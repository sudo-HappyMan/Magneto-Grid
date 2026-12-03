# Files to keep for each new 12-corridor trial

The app already writes the raw MP4, control log, and analysis files. Preserve these four files for each new run:

1. The **original MP4** under the selected `slow-mo captures/automated_trials` recording folder (or its later `organized_trials` location). This is the evidence from which every count can be checked.
2. `magneto_grid/control_app/trial_logs/<trial-id>.json`: magnet target and command times, batch size, tilt, and feed settings.
3. `magneto_grid/cv/results/processed_trials/<trial-folder>/crossings.csv`: one crossing event per row, with `frame,capture_s,segment,track_id,x_px,y_px,event`. For C7 rerouting, filter `segment` to **C1** and **C7** and count rows for each.
4. `magneto_grid/cv/results/processed_trials/<trial-folder>/trial_record.json`: ties the recording to its control log, magnet target, and analysis folder. Keep `end_state.json` beside it for the CV end-state estimate.

For a defended retained-group outcome, inspect the ending frame and add one row to `magneto_grid/iris_results/end_frame_visual_audit.csv`. The CV end-state label alone is not the audited outcome used in the current comparison.

`next_run_data_template.csv` is a **one-row-per-trial summary template**. The app does not fill it automatically. Record whether all 160 beads left the feeder and crossed the two inlet-branch counting lines within the video. If the C1+C7 total is below `160 - feeder_remaining_after_run`, explain the difference before reporting a whole-batch route fraction.

For the next C7 comparison, collect both **no-magnet** and **magnet-on-C7** runs at the same verified setup. Keep magnet-on runs with a clear ending separate from runs with a visible retained group. The current combined baseline/C7 per-trial table is `c7_rerouting_pilot.csv`. After the new audit rows are added, run `python magneto_grid/iris_results/build_results.py`, then `python magneto_grid/iris_results/analyze_c7_rerouting.py` to regenerate it.

The older `corridor_report.csv` and `activity_timeseries.csv` files are optional context for whole-network motion. The primary quantitative rerouting evidence here is `crossings.csv` plus the outcome and control metadata. Historical raw filenames may contain pre-correction count text; the corrected 160-bead value and original value are both preserved in JSON provenance fields.
