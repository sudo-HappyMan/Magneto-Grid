"""Independent Mega connection, calibration and trial lifecycle."""
from __future__ import annotations
import csv
import io
import json
import math
import threading
import time
from collections import deque
from pathlib import Path
import serial
from serial.tools import list_ports
from ir_data import (PacketParser, TrialRecorder, calibration_quality, normalized, classify,
                     save_json, utc_now, VERSION)

class IRService:
    def __init__(self, root):
        self.root=Path(root)
        self.logs=self.root/"trials"
        self.lock=threading.RLock()
        self.port=None
        self.port_name=None
        self.last_seen=0.0
        self.latest=None
        self.error=""
        self.parser=PacketParser()
        self.previous=None
        self.unwrapped=0
        self.total_missing=0
        self.received=0
        self.first_device_time=None
        self.calibration=[{} for _ in range(12)]
        path=self.root/"ir_calibration.json"
        if path.exists():
            try:
                data=json.loads(path.read_text(encoding="utf-8"))
                rows=data["channels"]
                if len(rows)!=12: raise ValueError("Expected 12 channels")
                for row in rows:
                    for key in ("clear",):
                        if key in row:
                            ref=row[key]
                            if not (0 <= float(ref["mean"]) <= 1023 and 0 <= float(ref["sd"]) <= 1023):
                                raise ValueError("Invalid calibration reference")
                self.calibration=rows
            except (ValueError,KeyError,TypeError):
                self.error="Saved calibration is invalid; capture new references."
        self.clear_verified=False
        self.capture=None
        self.capture_message=""
        self.states=[None]*12
        self.blocked_since=[None]*12
        self.last_change=[None]*12
        self.history=deque(maxlen=250)
        self.recorder=None
        self.last_trial=None
        self.crc_at_start=0
        self.first_frame_event=threading.Event()
        self.before_trial_finish=None

    def connect(self, name):
        if name not in {p.device for p in list_ports.comports()}:
            raise ValueError("Choose the Mega COM port from the detected list")
        self.disconnect()
        p=serial.Serial(name,250000,timeout=0.02,write_timeout=0.5)
        with self.lock:
            self.port=p; self.port_name=name; self.latest=None; self.last_seen=0
            self.error=""; self.previous=None; self.parser=PacketParser(); self.total_missing=0
            self.received=0; self.first_device_time=None
            self.clear_verified=False; self.capture=None; self.states=[None]*12; self.history.clear()
        threading.Thread(target=self._read,args=(p,),daemon=True).start()

    def disconnect(self):
        with self.lock:
            if self.recorder: self._finish("mega_disconnected")
            old=self.port
            self.port=None; self.port_name=None; self.latest=None; self.capture=None
            self.clear_verified=False
        if old:
            try: old.close()
            except (OSError,serial.SerialException): pass

    def _read(self, p):
        start=time.monotonic(); next_hello=start+2; identified=False
        try:
            while True:
                with self.lock:
                    if self.port is not p: return
                data=p.read(p.in_waiting or 1)
                with self.lock:
                    if self.port is not p: return
                    for f in self.parser.feed(data):
                        if f["kind"]==2 and f["raw"][:2]==[0x4D47,0x4952]:
                            if f["raw"][2:4] != [500,2000]:
                                self.error="Mega sketch is outdated: upload the 500 scans/s mega_ir_controller.ino."
                                continue
                            if self.recorder: self._finish("mega_reset")
                            identified=True; self.previous=None; self.latest=None
                            self.received=0; self.first_device_time=None; self.total_missing=0
                            self.clear_verified=False
                            self._begin_baseline("Automatic baseline: keep all corridors empty for 3 seconds.")
                            self.states=[None]*12
                            p.write(b"START\n")
                        elif f["kind"]==1 and identified:
                            self._receive(f)
                    now=time.monotonic()
                    if not identified and now>=next_hello:
                        p.write(b"HELLO\n"); next_hello=now+0.75
                    if now-start>5 and not identified and not self.error:
                        self.error="No Mega IR firmware handshake. Check port and upload mega_ir_controller.ino."
                    if self.recorder and now-self.last_seen>2:
                        self._finish("mega_stream_timeout")
                    if self.capture and now-self.last_seen>2:
                        self.capture=None; self.capture_message="Capture failed: sensor stream stopped."
                    if self.recorder:
                        limit=self.recorder.meta["experiment"].get("duration_s",0)
                        if limit and self.recorder.last_t is not None and self.recorder.last_t>=limit:
                            self._finish("duration")
        except (serial.SerialException,OSError,ValueError) as exc:
            with self.lock:
                if self.port is p:
                    self.error=f"Mega acquisition stopped: {exc}"
                    self.port=None; self.latest=None; self.capture=None
                    if self.recorder:
                        try: self._finish("acquisition_error")
                        except OSError:
                            for stream in self.recorder.files:
                                try: stream.close()
                                except OSError: pass
                            self.recorder=None
            try: p.close()
            except (serial.SerialException,OSError): pass

    def _receive(self, frame):
        if self.previous is not None:
            seq_delta=(frame["seq"]-self.previous["seq"])&0xFFFFFFFF
            clock_delta=(frame["device_us"]-self.previous["device_us"])&0xFFFFFFFF
            if not seq_delta: return
            if seq_delta>=0x80000000 or clock_delta>=0x80000000:
                if self.recorder: self._finish("device_clock_or_sequence_reset")
                self.clear_verified=False; self.states=[None]*12
                self.previous=None
                self.received=0; self.first_device_time=None
            else:
                self.total_missing+=max(0,seq_delta-1)
                self.unwrapped+=clock_delta
                if seq_delta>1 or clock_delta>8000:
                    self.states=[None]*12
        if self.previous is None:
            self.unwrapped=frame["device_us"]
        frame.update(device_time_us=self.unwrapped,host_utc=utc_now(),host_mono=time.monotonic(),
                     crc_errors=self.parser.crc_errors,trial_crc_errors=self.parser.crc_errors-self.crc_at_start)
        self.last_seen=frame["host_mono"]
        if self.first_device_time is None: self.first_device_time=self.unwrapped
        self.received+=1
        self.previous=frame
        self.latest=frame
        self.error=""
        if self.capture:
            capture=self.capture
            if capture["start"] is None: capture["start"]=frame["host_mono"]
            capture["n"]+=1
            for i,v in enumerate(frame["raw"]):
                capture["sums"][i]+=v; capture["squares"][i]+=v*v
            if frame["host_mono"]-capture["start"]>=3:
                n=capture["n"]
                if n<500:
                    self.capture_message="Capture failed: too few samples. Check USB stream."
                else:
                    for i in capture["indices"]:
                        mean=capture["sums"][i]/n
                        sd=math.sqrt(max(0,capture["squares"][i]/n-mean*mean))
                        self.calibration[i]["clear"]=dict(mean=mean,sd=sd,n=n,utc=utc_now(),method="empty_track_baseline")
                    save_json(self.root/"ir_calibration.json",dict(schema=VERSION,channels=self.calibration))
                    self.clear_verified=True
                    self.capture_message=f"Saved empty-track baseline for all 12 receivers from {n} scans. Check signal direction with passing beads."
                    self.states=[None]*12
                self.capture=None
        levels=[]
        for i,raw in enumerate(frame["raw"]):
            if calibration_quality(self.calibration[i])["valid"]:
                value=normalized(raw,self.calibration[i]); levels.append(value)
                before=self.states[i]
                self.states[i]=classify(value,before)
                if self.states[i] and before is not True: self.blocked_since[i]=self.unwrapped
                if self.states[i] != before: self.last_change[i]=self.unwrapped
                if not self.states[i]: self.blocked_since[i]=None
            else:
                levels.append(None); self.states[i]=None; self.blocked_since[i]=None
        if frame["seq"]%20==0:
            self.history.append(dict(t=self.unwrapped/1e6,raw=frame["raw"],levels=levels))
        if self.recorder:
            self.recorder.consume(frame)
            self.first_frame_event.set()

    def _begin_baseline(self, message):
        self.capture=dict(kind="clear",indices=list(range(12)),start=None,n=0,
                          sums=[0]*12,squares=[0]*12)
        self.capture_message=message
        self.clear_verified=False

    def capture_reference(self, kind, channel):
        with self.lock:
            if self.recorder: raise ValueError("Finish the trial before changing calibration")
            if not self.is_ready(): raise ValueError("Connect the Mega and wait for live readings")
            if self.capture: raise ValueError("A calibration capture is already running")
            if kind != "clear" or channel is not None: raise ValueError("Choose empty-track baseline capture")
            self._begin_baseline("Manual baseline capture: keep all corridors empty for 3 seconds.")

    def set_direction(self, channel, direction):
        with self.lock:
            if self.recorder or self.capture: raise ValueError("Wait until calibration or recording finishes")
            if type(channel) is not int or not 1 <= channel <= 12:
                raise ValueError("Choose a receiver R1 through R12")
            if direction not in ("fall","rise","auto"):
                raise ValueError("Choose falling, rising or automatic signal direction")
            row=self.calibration[channel-1]
            if direction=="auto": row.pop("direction",None)
            else: row["direction"]=direction
            save_json(self.root/"ir_calibration.json",dict(schema=VERSION,channels=self.calibration))
            self.states[channel-1]=None
            self.blocked_since[channel-1]=None

    def is_ready(self):
        return self.port is not None and self.latest is not None and time.monotonic()-self.last_seen<1

    def start_trial(self, metadata, sustained_ms):
        with self.lock:
            if self.recorder: raise ValueError("A trial is already recording")
            if not self.is_ready(): raise ValueError("Mega stream is not ready")
            if self.capture: raise ValueError("Wait for calibration capture to finish")
            if not self.clear_verified: raise ValueError("Capture clear beams once after each Mega connection")
            if not all(calibration_quality(c)["valid"] for c in self.calibration):
                raise ValueError("All 12 receivers need stable empty-track baselines")
            self.crc_at_start=self.parser.crc_errors
            self.first_frame_event.clear()
            self.recorder=TrialRecorder(self.logs,metadata,self.calibration,sustained_ms)
            self.recorder.mark("logger","recording_armed")
            return self.recorder.id

    def stop_trial(self, reason="manual"):
        with self.lock:
            if not self.recorder: raise ValueError("No active trial")
            self._finish(reason)
            return self.last_trial

    def _finish(self, reason):
        recorder=self.recorder
        if self.before_trial_finish:
            try:
                self.before_trial_finish()
            except (ValueError, OSError, serial.SerialException) as exc:
                recorder.mark("logger","magnet_off_request_failed",{"error":str(exc)})
        recorder.finish(reason)
        self.last_trial=dict(id=recorder.id,status=recorder.meta["status"],reason=reason)
        self.recorder=None

    def observe_motion(self, kind, value):
        with self.lock:
            if self.recorder:
                if kind=="status": self.recorder.motion_status(value)
                else: self.recorder.mark("motion_controller",kind,value)

    def marker(self, name, note=""):
        with self.lock:
            if not self.recorder: raise ValueError("Start a trial before adding a marker")
            self.recorder.mark("operator",name,dict(note=note))

    def snapshot(self):
        with self.lock:
            ready=self.is_ready()
            rows=[]
            for i,c in enumerate(self.calibration):
                quality=calibration_quality(c)
                raw=self.latest["raw"][i] if ready else None
                duration=(self.unwrapped-self.blocked_since[i])/1e6 if ready and self.blocked_since[i] is not None else 0
                recent=[p["raw"][i] for p in self.history if ready and self.unwrapped-p["t"]*1e6<=1_000_000]
                span=max(recent)-min(recent) if len(recent)>=8 else 0
                varying=quality["valid"] and span>=max(20,6*quality["noise_adc"])
                signal_state=("uncalibrated" if not quality["valid"] else
                    "variable_signal" if varying else
                    "stable_occlusion_candidate" if self.states[i] and duration>=1 else
                    "beam_deviated" if self.states[i] else "near_baseline")
                rows.append(dict(channel=i+1,pin=f"A{i}",raw=raw,calibration=c,quality=quality,
                    level=normalized(raw,c) if ready and quality["valid"] else None,
                    blocked=self.states[i] if ready else None, continuous_block_s=duration,
                    recent_span_adc=span,signal_state=signal_state))
            trial=None
            if self.recorder:
                r=self.recorder
                trial=dict(id=r.id,elapsed_s=r.last_t or 0,samples=r.samples,missing_frames=r.missing,
                    gaps=r.gaps,summary=r.summary(),metadata=r.meta["experiment"])
            capture=None
            if self.capture:
                capture=dict(kind=self.capture["kind"],channels=[i+1 for i in self.capture["indices"]],
                             progress=min(1,(time.monotonic()-self.capture["start"])/3) if self.capture["start"] else 0)
            return dict(connected=self.port is not None,ready=ready,port=self.port_name,error=self.error,
                channels=rows,history=list(self.history) if ready else [],clear_verified=self.clear_verified,
                calibration_ready=all(r["quality"]["valid"] for r in rows),capture=capture,capture_message=self.capture_message,
                sequence=self.latest["seq"] if ready else None,scan_span_us=self.latest["scan_us"] if ready else None,
                nominal_scan_hz=500,missing_frames=self.total_missing,crc_errors=self.parser.crc_errors,
                received_frames=self.received,effective_received_hz=(self.received-1)*1e6/(self.unwrapped-self.first_device_time)
                    if self.first_device_time is not None and self.unwrapped>self.first_device_time else None,
                trial=trial,last_trial=self.last_trial)

    def list_trials(self):
        result=[]
        if not self.logs.exists(): return result
        for folder in sorted(self.logs.iterdir(),reverse=True):
            if not folder.is_dir(): continue
            try:
                meta=json.loads((folder/"metadata.json").read_text(encoding="utf-8"))
            except (OSError,ValueError): continue
            active=self.recorder and self.recorder.id==folder.name
            status=meta["status"]
            if status=="recording" and not active: status="incomplete (app stopped)"
            result.append(dict(id=folder.name,label=meta["experiment"].get("label",""),condition=meta["experiment"].get("condition"),
                status=status,duration_s=meta.get("sensor_duration_s"),samples=meta.get("samples"),
                quality_flags=meta.get("quality_flags",[]),has_report=(folder/"report.html").exists()))
        return result

    def combined_summary(self):
        output=io.StringIO(newline="")
        writer=None
        for item in reversed(self.list_trials()):
            path=self.logs/item["id"]
            if not (path/"summary.csv").exists(): continue
            meta=json.loads((path/"metadata.json").read_text(encoding="utf-8"))
            with (path/"summary.csv").open(newline="",encoding="utf-8") as f:
                for row in csv.DictReader(f):
                    row=dict(trial_id=item["id"],condition=meta["experiment"].get("condition"),
                        target_corridor=meta["experiment"].get("target_corridor"),batch_beads=meta["experiment"].get("batch_beads"),
                        status=item["status"],quality_flags=";".join(meta.get("quality_flags",[])),**row)
                    if writer is None: writer=csv.DictWriter(output,fieldnames=list(row)); writer.writeheader()
                    writer.writerow(row)
        return output.getvalue().encode("utf-8")
