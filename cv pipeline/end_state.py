# I check a window at the end. The last frame can look very convincing by itself.
"""Estimate beads left in the network after a filmed trial has settled.

This is a reference-difference estimate. Touching beads and reflections need
validation against labeled blocked trials before use as exact bead counts.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import cv2
import numpy as np

from analyze import assign, geometry, network_extent_mask


def ending_frames(video: Path, count: int = 24) -> list[np.ndarray]:
    cap = cv2.VideoCapture(str(video))
    if not cap.isOpened():
        raise ValueError(f"Cannot open {video}")
    total = round(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    cap.set(cv2.CAP_PROP_POS_FRAMES, max(0, total - count))
    frames = []
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        frames.append(frame)
    cap.release()
    if len(frames) < 8:
        raise ValueError(f"Too few ending frames in {video}")
    return frames


def starting_frames(video: Path, count: int = 12) -> list[np.ndarray]:
    cap = cv2.VideoCapture(str(video))
    if not cap.isOpened():
        raise ValueError(f"Cannot open {video}")
    frames = []
    for _ in range(count):
        ok, frame = cap.read()
        if not ok:
            break
        frames.append(frame)
    cap.release()
    if len(frames) < 8:
        raise ValueError(f"Too few starting frames in {video}")
    return frames


def preflow_reference(video: Path, config: dict) -> tuple[np.ndarray, dict]:
    """Choose a still, empty-network view after any programmed tilt.

    The feeder is closed while the automated rig tilts. An opening frame can
    show a different plate perspective, so compare early still windows with
    the final plate and take the first aligned one. The search stops before
    the later part of the trial, where a clog might already be present.
    """
    cap = cv2.VideoCapture(str(video))
    if not cap.isOpened():
        raise ValueError(f"Cannot open {video}")
    total = round(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    target = ending_image(ending_frames(video))
    mask = network_mask(target.shape, config)
    fallback = ending_image(starting_frames(video))
    window = 16
    step = max(24, total // 36)
    limit = max(0, min(round(total * 0.35), total - window))
    try:
        for start in range(0, limit + 1, step):
            cap.set(cv2.CAP_PROP_POS_FRAMES, start)
            frames = []
            for _ in range(window):
                ok, frame = cap.read()
                if not ok:
                    break
                frames.append(frame)
            if len(frames) < 8 or window_motion_fraction(frames, mask) >= 0.008:
                continue
            candidate = ending_image(frames)
            try:
                _, score, _ = align_reference(candidate, target, mask)
            except ValueError:
                continue
            if score >= 0.985:
                return candidate, {"start_frame": start, "alignment_score": round(score, 5),
                                   "selection": "still_preflow_aligned"}
    finally:
        cap.release()
    return fallback, {"start_frame": 0, "alignment_score": None,
                      "selection": "opening_fallback"}


def ending_image(frames: list[np.ndarray]) -> np.ndarray:
    return np.median(np.stack(frames), axis=0).astype(np.uint8)


def window_motion_fraction(frames: list[np.ndarray], mask: np.ndarray) -> float:
    first = ending_image(frames[:len(frames)//2])
    second = ending_image(frames[len(frames)//2:])
    movement = cv2.absdiff(cv2.cvtColor(first, cv2.COLOR_BGR2GRAY),
                           cv2.cvtColor(second, cv2.COLOR_BGR2GRAY))
    return float(np.mean(movement[mask > 0] > 18))


def network_mask(shape, config: dict) -> np.ndarray:
    mask = np.zeros(shape[:2], np.uint8)
    segments = geometry(config)
    for name, (a, b) in segments.items():
        if name in ("INLET", "OUTLET"):
            continue
        cv2.line(mask, tuple(np.rint(a).astype(int)), tuple(np.rint(b).astype(int)),
                 255, 34)
    for name, (a, b) in segments.items():
        if name in ("INLET", "OUTLET"):
            continue
        cv2.circle(mask, tuple(np.rint(a).astype(int)), 20, 255, -1)
        cv2.circle(mask, tuple(np.rint(b).astype(int)), 20, 255, -1)
    return cv2.bitwise_and(mask, network_extent_mask(shape, segments))


def align_reference(reference: np.ndarray, target: np.ndarray, mask: np.ndarray):
    reference_gray = cv2.cvtColor(reference, cv2.COLOR_BGR2GRAY)
    target_gray = cv2.cvtColor(target, cv2.COLOR_BGR2GRAY)
    # Match the solid bits of the plate. The beads have enough to do already.
    registration_mask = cv2.dilate(mask, np.ones((71, 71), np.uint8))
    warp = np.eye(2, 3, dtype=np.float32)
    try:
        score, warp = cv2.findTransformECC(
            cv2.GaussianBlur(target_gray, (5, 5), 0),
            cv2.GaussianBlur(reference_gray, (5, 5), 0),
            warp, cv2.MOTION_EUCLIDEAN,
            (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 120, 1e-6),
            registration_mask)
    except cv2.error as exc:
        raise ValueError("Empty-reference alignment failed; check camera position") from exc
    aligned = cv2.warpAffine(reference, warp, (target.shape[1], target.shape[0]),
                             flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)
    return aligned, float(score), warp.tolist()


def circle_candidates(target: np.ndarray, changed: np.ndarray, segments: dict) -> list[dict]:
    """Resolve individual circular highlights inside changed bead clusters.

    Dense steel beads often merge into one foreground component. Hough circles
    are only accepted where the opening-to-ending difference also changed,
    avoiding unchanged screws and printed details.
    """
    if not np.any(changed):
        return []
    gray = cv2.GaussianBlur(cv2.cvtColor(target, cv2.COLOR_BGR2GRAY), (3, 3), 0)
    grouped = cv2.dilate(changed, np.ones((13, 13), np.uint8))
    count, _, stats, _ = cv2.connectedComponentsWithStats(grouped)
    found = []
    for idx in range(1, count):
        x, y, width, height, area = map(int, stats[idx])
        if area < 100:
            continue
        x0, y0 = max(0, x - 9), max(0, y - 9)
        x1, y1 = min(gray.shape[1], x + width + 9), min(gray.shape[0], y + height + 9)
        roi = gray[y0:y1, x0:x1]
        if min(roi.shape) < 12:
            continue
        # Steel beads in a dense clog partly hide one another. The stricter
        # Hough threshold missed visible beads at the cluster boundary.
        circles = cv2.HoughCircles(roi, cv2.HOUGH_GRADIENT, 1, 7,
                                   param1=80, param2=6, minRadius=3, maxRadius=8)
        if circles is None:
            continue
        for cx, cy, radius in circles[0]:
            px, py = round(float(cx) + x0), round(float(cy) + y0)
            r = round(float(radius))
            if not (0 <= px < gray.shape[1] and 0 <= py < gray.shape[0]):
                continue
            local = changed[max(0, py-5):py+6, max(0, px-5):px+6]
            if local.size == 0 or np.count_nonzero(local) < 13:
                continue
            located = assign(np.array((px, py), dtype=np.float32), segments, 28)
            if not located:
                continue
            if any((px-old["x_px"])**2 + (py-old["y_px"])**2 < 42 for old in found):
                continue
            found.append({"x_px": px, "y_px": py, "radius_px": r,
                          "segment": located[0]})
    return found


def analyze_end(video: Path, reference_path: Path | None, config: dict, output: Path,
                loaded_estimate: int | None = None, loaded_verified: bool = False) -> dict:
    output.mkdir(parents=True, exist_ok=True)
    frames = ending_frames(video)
    target = ending_image(frames)
    mask = network_mask(target.shape, config)
    opening = None if reference_path else starting_frames(video)
    reference = (cv2.imread(str(reference_path)) if reference_path
                 else ending_image(opening))
    if reference is None or reference.shape != target.shape:
        raise ValueError("Empty reference must match video dimensions")
    opening_motion = window_motion_fraction(opening, mask) if opening else None
    aligned, score, transform = align_reference(reference, target, mask)
    gray = cv2.cvtColor(target, cv2.COLOR_BGR2GRAY)
    reference_gray = cv2.cvtColor(aligned, cv2.COLOR_BGR2GRAY)
    diff = cv2.absdiff(gray, reference_gray)
    diff = cv2.GaussianBlur(diff, (3, 3), 0)
    _, changed = cv2.threshold(diff, 30, 255, cv2.THRESH_BINARY)
    changed = cv2.bitwise_and(changed, mask)
    changed = cv2.morphologyEx(changed, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    count, labels, stats, centers = cv2.connectedComponentsWithStats(changed)
    candidates = []
    overlay = target.copy()
    cv2.addWeighted(overlay, 0.7, cv2.cvtColor(mask, cv2.COLOR_GRAY2BGR), 0.3, 0, overlay)
    segments = {name: pair for name, pair in geometry(config).items()
                if name not in ("INLET", "OUTLET")}
    for i in range(1, count):
        x, y, width, height, area = map(int, stats[i])
        if not (12 <= area <= 500 and 5 <= width <= 45 and 5 <= height <= 45):
            continue
        cx, cy = map(float, centers[i])
        located = assign(np.array((cx, cy), dtype=np.float32), segments, 24)
        segment = located[0] if located else "JUNCTION"
        candidates.append(dict(x_px=round(cx, 1), y_px=round(cy, 1),
                               area_px=area, width_px=width, height_px=height,
                               segment=segment))
        cv2.circle(overlay, (round(cx), round(cy)), 8, (0, 0, 255), 1)
    circles = circle_candidates(target, changed, segments)
    circle_overlay = target.copy()
    for bead in circles:
        cv2.circle(circle_overlay, (bead["x_px"], bead["y_px"]),
                   bead["radius_px"] + 2, (0, 0, 255), 1, cv2.LINE_AA)
    cv2.imwrite(str(output/"end_circle_candidates.png"), circle_overlay)
    # Compare the two halves of the ending window; a moving bead invalidates
    # the final retained count even if the final single frame looks clear.
    moving_fraction = window_motion_fraction(frames, mask)
    cv2.imwrite(str(output/"end_reference_aligned.png"), aligned)
    cv2.imwrite(str(output/"end_frame_median.png"), target)
    cv2.imwrite(str(output/"end_difference.png"), changed)
    cv2.imwrite(str(output/"end_candidates.png"), overlay)
    settled = moving_fraction < 0.008
    # ECC's global score falls when a large *real* bead cluster covers the
    # corridor mask, even if the plate itself is correctly registered.
    valid_reference = (opening_motion is None or opening_motion < 0.008) and score >= 0.90
    # Touching balls can show up as one blob, and one ball can split into two.
    # Keep the candidate count so I can check it against the recording.
    retained_candidates = len(circles) if settled and valid_reference else None
    component_candidates = len(candidates) if settled and valid_reference else None
    by_corridor = {f"C{i}": 0 for i in range(1, 13)}
    by_corridor["JUNCTION"] = 0
    if retained_candidates is not None:
        for candidate in circles:
            by_corridor[candidate["segment"]] += 1
    conditional_outlet = (loaded_estimate - retained_candidates
                       if loaded_estimate is not None and retained_candidates is not None
                       else None)
    result = dict(video=str(video), empty_reference=str(reference_path) if reference_path else "start_of_same_video",
                  end_window_frames=len(frames), settled=settled,
                  initial_reference_still=(opening_motion < 0.008 if opening_motion is not None else None),
                  initial_motion_fraction=(round(opening_motion, 5) if opening_motion is not None else None),
                  valid_reference=valid_reference,
                  ending_motion_fraction=round(moving_fraction, 5),
                  reference_alignment_score=round(score, 5),
                  reference_alignment_transform=transform,
                  retained_candidate_count=retained_candidates,
                  retained_component_count=component_candidates,
                  retained_circle_candidate_count=retained_candidates,
                  retained_by_corridor=by_corridor if retained_candidates is not None else None,
                  retained_candidates=circles,
                  retained_components=candidates,
                  loaded_balls=loaded_estimate, loaded_balls_verified=loaded_verified,
                  outlet_balls_if_all_nonretained_exit=conditional_outlet,
                  outlet_balls_if_all_nonretained_exit_is_exact=False,
                  count_quality=("unvalidated_reference_difference_circles"
                                 if retained_candidates is not None else
                                 "incomplete_or_unaligned_reference"))
    (output/"end_state.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result


def main():
    parser = argparse.ArgumentParser(description="Analyze retained beads at the end of a fixed-camera trial")
    parser.add_argument("video", type=Path)
    parser.add_argument("--reference", type=Path,
                        help="Optional empty-track image; otherwise use starting frames of this video")
    parser.add_argument("--config", type=Path, default=Path(__file__).with_name("portrait_120fps.json"))
    parser.add_argument("--output", type=Path)
    parser.add_argument("--loaded", type=int)
    parser.add_argument("--loaded-verified", action="store_true")
    args = parser.parse_args()
    config = json.loads(args.config.read_text(encoding="utf-8"))
    result = analyze_end(args.video, args.reference, config,
                         args.output or (Path(__file__).resolve().parents[1] / "results" / "video")/args.video.stem,
                         args.loaded, args.loaded_verified)
    print(json.dumps({key: result[key] for key in ("settled", "ending_motion_fraction",
          "reference_alignment_score", "retained_candidate_count",
          "outlet_balls_if_all_nonretained_exit")}, indent=2))


if __name__ == "__main__":
    main()
