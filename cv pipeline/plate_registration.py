"""Locate the yellow printed plate in portrait or landscape phone captures."""
from __future__ import annotations

# The plate gets its own coordinates. The camera has other plans :)
import cv2
import numpy as np
from scipy.optimize import linear_sum_assignment


def locate_plate(frame: np.ndarray) -> dict:
    """Return an axis-aligned plate box and a simple image-based quality score.

    The feeder is a much narrower yellow strip, so requiring broad yellow
    coverage along both axes excludes it. This is registration, not ball
    detection; callers should still inspect the saved geometry overlay.
    """
    height, width = frame.shape[:2]
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    yellow = cv2.inRange(hsv, np.array([15, 60, 75]), np.array([46, 255, 255]))
    yellow = cv2.morphologyEx(yellow, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    column = np.count_nonzero(yellow, axis=0)
    row = np.count_nonzero(yellow, axis=1)
    xs = np.flatnonzero(column > max(45, 0.55 * column.max()))
    ys = np.flatnonzero(row > max(45, 0.55 * row.max()))
    if len(xs) < width * 0.35 or len(ys) < height * 0.35:
        raise ValueError("Could not locate a broad yellow network plate")
    x0, x1 = int(xs[0]), int(xs[-1])
    y0, y1 = int(ys[0]), int(ys[-1])
    # Leave a few pixels around the yellow face for the dark rim.
    x0, x1 = max(0, x0 - 4), min(width - 1, x1 + 4)
    y0, y1 = max(0, y0 - 4), min(height - 1, y1 + 4)
    ratio = (x1 - x0 + 1) / (y1 - y0 + 1)
    if not 0.78 <= ratio <= 1.23:
        raise ValueError(f"Yellow region is not plate-shaped (aspect {ratio:.2f})")
    occupancy = float(np.mean(yellow[y0:y1+1, x0:x1+1] > 0))
    if occupancy < 0.30:
        raise ValueError("Yellow plate mask has too little coverage")
    return {"box": [x0, y0, x1, y1], "yellow_occupancy": round(occupancy, 3)}


def corners_for(frame: np.ndarray) -> tuple[list[list[int]], dict]:
    found = locate_plate(frame)
    x0, y0, x1, y1 = found["box"]
    height, width = frame.shape[:2]
    if height > width:  # Feeder at the bottom, network flows upward.
        corners = [[x0, y1], [x0, y0], [x1, y0], [x1, y1]]
    else:  # Feeder at the left, network flows rightward.
        corners = [[x0, y0], [x1, y0], [x1, y1], [x0, y1]]
    return corners, found


def register_network_markers(frame: np.ndarray, config: dict) -> dict:
    """Refine the channel map using the twelve dark floor-patch markers.

    Plate-box registration alone can shift the channel centerlines by tens of
    pixels when the chassis is rotated or the feeder changes its silhouette.
    Return an identity fallback when all twelve markers cannot be matched.
    """
    from analyze import geometry

    x0, y0, x1, y1 = config["plate_registration"]["box"]
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    plate = np.zeros(gray.shape, np.uint8)
    plate[y0:y1+1, x0:x1+1] = 255
    observed = None
    threshold_used = None
    best_partial = None
    for threshold in (90, 85, 95, 80, 100):
        dark = cv2.bitwise_and(cv2.inRange(gray, 0, threshold), plate)
        count, _, stats, centers = cv2.connectedComponentsWithStats(dark)
        points = []
        for idx in range(1, count):
            x, y, width, height, area = map(int, stats[idx])
            if (45 <= width <= 85 and 45 <= height <= 85 and area >= 500
                    and x0+40 < x < x1-40 and y0+40 < y < y1-40):
                points.append(centers[idx])
        if len(points) == 12:
            observed = np.asarray(points, np.float32)
            threshold_used = threshold
            break
        if 10 <= len(points) <= 11 and (best_partial is None or len(points) > len(best_partial[0])):
            best_partial = (points, threshold)
    if observed is None:
        if best_partial is None:
            return {"status": "fallback_plate_only", "dark_marker_count": len(points)}
        observed = np.asarray(best_partial[0], np.float32)
        threshold_used = best_partial[1]

    segments = geometry(config)
    best = None
    for position in (0.35, 0.65):
        predicted = np.asarray([start + position*(end-start)
                                for name, (start, end) in segments.items()
                                if name.startswith("C")], np.float32)
        offset = observed.mean(axis=0) - predicted.mean(axis=0)
        costs = np.linalg.norm(predicted[:, None, :] + offset - observed[None, :, :], axis=2)
        rows, columns = linear_sum_assignment(costs)
        target = observed[columns]
        affine, inliers = cv2.estimateAffine2D(
            predicted[rows], target, method=cv2.RANSAC, ransacReprojThreshold=12)
        if affine is None or inliers is None:
            continue
        fitted = cv2.transform(predicted[rows].reshape(-1, 1, 2), affine).reshape(-1, 2)
        errors = np.linalg.norm(fitted - target, axis=1)
        inlier_count = int(np.count_nonzero(inliers))
        score = (inlier_count, -float(np.median(errors)))
        if best is None or score > best[0]:
            best = (score, affine, position, errors)
    # If the markers disagree, the rough plate fit gets another shift. :)
    if best is None or best[0][0] < max(9, len(observed)-1) or np.median(best[3]) > 12:
        return {"status": "fallback_plate_only", "dark_marker_count": len(observed),
                "reason": "marker_fit_failed"}
    _, affine, position, errors = best
    return {"status": "aligned_to_floor_markers", "dark_marker_count": len(observed),
            "threshold": threshold_used, "marker_position_fraction": position,
            "median_marker_error_px": round(float(np.median(errors)), 2),
            "affine_px": affine.tolist()}
