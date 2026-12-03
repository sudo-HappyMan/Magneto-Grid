# Video analysis

`process_trials.py` is the batch entry point for 120 fps OnePlus recordings. It registers the printed plate in each clip, measures activity by corridor, and saves CSV tables and a review video. I keep the original video so the automated result can be checked against it.

From this folder:

```powershell
python -m pip install -r requirements.txt
python process_trials.py "..\results\captures\my_trial.mp4" --loaded 160 --loaded-verified
```

Use `--loaded-verified` only for a counted batch. Results go to `../results/video/processed_trials` unless `--output` is set. Detection details and limitations are in [notes.md](notes.md). `run.md` has more command examples.
Note that surface glare by the acrylic top cover can cause detection inaccuracies.

*Acrylic cover's surface glare has yet to read the calibration notes. :)*
