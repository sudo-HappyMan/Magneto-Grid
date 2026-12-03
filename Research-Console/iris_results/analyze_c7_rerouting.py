"""Summarize user-confirmed C1/C7 crossings for unique logged trials."""
from __future__ import annotations

import csv
import json
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

import matplotlib.pyplot as plt
from scipy.stats import permutation_test

HERE = Path(__file__).resolve().parent


def main():
    records = json.loads((HERE / "full_grid_trials.json").read_text(encoding="utf-8"))
    unique = {r["control_log_id"]: r for r in records
              if r.get("control_log_id") and r.get("metadata_source") == "matched_control_log"}
    with (HERE / "end_frame_visual_audit.csv").open(encoding="utf-8", newline="") as stream:
        audit = {r["control_log_id"]: r for r in csv.DictReader(stream)}

    rows = []
    for trial_id, record in sorted(unique.items()):
        if record.get("magnet_used") is not False and record.get("target_corridor") != "C7":
            continue
        with (Path(record["analysis_folder"]) / "crossings.csv").open(encoding="utf-8", newline="") as stream:
            counts = Counter(r["segment"] for r in csv.DictReader(stream))
        a = audit[trial_id]
        if record.get("magnet_used") is False:
            group = "No magnet"
        elif a["settled_end_recorded"] != "True":
            group = "C7 magnet, incomplete"
        elif a["visible_multi_bead_group"] == "True":
            group = "C7 magnet, retained"
        else:
            group = "C7 magnet, clear"
        branch_count = counts["C1"] + counts["C7"]
        rows.append({"trial_id": trial_id, "group": group, "C1_crossings": counts["C1"],
                     "C7_crossings": counts["C7"], "C1_plus_C7_crossings": branch_count,
                     "C1_share": counts["C1"] / branch_count if branch_count else "",
                     "loaded_balls": record["loaded_balls"],
                     "source_crossings_csv": str(Path(record["analysis_folder"]) / "crossings.csv")})

    with (HERE / "c7_rerouting_pilot.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    groups = defaultdict(list)
    for row in rows:
        if row["C1_share"] != "":
            groups[row["group"]].append(row["C1_share"])
    shown = ["No magnet", "C7 magnet, clear", "C7 magnet, retained"]
    colors = ["#5c7793", "#8b9c67", "#d9792f"]
    fig, ax = plt.subplots(figsize=(9, 5), constrained_layout=True)
    for x, (label, color) in enumerate(zip(shown, colors)):
        values = groups[label]
        # Deterministic spacing keeps individual trials visible without implying time order.
        offsets = [((i % 5) - 2) * 0.055 for i in range(len(values))]
        ax.scatter([x + offset for offset in offsets], [v * 100 for v in values],
                   color=color, edgecolor="white", s=75, zorder=3)
        ax.plot([x - 0.25, x + 0.25], [mean(values) * 100] * 2,
                color="#1d2730", lw=2.4)
        ax.text(x, mean(values) * 100 + 3, f"Mean {mean(values)*100:.1f}% · n={len(values)}",
                ha="center", fontsize=10)
    ax.set_xticks(range(len(shown)), ["No magnet", "C7 magnet\nclear ending", "C7 magnet\nretained group"])
    ax.set_ylim(25, 100)
    ax.set_ylabel("C1 / (C1 + C7) crossings (%)")
    ax.set_title("C7 rerouting pilot: each dot is one recorded trial")
    ax.grid(axis="y", alpha=0.2)
    fig.savefig(HERE / "11_c7_rerouting_pilot.png", dpi=180)
    plt.close(fig)

    baseline, retained = groups[shown[0]], groups[shown[2]]
    result = permutation_test((baseline, retained), lambda a, b: mean(b) - mean(a),
                              alternative="two-sided", n_resamples=100000, random_state=0)
    coverage = [r for r in rows if r["C1_plus_C7_crossings"] < 80]
    report = f"""# C7 rerouting pilot from existing recordings

The project owner confirmed the corridor crossing events as accurate. One record per control log was selected from `full_grid_trials.json`, and outcomes use the manually audited end frame. C1 share is C1 crossings / (C1 + C7 crossings). Incomplete endings are preserved in the CSV but excluded from the chart comparison.

| Condition | Settled trials | Mean C1 share |
|---|---:|---:|
| No magnet | {len(groups[shown[0]])} | {mean(groups[shown[0]])*100:.1f}% |
| C7 magnet, clear ending | {len(groups[shown[1]])} | {mean(groups[shown[1]])*100:.1f}% |
| C7 magnet, retained group | {len(groups[shown[2]])} | {mean(groups[shown[2]])*100:.1f}% |

The retained-group mean exceeds the no-magnet mean by {(mean(retained)-mean(baseline))*100:.1f} percentage points. The three retained-group shares are {', '.join(f'{v*100:.1f}%' for v in retained)}. An exploratory two-sided trial-level permutation test gives p = {result.pvalue:.3f}; this does **not** establish repeatable rerouting yet.

The C1+C7 file totals range from {min(r['C1_plus_C7_crossings'] for r in rows)} to {max(r['C1_plus_C7_crossings'] for r in rows)} although 160 beads were loaded. In {len(coverage)} of {len(rows)} selected recordings, fewer than 80 crossings appear at these two lines. Accurate logged crossing events can still cover only part of a release. Before treating the shares as complete route fractions, determine whether the video window, line placement, or event definitions explain this coverage. Do not infer missing crossings as beads taking another path, since C1 and C7 are the two inlet branches.

The immediate next step is to reconcile crossing coverage with the 160-bead input, then collect more settled C7-retained trials under the same measured field and gate timing. Keep clear magnet runs as a separate condition.
"""
    (HERE / "c7_rerouting_pilot.md").write_text(report, encoding="utf-8")
    print(f"Saved {len(rows)} trials. Means: " + ", ".join(f"{k} {mean(groups[k])*100:.1f}%" for k in shown))


if __name__ == "__main__":
    main()
