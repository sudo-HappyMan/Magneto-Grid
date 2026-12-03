# ADB gets a button coordinate. The phone gets no pep talk.
"""ADB control of the OnePlus stock camera, kept in its user-selected slow-motion mode.

ADB cannot select OnePlus's proprietary 120 fps mode reliably. The user sets that
mode in Camera; this module taps the visible shutter and transfers the resulting MP4.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import struct
import subprocess
import threading
import time
from pathlib import Path
from release_paths import CONTROL, HOME

ROOT = CONTROL
CONFIG = ROOT / "phone_capture_config.json"
PHONE_VIDEO_DIR = "/sdcard/DCIM/Camera"
CAPTURES = HOME / "results" / "captures" / "phone_captures"
DEFAULT_CAPTURES = HOME / "results" / "captures" / "automated_trials"
_lock = threading.RLock()


def adb_path() -> Path | None:
    choices = [os.environ.get("MAGNETO_ADB", ""),
               str(Path.home() / "Downloads" / "platform-tools" / "adb.exe"),
               str(ROOT / "platform-tools" / "adb.exe"),
               shutil.which("adb") or ""]
    return next((Path(item) for item in choices if item and Path(item).is_file()), None)


def run(*args: str, timeout: float = 15, binary: bool = False):
    executable = adb_path()
    if not executable:
        raise RuntimeError("ADB not found. Extract Google Platform-Tools to Downloads\\platform-tools")
    command = [str(executable), *args]
    try:
        result = subprocess.run(command, capture_output=True, timeout=timeout, check=False)
    except subprocess.TimeoutExpired as exc:
        raise RuntimeError("Phone did not respond to ADB in time") from exc
    if result.returncode:
        detail = result.stderr.decode("utf-8", errors="replace").strip()
        raise RuntimeError(f"ADB failed: {detail or 'unknown error'}")
    return result.stdout if binary else result.stdout.decode("utf-8", errors="replace")


def device_status() -> dict:
    executable = adb_path()
    if not executable:
        return {"state": "adb_missing", "ready": False, "message": "Install Google Platform-Tools in Downloads\\platform-tools"}
    try:
        lines = run("devices", timeout=5).splitlines()[1:]
    except RuntimeError as exc:
        return {"state": "adb_error", "ready": False, "message": str(exc)}
    devices = [line.split() for line in lines if line.strip() and not line.startswith("*")]
    if len(devices) != 1:
        return {"state": "device_missing", "ready": False,
                "message": "Connect exactly one unlocked phone with USB debugging enabled"}
    serial, state = devices[0][:2]
    if state != "device":
        return {"state": state, "ready": False,
                "message": "Accept the USB debugging authorization on the phone" if state == "unauthorized" else f"Phone state: {state}"}
    config = settings()
    return {"state": "connected", "ready": True, "serial": serial,
            "shutter": config.get("shutter"), "adb": str(executable),
            "save_dir": str(capture_dir()),
            "message": "Phone connected. Keep stock Camera open in 720p/120 fps Slow Motion."}


def settings() -> dict:
    try:
        return json.loads(CONFIG.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def capture_dir() -> Path:
    return Path(settings().get("save_dir") or DEFAULT_CAPTURES).expanduser()


def set_capture_dir(raw: str) -> dict:
    if not isinstance(raw, str) or not raw.strip():
        raise ValueError("Enter a local PC folder for recordings")
    folder = Path(raw.strip()).expanduser()
    if not folder.is_absolute():
        raise ValueError("Enter an absolute folder path, such as C:\\Videos\\Magneto-Grid")
    folder.mkdir(parents=True, exist_ok=True)
    with _lock:
        config = settings()
        config["save_dir"] = str(folder.resolve())
        CONFIG.write_text(json.dumps(config, indent=2), encoding="utf-8")
    return {"save_dir": str(folder.resolve())}


def screenshot() -> bytes:
    if not device_status()["ready"]:
        raise RuntimeError("Phone is not ready")
    data = run("exec-out", "screencap", "-p", timeout=10, binary=True)
    if not data.startswith(b"\x89PNG\r\n\x1a\n"):
        raise RuntimeError("Could not capture the phone screen")
    return data


def calibrate_shutter(x: int, y: int, width: int, height: int) -> dict:
    if not (0 <= x < width and 0 <= y < height and width > 0 and height > 0):
        raise ValueError("Select the shutter button within the phone screenshot")
    with _lock:
        config = settings()
        config["shutter"] = {"x": x, "y": y, "width": width, "height": height}
        CONFIG.write_text(json.dumps(config, indent=2), encoding="utf-8")
    return config


def screen_size() -> tuple[int, int]:
    return struct.unpack(">II", screenshot()[16:24])


def tap_shutter() -> None:
    if not device_status()["ready"]:
        raise RuntimeError("Phone is not ready")
    shutter = settings().get("shutter")
    if not shutter:
        raise RuntimeError("Select the camera shutter on a phone screenshot first")
    width, height = screen_size()
    if (width, height) != (shutter["width"], shutter["height"]):
        raise RuntimeError("Phone orientation changed since shutter calibration; refresh its screenshot")
    run("shell", "input", "tap", str(shutter["x"]), str(shutter["y"]), timeout=8)


def tap_shutter_fast() -> None:
    """Stop recording promptly after tap_shutter validated this camera session."""
    shutter = settings().get("shutter")
    if not shutter:
        raise RuntimeError("Select the camera shutter on a phone screenshot first")
    run("shell", "input", "tap", str(shutter["x"]), str(shutter["y"]), timeout=8)


def mp4_names() -> set[str]:
    output = run("shell", "ls", "-1", PHONE_VIDEO_DIR, timeout=10)
    return {line.strip() for line in output.splitlines() if line.strip().lower().endswith(".mp4")}


def _remote_size(name: str) -> int | None:
    # Stock Camera uses plain filenames. Only those names should reach adb shell.
    if not re.fullmatch(r"[A-Za-z0-9_.() -]+\.mp4", name, re.IGNORECASE):
        return None
    remote = f"{PHONE_VIDEO_DIR}/{name}"
    try:
        output = run("shell", "stat", "-c", "%s", remote, timeout=8).strip()
        return int(output)
    except (RuntimeError, ValueError):
        return None


def pull_new_video(before: set[str], trial_id: str, label: str, timeout_s: float = 90) -> Path:
    deadline = time.monotonic() + timeout_s
    selected = None
    stable = 0
    old_size = None
    while time.monotonic() < deadline:
        fresh = sorted(mp4_names() - before)
        if fresh:
            name = fresh[-1]
            size = _remote_size(name)
            # A file can exist before Android is done writing it. Checking the
            # size beats downloading the exciting first half of the trial.
            if size and name == selected and size == old_size:
                stable += 1
            else:
                stable = 0
            selected, old_size = name, size
            if stable >= 2:
                break
        time.sleep(1.5)
    else:
        raise RuntimeError("No completed new MP4 appeared in DCIM/Camera; check the Camera app")
    if not re.fullmatch(r"[A-Za-z0-9_-]+", trial_id) or not re.fullmatch(r"[A-Za-z0-9_-]+", label):
        raise ValueError("Invalid trial filename")
    folder = capture_dir()
    folder.mkdir(parents=True, exist_ok=True)
    destination = folder / f"{trial_id}__{label}.mp4"
    run("pull", f"{PHONE_VIDEO_DIR}/{selected}", str(destination), timeout=120)
    if not destination.is_file() or destination.stat().st_size < 100_000:
        raise RuntimeError("Transferred video is missing or too small")
    return destination
