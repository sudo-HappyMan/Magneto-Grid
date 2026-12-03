# Track candidates first. A reflection has never volunteered to label itself.
"""Offline bead-flow measurements from a fixed-camera Magneto-Grid video.

The detector learns a static background from frames across the clip. It reports
visible candidates and track crossings, with no claim of exact bead counts.
"""
from __future__ import annotations

import argparse
import csv
import json
from collections import defaultdict, deque
from pathlib import Path

import cv2
import matplotlib.pyplot as plt
import numpy as np
from scipy.optimize import linear_sum_assignment


EDGE_PAIRS = [(0, 2), (1, 4), (3, 6), (2, 5), (4, 7), (6, 8),
              (0, 1), (1, 3), (2, 4), (4, 6), (5, 7), (7, 8)]
EDGE_MM = 40.0
A = EDGE_MM / np.sqrt(2)
NODES = np.array([(0, 0), (-A, -A), (A, -A), (-2*A, -2*A),
                  (0, -2*A), (2*A, -2*A), (-A, -3*A), (A, -3*A),
                  (0, -4*A)], dtype=np.float32)


def geometry(config: dict) -> dict[str, tuple[np.ndarray, np.ndarray]]:
    """Map the printed SCAD network into pixels using four plate corners."""
    # Image corners: plate uphill/left edge upper, downhill/right edge upper,
    # downhill/right edge lower, uphill/left edge lower.
    world = np.float32([[34, -80], [-140, -80], [-140, 80], [34, 80]])
    image = np.float32(config["plate_corners_px"])
    matrix = cv2.getPerspectiveTransform(world, image)
    model = np.column_stack((NODES[:, 1], NODES[:, 0]))
    points = cv2.perspectiveTransform(model.reshape(-1, 1, 2), matrix).reshape(-1, 2)
    segments = {f"C{i}": (points[u], points[v]) for i, (u, v) in enumerate(EDGE_PAIRS, 1)}
    entry = cv2.perspectiveTransform(np.float32([[[34, 0]]]), matrix).reshape(2)
    exit_ = cv2.perspectiveTransform(np.float32([[[-140, 0]]]), matrix).reshape(2)
    segments["INLET"] = (entry, points[0])
    segments["OUTLET"] = (points[8], exit_)
    correction = config.get("network_registration", {}).get("affine_px")
    if correction is not None:
        affine = np.asarray(correction, dtype=np.float32)
        segments = {name: (cv2.transform(start.reshape(1, 1, 2), affine).reshape(2),
                           cv2.transform(end.reshape(1, 1, 2), affine).reshape(2))
                    for name, (start, end) in segments.items()}
    return segments


def segment_masks(shape, segments, radius_px, end_margin=0.12):
    """Measure corridor interiors, leaving shared junctions out of each mask."""
    masks = {}
    for name, (start, end) in segments.items():
        mask = np.zeros(shape, dtype=np.uint8)
        interior_start = start + (end-start)*end_margin
        interior_end = end - (end-start)*end_margin
        cv2.line(mask, tuple(np.rint(interior_start).astype(int)),
                 tuple(np.rint(interior_end).astype(int)),
                 255, 2*radius_px)
        masks[name] = mask
    return masks


def network_extent_mask(shape, segments):
    """Include only pixels from the marked inlet to the marked outlet.

    Project onto the inlet-to-outlet axis rather than assuming that uphill is
    at the top of the image. This excludes the feeder and the outlet pipe for
    either camera orientation.
    """
    inlet = segments["INLET"][0]
    outlet = segments["OUTLET"][1]
    axis = outlet - inlet
    length_sq = float(np.dot(axis, axis))
    if length_sq <= 0:
        raise ValueError("Inlet and outlet registration overlap")
    yy, xx = np.indices(shape[:2], dtype=np.float32)
    projection = ((xx - inlet[0]) * axis[0] +
                  (yy - inlet[1]) * axis[1]) / length_sq
    return np.where((projection >= 0) & (projection <= 1), 255, 0).astype(np.uint8)


def assign(point, segments, radius_px):
    best = None
    for name, (start, end) in segments.items():
        vector = end-start
        t = float(np.dot(point-start, vector) / np.dot(vector, vector))
        clipped = np.clip(t, 0, 1)
        distance = float(np.linalg.norm(point-(start+clipped*vector)))
        if -0.02 <= t <= 1.02 and distance <= radius_px:
            if best is None or distance < best[2]:
                best = (name, float(clipped), distance)
    return best


def detect(frame, background, segments, config, extent_mask=None, previous_gray=None):
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    difference = cv2.absdiff(gray, background)
    _, foreground = cv2.threshold(difference, config["difference_threshold"], 255,
                                  cv2.THRESH_BINARY)
    if extent_mask is not None:
        foreground = cv2.bitwise_and(foreground, extent_mask)
    count, _, stats, centers = cv2.connectedComponentsWithStats(foreground)
    output = defaultdict(list)
    radius = config["center_tolerance_px"]
    frame_motion = cv2.absdiff(gray, previous_gray) if previous_gray is not None else None
    motion_threshold = int(config.get("candidate_motion_threshold", 20))
    motion_min_px = int(config.get("candidate_motion_min_px", 10))
    for idx in range(1, count):
        x, y, width, height, area = map(int, stats[idx])
        if not (config["blob_area_min"] <= area <= config["blob_area_max"]
                and 3 <= width <= 28 and 3 <= height <= 28
                and 0.30 <= width/height <= 3.3):
            continue
        # Compare several frames apart: a bead moving slowly through a junction
        # may barely change in one 120 fps frame, while printed patch features
        # remain fixed over the longer interval.
        if frame_motion is not None:
            x0, y0 = max(0, x-2), max(0, y-2)
            x1, y1 = min(gray.shape[1], x+width+2), min(gray.shape[0], y+height+2)
            moving_px = np.count_nonzero(frame_motion[y0:y1, x0:x1] >= motion_threshold)
            if moving_px < motion_min_px:
                continue
        center = centers[idx].astype(np.float32)
        located = assign(center, segments, radius)
        if located:
            name, progress, distance = located
            output[name].append(dict(x=float(center[0]), y=float(center[1]),
                                     progress=progress, area=area, distance=distance,
                                     bbox=(x, y, width, height)))
    return gray, foreground, output


def add_circle_candidates(frame, gray, foreground, lagged_gray, detected, segments, config):
    """Recover individual beads that merged into one foreground component."""
    if lagged_gray is None or not config.get("split_dense_clusters", True):
        return
    # Import here so end_state can still use the geometry above. Two modules
    # trying to open the door for each other was getting us nowhere.
    from end_state import circle_candidates

    motion = cv2.absdiff(gray, lagged_gray)
    for circle in circle_candidates(frame, foreground, segments):
        x, y, radius = circle["x_px"], circle["y_px"], circle["radius_px"]
        patch = motion[max(0, y-5):y+6, max(0, x-5):x+6]
        if np.count_nonzero(patch >= config.get("candidate_motion_threshold", 20)) < config.get("candidate_motion_min_px", 10):
            continue
        located = assign(np.array((x, y), dtype=np.float32), segments,
                         config["center_tolerance_px"])
        if not located:
            continue
        name, progress, distance = located
        if any((x-item["x"])**2 + (y-item["y"])**2 <= 49
               for items in detected.values() for item in items):
            continue
        detected[name].append(dict(x=float(x), y=float(y), progress=progress,
                                   area=round(np.pi*radius*radius), distance=distance,
                                   bbox=(x-radius, y-radius, 2*radius+1, 2*radius+1)))


class Tracker:
    def __init__(self, max_step):
        self.max_step = max_step
        self.tracks = {}
        self.next_id = 1

    def update(self, frame_idx, detections):
        crossings = []
        for name, items in detections.items():
            active = [track for track in self.tracks.values()
                      if track["segment"] == name and frame_idx-track["frame"] <= 2]
            assigned_tracks = set()
            assigned_items = set()
            if active and items:
                costs = np.full((len(active), len(items)), 1e6, dtype=np.float32)
                for i, track in enumerate(active):
                    for j, item in enumerate(items):
                        distance = np.hypot(track["x"]-item["x"], track["y"]-item["y"])
                        progress_change = item["progress"]-track["progress"]
                        if distance <= self.max_step and progress_change >= -0.09:
                            costs[i, j] = distance + max(0, -progress_change)*100
                rows, cols = linear_sum_assignment(costs)
                for i, j in zip(rows, cols):
                    if costs[i, j] >= 1e6:
                        continue
                    track, item = active[i], items[j]
                    previous = track["progress"]
                    track.update(x=item["x"], y=item["y"], progress=item["progress"],
                                 frame=frame_idx, hits=track["hits"]+1)
                    item["track_id"] = track["id"]
                    assigned_tracks.add(track["id"])
                    assigned_items.add(j)
                    if (not track["counted"] and track["hits"] >= 2 and
                            0.25 <= previous < 0.5 <= item["progress"] <= 0.75):
                        track["counted"] = True
                        crossings.append((name, track["id"], item["x"], item["y"]))
            for j, item in enumerate(items):
                if j in assigned_items:
                    continue
                identifier = self.next_id
                self.next_id += 1
                self.tracks[identifier] = dict(id=identifier, segment=name,
                    x=item["x"], y=item["y"], progress=item["progress"],
                    frame=frame_idx, hits=1, counted=False)
                item["track_id"] = identifier
        self.tracks = {key: track for key, track in self.tracks.items()
                       if frame_idx-track["frame"] <= 2}
        return crossings


def annotate(frame, segments, detections, crossings, frame_idx, capture_fps):
    overlay = frame.copy()
    for name, (start, end) in segments.items():
        a, b = tuple(np.rint(start).astype(int)), tuple(np.rint(end).astype(int))
        cv2.line(overlay, a, b, (50, 220, 220), 1, cv2.LINE_AA)
        midpoint = tuple(np.rint((start+end)/2).astype(int))
        cv2.circle(overlay, midpoint, 3, (0, 100, 255), -1)
        cv2.putText(overlay, name, (midpoint[0]+5, midpoint[1]-5),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.45, (20, 20, 200), 1, cv2.LINE_AA)
    for name, items in detections.items():
        for item in items:
            center = (round(item["x"]), round(item["y"]))
            cv2.circle(overlay, center, 6, (0, 0, 255), 1, cv2.LINE_AA)
    for _, _, x, y in crossings:
        cv2.circle(overlay, (round(x), round(y)), 11, (0, 255, 0), 2, cv2.LINE_AA)
    cv2.rectangle(overlay, (8, 8), (380, 52), (12, 20, 28), -1)
    cv2.putText(overlay, f"frame {frame_idx}  capture {frame_idx/capture_fps:.3f}s",
                (15, 37), cv2.FONT_HERSHEY_SIMPLEX, 0.75, (255, 255, 255), 2, cv2.LINE_AA)
    return overlay


def analyze(video_path: Path, config: dict, output: Path, background_image: Path | None = None):
    output.mkdir(parents=True, exist_ok=True)
    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        raise ValueError(f"Could not open video: {video_path}")
    width = round(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = round(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    if [width, height] != config["video_size_px"]:
        raise ValueError("Video resolution differs from geometry configuration")
    playback_fps = float(cap.get(cv2.CAP_PROP_FPS))
    # Playback time makes the slow-motion clip look good. The capture clock
    # is the one I want on the plots.
    source_fps = float(config["capture_fps"])
    if background_image:
        background = cv2.imread(str(background_image), cv2.IMREAD_GRAYSCALE)
        if background is None or background.shape != (height, width):
            raise ValueError("Background image must match the video resolution")
        background_source = str(background_image)
    else:
        frame_count = round(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        samples = []
        for idx in np.linspace(0, frame_count-1, config["background_samples"], dtype=int):
            cap.set(cv2.CAP_PROP_POS_FRAMES, int(idx))
            ok, frame = cap.read()
            if ok:
                samples.append(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY))
        if len(samples) < 5:
            raise ValueError("Too few readable frames for background training")
        background = np.median(np.stack(samples), axis=0).astype(np.uint8)
        background_source = f"temporal_median_of_{len(samples)}_frames"
    cv2.imwrite(str(output/"background.png"), background)
    cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
    segments = geometry(config)
    extent_mask = network_extent_mask(background.shape, segments)
    masks = segment_masks(background.shape, segments, config["center_tolerance_px"],
                          config.get("mask_end_margin_fraction", 0.12))
    masks = {name: cv2.bitwise_and(mask, extent_mask) for name, mask in masks.items()}
    writer = cv2.VideoWriter(str(output/"overlay.mp4"), cv2.VideoWriter_fourcc(*"mp4v"),
                             playback_fps or 30, (width, height))
    if not writer.isOpened():
        raise ValueError("Could not create overlay video")
    tracker = Tracker(config["track_max_step_px"])
    frame_rows, event_rows = [], []
    crossing_totals = defaultdict(int)
    previous_gray = None
    motion_history = deque(maxlen=max(1, int(config.get("candidate_motion_lag_frames", 4))))
    frame_idx = 0
    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            lagged_gray = motion_history[0] if len(motion_history) == motion_history.maxlen else None
            gray, foreground, detected = detect(frame, background, segments, config,
                                                 extent_mask, lagged_gray)
            if lagged_gray is None:
                detected.clear()
            else:
                add_circle_candidates(frame, gray, foreground, lagged_gray,
                                      detected, segments, config)
            crossings = tracker.update(frame_idx, detected)
            motion = ((cv2.absdiff(gray, previous_gray) >= config["motion_threshold"])
                      if previous_gray is not None else np.zeros_like(gray, dtype=bool))
            previous_gray = gray
            motion_history.append(gray)
            for name in segments:
                mask = masks[name] > 0
                area = int(np.count_nonzero(mask))
                frame_rows.append(dict(frame=frame_idx, capture_s=f"{frame_idx/source_fps:.6f}",
                    playback_s=f"{frame_idx/playback_fps:.6f}", segment=name,
                    candidates=len(detected[name]), foreground_px=int(np.count_nonzero(foreground[mask])),
                    motion_px=int(np.count_nonzero(motion[mask])),
                    motion_fraction=round(float(np.count_nonzero(motion[mask]))/area, 5)))
            for name, track_id, x, y in crossings:
                crossing_totals[name] += 1
                event_rows.append(dict(frame=frame_idx, capture_s=f"{frame_idx/source_fps:.6f}",
                    segment=name, track_id=track_id, x_px=round(x, 1), y_px=round(y, 1),
                    event="provisional_crossing"))
            marked = annotate(frame, segments, detected, crossings, frame_idx, source_fps)
            cv2.putText(marked, "CROSSINGS UNVALIDATED", (890, 36),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 0, 180), 2, cv2.LINE_AA)
            writer.write(marked)
            frame_idx += 1
    finally:
        writer.release()
        cap.release()
    with (output/"frame_metrics.csv").open("w", newline="", encoding="utf-8") as handle:
        records = csv.DictWriter(handle, fieldnames=list(frame_rows[0]))
        records.writeheader()
        records.writerows(frame_rows)
    with (output/"crossings.csv").open("w", newline="", encoding="utf-8") as handle:
        records = csv.DictWriter(handle, fieldnames=["frame", "capture_s", "segment",
                            "track_id", "x_px", "y_px", "event"])
        records.writeheader()
        records.writerows(event_rows)
    by_second = defaultdict(list)
    for row in frame_rows:
        by_second[(int(row["frame"]//source_fps), row["segment"])].append(row)
    with (output/"per_second.csv").open("w", newline="", encoding="utf-8") as handle:
        fields = ["capture_second", "segment", "frames", "mean_candidates",
                  "peak_candidates", "mean_foreground_px", "mean_motion_px",
                  "mean_motion_fraction", "candidate_crossings_unvalidated"]
        records = csv.DictWriter(handle, fieldnames=fields)
        records.writeheader()
        for (second, name), rows in sorted(by_second.items()):
            crossings = sum(int(float(e["capture_s"])) == second and e["segment"] == name
                            for e in event_rows)
            records.writerow(dict(capture_second=second, segment=name, frames=len(rows),
                mean_candidates=round(np.mean([r["candidates"] for r in rows]), 2),
                peak_candidates=max(r["candidates"] for r in rows),
                mean_foreground_px=round(np.mean([r["foreground_px"] for r in rows]), 2),
                mean_motion_px=round(np.mean([r["motion_px"] for r in rows]), 2),
                mean_motion_fraction=round(np.mean([r["motion_fraction"] for r in rows]), 5),
                candidate_crossings_unvalidated=crossings))
    bin_s = float(config.get("time_bin_s", 0.1))
    small_bins = defaultdict(list)
    for row in frame_rows:
        key = (int(float(row["capture_s"])/bin_s), row["segment"])
        small_bins[key].append(row)
    with (output/"activity_timeseries.csv").open("w", newline="", encoding="utf-8") as handle:
        records = csv.DictWriter(handle, fieldnames=["capture_s", "segment", "frames",
            "mean_motion_fraction", "mean_candidates", "mean_foreground_px"])
        records.writeheader()
        for (idx, name), rows in sorted(small_bins.items()):
            records.writerow(dict(capture_s=round(idx*bin_s, 4), segment=name,
                frames=len(rows),
                mean_motion_fraction=round(np.mean([r["motion_fraction"] for r in rows]), 5),
                mean_candidates=round(np.mean([r["candidates"] for r in rows]), 2),
                mean_foreground_px=round(np.mean([r["foreground_px"] for r in rows]), 2)))
    activity_threshold = float(config.get("activity_threshold_fraction", 0.025))
    activity_summary = []
    for name in segments:
        bins = sorted((idx, np.mean([r["motion_fraction"] for r in rows]))
                      for (idx, segment), rows in small_bins.items() if segment == name)
        active_bins = [idx for idx, value in bins if value >= activity_threshold]
        activity_summary.append(dict(segment=name,
            first_visible_activity_s=round(active_bins[0]*bin_s, 3) if active_bins else "",
            last_visible_activity_s=round((active_bins[-1]+1)*bin_s, 3) if active_bins else "",
            active_bin_duration_s=round(len(active_bins)*bin_s, 3),
            peak_motion_fraction=round(max((value for _, value in bins), default=0), 5),
            integrated_motion_fraction_s=round(sum(value for _, value in bins)*bin_s, 5)))
    with (output/"corridor_activity_summary.csv").open("w", newline="", encoding="utf-8") as handle:
        records = csv.DictWriter(handle, fieldnames=list(activity_summary[0]))
        records.writeheader()
        records.writerows(activity_summary)
    times = sorted({idx for idx, _ in small_bins})
    matrix = np.zeros((12, len(times)), dtype=np.float32)
    for channel in range(1, 13):
        name = f"C{channel}"
        for col, idx in enumerate(times):
            rows = small_bins.get((idx, name), [])
            if rows:
                matrix[channel-1, col] = np.mean([r["motion_fraction"] for r in rows])
    fig, ax = plt.subplots(figsize=(12, 5), constrained_layout=True)
    image = ax.imshow(matrix, origin="upper", aspect="auto", interpolation="nearest",
                      extent=[0, len(times)*bin_s, 12.5, 0.5], cmap="viridis")
    ax.set_yticks(range(1, 13), [f"C{i}" for i in range(1, 13)])
    ax.set_xlabel(f"Capture time (s), assuming {source_fps:g} fps")
    ax.set_ylabel("Printed corridor")
    ax.set_title("Visible motion activity by corridor")
    fig.colorbar(image, ax=ax, label="Mean fraction of corridor pixels changing per frame")
    fig.savefig(output/"activity_heatmap.png", dpi=180)
    plt.close(fig)
    conservation_failed = crossing_totals["OUTLET"] > crossing_totals["INLET"]
    summary = dict(video=str(video_path), video_frames=frame_idx,
                   playback_fps=playback_fps, assumed_capture_fps=source_fps,
                   trial_metadata=config.get("trial_metadata", {}),
                   background_source=background_source,
                   assumed_real_duration_s=frame_idx/source_fps,
                   playback_duration_s=frame_idx/playback_fps,
                   candidate_crossings_unvalidated=dict(sorted(crossing_totals.items())),
                   measured_bead_counts=None,
                   activity_threshold_fraction=activity_threshold,
                   corridor_activity=activity_summary,
                   quality_flags=["single_video_no_ground_truth", "crossings_unvalidated",
                                  "activity_proxy_not_ball_flux"] +
                                 (["background_may_absorb_long_clogs"] if not background_image else []) +
                                 (["inlet_outlet_conservation_failed"] if conservation_failed else []),
                   interpretation="Corridor motion fraction is an activity proxy. Candidate detections and crossings are unvalidated; dense/occluded balls can merge or be missed. Do not use these as exact bead counts.",
                   config=config)
    (output/"summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


def main():
    parser = argparse.ArgumentParser(description="Analyze a fixed-camera Magneto-Grid slow-motion video")
    parser.add_argument("video", type=Path)
    parser.add_argument("--config", type=Path, default=Path(__file__).with_name("oneplus_120fps.json"))
    parser.add_argument("--output", type=Path)
    parser.add_argument("--background-image", type=Path,
                        help="Empty-track frame at the same camera position; recommended for clog trials")
    args = parser.parse_args()
    config = json.loads(args.config.read_text(encoding="utf-8"))
    destination = args.output or (Path(__file__).resolve().parents[1] / "results" / "video")/args.video.stem
    summary = analyze(args.video, config, destination, args.background_image)
    print(f"Analyzed {summary['video_frames']} frames; outputs: {destination}")
    print("Unvalidated crossing candidates:", summary["candidate_crossings_unvalidated"])
    print("Quality flags:", ", ".join(summary["quality_flags"]))


if __name__ == "__main__":
    main()
