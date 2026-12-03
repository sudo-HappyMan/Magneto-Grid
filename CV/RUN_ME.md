# Run the CV pipeline by itself

From this folder:

```powershell
python -m pip install -r requirements.txt
python process_trials.py "..\Data\captures\organized_trials\your_trial.mp4" --loaded 160 --loaded-verified
```

The file path can also be a folder of MP4s. `results/processed_trials/` holds the per-trial CSVs, review videos, and end-state checks. The research console uses these same scripts and results through a relative path, so it does not require a second CV copy.

Read `README.md` for the detection method and its limits. In particular, visible activity is not automatically a bead count.
