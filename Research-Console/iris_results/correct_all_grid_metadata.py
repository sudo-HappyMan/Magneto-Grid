"""Apply experimenter's correction to all existing 12-corridor trial metadata.

The original instrument/app values remain in ``pre_correction_*`` fields. Trial
IDs, folder names and MP4 filenames are immutable identifiers and are not
renamed; display labels and numeric results use corrected values.
"""
from __future__ import annotations

import csv
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
RESULTS = PROJECT.parent / "CV" / "results"
LOGS = PROJECT.parent / "Data" / "trial-logs"
SOURCE = "experimenter_correction_2026-11-22_all_12_corridor_trials"
BALLS = 160
ANGLE = 25
FEED_MS = 3000


def write_json(path: Path, data: dict) -> None:
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def save_original(data: dict, field: str) -> None:
    key = f"pre_correction_{field}"
    if key not in data:
        data[key] = data.get(field)


def corrected_label(name: str) -> str:
    name = re.sub(r"__N\d+_(?:est|exact)__", "__N160_exact__", name, flags=re.I)
    name = re.sub(r"\(~\d+beads\)", "(N160_exact)", name, flags=re.I)
    return name


def correct_count(data: dict) -> None:
    for field in ("loaded_balls", "loaded_balls_verified", "count_type"):
        if field in data:
            save_original(data, field)
    data["loaded_balls"] = BALLS
    data["loaded_balls_verified"] = True
    if "count_type" in data:
        data["count_type"] = "exact"
    data["loaded_count_source"] = SOURCE


def correct_log(path: Path) -> None:
    log = json.loads(path.read_text(encoding="utf-8"))
    correct_count(log)
    for field in ("angle_deg", "flow_s"):
        save_original(log, field)
    log["angle_deg"] = ANGLE
    log["flow_s"] = FEED_MS / 1000
    if isinstance(log.get("feed_sequence"), dict):
        seq = log["feed_sequence"]
        if "pre_correction_duration_ms" not in seq:
            seq["pre_correction_duration_ms"] = seq.get("duration_ms")
        seq["duration_ms"] = FEED_MS
    log["trial_metadata_correction_source"] = SOURCE
    write_json(path, log)


def derived_outlet(data: dict, field: str, count_field: str) -> None:
    if field not in data:
        return
    save_original(data, field)
    count = data.get(count_field)
    if data[field] is not None and isinstance(count, int):
        data[field] = BALLS - count


def correct_end_state(path: Path) -> None:
    data = json.loads(path.read_text(encoding="utf-8"))
    correct_count(data)
    data["tilt_angle_deg"] = ANGLE
    data["feed_duration_s"] = FEED_MS / 1000
    derived_outlet(data, "outlet_balls_derived", "retained_candidate_count")
    derived_outlet(data, "outlet_balls_if_all_nonretained_exit", "retained_candidate_count")
    write_json(path, data)


def correct_record(path: Path) -> None:
    data = json.loads(path.read_text(encoding="utf-8"))
    correct_count(data)
    for field in ("tilt_angle_deg", "feed_duration_s", "display_name"):
        if field in data:
            save_original(data, field)
    data["tilt_angle_deg"] = ANGLE
    data["feed_duration_s"] = FEED_MS / 1000
    if data.get("display_name"):
        data["display_name"] = corrected_label(data["display_name"])
    derived_outlet(data, "conditional_outlet_after_drain", "retained_candidates")
    derived_outlet(data, "outlet_derived_estimate", "retained_candidates")
    write_json(path, data)


def correct_summary(path: Path) -> None:
    data = json.loads(path.read_text(encoding="utf-8"))
    meta = data.get("trial_metadata")
    if isinstance(meta, dict):
        correct_count(meta)
        if "loaded_balls_estimate" in meta:
            save_original(meta, "loaded_balls_estimate")
            meta["loaded_balls_estimate"] = BALLS
        if "loaded_balls_count_verified" in meta:
            save_original(meta, "loaded_balls_count_verified")
            meta["loaded_balls_count_verified"] = True
        meta["tilt_angle_deg"] = ANGLE
        meta["feed_duration_s"] = FEED_MS / 1000
    data["trial_metadata_correction_source"] = SOURCE
    write_json(path, data)


def correct_csv(path: Path) -> int:
    with path.open(newline="", encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    if not rows:
        return 0
    for row in rows:
        for field, replacement in (("loaded_balls", BALLS), ("loaded_estimate", BALLS),
                                   ("loaded_balls_verified", True), ("loaded_count_verified", True),
                                   ("loaded_exact", True),
                                   ("angle_deg", ANGLE), ("tilt_angle_deg", ANGLE),
                                   ("flow_s", FEED_MS / 1000), ("feed_duration_s", FEED_MS / 1000)):
            if field in row:
                key = f"pre_correction_{field}"
                row.setdefault(key, row[field])
                row[field] = str(replacement)
        if "loaded_balls" in row or "loaded_estimate" in row:
            row["loaded_count_source"] = SOURCE
            row["feed_duration_s"] = str(FEED_MS / 1000)
            row["tilt_angle_deg"] = str(ANGLE)
        for field in ("display_name", "video_name"):
            if field in row and row[field]:
                row.setdefault(f"pre_correction_{field}", row[field])
                row[field] = corrected_label(row[field])
        candidates = row.get("retained_candidates", row.get("retained_circle_candidates"))
        try:
            nret = int(candidates) if candidates not in (None, "", "None") else None
        except ValueError:
            nret = None
        for field in ("conditional_outlet_after_drain", "outlet_derived_estimate",
                      "conditional_outlet_estimate", "outlet_estimate_if_complete"):
            if field in row:
                row.setdefault(f"pre_correction_{field}", row[field])
                if row[field] not in ("", "None") and nret is not None:
                    row[field] = str(BALLS - nret)
        if "conditional_retained_fraction" in row:
            row.setdefault("pre_correction_conditional_retained_fraction", row["conditional_retained_fraction"])
            if nret is not None:
                row["conditional_retained_fraction"] = str(round(nret / BALLS, 3))
    fieldnames = list(dict.fromkeys(key for row in rows for key in row))
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    return len(rows)


def main() -> None:
    logs = list(LOGS.glob("*.json"))
    records = list(RESULTS.glob("*/*/trial_record.json"))
    summaries = list(RESULTS.glob("*/summary.json")) + [p.with_name("summary.json") for p in records if p.with_name("summary.json").is_file()]
    end_states = list(RESULTS.glob("*/end_state.json")) + [p.with_name("end_state.json") for p in records if p.with_name("end_state.json").is_file()]
    for path in logs: correct_log(path)
    for path in records: correct_record(path)
    for path in summaries: correct_summary(path)
    for path in end_states: correct_end_state(path)
    audit = HERE / "end_frame_visual_audit.csv"
    rows = correct_csv(audit)
    tables = list(RESULTS.glob("*/trials.csv")) + list(RESULTS.glob("*/iris_metrics.csv"))
    tables += list((HERE / "source_tables").glob("*_trials.csv")) + list((HERE / "source_tables").glob("*_iris_metrics.csv"))
    table_rows = sum(correct_csv(path) for path in tables)
    notes_path = PROJECT.parent / "CV" / "capture_metadata_20261120.json"
    notes = json.loads(notes_path.read_text(encoding="utf-8"))
    notes.setdefault("pre_correction_default_loaded_balls_estimate", notes.get("default_loaded_balls_estimate"))
    notes["note"] = "Experimenter correction on 2026-11-22: all recorded 12-corridor trials used exactly 160 balls at 25 degrees with a 3-second feed. Historical names and original log values are preserved as identifiers/provenance."
    notes["default_loaded_balls_estimate"] = BALLS
    notes["default_loaded_balls_verified"] = True
    notes["tilt_angle_deg"] = ANGLE
    notes["feed_duration_s"] = FEED_MS / 1000
    notes["correction_source"] = SOURCE
    write_json(notes_path, notes)
    config_path = PROJECT.parent / "CV" / "oneplus_120fps.json"
    config = json.loads(config_path.read_text(encoding="utf-8"))
    meta = config.setdefault("trial_metadata", {})
    for field in ("loaded_balls_estimate", "loaded_balls_count_verified"):
        save_original(meta, field)
    meta["loaded_balls_estimate"] = BALLS
    meta["loaded_balls_count_verified"] = True
    meta["tilt_angle_deg"] = ANGLE
    meta["feed_duration_s"] = FEED_MS / 1000
    meta["correction_source"] = SOURCE
    write_json(config_path, config)
    print(f"Corrected {len(logs)} control logs, {len(records)} analysis records, {len(end_states)} end states, {len(summaries)} summaries, {rows} audit rows, {table_rows} table rows")


if __name__ == "__main__":
    main()
