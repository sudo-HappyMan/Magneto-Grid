# Magneto-Grid Video Analysis Notes

## Processing complete trials automatically

For OnePlus recordings (portrait or landscape), use `process_trials.py`. It automatically detects and aligns the yellow baseplate in each video, so slight shifts in camera framing won't break it. You can pass it one or more MP4 files, or just point it to a whole folder:

```powershell
python process_trials.py 'C:\path\to\trial.mp4'
python process_trials.py 'C:\path\to\videos' --loaded 160 --loaded-verified
```

Use the `--loaded-verified` flag whenever the batch was actually counted. Some of the older filenames still have old bead counts in them, but for the 12-corridor experiment, I standardized every trial on 2026-11-22 to **160 beads, a 25° tilt, and 3 seconds of feeding**. The original logged numbers are still saved under the `pre_correction_*` fields just in case.

The script figures out whether the video is portrait or landscape from its resolution, locks onto the plate in the first frame, builds an empty-track reference from the first 12 frames, checks that everything has settled at the end, and then processes all the corridors. Just make sure the camera stays fixed relative to the chassis. Also, try to record at least **0.1 seconds** of the empty track before releasing the beads, and at least **0.2 seconds** after the last bead leaves the outlet. (Note: the opening check can catch motion, but it can't prove a stationary bead wasn't already sitting there at the start.)

Everything gets saved to `../results/video/processed_trials`, which includes `report.md`, `trials.csv`, `corridors.csv`, `baseline_variation.csv`, and `corridor_comparison.png`. Whenever you add a new video, it updates those combined tables using all the trials already in that folder. If a filename has `magnet_C5` in it, the script logs that metadata and generates `relative_to_baseline.csv` to compare its visible activity against the no-magnet baseline. Keep in mind that this percentage only compares motion—it is **not** an actual measurement of bead flux. Each trial also gets its own subfolder with a review video, heatmap, frame metrics, ending image, retained-candidate overlays, and `end_state.json`.

The three earlier no-magnet clips give us an initial repeatability baseline. Their batch counts were updated to 160 beads, but none of them have that required 0.2-second quiet tail at the end. Because of that, the reports show clear network endings, but hold off on giving a completed-trial outlet estimate.

The end-state detector compares the last 24 frames against the empty start of the same video. It looks for ball-sized circles in the changed regions (even in dense clogs) and also logs merged connected components for comparison. Since we haven't checked its candidate counts against hand-labeled ground truth yet, treat the retained and outlet numbers as rough estimates for now. Also, remember that `N_in = N_out + N_retained` is just a total count balance for a full run—it doesn't tell you the bead flux through a specific corridor over time.

## Eight recordings from 19–20 November 2026

I renamed these original MP4 files based on their visible end states (you can check `renamed_videos_20261120.csv` to see the original-to-new name mapping). All of these were also corrected to 160 balls per trial. Only the `17:17 C8` and `18:05 C7` clips have matching magnet control logs; the magnet states for the other clips aren't verified.

To run this batch into `../results/video/20261120/` and generate the summary:

```powershell
python process_trials.py 'C:\path\to\selected\clip.mp4' --output ../results/video/20261120
python summarize_runs.py ../results/video/20261120
```

This creates `metrics.csv`, `run_summary.md`, and `clog_growth.png`. You can also view all of these saved results—including the review video, CSVs, and summary—directly on the control app's Video Analysis page.

## Single-video diagnostic analysis

This offline pipeline is set up specifically for `oneplus_cap@120fps.mp4`. It learns a static background, maps the 12-corridor layout onto the video frame, finds changed ball-sized regions, and measures how much activity is visible in each corridor, outputting a review video and CSVs.

For this specific 12-corridor run, the electromagnet was off and the batch count was retrospectively corrected to 160 balls. Those notes are saved in both the config and `summary.json`.

## How to run it

From inside the `CV` folder:

```powershell
python -m pip install -r requirements.txt
python analyze.py '..\results\captures\oneplus_cap@120fps.mp4'
```

If a ball gets stuck for most of the video, it helps to pass in a separate picture of the completely empty chassis taken from the **exact same camera position**:

```powershell
python analyze.py 'C:\path\to\trial.mp4' --background-image 'C:\path\to\empty_track.png'
```

The default geometry is stored in `oneplus_120fps.json`. Its four plate corners are aligned to this clip. If the camera moves, you'll need to update those corners. The script assumes a 120 fps capture rate (even though the MP4 plays back at ~30 fps), so real trial time is calculated as `frame number ÷ 120`. Keep the original file and camera metadata so that the slow-motion playback assumption can be verified later.

## Outputs

* `background.png`: The learned static scene (though a separate empty-track photo works better for long clogs).
* `overlay.mp4`: Review video showing corridor axes, candidate detections, and rough crossing marks.
* `frame_metrics.csv`: Per-frame, per-corridor candidate counts, foreground area, and frame-to-frame motion area.
* `activity_timeseries.csv`: 0.1-second visible activity series for all 12 corridors, plus the inlet and outlet.
* `corridor_activity_summary.csv`: First/last active bins, active duration, peak activity, and integrated activity per corridor. The default cutoff is `0.025` changed pixels per frame (you can tweak this in the JSON config).
* `per_second.csv`: One-second summaries.
* `activity_heatmap.png`: Plot of normalized visible motion per corridor.
* `crossings.csv`: **Unvalidated candidate crossings**—mainly for debugging the detector.
* `summary.json`: Timing, config, and quality flags. `measured_bead_counts` stays `null` until we have an independent labeled validation set.

`motion_fraction` measures the fraction of pixels in the middle of each corridor that change from one frame to the next (excluding the shared junctions at the ends so we don't double-count). It's a decent relative activity metric as long as the camera and lighting stay the same, but it doesn't directly equal bead flux. The detector can also accidentally split one bead into multiple objects or merge touching beads together. In fact, in this clip, the candidate outlet total is actually higher than the candidate inlet total—which breaks conservation, so we definitely shouldn't report these crossing numbers as real bead counts.

## Next steps for individual-ball counting

To actually train and validate a reliable ball counter, we need more full-trial videos from the same camera mount covering different scenarios: free-flowing runs, magnetic clogs in different corridors, dense and sparse releases, and empty-track references. We'll need to hand-label ball centers or bounding boxes in frames across different videos (including touching balls and reflections), while keeping entire videos separate between training and evaluation. Having a known loaded-bead count and a clear final view of the outlet/retained beads will give us an independent conservation check. Right now, this single clip is enough for a background model and activity analysis, but it's not enough ground truth for a supervised ball detector.

*Glare has yet to read the calibration notes. :)*
