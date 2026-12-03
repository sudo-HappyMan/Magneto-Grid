# Magneto-Grid recorded-video analysis

## Process complete trials automatically

Use `process_trials.py` for OnePlus recordings in portrait or landscape. It
registers the yellow baseplate separately in each recording, so modest changes
in framing are handled automatically. Pass one or more MP4 paths, or a folder:

```powershell
python process_trials.py 'C:\path\to\trial.mp4'
python process_trials.py 'C:\path\to\videos' --loaded 160 --loaded-verified
```

Use `--loaded-verified` when the batch was counted. Historical filenames may
contain old counts; for the 12-corridor experiment, the experimenter corrected
every trial to exactly 160 beads, 25° tilt, and 3 seconds of feeding on
2026-11-22. The original logged values remain in `pre_correction_*` fields.
The program chooses the portrait or landscape geometry from video resolution,
registers the plate in the opening frame,
builds an empty-track reference from the first 12 frames, checks that the
network is settled at the end, and processes all corridors. Keep the camera
fixed relative to the chassis. Record at least 0.1 second with the network
empty **before release**, then at least 0.2 second after the last visible
outlet motion. The opening-reference check detects motion but cannot prove
that a stationary bead was absent at the start.

The output folder `results/processed_trials` contains `report.md`,
`trials.csv`, `corridors.csv`, `baseline_variation.csv`, and
`corridor_comparison.png`. Adding a new video updates the combined tables using
all previously processed trials in that folder. When a filename includes
`magnet_C5`, the report records that metadata and
creates `relative_to_baseline.csv` to compare its visible activity with the
no-magnet baseline. That percentage is a motion comparison, **not** measured
bead flux. Each trial gets a folder with the review video,
heatmap, frame metrics, ending image, retained-candidate overlays, and
`end_state.json`. The three earlier supplied no-magnet clips form an initial
repeatability baseline. Their batch count was corrected to 160 beads, but none has the required
0.2-second quiet outlet tail.
The reports therefore show clear network endings but withhold a completed-trial
outlet estimate.

The end-state detector compares the final 24 frames with the empty beginning
of the same recording. It locates ball-sized circles in changed regions,
including dense clogs, and also reports merged connected components for
comparison. Its candidate count has not been checked against labeled ground
truth. Treat retained and derived outlet numbers as provisional until a
clog is hand-labeled. The identity `N_in = N_out + N_retained`
is a count balance for a complete run. It does not by itself give
time-resolved bead flux through a corridor.

## Eight recordings from 19–20 November 2026

The original MP4 files were renamed by visible end state. See
`renamed_videos_20261120.csv` for the original-to-new name mapping. The
experimenter corrected the batch count to exactly 160 balls in each trial. Only the 17:17 C8 and 18:05
C7 clips have matching magnet control logs; other magnet states are
unverified. Run the set into `results/iris_20261120/` and then prepare the
research summary:

```powershell
python process_trials.py 'C:\path\to\selected\clip.mp4' --output results/iris_20261120
python iris_summary.py results/iris_20261120
```

`iris_metrics.csv`, `iris_summary.md`, and `clog_growth.png` summarize these
recordings. The control app's Video Analysis page lists saved results and opens
their review video, CSV data, and research summary.

## Single-video diagnostic analysis

This offline pipeline is configured for `oneplus_cap@120fps.mp4`. It learns a static background, maps the printed 12-corridor topology onto the frame, detects changed ball-sized regions, and measures visible activity in each corridor. The output includes a review video and CSV files.

Trial notes supplied by the experimenter: the electromagnet was off; the batch count was retrospectively corrected to exactly 160 balls for this 12-corridor run. These notes are stored in the configuration and `summary.json`.

## Run

From this `CV` folder:

```powershell
python -m pip install -r requirements.txt
python analyze.py '..\Data\captures\oneplus_cap@120fps.mp4'
```

For a trial with a ball that remains stuck for much of the recording, supply a frame of the completely empty chassis taken from the **same fixed camera position**:

```powershell
python analyze.py 'C:\path\to\trial.mp4' --background-image 'C:\path\to\empty_track.png'
```

The default geometry is in `oneplus_120fps.json`. Its four plate corners were aligned to this clip, and corridor numbers follow `magneto_grid_v2.scad`. Update the corners when the camera moves. The file assumes the stated 120 capture frames/s; the MP4 itself plays at about 30 frames/s. Real trial time is computed as frame number ÷ 120, assuming uniform slow-motion playback. Keep the original file and camera metadata to verify that assumption.

## Outputs

- `background.png`: learned static scene. A separate empty-track frame is preferable for long clogs.
- `overlay.mp4`: visual review with corridor axes, candidate detections, and provisional crossing marks.
- `frame_metrics.csv`: per-frame, per-corridor candidate count, foreground area, and frame-to-frame motion area.
- `activity_timeseries.csv`: 0.1-second visible activity series for all 12 corridors, inlet, and outlet.
- `corridor_activity_summary.csv`: first and last active bins, visible active duration, peak activity, and integrated activity for each corridor. The default activity cutoff is `0.025` changed pixels per frame and is adjustable in the JSON configuration.
- `per_second.csv`: one-second summaries.
- `activity_heatmap.png`: scientific plot of normalized visible motion per corridor.
- `crossings.csv`: **unvalidated candidate crossings** for detector debugging.
- `summary.json`: timing, configuration, and quality flags. `measured_bead_counts` remains null until an independent labeled validation set exists.

`motion_fraction` is the fraction of the middle section of each corridor's pixels that change from one video frame to the next. The shared junction ends are excluded to reduce double assignment. It is a relative activity measure under the same camera/lighting setup. It does not directly equal bead flux. Candidate detections can split a bead into multiple objects or merge touching beads. This clip's candidate outlet total exceeds its candidate inlet total, so the crossing numbers fail conservation and must not be reported as bead counts.

## To train and validate individual-ball counting

Collect more original full-trial videos with the same camera mount: no-block flow, magnetic clogs at several corridors, dense and sparse releases, and empty-track reference. Label ball centers or boxes in selected frames from different videos, including touching balls and reflections. Keep entire videos separate between training and evaluation. A known loaded-bead count and a final view of the outlet/retained beads provide an independent conservation check. The current clip alone supports a background model and activity analysis, but does not provide labeled ground truth for a trustworthy supervised ball detector.
