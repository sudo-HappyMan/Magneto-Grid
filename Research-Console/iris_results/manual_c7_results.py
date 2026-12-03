"""Integrate six source-CSV-only C7 runs with the logged crossing pilot.

These runs have no linked video or end-frame audit. They are kept separate from
the control-logged trial and retained-group counts throughout the results pack.
"""
from __future__ import annotations

import csv
import hashlib
from collections import Counter
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import permutation_test

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "source_tables" / "manually_supervised_6_trials.csv"
PILOT = HERE / "c7_rerouting_pilot.csv"
FIELDS = ["frame", "capture_s", "segment", "track_id", "x_px", "y_px", "event"]


def _manual_runs() -> list[dict]:
    with SOURCE.open(encoding="utf-8-sig", newline="") as stream:
        lines = list(csv.reader(stream))
    starts = [i for i, row in enumerate(lines)
              if row and row[0].startswith("Manually Supervised Trial ")]
    if len(starts) != 6:
        raise ValueError(f"Expected six labeled trial blocks, found {len(starts)}")
    runs = []
    for number, (start, end) in enumerate(zip(starts, starts[1:] + [len(lines)]), 1):
        if lines[start][0] != f"Manually Supervised Trial {number}" or lines[start + 1] != FIELDS:
            raise ValueError(f"Unexpected label or header for manual trial {number}")
        events = [dict(zip(FIELDS, row)) for row in lines[start + 2:end] if any(row)]
        if not events or any(len(row) != len(FIELDS) or not row["frame"].isdigit() for row in events):
            raise ValueError(f"Malformed crossing block for manual trial {number}")
        counts = Counter(row["segment"] for row in events)
        if not counts["C1"] or not counts["C7"]:
            raise ValueError(f"Manual trial {number} lacks a C1 or C7 crossing")
        target = HERE / "manual_c7_trials" / f"trial_{number:02d}" / "crossings.csv"
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(events)
        digest = hashlib.sha256(target.read_bytes()).hexdigest()
        runs.append({"trial_id": f"manual_C7_{number:02d}", "counts": counts,
                     "crossings_csv": str(target.resolve()), "sha256": digest,
                     "event_rows": len(events),
                     "last_capture_s": max(float(row["capture_s"]) for row in events)})
    return runs


def integrate_manual_c7(summary: dict, readme_lines: list[str]) -> None:
    """Write derived CSV/figure and add a clearly qualified result to the pack."""
    manual = _manual_runs()
    with PILOT.open(encoding="utf-8", newline="") as stream:
        prior = list(csv.DictReader(stream))
    baseline = [row for row in prior if row["group"] == "No magnet"]
    old_magnet = [row for row in prior if row["group"].startswith("C7 magnet")]
    if len(baseline) != 10 or len(old_magnet) != 10:
        raise ValueError("Logged C7 pilot cohort has changed; review comparison before rebuilding")

    output = []
    for row in prior:
        output.append({"trial_id": row["trial_id"], "condition": "No magnet" if row["group"] == "No magnet" else "C7 magnet",
                       "provenance": "control_log_and_video", "ending": row["group"],
                       "C1_crossings": int(row["C1_crossings"]), "C7_crossings": int(row["C7_crossings"]),
                       "C1_plus_C7_crossings": int(row["C1_plus_C7_crossings"]),
                       "C1_share": float(row["C1_share"]), "loaded_balls": 160,
                       "tilt_deg": 25, "feed_duration_s": 3,
                       "crossings_csv": row["source_crossings_csv"]})
    for run in manual:
        c = run["counts"]
        output.append({"trial_id": run["trial_id"], "condition": "C7 magnet",
                       "provenance": "experimenter_supplied_crossings_csv_only", "ending": "not supplied",
                       "C1_crossings": c["C1"], "C7_crossings": c["C7"],
                       "C1_plus_C7_crossings": c["C1"] + c["C7"],
                       "C1_share": c["C1"] / (c["C1"] + c["C7"]),
                       "loaded_balls": 160, "tilt_deg": 25, "feed_duration_s": 3,
                       "crossings_csv": run["crossings_csv"]})
    combined_file = HERE / "c7_crossing_comparison_26_trials.csv"
    with combined_file.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(output[0]))
        writer.writeheader()
        writer.writerows(output)

    b = np.array([float(row["C1_share"]) for row in output if row["condition"] == "No magnet"])
    old = np.array([float(row["C1_share"]) for row in output if row["condition"] == "C7 magnet"
                    and row["provenance"] == "control_log_and_video"])
    new = np.array([float(row["C1_share"]) for row in output if row["provenance"] == "experimenter_supplied_crossings_csv_only"])
    m = np.concatenate((old, new))
    effect = float(m.mean() - b.mean())
    test = permutation_test((m, b), lambda x, y: float(np.mean(x) - np.mean(y)),
                            alternative="two-sided", n_resamples=200000, random_state=0)
    rng = np.random.default_rng(20261123)
    bootstrap = np.array([rng.choice(m, len(m), replace=True).mean() -
                          rng.choice(b, len(b), replace=True).mean() for _ in range(50000)])
    ci = np.quantile(bootstrap, [0.025, 0.975])
    settled_old = np.array([float(row["C1_share"]) for row in old_magnet
                            if row["group"] != "C7 magnet, incomplete"])
    sensitivity_mean = float(np.concatenate((settled_old, new)).mean())

    fig, ax = plt.subplots(figsize=(9.3, 5.2), constrained_layout=True)
    groups = [("No magnet\nlogged", b, "#426e8b"),
              ("C7 magnet\nlogged", old, "#b88742"),
              ("C7 magnet\nCSV only", new, "#d36742")]
    for x, (label, values, color) in enumerate(groups):
        offsets = np.linspace(-0.17, 0.17, len(values))
        ax.scatter(x + offsets, values * 100, s=62, color=color, edgecolors="white", linewidths=.8, zorder=3)
        ax.hlines(values.mean() * 100, x - .25, x + .25, color="#202c34", linewidth=2.3)
        ax.text(x, min(79, values.max()*100 + 4), f"mean {values.mean()*100:.1f}%\nn={len(values)}",
                ha="center", va="bottom", fontsize=10, fontweight="bold")
    ax.set_xticks(range(3), [g[0] for g in groups])
    ax.set_ylim(25, 85)
    ax.set_ylabel("C1 / (C1 + C7) crossing events (%)")
    ax.set_title("C7 magnet: 16 trials show no measured C1 routing shift")
    ax.text(.01, .02, f"Combined C7 vs no magnet: {effect*100:+.1f} percentage points; two-sided permutation p={test.pvalue:.3f}",
            transform=ax.transAxes, fontsize=9, color="#33434c")
    ax.grid(axis="y", alpha=.22)
    fig.savefig(HERE / "12_c7_crossing_comparison.png", dpi=190)
    plt.close(fig)

    result = {
        "measure": "Mean trial-level C1 / (C1 + C7) crossing-event share",
        "no_magnet_n": len(b), "logged_c7_n": len(old), "manual_c7_n": len(new),
        "total_c7_n": len(m), "no_magnet_mean": float(b.mean()),
        "logged_c7_mean": float(old.mean()), "manual_c7_mean": float(new.mean()),
        "combined_c7_mean": float(m.mean()), "difference_percentage_points": effect * 100,
        "permutation_p_two_sided": float(test.pvalue),
        "bootstrap_95ci_difference_percentage_points": [float(v * 100) for v in ci],
        "sensitivity_excluding_two_logged_incomplete_c7_mean": sensitivity_mean,
        "new_trial_c1_shares": [float(v) for v in new],
        "source_note": "Six experimenter-supplied crossing tables have no linked MP4, control log or end-frame label. The supplied settings (160 beads, 25 degrees, 3-second feed, C7 magnet) are reported by the experimenter and cannot be independently checked from this CSV.",
        "interpretation": "The added crossings do not show a reproducible increase in C1 share when the C7 magnet is on. The confidence interval includes increases and decreases. This does not prove zero effect or rule out brief rerouting during a clog.",
        "csv_file": combined_file.name,
        "figure_file": "12_c7_crossing_comparison.png",
    }
    summary["c7_crossing_comparison"] = result
    summary["full_grid"]["additional_c7_crossing_only_trials"] = len(new)
    summary["full_grid"]["c7_and_baseline_crossing_comparison_trials"] = len(output)
    summary["figures"].append({"file": result["figure_file"],
                               "title": "C7 routing comparison · 26 crossing tables",
                               "caption": "Each dot is one trial. Six C7 trials have CSV data only; their video endings cannot be assessed."})
    summary["hypotheses"].append({"id": "C7 routing", "question": "Does the C7 magnet increase the fraction entering C1?",
                                  "null": "Mean C1 crossing share is the same with and without the C7 magnet",
                                  "alternative": "Mean C1 crossing share differs",
                                  "test": "Two-sided trial-level permutation test, 16 C7 versus 10 no-magnet trials",
                                  "status": f"No detected shift: {m.mean()*100:.1f}% versus {b.mean()*100:.1f}%; p={test.pvalue:.3f}. CSV-only trial provenance and crossing coverage limit interpretation."})
    summary["limitations"].append("Six manually supervised C7 runs are supplied as crossings CSV only, with no source MP4 or end-frame classification. They contribute to routing-event comparison, not retention or video-audit counts.")
    summary["limitations"].append("C1+C7 crossing-event totals differ from the 160-ball input in both cohorts, so C1 share is a ratio of recorded events, not a verified whole-batch route fraction.")
    readme_lines.extend(["", "## Added C7 crossing comparison", "",
        f"Six experimenter-supplied C7 crossing tables were added, yielding {len(m)} C7 magnet and {len(b)} no-magnet trials for the C1/(C1+C7) comparison. The six runs have no linked videos, logs or end-frame labels, so they do not change the 41 control-logged trial total or any retained-group count.",
        f"Mean trial-level C1 share: {b.mean()*100:.1f}% without magnet, {m.mean()*100:.1f}% with C7 magnet. Difference {effect*100:+.1f} percentage points; exploratory two-sided permutation p={test.pvalue:.3f}; bootstrap 95% interval {ci[0]*100:+.1f} to {ci[1]*100:+.1f} points. This does not demonstrate C7 rerouting. Excluding the two previously logged C7 recordings with incomplete end frames leaves a C7 mean of {sensitivity_mean*100:.1f}%; the interpretation is unchanged.",
        "See `c7_crossing_comparison_26_trials.csv` for each trial, `12_c7_crossing_comparison.png` for the chart, and `manual_c7_trials/trial_*/crossings.csv` for the six split source blocks. The unchanged source is `source_tables/manually_supervised_6_trials.csv`.",
        "The supplied CSV alone cannot establish whether a clog formed, when it formed, exact retained count, or field strength. C1+C7 event totals are not consistently 160, so the plotted ratio describes recorded events rather than a verified whole-batch split.", ""])
