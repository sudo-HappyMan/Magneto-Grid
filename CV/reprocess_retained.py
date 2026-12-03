"""Recheck retained beads in already processed trials without redoing flow videos."""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

import cv2

from end_state import analyze_end
from plate_registration import corners_for, register_network_markers
from process_trials import accumulation_metrics, config_for, run


def reprocess(folder: Path) -> tuple[int | None, str | None]:
    record_path = folder / "trial_record.json"
    end_path = folder / "end_state.json"
    if not record_path.is_file() or not end_path.is_file():
        raise ValueError(f"Missing prior analysis in {folder}")
    record = json.loads(record_path.read_text(encoding="utf-8"))
    old_end = json.loads(end_path.read_text(encoding="utf-8"))
    video = Path(old_end["video"])
    if not video.is_file():
        raise ValueError(f"Original MP4 is missing: {video}")
    reference = folder / "opening_reference.png"
    opening = cv2.imread(str(reference))
    if opening is None:
        raise ValueError(f"Opening reference is missing: {reference}")
    config = config_for(video)
    config["plate_corners_px"], config["plate_registration"] = corners_for(opening)
    config.pop("network_registration", None)
    config["network_registration"] = register_network_markers(opening, config)
    end = analyze_end(video, reference, config, folder,
                      record.get("loaded_balls"), bool(record.get("loaded_balls_verified")))
    retained = end["retained_by_corridor"] or {}
    dominant = max((f"C{i}" for i in range(1, 13)),
                   key=lambda name: retained.get(name, 0)) if retained else None
    if dominant and retained[dominant] < 3:
        dominant = None
    record.update(end_settled=end["settled"], empty_reference_valid=end["valid_reference"],
                  retained_candidates=end["retained_candidate_count"],
                  retained_component_candidates=end["retained_component_count"],
                  dominant_retained_corridor=dominant, count_quality=end["count_quality"])
    record.update(accumulation_metrics(folder / "frame_metrics.csv", dominant,
                                       float(config["capture_fps"])))
    complete = (end["settled"] and end["valid_reference"] and
                float(record.get("outlet_quiet_tail_s") or 0) >= 0.2)
    record["trial_complete_in_video"] = complete
    record["conditional_outlet_after_drain"] = end["outlet_balls_if_all_nonretained_exit"]
    record["outlet_derived_estimate"] = (
        end["outlet_balls_if_all_nonretained_exit"]
        if complete and record.get("feeder_empty_verified") else None)
    record_path.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    corridor_path = folder / "corridor_report.csv"
    with corridor_path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        fields = reader.fieldnames
        rows = list(reader)
    if fields is None:
        raise ValueError(f"Empty corridor report: {corridor_path}")
    for row in rows:
        value = retained.get(row["segment"])
        row["retained_candidates"] = "" if value is None else str(value)
    with corridor_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    return end["retained_candidate_count"], dominant


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("prefixes", nargs="*", help="Trial ID prefixes; all if omitted")
    parser.add_argument("--output", type=Path,
                        default=Path(__file__).with_name("results") / "processed_trials")
    args = parser.parse_args()
    output = args.output
    folders = sorted(path for path in output.iterdir()
                     if path.is_dir() and (path / "trial_record.json").is_file()
                     and (not args.prefixes or any(path.name.startswith(prefix) for prefix in args.prefixes)))
    if not folders:
        raise SystemExit("No matching processed trials")
    for folder in folders:
        count, corridor = reprocess(folder)
        print(f"{folder.name}: retained={count}, corridor={corridor}", flush=True)
    run([], output, None, False)


if __name__ == "__main__":
    main()
