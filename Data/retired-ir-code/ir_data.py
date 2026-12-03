"""Reproducible IR measurements. Pure analysis, packet decoding and disk recording."""
from __future__ import annotations
import binascii
import csv
import hashlib
import html
import json
import math
import struct
import time
from datetime import datetime, timezone
from pathlib import Path

CHANNELS = 12
PERIOD_US = 2000
VERSION = "mg-ir-2.1"
ENTER = 1.0
EXIT = 0.5
MIN_DROP_ADC = 30

def utc_now():
    return datetime.now(timezone.utc).isoformat()

def save_json(path, value):
    temporary = Path(str(path) + ".tmp")
    temporary.write_text(json.dumps(value, indent=2, allow_nan=False), encoding="utf-8")
    temporary.replace(path)

class PacketParser:
    def __init__(self):
        self.buffer = bytearray()
        self.crc_errors = 0
        self.discarded_bytes = 0

    def feed(self, data):
        self.buffer.extend(data)
        frames = []
        while len(self.buffer) >= 2:
            pos = self.buffer.find(b"\xaa\x55")
            if pos < 0:
                # Keep a possible first sync byte across reads.
                keep = 1 if self.buffer[-1] == 0xAA else 0
                self.discarded_bytes += len(self.buffer) - keep
                self.buffer = self.buffer[-1:] if keep else bytearray()
                break
            if pos:
                self.discarded_bytes += pos
                del self.buffer[:pos]
            if len(self.buffer) < 40:
                break
            p = self.buffer[:40]
            if p[2] != 1 or p[3] not in (1, 2) or binascii.crc_hqx(p[2:38], 0xFFFF) != int.from_bytes(p[38:40], "little"):
                self.crc_errors += 1
                del self.buffer[0]
                continue
            _, kind, seq, device_us, scan_us, *raw = struct.unpack("<BBIIH12H", p[2:38])
            del self.buffer[:40]
            if kind == 1 and any(x > 1023 for x in raw):
                self.crc_errors += 1
                continue
            frames.append(dict(kind=kind, seq=seq, device_us=device_us, scan_us=scan_us, raw=raw))
        return frames

def calibration_quality(row):
    clear = row.get("clear")
    if not clear:
        return dict(valid=False, reason="Capture empty-track baseline")
    mean, sd, n = float(clear["mean"]), float(clear["sd"]), int(clear["n"])
    # Near-zero channels cannot produce a meaningful downward excursion.
    direction = row.get("direction") or ("rise" if mean < 75 else "fall")
    if direction not in ("fall", "rise"):
        return dict(valid=False, reason="Choose rising or falling signal")
    available = mean if direction == "fall" else 1023-mean
    # Prototype 1 used a 30-count entry and a 15-count release. Raise the
    # entry only when measured baseline noise would otherwise cause chatter.
    delta = max(MIN_DROP_ADC, 6*sd)
    threshold = mean-delta if direction == "fall" else mean+delta
    valid = n >= 500 and 0 <= mean <= 1023 and sd <= 35 and available >= 2*delta
    reason = "Baseline ready; verify bead passages" if valid else "Unstable/near rail: check wiring, light or signal direction"
    return dict(valid=valid, reason=reason, direction=direction,
                direction_source="selected" if row.get("direction") else "inferred",
                baseline_adc=round(mean,2), noise_adc=round(sd,2), delta_adc=round(delta,2),
                threshold_enter_adc=round(threshold,2),
                threshold_exit_adc=round(mean-delta*EXIT if direction=="fall" else mean+delta*EXIT,2),
                method="empty_track_baseline", provisional=True)

def normalized(raw, cal):
    quality = calibration_quality(cal)
    mean = cal["clear"]["mean"]
    sign = 1 if quality["direction"] == "rise" else -1
    return sign * (raw-mean) / quality["delta_adc"]

def classify(value, previous):
    if previous is None:
        return value >= ENTER
    return value > EXIT if previous else value >= ENTER

class Channel:
    def __init__(self):
        self.state = None
        self.observed = 0.0
        self.blocked = 0.0
        self.entries = 0
        self.first_activity = None
        self.first_sustained = None
        self.run_start = None
        self.left_censored = False
        self.sustained_marked = False
        self.longest = 0.0
        self.complete_runs = 0
        self.complete_duration = 0.0
        self.bins = {}  # second -> [observed_s, blocked_s, new interruptions]

    def integrate(self, start, end):
        duration = end-start
        self.observed += duration
        if self.state:
            self.blocked += duration
        while start < end-1e-12:
            second = int(math.floor(start))
            stop = min(end, second+1)
            b = self.bins.setdefault(second, [0.0, 0.0, 0])
            b[0] += stop-start
            if self.state:
                b[1] += stop-start
            start = stop

class TrialRecorder:
    """Time integration excludes gaps. Run durations carry explicit censoring flags."""
    def __init__(self, root, metadata, calibration, sustained_ms=1000):
        self.id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S_%fZ")
        self.folder = Path(root) / self.id
        self.folder.mkdir(parents=True)
        self.calibration = json.loads(json.dumps(calibration))
        self.raw_only = metadata.get("raw_only") is True
        self.sustained = sustained_ms/1000
        self.channels = [Channel() for _ in range(CHANNELS)]
        self.raw_bins = [{} for _ in range(CHANNELS)]
        self.first_device = None
        self.last_t = None
        self.last_seq = None
        self.started_mono = time.monotonic()
        self.first_received_mono = None
        self.samples = 0
        self.missing = 0
        self.gaps = 0
        self.max_scan_us = 0
        self.crc_errors = 0
        self.files = []
        self.raw = self.writer("raw.csv", ["sequence","device_us_32","device_us_unwrapped","elapsed_s",
            "host_receive_utc","host_monotonic_s","scan_span_us","missing_before","gap_before","crc_errors_total"] +
            [f"R{i+1}_A{i}_adc" for i in range(12)] + ["blocked_mask"])
        self.events = self.writer("events.csv", ["host_utc","host_elapsed_s","latest_sensor_elapsed_s",
            "source","event","channel","details_json"])
        self.runs = self.writer("blockage_intervals.csv", ["channel","start_s","end_s","observed_duration_s",
            "left_censored","right_censored","sustained_threshold_reached"])
        self.motion = self.writer("motion.csv", ["host_utc","host_elapsed_s","latest_sensor_elapsed_s",
            "zero_known","estimated_angle_deg","target_deg","moving","gate_commanded","servo_output",
            "magnet_reported","magnet_remaining_ms"])
        self.meta = dict(schema=VERSION, trial_id=self.id, status="recording", started_utc=utc_now(),
            experiment=metadata, calibration=self.calibration,
            settings=dict(nominal_scan_hz=500, adc_bits=10, adc_reference="AVcc, not measured",
                channel_map={f"R{i+1}": f"A{i}" for i in range(12)}, enter=ENTER, exit=EXIT,
                threshold_rule="max(30 ADC, 6 baseline SD) entry; half that deviation for release (30/15 ADC at low noise); automatic rising direction if baseline <75 ADC, otherwise falling; per-channel override",
                consecutive_samples=1, sustained_blockage_ms=sustained_ms, gap_cutoff_us=2*PERIOD_US),
            interpretation="A classified state means the raw ADC crossed its baseline-derived threshold, not proven physical blockage. IR interruptions are not bead counts. Sustained occlusion is not a confirmed clog.",
            timing="Device scan-start clock; sequential channels span scan_span_us. Host markers are not hardware synchronized.")
        sources = [Path(__file__), Path(__file__).with_name("ir_service.py"), Path(__file__).with_name("app.py"),
                   Path(__file__).parent/"mega_ir_controller"/"mega_ir_controller.ino",
                   Path(__file__).parent/"ender_motion_controller"/"ender_motion_controller.ino"]
        self.meta["local_source_sha256"] = {str(p.relative_to(Path(__file__).parent)): hashlib.sha256(p.read_bytes()).hexdigest()
                                            for p in sources if p.exists()}
        self.meta["firmware_note"] = "Hashes describe local source files, not proof of the firmware flashed to either board."
        save_json(self.folder/"metadata.json", self.meta)
        self.flush_at = time.monotonic()+1
        self.closed = False

    def writer(self, name, fields):
        stream = (self.folder/name).open("w", newline="", encoding="utf-8")
        self.files.append(stream)
        writer = csv.writer(stream)
        writer.writerow(fields)
        return writer

    def mark(self, source, event, details=None, channel="", sensor_time=None):
        self.events.writerow([utc_now(), round(time.monotonic()-self.started_mono,6),
            sensor_time if sensor_time is not None else self.last_t if self.last_t is not None else "", source,event,channel,
            json.dumps(details or {}, ensure_ascii=True)])

    def motion_status(self, board):
        self.motion.writerow([utc_now(),round(time.monotonic()-self.started_mono,6),
            self.last_t if self.last_t is not None else "", board.get("zero"),board.get("angle"),
            board.get("target"),board.get("moving"),board.get("gate"),board.get("servo_output"),
            board.get("magnet"),board.get("magnet_remaining_ms")])

    def end_run(self, i, t, right):
        c = self.channels[i]
        if c.run_start is None:
            return
        duration = max(0,t-c.run_start)
        c.longest = max(c.longest,duration)
        if duration >= self.sustained and not c.sustained_marked:
            if c.first_sustained is None: c.first_sustained = c.run_start
            self.mark("sensor","sustained_blockage",dict(onset_s=c.run_start,confirmation_s=t,
                left_censored=c.left_censored,meaning="candidate only; validate with video"),i+1,sensor_time=t)
            c.sustained_marked = True
        self.runs.writerow([i+1,round(c.run_start,6),round(t,6),round(duration,6),
            int(c.left_censored),int(right),int(duration >= self.sustained)])
        if not right and not c.left_censored:
            c.complete_runs += 1
            c.complete_duration += duration
        c.run_start = None

    def consume(self, frame):
        if self.first_device is None:
            self.first_device = frame["device_time_us"]
            self.first_received_mono = frame["host_mono"]
        t = (frame["device_time_us"]-self.first_device)/1e6
        dt = t-self.last_t if self.last_t is not None else 0
        missing = max(0, ((frame["seq"]-self.last_seq)&0xFFFFFFFF)-1) if self.last_seq is not None else 0
        gap = self.last_t is not None and (missing > 0 or dt > 2*PERIOD_US/1e6 or dt <= 0)
        self.samples += 1
        self.missing += missing
        self.gaps += int(gap)
        self.max_scan_us = max(self.max_scan_us,frame["scan_us"])
        self.crc_errors = frame.get("trial_crc_errors",0)
        if gap:
            self.mark("acquisition","data_gap",dict(missing=missing,interval_s=dt))
        mask = 0
        for i,c in enumerate(self.channels):
            raw = frame["raw"][i]
            b = self.raw_bins[i].setdefault(int(t),[0,0,1023,0])
            b[0] += raw; b[1] += 1; b[2] = min(b[2],raw); b[3] = max(b[3],raw)
            if self.raw_only:
                continue
            if self.last_t is not None:
                if gap:
                    self.end_run(i,self.last_t,True)
                    c.state = None
                else:
                    c.integrate(self.last_t,t)
            before = c.state
            c.state = classify(normalized(frame["raw"][i],self.calibration[i]),before)
            if c.state:
                mask |= 1 << i
            if c.state and not before:
                c.run_start = t
                c.left_censored = before is None
                c.sustained_marked = False
                if c.first_activity is None:
                    c.first_activity = t
                if before is not None:
                    c.entries += 1
                    c.bins.setdefault(int(t),[0.0,0.0,0])[2] += 1
                    self.mark("sensor","beam_blocked",dict(sensor_elapsed_s=t),i+1,sensor_time=t)
            elif before and not c.state:
                self.end_run(i,t,False)
                self.mark("sensor","beam_clear",dict(sensor_elapsed_s=t),i+1,sensor_time=t)
            if c.state and c.run_start is not None and t-c.run_start >= self.sustained and not c.sustained_marked:
                c.sustained_marked = True
                if c.first_sustained is None:
                    c.first_sustained = c.run_start
                self.mark("sensor","sustained_blockage",dict(onset_s=c.run_start,confirmation_s=t,
                    left_censored=c.left_censored,meaning="candidate only; validate with video"),i+1,sensor_time=t)
        self.raw.writerow([frame["seq"],frame["device_us"],frame["device_time_us"],round(t,6),frame["host_utc"],
            frame["host_mono"],frame["scan_us"],missing,int(gap),frame.get("crc_errors",0),*frame["raw"],
            "" if self.raw_only else mask])
        self.last_t, self.last_seq = t,frame["seq"]
        if time.monotonic() >= self.flush_at:
            for f in self.files:
                f.flush()
            self.flush_at = time.monotonic()+1

    def summary(self):
        out = []
        for i,c in enumerate(self.channels):
            if self.raw_only:
                out.append(dict(channel=i+1,pin=f"A{i}",observed_s=None,blocked_s=None,
                    blocked_fraction=None,interruptions=None,interruptions_per_s=None,
                    first_observed_block_s=None,first_sustained_block_onset_s=None,
                    longest_observed_block_s=None,complete_block_intervals=None,
                    mean_complete_block_s=None,current_block_s=None))
                continue
            run = max(0,(self.last_t or 0)-c.run_start) if c.run_start is not None else 0
            out.append(dict(channel=i+1, pin=f"A{i}",observed_s=round(c.observed,6), blocked_s=round(c.blocked,6),
                blocked_fraction=c.blocked/c.observed if c.observed else None,
                interruptions=c.entries, interruptions_per_s=c.entries/c.observed if c.observed else None,
                first_observed_block_s=c.first_activity, first_sustained_block_onset_s=c.first_sustained,
                longest_observed_block_s=max(c.longest,run), complete_block_intervals=c.complete_runs,
                mean_complete_block_s=c.complete_duration/c.complete_runs if c.complete_runs else None,
                current_block_s=run))
        return out

    def finish(self, reason="manual"):
        if self.closed:
            return
        for i in range(12):
            self.end_run(i,self.last_t or 0,True)
        self.mark("logger","recording_stopped",dict(reason=reason))
        rows = self.summary()
        writer = self.writer("summary.csv",list(rows[0]))
        writer.writerows([list(r.values()) for r in rows])
        writer = self.writer("timeseries.csv",["channel","bin_start_s","observed_s","blocked_s","blocked_fraction",
            "interruptions","interruptions_per_observed_s","raw_mean_adc","raw_span_adc","signal_hint"])
        for i,c in enumerate(self.channels):
            for second,(total,n,low,high) in sorted(self.raw_bins[i].items()):
                obs,blocked,entries=c.bins.get(second,[0.0,0.0,0])
                span=high-low
                noise=calibration_quality(self.calibration[i]).get("noise_adc",0)
                hint=("unclassified" if self.raw_only or not obs else
                    "insufficient_coverage" if obs<0.5 or n<125 else
                    "variable_signal" if span>=max(20,6*noise) else
                    "stable_occlusion_candidate" if blocked/obs>=0.9 else
                    "near_baseline" if blocked/obs<=0.1 else "intermittent_deviation")
                writer.writerow([i+1,second,obs,blocked,blocked/obs if obs else "",entries,
                    entries/obs if obs else "",total/n,span,hint])
        self.meta.update(status="complete" if reason in ("manual","duration") else "interrupted",stop_reason=reason,
            ended_utc=utc_now(), sensor_duration_s=self.last_t or 0, samples=self.samples,
            missing_frames=self.missing, gap_intervals=self.gaps, crc_errors=self.crc_errors,
            maximum_scan_span_us=self.max_scan_us,
            effective_received_hz=(self.samples-1)/self.last_t if self.last_t else 0,
            quality_flags=(["raw_only_unclassified"] if self.raw_only else ["baseline_threshold_bead_validation_required"]) +
                (["data_gaps"] if self.gaps else []) + (["crc_errors"] if self.crc_errors else []) +
                (["no_samples"] if not self.samples else []) + (["interrupted"] if reason not in ("manual","duration") else []))
        save_json(self.folder/"metadata.json",self.meta)
        for stream in self.files:
            stream.close()
        self.closed = True
        self.write_report(rows)

    def write_report(self, rows):
        plots = []
        for name,key,title,scale in [("occupancy","blocked_fraction","Fraction of observed time beyond baseline threshold",100),
                                    ("activity","interruptions_per_s","Detected interruptions per observed second",1)]:
            vals=[(r[key] or 0)*scale for r in rows]
            maxv=100 if scale==100 else max(max(vals),1)
            svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="420" viewBox="0 0 1000 420">',
                '<rect width="1000" height="420" fill="white"/>',
                f'<text x="50" y="32" font-family="Arial" font-size="20">{title}</text>']
            for i,v in enumerate(vals):
                x=65+i*76; h=v/maxv*280
                svg += [f'<rect x="{x}" y="{340-h:.2f}" width="48" height="{h:.2f}" fill="#087e8b"/>',
                    f'<text x="{x+24}" y="365" text-anchor="middle" font-family="Arial">R{i+1}</text>',
                    f'<text x="{x+24}" y="{330-h:.2f}" text-anchor="middle" font-family="Arial" font-size="12">{(f"{v:.1f}{"%" if scale==100 else ""}" if rows[i][key] is not None else "n/a")}</text>']
            svg += ['<text x="50" y="405" font-family="Arial" font-size="13">IR proxy measurements. Interruptions are not bead counts; sustained occlusion is not proof of a clog.</text></svg>']
            content="".join(svg)
            (self.folder/f"{name}.svg").write_text(content,encoding="utf-8")
            plots.append(content)
        warnings=", ".join(self.meta["quality_flags"]) or "No detected packet gaps; physical sensor accuracy still requires validation."
        title=html.escape(str(self.meta["experiment"].get("label") or self.id))
        table="".join(f'<tr><td>R{r["channel"]}</td><td>{100*r["blocked_fraction"]:.2f}%</td><td>{r["interruptions"]}</td><td>{r["longest_observed_block_s"]:.3f}</td></tr>'
            if r["blocked_fraction"] is not None else f'<tr><td>R{r["channel"]}</td><td>n/a</td><td>n/a</td><td>n/a</td></tr>' for r in rows)
        report=f'''<!doctype html><meta charset="utf-8"><title>{title} — IR trial</title>
<style>body{{font:16px Arial;margin:36px auto;max-width:1050px;color:#173247}}svg{{width:100%;height:auto}}td,th{{padding:8px 24px;border-bottom:1px solid #ddd;text-align:left}}small{{color:#526574}}</style>
<h1>{title}</h1><p>Trial {self.id} · {self.meta['status']} · {self.meta['sensor_duration_s']:.3f} s · {self.samples} scans</p>
<p><b>Quality:</b> {html.escape(warnings)}</p><p>Condition: {html.escape(str(self.meta['experiment'].get('condition')))}. Gate and magnet commands and reported relay state are software timestamps, not measurements of physical actuation onset.</p>
{''.join(plots)}<table><tr><th>Corridor</th><th>Blocked time</th><th>Interruptions</th><th>Longest observed block (s)</th></tr>{table}</table>
<p>Baseline-derived thresholds are provisional until bead passages are checked against video. Long threshold-exceeding intervals can be dense moving flow or a stationary queue. Review video before assigning failure order. Near-baseline readings can mean no supply or an upstream blockage.</p>
<p>Samples are sequential at nominal 500 scans/s (2 ms per channel); observed maximum scan span: {self.max_scan_us} µs. Do not claim 1 ms timing accuracy. See metadata.json for calibration, missing samples and settings.</p>
<small>Generated from recorded data by {VERSION}. Use raw.csv and calibration metadata to reproduce the classification. Use complete and censored intervals appropriately in survival analysis; these intervals are not escape counts for a discrete Weibull fit.</small>'''
        (self.folder/"report.html").write_text(report,encoding="utf-8")
