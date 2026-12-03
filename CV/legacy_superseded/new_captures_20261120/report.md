# Magneto-Grid trial report

All times assume the videos were captured at a uniform 120 frames/s.
Integrated motion and visible activity are relative video measures, not ball flux.
Retained counts are image-component candidates; touching balls and reflections
have not been validated on a labeled clogged trial.

| Trial | Magnet | Loaded | Network settled | Retained candidates | Outlet quiet tail | Trial complete | Derived outlet |
| --- | --- | ---: | --- | ---: | ---: | --- | ---: |
| VID_20261120_171707_01 | True | ~120 | True | 12 | 0.242 s | True | ~108 |

![Corridor activity comparison](corridor_comparison.png)

## What these recordings support

- `trials.csv` holds trial-level metadata, end-state flags, and derived estimates.
- `corridors.csv` holds each corridor's onset, last activity, active duration, peak, and integrated motion.
- `baseline_variation.csv` describes repeatability across no-magnet trials, when available.
- `relative_to_baseline.csv` compares future magnet trials with baseline activity when available.
- Each trial folder contains the review video, heatmap, frame-level data, and end-state images.

## Limits

The filename's `~Nbeads` value is approximate. An exact N_out needs an exactly counted
loaded batch and a retained-ball detector validated with labeled clogged trials.
A still ending frame and an empty opening frame are required for retained-ball analysis.
A derived outlet estimate is reported only when the outlet has at least 0.2 seconds
of visible inactivity before the recording ends; otherwise only the conditional
after-drain estimate is stored in trials.csv.
The detector does not prove that a bead outside the camera view has returned to the hopper.
These baseline recordings end before a 0.2-second quiet outlet tail; their activity comparisons are preliminary.
