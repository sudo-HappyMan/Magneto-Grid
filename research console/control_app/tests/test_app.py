# No beads were inconvenienced by these tests.
"""Check the console routes, trial sequence, and review files."""
import json
import sys
import threading
import tempfile
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import app
import cv_jobs
import trial_library


class ControlAppTests(unittest.TestCase):
    def test_trial_library_moves_video_and_updates_paths(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            results = root / "results"
            folder = results / "trial-1"
            folder.mkdir(parents=True)
            source = root / "trial-1.mp4"
            source.write_bytes(b"video")
            (folder / "trial_record.json").write_text(json.dumps({
                "trial": "trial-1", "magnet_used": True, "target_corridor": "C7",
                "retained_candidates": 48}), encoding="utf-8")
            (folder / "end_state.json").write_text(json.dumps({"video": str(source)}), encoding="utf-8")
            (folder / "summary.json").write_text(json.dumps({"video": str(source)}), encoding="utf-8")
            library = root / "library"
            with patch.object(trial_library, "RESULTS", results), \
                 patch.object(trial_library, "LIBRARY", library), \
                 patch.object(trial_library, "MANIFEST", library / "organization_manifest.csv"):
                moved = trial_library.organize(folder)
            target = Path(moved["video"])
            self.assertTrue(target.is_file())
            self.assertEqual(target.parent, library)
            self.assertTrue(target.name.startswith("03_magnet_retained__C07__R0048__"))
            self.assertFalse(source.exists())
            self.assertEqual(json.loads((folder / "end_state.json").read_text())["video"], str(target))
            self.assertEqual(json.loads((folder / "summary.json").read_text())["video"], str(target))
            self.assertEqual(json.loads((folder / "trial_record.json").read_text())["display_name"], target.name)

    def test_previous_trial_completion_cannot_end_new_trial_before_board_start(self):
        unit = app.Controller()
        unit.trial = {"id": "new-trial", "state": "running", "finished_at": None}
        with patch.object(unit, "_save_trial"):
            unit._apply_board_status({"trial_phase": "complete"})
            self.assertEqual(unit.trial["state"], "running")
            unit._apply_board_status({"trial_phase": "tilting"})
            unit._apply_board_status({"trial_phase": "complete"})
        self.assertEqual(unit.trial["state"], "complete")
        self.assertIsNotNone(unit.trial["finished_at"])

    def test_delete_plan_only_includes_matching_trial_files(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            result_root = root / "results"
            folder = result_root / "processed_trials" / "sample"
            folder.mkdir(parents=True)
            source = root / "sample.mp4"
            source.write_bytes(b"video")
            (folder / "trial_record.json").write_text(json.dumps({"trial": "sample"}))
            (folder / "corridor_report.csv").write_text("segment\nC1\n")
            (folder / "summary.json").write_text(json.dumps({"video": str(source)}))
            with patch.object(cv_jobs, "RESULTS_ROOT", result_root), patch.object(cv_jobs, "OUTPUT", result_root / "processed_trials"):
                plan = cv_jobs.deletion_plan("processed_trials/sample")
                self.assertEqual(plan, [source.resolve(), folder.resolve()])
                with self.assertRaises(ValueError):
                    cv_jobs.deletion_plan("../sample")

    def test_magnet_on_and_off(self):
        self.assertEqual(app.command_for({"action": "magnet_on"}), "MAGNET ON")
        self.assertEqual(app.command_for({"action": "magnet_off"}), "MAGNET OFF")
        self.assertEqual(app.command_for({"action": "tilt25"}), "TILT25")

    def test_manual_gate_angle_validation(self):
        self.assertEqual(app.command_for({"action": "gate_angle", "value": 0}), "GATE ANGLE 0")
        self.assertEqual(app.command_for({"action": "gate_angle", "value": 38}), "GATE ANGLE 38")
        self.assertEqual(app.command_for({"action": "gate_angle", "value": 43}), "GATE ANGLE 43")
        for value in (-1, 44, 30.5, True, None, "nan"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                app.command_for({"action": "gate_angle", "value": value})

    def test_trial_requires_physical_confirmations_and_sends_board_sequence(self):
        board = {"zero": True, "moving": False, "feed_active": False,
                 "trial_supported": True, "trial_protocol": 4, "trial_phase": "idle"}
        unit = app.Controller()
        payload = {"horizontal_checked": True, "beads_loaded": True,
                   "loaded_balls": 120, "count_type": "estimated", "magnet": True,
                   "corridor": 5, "magnet_attached": True}
        with patch.object(unit, "snapshot", return_value={"ready": True, "board": board}), \
             patch.object(unit, "send") as send, patch.object(unit, "_save_trial"), \
             patch.object(app, "feed_settings", return_value=app.DEFAULT_FEED_SETTINGS):
            with self.assertRaisesRegex(ValueError, "Select the electromagnet corridor"):
                unit.start_trial({**payload, "corridor": None})
            with self.assertRaisesRegex(ValueError, "horizontal zero reference"):
                unit.start_trial({**payload, "horizontal_checked": False})
            trial = unit.start_trial(payload)
        self.assertEqual([call.args[0] for call in send.call_args_list],
                         ["TRIAL FEED 23 26", "TRIAL START 1"])
        self.assertEqual((trial["angle_deg"], trial["corridor"], trial["state"]), (25, 5, "running"))
        self.assertEqual(trial["magnet_hold_after_close_s"], 0)
        self.assertEqual(trial["flow_s"], 3)
        self.assertEqual(trial["feed_sequence"], {"angles_deg": [23, 26],
                         "half_cycle_ms": 120, "duration_ms": 3000, "ending_angle_deg": 43})
        self.assertEqual((trial["video_preroll_s"], trial["video_postroll_s"]), (0.5, 0))

        unit = app.Controller()
        with patch.object(unit, "snapshot", return_value={"ready": True, "board": board}), \
             patch.object(unit, "send") as send, patch.object(unit, "_save_trial"), \
             patch.object(app, "feed_settings", return_value=app.DEFAULT_FEED_SETTINGS):
            clear_trial = unit.start_trial({**payload, "magnet": False, "corridor": None})
        self.assertEqual([call.args[0] for call in send.call_args_list],
                         ["TRIAL FEED 23 26", "TRIAL START 0"])
        self.assertEqual(clear_trial["flow_s"], 3)
        self.assertEqual(clear_trial["feed_sequence"]["duration_ms"], 3000)
        self.assertEqual(clear_trial["video_postroll_s"], 0)

    def test_release_requires_armed_trial(self):
        unit = app.Controller()
        unit.trial = {"id": "trial-1", "state": "running"}
        with patch.object(unit, "snapshot", return_value={"ready": True,
                "board": {"trial_phase": "armed"}}), patch.object(unit, "send") as send, \
             patch.object(unit, "_save_trial"):
            unit.release_trial("trial-1")
        send.assert_called_once_with("TRIAL RELEASE")
        self.assertIn("released_at", unit.trial)

    # A successful take starts with the shutter, before the beads get a vote.
    def test_phone_recording_brackets_gate_release(self):
        events = []
        trial = {"id": "trial-2", "loaded_balls": 60, "count_type": "exact",
                 "magnet": False, "corridor": None, "angle_deg": 25, "state": "running"}
        fake = Mock()
        fake.lock = threading.RLock()
        fake.trial = trial
        fake.start_trial.side_effect = lambda payload: (events.append("start_trial"), trial.copy())[1]
        fake.release_trial.side_effect = lambda trial_id: events.append("release")
        fake.snapshot.return_value = {"trial": {"id": "trial-2", "state": "complete"}}
        with patch.object(app, "controller", fake), \
             patch.object(app, "wait_for_trial_phase", side_effect=lambda *args: events.append("armed")), \
             patch.object(app.phone_capture, "device_status", return_value={"ready": True}), \
             patch.object(app.phone_capture, "mp4_names", return_value=set()), \
             patch.object(app.phone_capture, "tap_shutter", side_effect=lambda: events.append("shutter")), \
             patch.object(app.phone_capture, "tap_shutter_fast", side_effect=lambda: events.append("shutter")), \
             patch.object(app.phone_capture, "pull_new_video", return_value=Path("trial-2.mp4")), \
             patch.object(app.cv_jobs, "queue_local_video", return_value={"message": "queued"}), \
             patch.object(app.time, "sleep", side_effect=lambda seconds: events.append(("sleep", seconds))):
            app._run_phone_trial({"loaded_balls": 60})
        self.assertEqual(events[:5], ["start_trial", "armed", "shutter", ("sleep", 0.5), "release"])
        self.assertNotIn(("sleep", 0.2), events)
        self.assertNotIn(("sleep", 3.0), events)
        self.assertEqual(events[-1], "shutter")

    def test_motion_only_api_routes(self):
        server = ThreadingHTTPServer(("127.0.0.1", 0), app.Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        base = f"http://127.0.0.1:{server.server_port}"
        try:
            with urllib.request.urlopen(base + "/") as response:
                page = response.read().decode("utf-8")
            self.assertIn('id="magnet-toggle"', page)
            self.assertNotIn('data-view="ir"', page)
            for path in ("/api/ir/status", "/api/trials", "/research.js"):
                with self.assertRaises(urllib.error.HTTPError) as error:
                    urllib.request.urlopen(base + path)
                self.assertEqual(error.exception.code, 404)
            request = urllib.request.Request(
                base + "/api/action", json.dumps({"action": "magnet_on"}).encode(),
                {"Content-Type": "application/json"})
            with patch.object(app.controller, "send") as send:
                with urllib.request.urlopen(request) as response:
                    self.assertTrue(json.load(response)["ok"])
                send.assert_called_once_with("MAGNET ON")
        finally:
            server.shutdown()
            server.server_close()
            thread.join()

    def test_results_video_supports_byte_ranges(self):
        server = ThreadingHTTPServer(("127.0.0.1", 0), app.Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            url = f"http://127.0.0.1:{server.server_port}/results/visual_evidence/BaselineFlow.mp4"
            request = urllib.request.Request(url, headers={"Range": "bytes=0-63"})
            with urllib.request.urlopen(request) as response:
                self.assertEqual(response.status, 206)
                self.assertEqual(response.headers["Content-Type"], "video/mp4")
                self.assertEqual(len(response.read()), 64)
        finally:
            server.shutdown()
            server.server_close()
            thread.join()


if __name__ == "__main__":
    unittest.main()
