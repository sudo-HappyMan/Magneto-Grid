# From one recording to a trial folder. The folder usually outlives my notes.
"""One-command offline processing and comparison of Magneto-Grid trial videos."""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import re
from pathlib import Path

import cv2
import matplotlib.pyplot as plt
import numpy as np

from analyze import analyze
from end_state import analyze_end, preflow_reference
from plate_registration import corners_for, register_network_markers


ROOT = Path(__file__).resolve().parent
TRIAL_LOGS = ROOT.parent / "results" / "trial-logs"
LOCAL_TIME = dt.timezone(dt.timedelta(hours=5, minutes=30))


def videos_from(paths: list[Path]) -> list[Path]:
    found = []
    for path in paths:
        found.extend(sorted(path.glob("*.mp4")) if path.is_dir() else [path])
    videos = list(dict.fromkeys(path.resolve() for path in found))
    if not videos or any(not path.is_file() for path in videos):
        raise ValueError("Provide existing MP4 files or a folder containing them")
    return videos


def config_for(video: Path) -> dict:
    # First ask OpenCV whether this is actually a video. Optimism is not a codec.
    cap = cv2.VideoCapture(str(video))
    if not cap.isOpened():
        raise ValueError(f"Cannot open {video}")
    dimensions = [round(cap.get(cv2.CAP_PROP_FRAME_WIDTH)),
                  round(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))]
    ok, first = cap.read()
    cap.release()
    config_file = ("portrait_120fps.json" if dimensions == [720, 1280] else
                   "oneplus_120fps.json" if dimensions == [1280, 720] else None)
    if config_file is None:
        raise ValueError(f"Unsupported resolution {dimensions} for {video.name}")
    if not ok:
        raise ValueError(f"Cannot read first frame of {video.name}")
    config = json.loads((ROOT/config_file).read_text(encoding="utf-8"))
    corners, registration = corners_for(first)
    config["plate_corners_px"] = corners
    config["plate_registration"] = registration
    config["network_registration"] = register_network_markers(first, config)
    return config


def matching_control_log(video: Path) -> dict | None:
    # Match the UTC ID first. "Was this the one I recorded after dinner?" is
    # surprisingly hard to query.
    exact_match = re.search(r"20\d{6}_\d{6}_[a-f0-9]{4}", video.stem)
    exact_id = exact_match.group(0) if exact_match else video.stem.split("__", 1)[0]
    exact_log = TRIAL_LOGS / f"{exact_id}.json"
    if exact_log.is_file():
        try:
            return json.loads(exact_log.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            pass
    stamp = re.search(r"(20\d{6})[_-](\d{6})", video.stem)
    if not stamp or not TRIAL_LOGS.is_dir():
        return None
    filmed = dt.datetime.strptime("".join(stamp.groups()), "%Y%m%d%H%M%S").replace(tzinfo=LOCAL_TIME)
    candidates = []
    for path in TRIAL_LOGS.glob("*.json"):
        try:
            log = json.loads(path.read_text(encoding="utf-8"))
            started = dt.datetime.fromisoformat(log["started_at"])
            delta = abs((filmed - started).total_seconds())
            if delta <= 12 and log.get("state") == "complete":
                candidates.append((delta, log))
        except (OSError, KeyError, ValueError, json.JSONDecodeError):
            continue
    return min(candidates, key=lambda pair: pair[0])[1] if candidates else None


def file_metadata(video: Path, loaded_override: int | None, verified: bool) -> dict:
    name = video.stem.lower()
    original_stem = re.sub(r"^(?:b|r|u)\d{4}__", "", video.stem, flags=re.I)
    original_stem = re.sub(r"__retained_(?:candidates_\d+|unavailable)$", "", original_stem)
    control = matching_control_log(video)
    capture_notes = json.loads((ROOT/"capture_metadata_20261120.json").read_text(encoding="utf-8"))
    noted = original_stem in capture_notes["trial_stems"] or any(
        stem in video.stem for stem in capture_notes["trial_stems"])
    corrected_legacy = noted or video.stem.startswith("no_magnet_basline_flow") or video.stem.startswith("oneplus_cap@120fps")
    approximate = re.search(r"~\s*(\d+)\s*beads?", name)
    loaded = loaded_override if loaded_override is not None else (
        capture_notes["default_loaded_balls_estimate"] if corrected_legacy else
        control.get("loaded_balls") if control else
        int(approximate.group(1)) if approximate else None)
    magnet = (bool(control["magnet"]) if control else
              False if "no_magnet" in name else
              True if re.search(r"(?:^|_)magnet_(?:on|c(?:1[0-2]|[1-9]))(?:_|$)", name) else None)
    target = re.search(r"(?:^|[_\- ])(?:target|magnet)_c(1[0-2]|[1-9])(?:[_\- .]|$)", name)
    return dict(loaded_balls=loaded,
                loaded_balls_verified=(verified if loaded_override is not None else
                                       capture_notes.get("default_loaded_balls_verified", False) if corrected_legacy else
                                       control.get("count_type") == "exact" if control else False),
                tilt_angle_deg=control.get("angle_deg", 25) if control else (25 if corrected_legacy else None),
                feed_duration_s=control.get("flow_s", 3) if control else (3 if corrected_legacy else None),
                electromagnet_used=magnet,
                feeder_empty_verified=bool(control.get("feeder_empty_verified", False)) if control else False,
                target_corridor=(f"C{control['corridor']}" if control and control.get("corridor") else
                                 f"C{target.group(1)}" if target else None),
                control_log_id=control.get("id") if control else None,
                metadata_source=("experimenter_count_and_matched_control_log" if noted and control else
                                 "experimenter_count" if noted else
                                 "matched_control_log" if control else "filename_or_user"))


def write_csv(path: Path, rows: list[dict], fields: list[str]):
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def all_fields(rows: list[dict]) -> list[str]:
    return list(dict.fromkeys(key for row in rows for key in row))


def accumulation_metrics(frame_csv: Path, segment: str | None, capture_fps: float) -> dict:
    """Describe sustained changed-pixel occupancy in the retained corridor."""
    if not segment:
        return {"accumulation_onset_s": None, "final_occupancy_px": None,
                "peak_occupancy_px": None}
    with frame_csv.open(newline="", encoding="utf-8") as handle:
        values = [int(row["foreground_px"]) for row in csv.DictReader(handle)
                  if row["segment"] == segment]
    if len(values) < 30:
        return {"accumulation_onset_s": None, "final_occupancy_px": None,
                "peak_occupancy_px": None}
    final = float(np.median(values[-24:]))
    threshold = max(100, final * 0.5)
    window = max(8, round(capture_fps * 0.2))
    onset = next((i / capture_fps for i in range(len(values) - window + 1)
                  if np.median(values[i:i+window]) >= threshold), None)
    return {"accumulation_onset_s": round(onset, 3) if onset is not None else None,
            "final_occupancy_px": round(final), "peak_occupancy_px": max(values)}


def run(videos: list[Path], output: Path, loaded_override: int | None,
        verified: bool):
    output.mkdir(parents=True, exist_ok=True)
    trials, corridors = [], []
    for video in videos:
        config = config_for(video)
        metadata = file_metadata(video, loaded_override, verified)
        config["trial_metadata"] = metadata
        destination = output/video.stem
        destination.mkdir(parents=True, exist_ok=True)
        # The chassis can move from horizontal to 25 degrees before release.
        # Use a still preflow frame at the final tilt for both flow and end state.
        opening, reference_selection = preflow_reference(video, config)
        # Register corridor geometry at the same tilt used for measurement.
        tilted_corners, tilted_registration = corners_for(opening)
        config["plate_corners_px"] = tilted_corners
        config["plate_registration"] = tilted_registration
        config.pop("network_registration", None)
        config["network_registration"] = register_network_markers(opening, config)
        empty_path = destination/"opening_reference.png"
        cv2.imwrite(str(empty_path), opening)
        flow = analyze(video, config, destination, empty_path)
        end = analyze_end(video, empty_path, config, destination,
                          metadata["loaded_balls"], metadata["loaded_balls_verified"])
        activity = {row["segment"]: row for row in flow["corridor_activity"]}
        corridor_rows = []
        for segment in (f"C{i}" for i in range(1, 13)):
            row = dict(trial=video.stem, **activity[segment],
                       retained_candidates=(end["retained_by_corridor"] or {}).get(segment))
            corridor_rows.append(row)
            corridors.append(row)
        write_csv(destination/"corridor_report.csv", corridor_rows,
                  list(corridor_rows[0]))
        network_activity = sum(float(activity[f"C{i}"]["integrated_motion_fraction_s"])
                               for i in range(1, 13))
        retained_by = end["retained_by_corridor"] or {}
        dominant = max((f"C{i}" for i in range(1, 13)),
                       key=lambda key: retained_by.get(key, 0)) if retained_by else None
        if dominant and retained_by[dominant] < 3:
            dominant = None
        accumulation = accumulation_metrics(destination/"frame_metrics.csv", dominant,
                                            float(config["capture_fps"]))
        outlet_quiet_tail = max(0.0, flow["assumed_real_duration_s"] -
                                float(activity["OUTLET"]["last_visible_activity_s"] or 0))
        trial_complete = (end["settled"] and end["valid_reference"] and
                          outlet_quiet_tail >= 0.2)
        trial_record = dict(trial=video.stem, video_frames=flow["video_frames"],
            assumed_capture_duration_s=round(flow["assumed_real_duration_s"], 3),
            magnet_used=metadata["electromagnet_used"],
            target_corridor=metadata["target_corridor"],
            control_log_id=metadata["control_log_id"],
            metadata_source=metadata["metadata_source"],
            reference_selection=reference_selection,
            plate_box_px=config["plate_registration"]["box"],
            loaded_balls=metadata["loaded_balls"],
            loaded_balls_verified=metadata["loaded_balls_verified"],
            tilt_angle_deg=metadata["tilt_angle_deg"],
            feed_duration_s=metadata["feed_duration_s"],
            feeder_empty_verified=metadata["feeder_empty_verified"],
            end_settled=end["settled"], empty_reference_valid=end["valid_reference"],
            retained_candidates=end["retained_candidate_count"],
            retained_component_candidates=end["retained_component_count"],
            dominant_retained_corridor=dominant,
            **accumulation,
            outlet_quiet_tail_s=round(outlet_quiet_tail, 3),
            trial_complete_in_video=trial_complete,
            outlet_derived_estimate=(end["outlet_balls_if_all_nonretained_exit"]
                                     if trial_complete and metadata["feeder_empty_verified"] else None),
            conditional_outlet_after_drain=end["outlet_balls_if_all_nonretained_exit"],
            outlet_derived_is_exact=False,
            last_visible_outlet_activity_s=activity["OUTLET"]["last_visible_activity_s"],
            network_integrated_motion_fraction_s=round(network_activity, 5),
            count_quality=end["count_quality"])
        (destination/"trial_record.json").write_text(json.dumps(trial_record, indent=2),
                                                      encoding="utf-8")
        print(f"{video.name}: retained candidates={end['retained_candidate_count']}, "
              f"reference valid={end['valid_reference']}", flush=True)
    # Rebuild the comparison from all the saved runs so the new one joins
    # the table instead of taking it over.
    trials, corridors = [], []
    for folder in sorted(path for path in output.iterdir() if path.is_dir()):
        record = folder/"trial_record.json"
        detail = folder/"corridor_report.csv"
        if record.is_file() and detail.is_file():
            trials.append(json.loads(record.read_text(encoding="utf-8")))
            with detail.open(newline="", encoding="utf-8") as handle:
                corridors.extend(csv.DictReader(handle))
    write_csv(output/"trials.csv", trials, all_fields(trials))
    write_csv(output/"corridors.csv", corridors, all_fields(corridors))

    baseline = [row for row in trials if row["magnet_used"] is False]
    baseline_stats = []
    for i in range(1, 13):
        segment = f"C{i}"
        values = [float(row["integrated_motion_fraction_s"]) for row in corridors
                  if row["segment"] == segment and
                  any(trial["trial"] == row["trial"] for trial in baseline)]
        if not values:
            continue
        mean = float(np.mean(values))
        sd = float(np.std(values, ddof=1)) if len(values) > 1 else 0.0
        baseline_stats.append(dict(segment=segment, trials=len(values),
            mean_integrated_motion_fraction_s=round(mean, 5),
            sample_sd=round(sd, 5), coefficient_of_variation=round(sd/mean, 3)
            if mean > 0 and len(values) > 1 else None))
    if baseline_stats:
        write_csv(output/"baseline_variation.csv", baseline_stats,
                  list(baseline_stats[0]))
    if baseline_stats:
        means = {row["segment"]: row for row in baseline_stats}
        magnet_trials = {row["trial"] for row in trials if row["magnet_used"] is True}
        redistribution = []
        for row in corridors:
            if row["trial"] not in magnet_trials:
                continue
            baseline_mean = means[row["segment"]]["mean_integrated_motion_fraction_s"]
            observed = float(row["integrated_motion_fraction_s"])
            redistribution.append(dict(trial=row["trial"], segment=row["segment"],
                observed_integrated_motion_fraction_s=observed,
                no_magnet_mean=baseline_mean,
                relative_activity_change_pct=round(100*(observed-baseline_mean)/baseline_mean, 1)
                if baseline_mean else None,
                metric_is_bead_flux=False))
        if redistribution:
            write_csv(output/"relative_to_baseline.csv", redistribution,
                      list(redistribution[0]))
    fig, ax = plt.subplots(figsize=(12, 5), constrained_layout=True)
    x = np.arange(12)
    width = 0.8/max(len(trials), 1)
    for j, trial in enumerate(trials):
        values = [next(float(row["integrated_motion_fraction_s"]) for row in corridors
                       if row["trial"] == trial["trial"] and row["segment"] == f"C{i}")
                  for i in range(1, 13)]
        ax.bar(x-0.4+width*(j+0.5), values, width,
               label=trial.get("display_name", trial["trial"]))
    ax.set_xticks(x, [f"C{i}" for i in range(1, 13)])
    ax.set_ylabel("Integrated visible motion fraction × seconds")
    ax.set_title("Corridor activity across trials (relative activity, not bead flux)")
    ax.legend(fontsize=7)
    fig.savefig(output/"corridor_comparison.png", dpi=180)
    plt.close(fig)

    lines = ["# Magneto-Grid trial report", "",
        "All times assume the videos were captured at a uniform 120 frames/s.",
        "Integrated motion and visible activity are relative video measures, not ball flux.",
        "Retained counts are image-circle candidates; touching balls and reflections",
        "have not been validated on a labeled clogged trial.", "",
        "| Trial | Magnet | Loaded | Network settled | Retained candidates | Outlet quiet tail | Trial complete | Derived outlet |",
        "| --- | --- | ---: | --- | ---: | ---: | --- | ---: |"]
    for row in trials:
        loaded = f"~{row['loaded_balls']}" if row["loaded_balls"] is not None and not row["loaded_balls_verified"] else str(row["loaded_balls"] or "unknown")
        outlet = f"~{row['outlet_derived_estimate']}" if row["outlet_derived_estimate"] is not None else "unknown"
        lines.append(f"| {row.get('display_name', row['trial'])} | {row['magnet_used']} | {loaded} | "
                     f"{row['end_settled']} | {row['retained_candidates']} | "
                     f"{row['outlet_quiet_tail_s']} s | {row['trial_complete_in_video']} | {outlet} |")
    lines += ["", "![Corridor activity comparison](corridor_comparison.png)",
        "", "## What these recordings support", "",
        "- `trials.csv` holds trial-level metadata, end-state flags, and derived estimates.",
        "- `corridors.csv` holds each corridor's onset, last activity, active duration, peak, and integrated motion.",
        "- `baseline_variation.csv` describes repeatability across no-magnet trials, when available.",
        "- `relative_to_baseline.csv` compares future magnet trials with baseline activity when available.",
        "- Each trial folder contains the review video, heatmap, frame-level data, and end-state images.",
        "", "## Limits", "",
        "The experimenter corrected all existing 12-corridor trials to 160 loaded balls, 25 degrees and 3 seconds of feeding on 2026-11-22.",
        "An exact N_out still needs a retained-ball detector validated with labeled clogged trials.",
        "A still ending frame and an aligned, still preflow reference are required for retained-ball analysis.",
        "A derived outlet estimate also requires confirmation that the feeder emptied and at least 0.2 seconds",
        "of visible outlet inactivity before recording ends; otherwise only the conditional",
        "after-drain estimate is stored in trials.csv.",
        "The detector does not prove that a bead outside the camera view has returned to the hopper.",
        "Activity comparisons across unverified magnet states are exploratory.",
        ""]
    if len(baseline_stats) >= 3 and len(baseline) >= 3:
        ranked = sorted(baseline_stats, key=lambda row: row["coefficient_of_variation"])
        lines += ["## Exploratory baseline comparison", "",
            f"Across {len(baseline)} no-magnet clips, {ranked[-1]['segment']} had the highest "
            f"relative variation in integrated visible motion "
            f"({100*ranked[-1]['coefficient_of_variation']:.1f}%), while "
            f"{ranked[0]['segment']} had the lowest "
            f"({100*ranked[0]['coefficient_of_variation']:.1f}%).",
            "This suggests which corridors to inspect in further controlled runs; it does not establish a difference in bead flux.",
            ""]
    (output/"report.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"Reports: {output}")


def main():
    parser = argparse.ArgumentParser(description="Process 120 fps Magneto-Grid recordings")
    parser.add_argument("videos", type=Path, nargs="+", help="MP4 files or folders")
    parser.add_argument("--output", type=Path, default=ROOT.parent/"results"/"video"/"processed_trials")
    parser.add_argument("--loaded", type=int, help="Known starting ball count for all supplied videos")
    parser.add_argument("--loaded-verified", action="store_true",
                        help="Use only when the starting batch was actually counted")
    args = parser.parse_args()
    if args.loaded is not None and args.loaded < 0:
        parser.error("--loaded must be nonnegative")
    if args.loaded_verified and args.loaded is None:
        parser.error("--loaded-verified requires an exact --loaded count")
    run(videos_from(args.videos), args.output, args.loaded, args.loaded_verified)


if __name__ == "__main__":
    main()
