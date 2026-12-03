# If two clips look identical, at least their trial IDs have manners.
"""Organize source MP4s while keeping processed trial IDs stable."""
from __future__ import annotations

import csv
import json
import os
import re
from pathlib import Path
from release_paths import CONTROL, HOME

HERE = CONTROL
CV_ROOT = HOME / "cv pipeline"
RESULTS = CV_ROOT.parent / "results" / "video" / "processed_trials"
ARCHIVE = CV_ROOT.parent / "results" / "video" / "20261120"
LIBRARY = Path(os.environ.get(
    "MAGNETO_TRIAL_LIBRARY",
    str(HOME / "results" / "captures" / "organized_trials"),
)).expanduser()
MANIFEST = LIBRARY / "organization_manifest.csv"


def category(record: dict) -> tuple[str, str, int]:
    count = record.get("retained_candidates")
    corridor = record.get("target_corridor")
    if record.get("magnet_used") is False:
        return "C00_No_Magnet", "01_No_Magnet", 0
    if corridor is None:
        corridor = record.get("dominant_retained_corridor")
    if not re.fullmatch(r"C(?:[1-9]|1[0-2])", str(corridor)):
        return "C99_Unclassified", "05_Unverified", 5
    group = f"C{int(corridor[1:]):02d}"
    if record.get("magnet_used") is None:
        return group, "05_Unverified", 5
    if count is None:
        return group, "04_Count_Unavailable", 4
    if count == 0:
        return group, "02_Magnet_Clear", 2
    return group, "03_Magnet_Retained", 3


# Put the outcome near the front so it survives a narrow Explorer column.
def named_video(source: Path, record: dict) -> str:
    stem = source.stem
    stem = re.sub(r"^\d{2}__(?:no_magnet|magnet_clear|magnet_retained|count_unavailable|unverified)__(?:C\d{2}__)?(?:B|R|U)\d{4}__", "", stem, flags=re.I)
    stem = re.sub(r"^(?:B|R|U)\d{4}__", "", stem)
    stem = re.sub(r"__retained_(?:candidates_\d+|unavailable)$", "", stem)
    count = record.get("retained_candidates")
    group, section, _ = category(record)
    kind = section.lower()
    prefix = "B" if record.get("magnet_used") is False else "U" if record.get("magnet_used") is None else "R"
    rank = 9999 if count is None else min(int(count), 9998)
    suffix = "retained_unavailable" if count is None else f"retained_candidates_{int(count):03d}"
    corridor = "" if record.get("magnet_used") is False else f"{group}__"
    return f"{kind}__{corridor}{prefix}{rank:04d}__{stem}__{suffix}.mp4"


def prepare_library() -> None:
    LIBRARY.mkdir(parents=True, exist_ok=True)


def _write_json(path: Path, data: dict) -> None:
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def refresh_indexes() -> None:
    """Put a results index beside the sorted MP4s without duplicating overlays."""
    columns = ["video_name", "magnet_used", "target_corridor", "retained_candidates",
               "analysis_folder", "review_video"]
    all_rows: list[dict] = []
    for root in (RESULTS, ARCHIVE):
        for record_path in root.glob("*/trial_record.json"):
            record = json.loads(record_path.read_text(encoding="utf-8"))
            source = Path(record.get("video_file", ""))
            if not source.is_file() or not source.resolve().is_relative_to(LIBRARY.resolve()):
                continue
            row = {"video_name": source.name, "magnet_used": record.get("magnet_used"),
                   "target_corridor": record.get("target_corridor"),
                   "retained_candidates": record.get("retained_candidates"),
                   "analysis_folder": str(record_path.parent.resolve()),
                   "review_video": str((record_path.parent / "overlay_browser.mp4").resolve())}
            all_rows.append(row)
    # Sort by filename so the CSV and Explorer tell the same story.
    all_rows.sort(key=lambda row: row["video_name"])
    with (LIBRARY / "ZZ_ALL_TRIALS_INDEX.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns)
        writer.writeheader()
        writer.writerows(all_rows)


def organize(folder: Path) -> dict:
    """Move one MP4, then update every path that points to it."""
    folder = folder.resolve()
    if folder.parent not in (RESULTS.resolve(), ARCHIVE.resolve()) or not (folder / "trial_record.json").is_file():
        raise ValueError("Expected a processed trial folder")
    record_path = folder / "trial_record.json"
    record = json.loads(record_path.read_text(encoding="utf-8"))
    end_path = folder / "end_state.json"
    summary_path = folder / "summary.json"
    end = json.loads(end_path.read_text(encoding="utf-8"))
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    source = Path(end["video"]).resolve()
    if source.suffix.lower() != ".mp4" or not source.is_file():
        raise ValueError(f"Source MP4 missing: {source}")
    group, section, order = category(record)
    prepare_library()
    target_dir = LIBRARY.resolve()
    if not target_dir.is_relative_to(LIBRARY.resolve()):
        raise ValueError("Invalid library destination")
    target_dir.mkdir(parents=True, exist_ok=True)
    target = target_dir / named_video(source, record)
    if target.exists() and target != source:
        raise FileExistsError(f"Refusing to replace existing MP4: {target}")
    if source != target:
        source.rename(target)
    end["video"] = str(target)
    summary["video"] = str(target)
    record["video_file"] = str(target)
    record["display_name"] = target.name
    record["library_group"] = group
    record["library_section"] = section
    _write_json(end_path, end)
    _write_json(summary_path, summary)
    _write_json(record_path, record)
    log_id = record.get("control_log_id")
    if log_id and re.fullmatch(r"20\d{6}_\d{6}_[a-f0-9]{4}", log_id):
        log_path = HOME / "results" / "trial-logs" / f"{log_id}.json"
        if log_path.is_file():
            log = json.loads(log_path.read_text(encoding="utf-8"))
            if log.get("id") == log_id and log.get("video_file") in (str(source), str(target)):
                log["video_file"] = str(target)
                _write_json(log_path, log)
    first = not MANIFEST.exists()
    with MANIFEST.open("a", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["trial_id", "old_video", "organized_video",
                                                     "group", "section", "retained_candidates"])
        if first:
            writer.writeheader()
        writer.writerow({"trial_id": record["trial"], "old_video": str(source),
                         "organized_video": str(target), "group": group, "section": section,
                         "retained_candidates": record.get("retained_candidates")})
    refresh_indexes()
    return {"trial": record["trial"], "video": str(target), "group": group,
            "section": section, "order": order}


def organize_all() -> list[dict]:
    return [organize(folder) for folder in sorted(RESULTS.iterdir())
            if folder.is_dir() and (folder / "trial_record.json").is_file()]


if __name__ == "__main__":
    items = organize_all()
    for item in items:
        print(f"{item['group']}/{item['section']}: {Path(item['video']).name}")
    print(f"Organized {len(items)} trial videos in {LIBRARY}")
