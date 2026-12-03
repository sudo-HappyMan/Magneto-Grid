# The browser is the front panel. One less screen to wire.
"""Local Magneto-Grid motion, gate and manually switched electromagnet console."""
from __future__ import annotations

import argparse
import json
import math
import mimetypes
import re
import socket
import threading
import time
import datetime as dt
import errno
import uuid
import webbrowser
from collections import deque
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, unquote, urlsplit
from urllib.request import urlopen

import cv_jobs
import phone_capture
import predictive_bridge
from release_paths import CONTROL, HOME

try:
    import serial
    from serial.tools import list_ports
except ImportError as exc:
    raise SystemExit("Install the serial dependency: python -m pip install -r requirements.txt") from exc

ROOT = CONTROL
TRIAL_LOGS = HOME / "results" / "trial-logs"
FEED_SETTINGS_PATH = ROOT / "feed_settings.json"
DEFAULT_FEED_SETTINGS = {"quick_low": 23, "quick_high": 26,
                         "trial_low": 23, "trial_high": 26}
BAUD = 115200
operation_lock = threading.RLock()


def feed_settings() -> dict[str, int]:
    try:
        saved = json.loads(FEED_SETTINGS_PATH.read_text(encoding="utf-8"))
        return validate_feed_settings(saved)
    except (OSError, ValueError, TypeError, KeyError):
        return DEFAULT_FEED_SETTINGS.copy()


def validate_feed_settings(values: dict[str, Any]) -> dict[str, int]:
    if not isinstance(values, dict):
        raise ValueError("Feed settings must be an object")
    result = {}
    for prefix in ("quick", "trial"):
        low, high = values.get(f"{prefix}_low"), values.get(f"{prefix}_high")
        if any(isinstance(value, bool) or not isinstance(value, int) for value in (low, high)) or not 0 <= low < high <= 43:
            raise ValueError(f"{prefix.title()} feed needs whole-number angles from 0° to 43°, with low below high")
        result[f"{prefix}_low"], result[f"{prefix}_high"] = low, high
    return result


def save_feed_settings(values: dict[str, Any]) -> dict[str, int]:
    settings = validate_feed_settings(values)
    FEED_SETTINGS_PATH.write_text(json.dumps(settings, indent=2) + "\n", encoding="utf-8")
    return settings

class Controller:
    def __init__(self) -> None:
        self.lock = threading.RLock()
        self.port: serial.Serial | None = None
        self.port_name: str | None = None
        self.board: dict[str, Any] | None = None
        self.last_seen = 0.0
        self.ready_after = 0.0
        self.events: deque[dict[str, Any]] = deque(maxlen=40)
        self.trial: dict[str, Any] | None = None
        self._active_trial_seen = False

    def _save_trial(self) -> None:
        if self.trial is None:
            return
        TRIAL_LOGS.mkdir(parents=True, exist_ok=True)
        target = TRIAL_LOGS / f"{self.trial['id']}.json"
        target.write_text(json.dumps(self.trial, indent=2) + "\n", encoding="utf-8")

    def log(self, level: str, message: str) -> None:
        self.events.append({"time": time.strftime("%H:%M:%S"), "level": level, "text": message})

    def available_ports(self) -> list[dict[str, str]]:
        return [{"device": port.device, "description": port.description}
                for port in list_ports.comports()]

    def snapshot(self) -> dict[str, Any]:
        with self.lock:
            connected = self.port is not None and self.port.is_open
            fresh = bool(self.board and time.monotonic() - self.last_seen < 2.0)
            return {
                "connected": connected,
                "ready": connected and fresh and time.monotonic() >= self.ready_after,
                "port": self.port_name,
                "board": self.board,
                "trial": self.trial,
                "events": list(self.events),
            }

    def disconnect(self) -> None:
        with self.lock:
            old = self.port
            self.port = None
            self.port_name = None
            self.board = None
            if old is not None:
                try:
                    old.close()
                except serial.SerialException:
                    pass
                self.log("info", "Port disconnected")

    def connect(self, name: str) -> None:
        valid = {item["device"] for item in self.available_ports()}
        if name not in valid:
            raise ValueError("Choose a COM port from the detected list")
        self.disconnect()
        try:
            port = serial.Serial(name, BAUD, timeout=0.15, write_timeout=0.5)
        except (serial.SerialException, OSError) as exc:
            raise ValueError(f"Could not open {name}: {exc}") from exc
        with self.lock:
            self.port = port
            self.port_name = name
            self.board = None
            self.last_seen = 0.0
            # Opening serial can reboot the board. Give it a moment to remember
            # that it has a job.
            self.ready_after = time.monotonic() + 2.0
            self.log("info", f"Connected to {name}; waiting for board startup")
        threading.Thread(target=self._read_loop, args=(port,), daemon=True).start()

    def _read_loop(self, port: serial.Serial) -> None:
        next_poll = 0.0
        while True:
            with self.lock:
                if self.port is not port:
                    return
            try:
                raw = port.readline()
                if raw:
                    line = raw.decode("utf-8", errors="replace").strip()
                    try:
                        data = json.loads(line)
                    except json.JSONDecodeError:
                        with self.lock:
                            self.log("warn", f"Board text: {line[:100]}")
                    else:
                        with self.lock:
                            if data.get("type") == "status":
                                self._apply_board_status(data)
                            elif data.get("type") == "ack":
                                self.log("ok" if data.get("ok") else "error",
                                         str(data.get("message", "Board response")))
                            elif data.get("type") == "ready":
                                self.log("ok", "Motion firmware ready")
                now = time.monotonic()
                if now >= next_poll:
                    with self.lock:
                        if self.port is port:
                            port.write(b"STATUS\n")
                    next_poll = now + 0.25
            except (serial.SerialException, OSError) as exc:
                with self.lock:
                    if self.port is port:
                        self.port = None
                        self.board = None
                        self.log("error", f"Serial connection lost: {exc}")
                try:
                    port.close()
                except serial.SerialException:
                    pass
                return

    def _apply_board_status(self, data: dict[str, Any]) -> None:
        """Ignore a previous run's terminal status until this run starts on board."""
        self.board = data
        self.last_seen = time.monotonic()
        if not self.trial or self.trial.get("state") != "running":
            return
        phase = data.get("trial_phase")
        if phase in ("tilting", "settling", "armed", "flowing"):
            self._active_trial_seen = True
        elif phase in ("complete", "aborted") and self._active_trial_seen:
            self.trial["state"] = phase
            self.trial["finished_at"] = dt.datetime.now(dt.timezone.utc).isoformat()
            self._save_trial()
            self.log("ok" if phase == "complete" else "warn",
                     f"Trial {self.trial['id']} {phase}")

    def send(self, command: str) -> None:
        with self.lock:
            if not self.snapshot()["ready"]:
                raise ValueError("Board is not ready; wait for live status after connecting")
            assert self.port is not None
            try:
                self.port.write((command + "\n").encode("ascii"))
            except (serial.SerialException, OSError) as exc:
                raise ValueError(f"Could not send command: {exc}") from exc
            self.log("info", f"Sent {command}")

    def start_trial(self, payload: dict[str, Any]) -> dict[str, Any]:
        with self.lock:
            state = self.snapshot()
            board = state["board"] or {}
            if not state["ready"] or board.get("trial_protocol") != 4:
                raise ValueError("Connect the board with the updated automated-trial firmware")
            if self.trial and self.trial.get("state") == "running":
                raise ValueError("A trial is already running")
            if not board.get("zero") or board.get("moving") or board.get("feed_active"):
                raise ValueError("Set horizontal zero and wait for motion or feeding to stop")
            if board.get("trial_phase") in ("tilting", "settling", "armed", "flowing"):
                raise ValueError("The board is already running a trial")
            if payload.get("horizontal_checked") is not True:
                raise ValueError("Confirm that the horizontal zero reference was checked")
            if payload.get("beads_loaded") is not True:
                raise ValueError("Confirm that the beads are loaded in the feeder")
            count = payload.get("loaded_balls")
            if isinstance(count, bool) or not isinstance(count, int) or not 1 <= count <= 1000000:
                raise ValueError("Enter a positive whole-number bead count")
            count_type = payload.get("count_type")
            if count_type not in ("estimated", "exact"):
                raise ValueError("Choose whether the bead count is estimated or exact")
            magnet = payload.get("magnet")
            if not isinstance(magnet, bool):
                raise ValueError("Choose a trial with or without the electromagnet")
            corridor = payload.get("corridor")
            if magnet:
                if isinstance(corridor, bool) or not isinstance(corridor, int) or not 1 <= corridor <= 12:
                    raise ValueError("Select the electromagnet corridor on the baseplate image")
                if payload.get("magnet_attached") is not True:
                    raise ValueError("Confirm the coil and core are attached to that corridor")
            else:
                corridor = None
            settings = feed_settings()
            self.send(f"TRIAL FEED {settings['trial_low']} {settings['trial_high']}")
            self.send(f"TRIAL START {1 if magnet else 0}")
            now = dt.datetime.now(dt.timezone.utc)
            self.trial = {
                "id": now.strftime("%Y%m%d_%H%M%S") + "_" + uuid.uuid4().hex[:4],
                "started_at": now.isoformat(), "finished_at": None, "state": "running",
                "loaded_balls": count, "count_type": count_type,
                "magnet": magnet, "corridor": corridor, "angle_deg": 25,
                "settle_s": 1, "flow_s": 3, "magnet_hold_after_close_s": 0,
                "feed_sequence": {"angles_deg": [settings["trial_low"], settings["trial_high"]], "half_cycle_ms": 120,
                                  "duration_ms": 3000, "ending_angle_deg": 43},
                "video_preroll_s": 0.5, "video_postroll_s": 0,
                "horizontal_checked": True, "beads_loaded_confirmed": True,
                "magnet_attached_confirmed": bool(magnet),
                "feeder_empty_verified": False,
            }
            self._active_trial_seen = False
            self.board = {**board, "trial_phase": "tilting"}
            self._save_trial()
            self.log("ok", f"Trial {self.trial['id']} started")
            return self.trial.copy()

    def release_trial(self, trial_id: str) -> None:
        with self.lock:
            state = self.snapshot()
            if not self.trial or self.trial["id"] != trial_id or self.trial["state"] != "running":
                raise ValueError("Trial is no longer running")
            if not state["ready"] or (state["board"] or {}).get("trial_phase") != "armed":
                raise ValueError("Trial is not ready to release")
            self.send("TRIAL RELEASE")
            self.trial["released_at"] = dt.datetime.now(dt.timezone.utc).isoformat()
            self._save_trial()


# The board calls the phase changes. A stopwatch on the PC would be guessing.
def wait_for_trial_phase(trial_id: str, phase: str, timeout_s: float = 40) -> None:
    deadline = time.monotonic() + timeout_s
    while time.monotonic() < deadline:
        state = controller.snapshot()
        trial = state.get("trial") or {}
        if trial.get("id") != trial_id or trial.get("state") in ("complete", "aborted"):
            raise RuntimeError("Trial ended before the release step")
        if state["ready"] and (state.get("board") or {}).get("trial_phase") == phase:
            return
        time.sleep(0.05)
    raise RuntimeError(f"Trial did not reach {phase} within {timeout_s:g} seconds")


def run_manual_release(trial_id: str) -> None:
    try:
        wait_for_trial_phase(trial_id, "armed")
        time.sleep(0.5)
        with operation_lock:
            controller.release_trial(trial_id)
    except Exception as exc:
        with operation_lock:
            if controller.trial and controller.trial.get("id") == trial_id and controller.trial.get("state") == "running":
                try:
                    controller.send("STOP")
                except ValueError:
                    pass
            controller.log("error", f"Manual trial release failed: {exc}")


controller = Controller()
phone_lock = threading.RLock()
phone_job: dict[str, Any] = {"state": "idle", "message": "Connect and calibrate the OnePlus camera."}


def _video_organized(item: dict[str, Any]) -> None:
    trial_id = item["trial"].split("__", 1)[0]
    with controller.lock:
        if controller.trial and controller.trial.get("id") == trial_id:
            controller.trial["video_file"] = item["video"]
            controller._save_trial()
    with phone_lock:
        if phone_job.get("trial_id") == trial_id:
            phone_job["video_file"] = item["video"]


cv_jobs.on_organized = _video_organized


def phone_status() -> dict[str, Any]:
    with phone_lock:
        job = dict(phone_job)
    return {"device": phone_capture.device_status(), "job": job}


def _phone_update(**fields: Any) -> None:
    with phone_lock:
        phone_job.update(fields)


def _run_phone_trial(payload: dict[str, Any]) -> None:
    recording = False
    trial: dict[str, Any] | None = None
    try:
        _phone_update(state="starting", message="Checking phone and preparing trial…")
        if not phone_capture.device_status()["ready"]:
            raise RuntimeError("ADB phone is not connected or authorized")
        before = phone_capture.mp4_names()
        with operation_lock:
            trial = controller.start_trial(payload)
        _phone_update(state="tilting", message=f"Trial {trial['id']}: tilting and settling with gate closed…",
                      trial_id=trial["id"])
        wait_for_trial_phase(trial["id"], "armed")
        _phone_update(state="starting", message="Starting camera; gate opens in 0.5 seconds…")
        phone_capture.tap_shutter()
        recording = True
        with controller.lock:
            if controller.trial and controller.trial.get("id") == trial["id"]:
                controller.trial["camera_start_command_at"] = dt.datetime.now(dt.timezone.utc).isoformat()
                controller._save_trial()
        time.sleep(0.5)
        with operation_lock:
            controller.release_trial(trial["id"])
        _phone_update(state="recording", message=f"Recording trial {trial['id']}…",
                      trial_id=trial["id"])
        deadline = time.monotonic() + 30
        while time.monotonic() < deadline:
            current = controller.snapshot().get("trial") or {}
            if current.get("id") == trial["id"] and current.get("state") in ("complete", "aborted"):
                break
            time.sleep(0.02)
        else:
            raise RuntimeError("Board trial did not finish within 30 seconds; check board status")
        _phone_update(state="saving", message="Stopping camera and waiting for its MP4…")
        phone_capture.tap_shutter_fast()
        recording = False
        with controller.lock:
            if controller.trial and controller.trial.get("id") == trial["id"]:
                controller.trial["camera_stop_command_at"] = dt.datetime.now(dt.timezone.utc).isoformat()
                controller._save_trial()
        mode = f"magnet_C{trial['corridor']}" if trial["magnet"] else "no_magnet"
        quality = "exact" if trial["count_type"] == "exact" else "est"
        label = f"N{trial['loaded_balls']}_{quality}__{mode}__tilt{trial['angle_deg']}deg"
        video = phone_capture.pull_new_video(before, trial["id"], label)
        with controller.lock:
            if controller.trial and controller.trial.get("id") == trial["id"]:
                controller.trial["video_file"] = str(video)
                controller._save_trial()
        _phone_update(state="transferred", message=f"Saved {video.name}; starting CV analysis…",
                      video_file=str(video))
        if current.get("state") == "complete":
            analysis = cv_jobs.queue_local_video(video, trial["loaded_balls"], trial["count_type"] == "exact")
            _phone_update(state="complete", message=f"Video saved; {analysis['message']}")
        else:
            _phone_update(state="complete", message="Aborted trial video saved for review.")
    except Exception as exc:
        _phone_update(state="error", message=str(exc))
    finally:
        if trial and (controller.snapshot().get("trial") or {}).get("state") == "running":
            with operation_lock:
                try:
                    controller.send("STOP")
                except ValueError:
                    pass
        if recording:
            try:
                phone_capture.tap_shutter()
            except Exception:
                pass


def start_phone_trial(payload: dict[str, Any]) -> dict[str, Any]:
    global phone_job
    with phone_lock:
        if phone_job["state"] in ("starting", "tilting", "recording", "saving", "transferred"):
            raise ValueError("Phone capture is already running")
        phone_job = {"state": "starting", "message": "Preparing phone recording…"}
    threading.Thread(target=_run_phone_trial, args=(payload,), daemon=True).start()
    return phone_status()


def confirm_feeder_empty(payload: dict[str, Any]) -> dict[str, Any]:
    trial_id = payload.get("trial_id")
    if not isinstance(trial_id, str) or not re.fullmatch(r"20\d{6}_\d{6}_[a-f0-9]{4}", trial_id):
        raise ValueError("Select a completed trial")
    if payload.get("feeder_empty") is not True:
        raise ValueError("Confirm the feeder is empty before calculating outlet flow")
    path = TRIAL_LOGS / f"{trial_id}.json"
    if not path.is_file():
        raise ValueError("Trial log not found")
    with operation_lock:
        trial = json.loads(path.read_text(encoding="utf-8"))
        if trial.get("state") != "complete":
            raise ValueError("Wait for the trial to complete")
        trial["feeder_empty_verified"] = True
        trial["feeder_empty_verification"] = "Experimenter confirmed in app after trial"
        path.write_text(json.dumps(trial, indent=2) + "\n", encoding="utf-8")
        with controller.lock:
            if controller.trial and controller.trial.get("id") == trial_id:
                controller.trial.update(trial)
    video = Path(trial["video_file"]) if trial.get("video_file") else None
    analysis = cv_jobs.queue_local_video(video, trial["loaded_balls"], trial["count_type"] == "exact") if video and video.is_file() else None
    return {"trial": trial, "analysis": analysis}


def perform_api(path: str, payload: dict[str, Any]) -> dict[str, Any]:
    with operation_lock:
        if path == "/api/connect":
            if controller.trial and controller.trial.get("state") == "running":
                raise ValueError("Stop the active trial before changing ports")
            controller.connect(str(payload.get("port", "")))
        elif path == "/api/disconnect":
            if controller.trial and controller.trial.get("state") == "running":
                raise ValueError("Stop the active trial before disconnecting")
            controller.disconnect()
        elif path == "/api/action":
            command = command_for(payload)
            if controller.trial and controller.trial.get("state") == "running" and command not in ("STOP", "MAGNET OFF"):
                raise ValueError("Trial is running; use STOP to abort")
            controller.send(command)
        elif path == "/api/trial/start":
            trial = controller.start_trial(payload)
            threading.Thread(target=run_manual_release, args=(trial["id"],), daemon=True).start()
            return {"trial": trial}
        elif path == "/api/cv/delete_preview":
            return {"files": [str(item) for item in cv_jobs.deletion_plan(str(payload.get("trial", "")))]}
        elif path == "/api/cv/delete":
            if (controller.trial or {}).get("state") == "running" or phone_job.get("state") in ("starting", "tilting", "recording", "saving", "transferred"):
                raise ValueError("Wait for the active trial and transfer to finish")
            return cv_jobs.delete_trial(str(payload.get("trial", "")))
        elif path == "/api/feed/settings":
            if (controller.trial or {}).get("state") == "running":
                raise ValueError("Wait for the active trial to finish before changing feed angles")
            return {"settings": save_feed_settings(payload)}
        else:
            raise ValueError("Unknown endpoint")
    return {}


def command_for(payload: dict[str, Any]) -> str:
    action = payload.get("action")
    fixed = {
        "zero": "ZERO", "recalibrate": "REZERO",
        "home": "HOME", "tilt25": "TILT25",
        "stop": "STOP", "gate_open": "GATE OPEN", "gate_close": "GATE CLOSE",
        "gate_feed": "GATE FEED", "magnet_off": "MAGNET OFF",
    }
    if action in fixed:
        return fixed[action]
    if action == "magnet_on":
        return "MAGNET ON"
    if action == "gate_angle":
        raw = payload.get("value")
        if isinstance(raw, bool):
            raise ValueError("Gate angle must be a whole number from 0° to 43°")
        try:
            value = float(raw)
        except (TypeError, ValueError) as exc:
            raise ValueError("Gate angle must be a whole number from 0° to 43°") from exc
        if not math.isfinite(value) or not value.is_integer() or not 0 <= value <= 43:
            raise ValueError("Gate angle must be a whole number from 0° to 43°")
        return f"GATE ANGLE {int(value)}"
    if action == "move":
        value = float(payload.get("value"))
        if not math.isfinite(value) or not -40 <= value <= 40:
            raise ValueError("Target angle must be from -40° to +40°")
        return f"MOVE {value:.2f}"
    if action == "cal_jog":
        value = float(payload.get("value"))
        if value not in (-5, -2, -1, -0.5, 0.5, 1, 2, 5):
            raise ValueError("Use one of the displayed calibration jog sizes")
        return f"CALJOG {value:g}"
    if action == "speed":
        raw = payload.get("value")
        if isinstance(raw, bool) or int(raw) != float(raw) or not 1 <= int(raw) <= 100:
            raise ValueError("Speed must be an integer from 1% to 100%")
        return f"SPEED {int(raw)}"
    raise ValueError("Unknown action")


class Handler(BaseHTTPRequestHandler):
    def serve_ranged_file(self, target: Path) -> None:
        size = target.stat().st_size
        start, end = 0, size - 1
        byte_range = self.headers.get("Range", "")
        if byte_range:
            try:
                if not byte_range.startswith("bytes=") or "," in byte_range:
                    raise ValueError
                first, last = byte_range[6:].split("-", 1)
                if first:
                    start = int(first)
                    end = min(int(last), size - 1) if last else size - 1
                else:
                    start = max(0, size - int(last))
                if not 0 <= start <= end < size:
                    raise ValueError
            except ValueError:
                self.send_response(416)
                self.send_header("Content-Range", f"bytes */{size}")
                self.end_headers()
                return
        self.send_response(206 if byte_range else 200)
        self.send_header("Content-Type", mimetypes.guess_type(target.name)[0] or "application/octet-stream")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(end - start + 1))
        if byte_range:
            self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        self.end_headers()
        try:
            with target.open("rb") as handle:
                handle.seek(start)
                remaining = end - start + 1
                while remaining:
                    block = handle.read(min(1024 * 1024, remaining))
                    if not block:
                        break
                    self.wfile.write(block)
                    remaining -= len(block)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def log_message(self, _format: str, *_args: object) -> None:
        pass

    def response(self, status: int, data: dict[str, Any]) -> None:
        body = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        if urlsplit(self.path).path.startswith("/predictive/"):
            relative = unquote(urlsplit(self.path).path[len("/predictive/"):]) or "report.html"
            root = predictive_bridge.OUTPUT_ROOT.resolve()
            target = (root / relative).resolve()
            if relative == "report.html" and not predictive_bridge.available():
                root = ROOT.resolve()
                target = root / "install-simulator.html"
            if not target.is_relative_to(root) or not target.is_file():
                self.send_error(404, "Build the predictive model report first")
                return
            body = target.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", mimetypes.guess_type(target.name)[0] or "application/octet-stream")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if self.path == "/api/phone/status":
            self.response(200, phone_status())
            return
        if self.path == "/api/phone/settings":
            self.response(200, {"save_dir": str(phone_capture.capture_dir())})
            return
        if self.path == "/api/feed/settings":
            self.response(200, {"settings": feed_settings()})
            return
        if self.path == "/api/phone/screenshot":
            try:
                body = phone_capture.screenshot()
            except RuntimeError as exc:
                self.response(400, {"error": str(exc)})
                return
            self.send_response(200)
            self.send_header("Content-Type", "image/png")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if self.path == "/api/cv/trials":
            self.response(200, {"trials": cv_jobs.list_results()})
            return
        if urlsplit(self.path).path == "/api/cv/result":
            stem = parse_qs(urlsplit(self.path).query).get("trial", [""])[0]
            try:
                self.response(200, {"result": cv_jobs.get_result(stem)})
            except ValueError as exc:
                self.response(404, {"error": str(exc)})
            return
        if self.path == "/api/cv/status":
            self.response(200, cv_jobs.status())
            return
        if self.path == "/api/status":
            self.response(200, controller.snapshot())
            return
        if self.path == "/api/ports":
            self.response(200, {"ports": controller.available_ports()})
            return
        if self.path.startswith("/cv/results/"):
            relative = unquote(urlsplit(self.path).path[len("/cv/results/"):])
            target = (cv_jobs.RESULTS_ROOT / relative).resolve()
            if not target.is_relative_to(cv_jobs.RESULTS_ROOT.resolve()) or not target.is_file():
                self.send_error(404)
                return
            size = target.stat().st_size
            start, end = 0, size - 1
            byte_range = self.headers.get("Range", "")
            if byte_range:
                try:
                    if not byte_range.startswith("bytes=") or "," in byte_range:
                        raise ValueError
                    first, last = byte_range[6:].split("-", 1)
                    if first:
                        start = int(first)
                        end = min(int(last), size - 1) if last else size - 1
                    else:
                        start = max(0, size - int(last))
                    if not 0 <= start <= end < size:
                        raise ValueError
                except ValueError:
                    self.send_response(416)
                    self.send_header("Content-Range", f"bytes */{size}")
                    self.end_headers()
                    return
            self.send_response(206 if byte_range else 200)
            self.send_header("Content-Type", mimetypes.guess_type(target.name)[0] or "application/octet-stream")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Accept-Ranges", "bytes")
            self.send_header("Content-Length", str(end - start + 1))
            if byte_range:
                self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
            self.end_headers()
            try:
                with target.open("rb") as handle:
                    handle.seek(start)
                    remaining = end - start + 1
                    while remaining:
                        block = handle.read(min(1024 * 1024, remaining))
                        if not block:
                            break
                        self.wfile.write(block)
                        remaining -= len(block)
            except (BrokenPipeError, ConnectionResetError):
                pass
            return
        if urlsplit(self.path).path.startswith("/results/"):
            relative = unquote(urlsplit(self.path).path[len("/results/"):])
            root = (ROOT.parent.parent / "results" / "published").resolve()
            target = (root / relative).resolve()
            if (not target.is_relative_to(root) or not target.is_file() or
                    target.suffix.lower() not in (".json", ".png", ".jpg", ".jpeg", ".csv", ".md", ".mp4")):
                self.send_error(404)
                return
            if target.suffix.lower() == ".mp4":
                self.serve_ranged_file(target)
                return
            body = target.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", mimetypes.guess_type(target.name)[0] or "application/octet-stream")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        files = {"/": ("index.html", "text/html; charset=utf-8"),
                 "/styles.css": ("styles.css", "text/css; charset=utf-8"),
                 "/app.js": ("app.js", "text/javascript; charset=utf-8"),
                 "/baseplate-map.jpg": ("../../cv pipeline/geometry_overlay.jpg", "image/jpeg")}
        if self.path not in files:
            self.send_error(404)
            return
        file_name, content_type = files[self.path]
        body = (ROOT / file_name).read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self) -> None:
        if self.path in ("/predictive/api/simulate", "/predictive/api/ensemble"):
            if self.headers.get("Content-Type", "").split(";", 1)[0] != "application/json":
                self.response(415, {"error": "Use application/json"})
                return
            origin = self.headers.get("Origin")
            if origin and urlsplit(origin).netloc != self.headers.get("Host"):
                self.response(403, {"error": "Cross-origin requests are not accepted"})
                return
            try:
                length = int(self.headers.get("Content-Length", "0"))
                if not 0 < length <= 32768:
                    raise ValueError("Invalid scenario size")
                payload = json.loads(self.rfile.read(length))
                if not isinstance(payload, dict):
                    raise ValueError("Scenario must be an object")
                result = predictive_bridge.run(payload, ensemble=self.path.endswith("ensemble"))
                self.response(200, result)
            except (ValueError, TypeError, KeyError, ZeroDivisionError, FileNotFoundError) as exc:
                self.response(400, {"error": str(exc)})
            return
        if self.path == "/api/cv/upload":
            if self.headers.get("Content-Type", "").split(";", 1)[0] != "application/octet-stream":
                self.response(415, {"ok": False, "error": "Use a binary MP4 upload"})
                return
            try:
                self.response(202, {"ok": True, **cv_jobs.receive(self.rfile, self.headers)})
            except (ValueError, OSError, RuntimeError) as exc:
                self.response(409 if isinstance(exc, RuntimeError) else 400,
                              {"ok": False, "error": str(exc)})
            return
        if self.path not in ("/api/connect", "/api/disconnect", "/api/action", "/api/trial/start",
                             "/api/cv/delete_preview", "/api/cv/delete", "/api/feed/settings",
                             "/api/phone/calibrate", "/api/phone/start_trial",
                             "/api/phone/save_folder", "/api/trial/confirm_feeder_empty"):
            self.send_error(404)
            return
        if self.headers.get("Content-Type", "").split(";", 1)[0] != "application/json":
            self.response(415, {"ok": False, "error": "Use application/json"})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 <= length <= 8192:
                raise ValueError("Invalid request size")
            payload = json.loads(self.rfile.read(length))
            if not isinstance(payload, dict):
                raise ValueError("Request must be an object")
            if self.path == "/api/phone/calibrate":
                result = phone_capture.calibrate_shutter(*(int(payload[key]) for key in ("x", "y", "width", "height")))
            elif self.path == "/api/phone/save_folder":
                result = phone_capture.set_capture_dir(payload.get("save_dir"))
            elif self.path == "/api/phone/start_trial":
                result = start_phone_trial(payload)
            elif self.path == "/api/trial/confirm_feeder_empty":
                result = confirm_feeder_empty(payload)
            else:
                result = perform_api(self.path, payload)
            self.response(200, {"ok": True, **result})
        except (ValueError, TypeError, OSError, serial.SerialException) as exc:
            self.response(400, {"ok": False, "error": str(exc)})


class SingleInstanceServer(ThreadingHTTPServer):
    allow_reuse_address = False

    def server_bind(self) -> None:
        if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        super().server_bind()


def main() -> None:
    parser = argparse.ArgumentParser(description="Magneto-Grid local motion console")
    parser.add_argument("--port", type=int, default=8765, help="Local HTTP port (default 8765)")
    parser.add_argument("--no-browser", action="store_true", help="Do not open a browser tab")
    args = parser.parse_args()
    url = f"http://127.0.0.1:{args.port}/"
    try:
        server = SingleInstanceServer(("127.0.0.1", args.port), Handler)
    except OSError as exc:
        if exc.errno not in (errno.EADDRINUSE, 10048):
            raise
        try:
            with urlopen(url, timeout=2) as response:
                existing_app = b"Magneto-Grid | Research Console" in response.read(2048)
        except OSError:
            existing_app = False
        if not existing_app:
            raise SystemExit(f"Port {args.port} is in use by another program. Close it or choose --port.") from None
        print(f"Magneto-Grid console is already running: {url}", flush=True)
        if not args.no_browser:
            webbrowser.open(url)
        return
    server.daemon_threads = True
    print(f"Magneto-Grid console: {url}", flush=True)
    if not args.no_browser:
        threading.Timer(0.5, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever(poll_interval=0.2)
    except KeyboardInterrupt:
        pass
    finally:
        controller.disconnect()
        server.server_close()


if __name__ == "__main__":
    main()
