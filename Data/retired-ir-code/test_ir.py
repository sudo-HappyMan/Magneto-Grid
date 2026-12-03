"""Synthetic verification only. Temporary recordings never enter real trial storage."""
import binascii
import csv
import json
import struct
import sys
import tempfile
import threading
import time
import unittest
import urllib.request
import urllib.error
import zipfile
import io
from types import SimpleNamespace
from http.server import ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch, MagicMock

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from ir_data import PacketParser, TrialRecorder, calibration_quality, classify, normalized
from ir_service import IRService
import app

def reference(clear=800,blocked=200):
    return {"clear":{"mean":clear,"sd":2,"n":1500},"blocked":{"mean":blocked,"sd":2,"n":1500}}

def frame(seq,raw=800,device=None):
    device=seq*2000 if device is None else device
    return dict(seq=seq,device_us=device&0xFFFFFFFF,device_time_us=device,scan_us=1512,
                raw=[raw]*12,host_utc="SYNTHETIC",host_mono=time.monotonic(),crc_errors=0)

def packet(f,kind=1):
    p=struct.pack("<BBIIH12H",1,kind,f["seq"],f["device_us"],f["scan_us"],*f["raw"])
    return b"\xaa\x55"+p+struct.pack("<H",binascii.crc_hqx(p,0xFFFF))

class PacketTests(unittest.TestCase):
    def test_split_frames_resync_and_crc(self):
        p=PacketParser(); good=packet(frame(1)); bad=bytearray(packet(frame(2))); bad[20]^=1
        stream=b"garbage"+good+bad+packet(frame(3))
        output=[]
        for i in range(0,len(stream),7): output+=p.feed(stream[i:i+7])
        self.assertEqual([f["seq"] for f in output],[1,3])
        self.assertGreater(p.crc_errors,0)
        self.assertEqual(output[0]["raw"],[800]*12)

    def test_baseline_threshold_direction_and_hysteresis(self):
        high=reference()
        self.assertTrue(calibration_quality(high)["valid"])
        self.assertEqual(calibration_quality(high)["direction"],"fall")
        self.assertEqual(calibration_quality(high)["threshold_enter_adc"],770)
        self.assertEqual(calibration_quality(high)["threshold_exit_adc"],785)
        self.assertGreaterEqual(normalized(750,high),1)
        low=reference(16,800)
        self.assertEqual(calibration_quality(low)["direction"],"rise")
        self.assertGreaterEqual(normalized(80,low),1)
        low["direction"]="fall"
        self.assertFalse(calibration_quality(low)["valid"])
        self.assertFalse(classify(.8,False))
        self.assertTrue(classify(.8,True))
        self.assertFalse(classify(.4,True))
        bad=reference();bad["clear"]["sd"]=200
        self.assertFalse(calibration_quality(bad)["valid"])

class RecordingTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.r=TrialRecorder(self.temp.name,{"label":"SYNTHETIC TEST","condition":"baseline"},[reference() for _ in range(12)],100)
    def tearDown(self):
        if not self.r.closed: self.r.finish("test")
        self.temp.cleanup()
    def test_known_occupancy_edges_and_interval_export(self):
        for n in range(251): self.r.consume(frame(n,200 if 50<=n<150 else 800))
        row=self.r.summary()[0]
        self.assertAlmostEqual(row["observed_s"],.5)
        self.assertAlmostEqual(row["blocked_fraction"],.4)
        self.assertEqual(row["interruptions"],1)
        self.assertAlmostEqual(row["longest_observed_block_s"],.2)
        self.assertAlmostEqual(row["first_sustained_block_onset_s"],.1)
        self.r.finish()
        with (self.r.folder/"blockage_intervals.csv").open(newline="") as f: runs=list(csv.DictReader(f))
        self.assertEqual(len(runs),12)
        self.assertEqual(runs[0]["left_censored"],"0")
        self.assertEqual(runs[0]["right_censored"],"0")
        self.assertIn("not bead counts",(self.r.folder/"report.html").read_text())
        self.assertTrue((self.r.folder/"occupancy.svg").exists())
        with (self.r.folder/"timeseries.csv").open(newline="") as f:
            bins=list(csv.DictReader(f))
        self.assertEqual(bins[0]["signal_hint"],"variable_signal")
        self.assertEqual(float(bins[0]["raw_span_adc"]),600)
    def test_gap_excluded_and_censored(self):
        for n in (0,1,2,5,6): self.r.consume(frame(n,200))
        self.r.finish()
        row=self.r.summary()[0]
        self.assertAlmostEqual(row["observed_s"],.006)
        self.assertEqual(row["blocked_fraction"],1)
        self.assertEqual(self.r.missing,2)
        self.assertEqual(row["interruptions"],0)
        self.assertEqual(row["complete_block_intervals"],0)
        with (self.r.folder/"blockage_intervals.csv").open(newline="") as f: runs=list(csv.DictReader(f))
        self.assertTrue(all(r["left_censored"]=="1" and r["right_censored"]=="1" for r in runs))
    def test_threshold_reached_on_clear_sample(self):
        for n in range(60): self.r.consume(frame(n,200 if 1<=n<58 else 800))
        self.assertAlmostEqual(self.r.summary()[0]["first_sustained_block_onset_s"],.002)
    def test_metadata_labels_interrupted_and_bins_conserve_time(self):
        for n in range(510): self.r.consume(frame(n,200 if n%100<50 else 800))
        self.r.finish("mega_disconnected")
        meta=json.loads((self.r.folder/"metadata.json").read_text())
        self.assertEqual(meta["status"],"interrupted")
        self.assertIn("interrupted",meta["quality_flags"])
        c=self.r.channels[0]
        self.assertAlmostEqual(sum(v[0] for v in c.bins.values()),c.observed)
        self.assertAlmostEqual(sum(v[1] for v in c.bins.values()),c.blocked)

class ServiceTests(unittest.TestCase):
    def test_empty_baseline_capture_and_direction_override(self):
        with tempfile.TemporaryDirectory() as d:
            s=IRService(d)
            s._begin_baseline("test")
            for n in range(600):
                f=frame(n,800)
                f["raw"][0]=16
                s._receive(f)
            s.capture["start"]=time.monotonic()-4
            f=frame(600,800);f["raw"][0]=16;s._receive(f)
            self.assertTrue(s.clear_verified)
            self.assertTrue(s.snapshot()["calibration_ready"])
            self.assertEqual(s.snapshot()["channels"][0]["quality"]["direction"],"rise")
            s.set_direction(1,"fall")
            self.assertFalse(s.snapshot()["channels"][0]["quality"]["valid"])
            s.set_direction(1,"auto")
            self.assertTrue(s.snapshot()["channels"][0]["quality"]["valid"])
    def test_clock_wrap_and_reset_detection(self):
        with tempfile.TemporaryDirectory() as d:
            s=IRService(d)
            s._receive(frame(9,device=0xFFFFFF00))
            s._receive(frame(10,device=0xFFFFFF00+2000))
            self.assertEqual(s.unwrapped,0xFFFFFF00+2000)
            s._receive(frame(0,device=20))
            self.assertEqual(s.unwrapped,20)
            self.assertFalse(s.clear_verified)
    def test_calibration_validation_prevents_bad_trial(self):
        with tempfile.TemporaryDirectory() as d:
            s=IRService(d)
            with patch.object(s,"is_ready",return_value=True):
                with self.assertRaises(ValueError):s.start_trial({},1000)
                s.clear_verified=True
                with self.assertRaises(ValueError):s.start_trial({},1000)
    def test_connection_reset_does_not_join_sessions(self):
        with tempfile.TemporaryDirectory() as d:
            s=IRService(d);s.calibration=[reference() for _ in range(12)];s.clear_verified=True
            with patch.object(s,"is_ready",return_value=True):s.start_trial({"label":"SYNTHETIC"},100)
            for n in range(10,30):s._receive(frame(n))
            s._receive(frame(0,device=1))
            self.assertIsNone(s.recorder)
            self.assertEqual(s.last_trial["status"],"interrupted")
    def test_api_range_and_trial_metadata_validation(self):
        self.assertEqual(app.command_for({"action":"move","value":-180}),"MOVE -180.00")
        for v in (-181,41,float('nan')):
            with self.assertRaises(ValueError):app.command_for({"action":"move","value":v})
        with self.assertRaises(ValueError):app.trial_settings({"condition":"magnetic_block","duration_s":10,"sustained_ms":1000})
        meta,threshold=app.trial_settings({"condition":"baseline","duration_s":15,"sustained_ms":1000})
        self.assertIsNone(meta["batch_beads"])
        self.assertEqual(threshold,1000)
        self.assertEqual(app.command_for({"action":"magnet_on","value":500}),"MAGNET ON 500")
        self.assertEqual(app.command_for({"action":"magnet_off"}),"MAGNET OFF")
        for duration in (0,2001,20.5,float('nan')):
            with self.assertRaises(ValueError):app.command_for({"action":"magnet_on","value":duration})
        with self.assertRaises(ValueError):
            app.trial_settings({"condition":"baseline","duration_s":15,"sustained_ms":1000,
                                "magnet_pulse_ms":500,"open_gate":True})
        with self.assertRaises(ValueError):
            app.trial_settings({"condition":"magnetic_block","target_corridor":1,"duration_s":15,
                                "sustained_ms":1000,"magnet_pulse_ms":500,"open_gate":False})

class HTTPWorkflowTests(unittest.TestCase):
    def test_automatic_gate_then_magnet_pulse_order(self):
        fake_sensors=MagicMock()
        fake_sensors.recorder=None
        fake_sensors.lock=threading.RLock()
        fake_sensors.start_trial.side_effect=lambda *_: setattr(fake_sensors,'recorder',SimpleNamespace(id='TEST')) or 'TEST'
        fake_sensors.first_frame_event.wait.return_value=True
        fake_sensors.is_ready.return_value=True
        fake_motion=MagicMock()
        fake_motion.snapshot.return_value={'ready':True,'board':{'zero':True,'moving':False,
            'gate':'closed','magnet':'off'}}
        with patch.object(app,'sensors',fake_sensors),patch.object(app,'controller',fake_motion):
            result=app.perform_api('/api/trial/start',{'condition':'magnetic_block','target_corridor':3,
                'duration_s':10,'sustained_ms':1000,'open_gate':True,'magnet_pulse_ms':500})
        self.assertEqual(result['trial_id'],'TEST')
        self.assertEqual([c.args[0] for c in fake_motion.send.call_args_list],['GATE OPEN','MAGNET ON 500'])

    def test_trial_finish_requests_magnet_off(self):
        with tempfile.TemporaryDirectory() as d:
            s=IRService(d)
            s.calibration=[reference() for _ in range(12)]
            s.clear_verified=True
            fake_motion=MagicMock()
            fake_motion.snapshot.return_value={'ready':True,'board':{'magnet':'on'}}
            with patch.object(s,'is_ready',return_value=True),patch.object(app,'controller',fake_motion):
                s.before_trial_finish=app.release_magnet_at_trial_end
                s.start_trial({'label':'SYNTHETIC'},100)
                s._receive(frame(0))
                s.stop_trial('duration')
            fake_motion.send.assert_called_once_with('MAGNET OFF')

    def test_record_mark_finalize_download_and_motion_guard(self):
        with tempfile.TemporaryDirectory() as d:
            s=IRService(d)
            s.port=object()  # No real serial connection or motor command is used.
            s.calibration=[reference() for _ in range(12)];s.clear_verified=True
            s._receive(frame(0))
            with patch.object(app,"sensors",s):
                server=ThreadingHTTPServer(('127.0.0.1',0),app.Handler)
                thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
                base=f'http://127.0.0.1:{server.server_port}'
                def post(path,data):
                    req=urllib.request.Request(base+path,json.dumps(data).encode(),{'Content-Type':'application/json'})
                    with urllib.request.urlopen(req) as r:return json.load(r)
                try:
                    started=post('/api/trial/start',{'label':'SYNTHETIC HTTP TEST','condition':'baseline','duration_s':0,'sustained_ms':100})
                    self.assertTrue(started['ok'])
                    with self.assertRaises(urllib.error.HTTPError) as error:post('/api/action',{'action':'move','value':40})
                    self.assertEqual(error.exception.code,400)
                    for n in range(1,252):s._receive(frame(n,200 if 51<=n<151 else 800))
                    post('/api/trial/marker',{'name':'magnet_on','note':'synthetic observation only'})
                    post('/api/trial/stop',{})
                    with urllib.request.urlopen(base+'/api/trials') as r:listed=json.load(r)
                    self.assertEqual(listed['trials'][0]['status'],'complete')
                    with urllib.request.urlopen(base+f"/api/trials/{started['trial_id']}/download.zip") as r:z=zipfile.ZipFile(io.BytesIO(r.read()))
                    names=z.namelist()
                    self.assertTrue(any(n.endswith('/raw.csv') for n in names))
                    events=z.read(next(n for n in names if n.endswith('/events.csv'))).decode()
                    self.assertIn('magnet_on',events)
                    with urllib.request.urlopen(base+'/api/trials-summary.csv') as r:
                        rows=list(csv.DictReader(io.StringIO(r.read().decode())))
                    self.assertEqual(len(rows),12)
                    self.assertAlmostEqual(float(rows[0]['blocked_fraction']),.4)
                finally:
                    server.shutdown();server.server_close();thread.join()
                    if s.recorder:s.stop_trial('test_cleanup')
                    s.port=None

if __name__=="__main__":unittest.main()
