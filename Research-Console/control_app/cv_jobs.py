"""Run video analysis without blocking the rig controls."""
from __future__ import annotations

import csv
import json
import re
import shutil
import subprocess
import sys
import threading
import uuid
from pathlib import Path
from urllib.parse import quote
from send2trash import send2trash
import trial_library
from release_paths import CONTROL, HOME

CV_ROOT = HOME / "CV"
RESULTS_ROOT = CV_ROOT / "results"
OUTPUT = RESULTS_ROOT / "processed_trials"
UPLOADS = CV_ROOT / "uploads"
MAX_UPLOAD = 512 * 1024 * 1024
_lock = threading.Lock()
_job: dict = {"state": "idle", "message": "Select a 120 fps MP4 to analyze."}
_pending: list[tuple[Path, int | None, bool]] = []
on_organized = None


def _refresh_research_results() -> str | None:
    """Update the results pages after a video finishes."""
    if getattr(sys, "frozen", False):
        return None  # A visitor's uploaded clip should not rewrite the research results.
    try:
        root = HOME / "Research-Console" / "iris_results"
        if str(root) not in sys.path:
            sys.path.insert(0, str(root))
        from build_results import build
        build()
    except Exception as exc:
        return str(exc)
    return None


def status() -> dict:
    global _job
    with _lock:
        if _job["state"] == "idle" and RESULTS_ROOT.is_dir():
            records = list(RESULTS_ROOT.glob("*/*/trial_record.json"))
            if records:
                def recorded_order(path: Path) -> tuple[str, float]:
                    match = re.search(r"20\d{6}_\d{6}", path.parent.name)
                    return (match.group(0) if match else "", path.stat().st_mtime)
                latest = max(records, key=recorded_order)
                try:
                    _job = {"state": "complete", "message": "Last analysis restored.",
                            "result": _result(latest.parent)}
                except (OSError, ValueError, KeyError):
                    pass
        return dict(_job)


def _set(**fields) -> None:
    with _lock:
        _job.update(fields)


def _url(path: Path) -> str:
    return "/cv/results/" + quote(path.relative_to(RESULTS_ROOT).as_posix())


def _make_browser_video(folder: Path) -> Path:
    source = folder / "overlay.mp4"
    target = folder / "overlay_browser.mp4"
    record = json.loads((folder / "trial_record.json").read_text(encoding="utf-8"))
    box = record.get("plate_box_px")
    if not isinstance(box, list) or len(box) != 4:
        reference = folder / "opening_reference.png"
        if not reference.is_file():
            raise ValueError(f"Plate crop unavailable for {folder.name}")
        if str(CV_ROOT) not in sys.path:
            sys.path.insert(0, str(CV_ROOT))
        from plate_registration import locate_plate
        import cv2
        frame = cv2.imread(str(reference))
        if frame is None:
            raise ValueError(f"Could not read plate reference: {reference}")
        box = locate_plate(frame)["box"]
    import cv2
    cap = cv2.VideoCapture(str(source))
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    cap.release()
    if width < 2 or height < 2:
        raise ValueError(f"Could not read overlay dimensions: {source}")
    x0, y0, x1, y1 = map(int, box)
    left, top = max(0, x0 - 4), max(0, y0 - 4)
    right, bottom = min(width, x1 + 5), min(height, y1 + 5)
    crop_width, crop_height = right - left, bottom - top
    if crop_width < 2 or crop_height < 2:
        raise ValueError(f"Invalid plate crop: {box}")
    crop_width -= crop_width % 2
    crop_height -= crop_height % 2
    crop = [left, top, crop_width, crop_height]
    marker = folder / "review_crop.json"
    version = {"source_mtime_ns": source.stat().st_mtime_ns, "crop": crop}
    if target.is_file() and marker.is_file() and json.loads(marker.read_text(encoding="utf-8")) == version:
        return target
    bundled_ffmpeg = HOME / "ffmpeg.exe"
    executable = str(bundled_ffmpeg) if bundled_ffmpeg.is_file() else shutil.which("ffmpeg")
    if not executable:
        try:
            import imageio_ffmpeg
            executable = imageio_ffmpeg.get_ffmpeg_exe()
        except ImportError as exc:
            raise RuntimeError("FFmpeg is required for the in-app review player; install the updated requirements") from exc
    temporary = folder / "overlay_browser.tmp.mp4"
    try:
        subprocess.run([executable, "-y", "-loglevel", "error", "-i", str(source),
                        "-vf", f"crop={crop_width}:{crop_height}:{left}:{top}",
                        "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "22",
                        "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(temporary)],
                       check=True, capture_output=True, text=True, timeout=180)
        temporary.replace(target)
        marker.write_text(json.dumps(version), encoding="utf-8")
    finally:
        temporary.unlink(missing_ok=True)
    return target


def _result(folder: Path) -> dict:
    record = json.loads((folder / "trial_record.json").read_text(encoding="utf-8"))
    with (folder / "corridor_report.csv").open(newline="", encoding="utf-8") as handle:
        corridors = list(csv.DictReader(handle))
    names = {
        "overlay": folder / "overlay.mp4",
        "review_video": folder / "overlay_browser.mp4",
        "heatmap": folder / "activity_heatmap.png",
        "end_candidates": folder / "end_candidates.png",
        "end_circle_candidates": folder / "end_circle_candidates.png",
        "trial_csv": folder / "corridor_report.csv",
        "frames_csv": folder / "frame_metrics.csv",
        "timeseries_csv": folder / "activity_timeseries.csv",
        "trial_json": folder / "trial_record.json",
        "report": (folder.parent / "iris_summary.md" if (folder.parent / "iris_summary.md").is_file()
                   else folder.parent / "report.md"),
        "iris_metrics": folder.parent / "iris_metrics.csv",
        "clog_growth": folder.parent / "clog_growth.png",
        "trials_csv": folder.parent / "trials.csv",
        "corridors_csv": folder.parent / "corridors.csv",
        "comparison": folder.parent / "corridor_comparison.png",
    }
    files = {key: _url(path) for key, path in names.items() if path.is_file()}
    if "review_video" in files:
        files["review_video"] += f"?v={names['review_video'].stat().st_mtime_ns}"
    return {"trial": record, "corridors": corridors, "files": files}


def list_results() -> list[dict]:
    items = []
    for path in RESULTS_ROOT.glob("*/*/trial_record.json"):
        record = json.loads(path.read_text(encoding="utf-8"))
        group, section, order = trial_library.category(record)
        items.append({"id": path.parent.relative_to(RESULTS_ROOT).as_posix(),
                      "trial": path.parent.name,
                      "display_name": record.get("display_name", path.parent.name + ".mp4"),
                      "group": group, "section": section, "order": order,
                      "magnet_used": record.get("magnet_used"),
                      "retained_candidates": record.get("retained_candidates"),
                      "dominant_retained_corridor": record.get("dominant_retained_corridor")})
    return sorted(items, key=lambda item: (item["order"], item["group"],
                                           item["retained_candidates"] if item["retained_candidates"] is not None else 9999,
                                           item["display_name"]))


def get_result(identifier: str) -> dict:
    parts = identifier.split("/")
    if len(parts) != 2 or any(part in ("", ".", "..") or "\\" in part for part in parts):
        raise ValueError("Unknown processed trial")
    folder = (RESULTS_ROOT / parts[0] / parts[1]).resolve()
    if not folder.is_relative_to(RESULTS_ROOT.resolve()) or not (folder/"trial_record.json").is_file():
        raise ValueError("Unknown processed trial")
    return _result(folder)


def deletion_plan(identifier: str) -> list[Path]:
    """List only files tied to one recent processed trial."""
    get_result(identifier)  # Validate the identifier and require a complete result.
    parts = identifier.split("/")
    if parts[0] != OUTPUT.name:
        raise ValueError("Delete is available for recent processed trials, not the archived IRIS collection")
    folder = (RESULTS_ROOT / parts[0] / parts[1]).resolve()
    record = json.loads((folder / "trial_record.json").read_text(encoding="utf-8"))
    if record.get("trial") != folder.name:
        raise ValueError("Trial folder and record do not match")
    paths = [folder]
    summary = folder / "summary.json"
    source = None
    if summary.is_file():
        source = Path(json.loads(summary.read_text(encoding="utf-8")).get("video", ""))
        organized = source.resolve().is_relative_to(trial_library.LIBRARY.resolve())
        if source.is_file() and source.suffix.lower() == ".mp4" and (source.stem == folder.name or
                organized and record.get("video_file") == str(source)):
            paths.append(source.resolve())
    log_id = record.get("control_log_id")
    if log_id and source and re.fullmatch(r"20\d{6}_\d{6}_[a-f0-9]{4}", log_id):
        log_path = CONTROL / "trial_logs" / f"{log_id}.json"
        if log_path.is_file():
            log = json.loads(log_path.read_text(encoding="utf-8"))
            if log.get("id") == log_id and log.get("video_file") and Path(log["video_file"]).resolve() == source.resolve():
                paths.append(log_path.resolve())
    return paths[1:] + paths[:1]


def delete_trial(identifier: str) -> dict:
    with _lock:
        if _job.get("state") in ("uploading", "running", "deleting") or _pending:
            raise ValueError("Wait for video analysis to finish before deleting a trial")
        paths = deletion_plan(identifier)
        _job.clear()
        _job.update(state="deleting", message="Moving trial to Recycle Bin and rebuilding reports…")
        try:
            for path in paths:
                send2trash(str(path))
            # These optional comparisons may otherwise keep rows from the deleted
            # trial when the remaining set lacks a baseline or magnet run.
            for name in ("baseline_variation.csv", "relative_to_baseline.csv"):
                shared = OUTPUT / name
                if shared.is_file():
                    send2trash(str(shared))
        except Exception:
            _job.update(state="error", message="Recycle Bin move failed; inspect the selected trial files.")
            raise
    # Regenerate shared CSVs and comparison plots from the remaining trial folders.
    if str(CV_ROOT) not in sys.path:
        sys.path.insert(0, str(CV_ROOT))
    import matplotlib
    matplotlib.use("Agg")
    from process_trials import run
    try:
        run([], OUTPUT, None, False)
        trial_library.refresh_indexes()
        warning = _refresh_research_results()
    except Exception as exc:
        _set(state="error", message=f"Trial moved to Recycle Bin, but shared report rebuild failed: {exc}")
        raise
    _set(state="idle", message=("Trial moved to Recycle Bin." if warning is None else
                                f"Trial moved to Recycle Bin; Results refresh failed: {warning}"), result=None)
    return {"moved": [str(path) for path in paths]}


def _worker(video: Path, loaded: int | None, verified: bool) -> None:
    _set(state="running", message="Analyzing frames and preparing trial reports…")
    try:
        # The existing pipeline uses sibling imports; import it only when needed.
        if str(CV_ROOT) not in sys.path:
            sys.path.insert(0, str(CV_ROOT))
        import matplotlib
        matplotlib.use("Agg")
        from process_trials import run
        run([video], OUTPUT, loaded, verified)
        organized = trial_library.organize(OUTPUT / video.stem)
        if on_organized is not None:
            on_organized(organized)
        run([], OUTPUT, None, False)
        _set(message="Preparing browser review video…")
        _make_browser_video(OUTPUT / video.stem)
        warning = _refresh_research_results()
        _set(state="complete", message=("Analysis complete." if warning is None else
                                      f"Analysis complete; Results refresh failed: {warning}"),
             result=_result(OUTPUT / video.stem))
    except Exception as exc:
        _set(state="error", message=f"Analysis failed: {exc}", result=None)
    finally:
        with _lock:
            next_job = _pending.pop(0) if _pending else None
            if next_job:
                _job.update(state="running", message=f"Analyzing queued phone video {next_job[0].name}…",
                            filename=next_job[0].name, result=None)
        if next_job:
            threading.Thread(target=_worker, args=next_job, daemon=True).start()


def receive(stream, headers) -> dict:
    global _job
    name = Path(headers.get("X-File-Name", "").replace("\\", "/")).name
    from urllib.parse import unquote
    name = Path(unquote(name).replace("\\", "/")).name
    if not name.lower().endswith(".mp4") or name in (".mp4", ""):
        raise ValueError("Select an MP4 file")
    try:
        length = int(headers.get("Content-Length", "0"))
    except ValueError as exc:
        raise ValueError("Invalid file size") from exc
    if not 0 < length <= MAX_UPLOAD:
        raise ValueError("MP4 must be between 1 byte and 512 MB")
    raw = headers.get("X-Loaded-Balls", "").strip()
    if raw:
        try:
            loaded = int(raw)
        except ValueError as exc:
            raise ValueError("Sample size must be a whole number") from exc
        if loaded < 0:
            raise ValueError("Sample size cannot be negative")
    else:
        loaded = None
    verified = headers.get("X-Loaded-Verified", "false").lower() == "true"
    if verified and loaded is None:
        raise ValueError("Enter a counted sample size before marking it exact")
    with _lock:
        if _job["state"] in ("uploading", "running", "deleting"):
            raise RuntimeError("A video is already being analyzed")
        _job = {"state": "uploading", "message": "Uploading video…", "filename": name}
    unique = uuid.uuid4().hex[:8]
    video = UPLOADS / unique / f"{Path(name).stem}__{unique}.mp4"
    video.parent.mkdir(parents=True, exist_ok=True)
    try:
        remaining = length
        with video.open("wb") as handle:
            while remaining:
                block = stream.read(min(1024 * 1024, remaining))
                if not block:
                    raise ValueError("Upload ended before the whole MP4 arrived")
                handle.write(block)
                remaining -= len(block)
        threading.Thread(target=_worker, args=(video, loaded, verified), daemon=True).start()
        return status()
    except Exception as exc:
        video.unlink(missing_ok=True)
        _set(state="error", message=str(exc))
        raise


def queue_local_video(video: Path, loaded: int | None, verified: bool) -> dict:
    """Analyze an already transferred phone MP4 without copying it again."""
    global _job
    if not video.is_file() or video.suffix.lower() != ".mp4":
        raise ValueError("Transferred MP4 is missing")
    with _lock:
        if _job["state"] in ("uploading", "running", "deleting"):
            _pending.append((video, loaded, verified))
            return {"state": "queued", "message": f"CV analysis queued for {video.name}",
                    "pending": len(_pending)}
        _job = {"state": "running", "message": "Analyzing phone recording…",
                "filename": video.name}
    threading.Thread(target=_worker, args=(video, loaded, verified), daemon=True).start()
    return status()
