"""Rebuild the IRIS evidence pack from the proposal appendix and CV results."""
from __future__ import annotations

import csv
import json
import shutil
import math
from collections import Counter, defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy import stats
from PIL import Image
from manual_c7_results import integrate_manual_c7

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
CV_RESULTS = PROJECT.parent / "CV" / "results"
VISUALS = PROJECT.parent / "Data" / "visual-references"

VISUAL_EVIDENCE = [
    {"file": "BaselineFlow.mp4", "kind": "video", "stage": "Y-junction", "title": "Baseline flow through both branches", "caption": "Beads leave the hopper and travel through both open branches; the network clears by the end of the clip."},
    {"file": "Gaate3Blocked2.mp4", "kind": "video", "stage": "Y-junction", "title": "Gate 3 queue and diversion", "caption": "A queue remains in the gated branch while beads continue through the open branch. The clip visually demonstrates storage and diversion."},
    {"file": "Gate3BlockOpen.mp4", "kind": "video", "stage": "Y-junction", "title": "Gate 3 queue release", "caption": "The previously stored queue drains after the gate is opened."},
    {"file": "BaselineFlowSplit.png", "kind": "image", "stage": "Y-junction", "title": "Baseline split still", "caption": "Both branches carry visible beads during an open-network run."},
    {"file": "Gate3BlockedFlow.png", "kind": "image", "stage": "Y-junction", "title": "Gate 3 blocked-flow still", "caption": "A dense queue is visible on one branch while the other branch carries flow."},
    {"file": "clog(2).jpeg", "kind": "image", "stage": "12-corridor", "title": "Upper-corridor accumulation · overview", "caption": "A dense retained group is visible in an upper corridor of the 12-corridor chassis."},
    {"file": "clog1.jpeg", "kind": "image", "stage": "12-corridor", "title": "Upper-corridor accumulation · close-up", "caption": "Close view of the same type of dense multi-row accumulation near a junction."},
    {"file": "stable_arch.jpeg", "kind": "image", "stage": "12-corridor", "title": "Outlet-junction accumulation · close-up", "caption": "Beads form a V-shaped retained group immediately upstream of the outlet throat."},
    {"file": "stable_arch1.jpeg", "kind": "image", "stage": "12-corridor", "title": "Outlet-junction accumulation · overview", "caption": "A similar outlet-junction group is visible with the downstream return channel in view."},
    {"file": "stable_arch2.jpeg", "kind": "image", "stage": "12-corridor", "title": "Side-corridor retained group", "caption": "Beads remain along a side corridor and around a bend; this is a distinct retention location from the outlet throat."},
    {"file": "stable_arch3.jpeg", "kind": "image", "stage": "12-corridor", "title": "Small junction accumulation", "caption": "A small group of beads sits beside a central junction and corridor patch."},
    {"file": "stable_arch4.jpeg", "kind": "image", "stage": "12-corridor", "title": "Side-corridor accumulation · overview", "caption": "A wider view of a retained group along a side corridor."},
]

PROCESSED_TRIAL_CLIPS = [
    ("20261120_214125_b423", "No magnet: clear", "The network clears without the electromagnet."),
    ("20261121_010057_885c", "C9 magnet: clear", "The magnet is on at C9, but no group remains at the settled ending."),
    ("20261121_003644_0b0e", "C6 magnet: retained", "A visible multi-bead group remains at the settled ending."),
    ("20261120_231756_4f07", "C8 magnet: retained", "A visible multi-bead group remains at the settled ending."),
    ("20261120_230138_58de", "C7 magnet: clear", "The magnet is on at C7, but the network clears."),
]


def read_csv(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def save_figure(name: str) -> None:
    plt.tight_layout()
    plt.savefig(HERE / name, dpi=190, bbox_inches="tight")
    plt.close()


def build() -> dict:
    unit = json.loads((HERE / "unit_cell_trials.json").read_text(encoding="utf-8"))
    assert len(unit) == 85
    baseline = [r for r in unit if r["condition"] == "baseline"]
    gates = {n: [r for r in unit if r["condition"] == f"gate_{n}"] for n in (1, 2, 3)}
    assert len(baseline) == 25 and all(len(rows) == 20 for rows in gates.values())
    shares = np.array([r["branch_a"] / r["total_recovered"] for r in baseline])
    mean_share = float(shares.mean())
    ci_share = stats.t.interval(.95, len(shares) - 1, loc=mean_share, scale=stats.sem(shares))
    split_test = stats.ttest_1samp(shares, .5)
    gated = [r for n in (1, 2, 3) for r in gates[n]]
    x = np.array([r["gate_distance_mm"] for r in gated], dtype=float)
    y = np.array([r["stored_queue_a"] for r in gated], dtype=float)
    slope = float(x @ y / (x @ x))
    slope_se = float(np.sqrt(np.sum((y - slope * x) ** 2) / (len(x) - 1) / (x @ x)))
    slope_ci = stats.t.interval(.95, len(x) - 1, loc=slope, scale=slope_se)
    centered_r2 = float(1 - np.sum((y - slope*x)**2) / np.sum((y-y.mean())**2))

    plt.figure(figsize=(8, 4.3))
    plt.scatter(range(1, 26), shares * 100, color="#157e95", s=40, label="Individual trials")
    plt.axhline(50, color="#8b929b", ls="--", label="Equal split")
    plt.axhline(mean_share*100, color="#cc5a30", label=f"Measured mean {mean_share*100:.1f}%")
    plt.fill_between([0, 26], ci_share[0]*100, ci_share[1]*100, color="#cc5a30", alpha=.13,
                     label="95% CI of mean")
    plt.xlim(0, 26); plt.ylim(45, 61)
    plt.xlabel("Baseline trial"); plt.ylabel("Branch A share of recovered balls (%)")
    plt.title("Y-junction baseline split · 25 trials")
    plt.legend(fontsize=8, ncol=2); plt.grid(alpha=.18)
    save_figure("01_unit_baseline_split.png")

    conditions = [baseline] + [gates[n] for n in (1, 2, 3)]
    labels = ["No pin", "Gate 1\n12 mm", "Gate 2\n34 mm", "Gate 3\n42 mm"]
    branch_b = [np.mean([r["branch_b"] for r in rr]) for rr in conditions]
    branch_sd = [np.std([r["branch_b"] for r in rr], ddof=1) for rr in conditions]
    stored = [np.mean([r["stored_queue_a"] for r in rr]) for rr in conditions]
    stored_sd = [np.std([r["stored_queue_a"] for r in rr], ddof=1) for rr in conditions]
    fig, ax = plt.subplots(figsize=(8, 4.5))
    xpos = np.arange(4)
    ax.bar(xpos-.17, branch_b, .34, yerr=branch_sd, capsize=4, color="#157e95", label="Branch B diverted")
    ax.bar(xpos+.17, stored, .34, yerr=stored_sd, capsize=4, color="#d88339", label="Stored in A")
    ax.set_xticks(xpos, labels); ax.set_ylabel("Balls per trial · mean ± SD")
    ax.set_title("Blocking Branch A redirects later arrivals to Branch B")
    ax.legend(); ax.grid(axis="y", alpha=.18); ax.set_axisbelow(True)
    save_figure("02_unit_redistribution.png")

    fig, ax = plt.subplots(figsize=(8, 4.5))
    colors = {1: "#157e95", 2: "#9a69b3", 3: "#d88339"}
    for n in (1, 2, 3):
        rr = gates[n]
        ax.scatter([rr[0]["gate_distance_mm"]]*len(rr), [r["stored_queue_a"] for r in rr],
                   color=colors[n], alpha=.42, s=33, label=f"Gate {n} · 20 trials")
    xx = np.linspace(0, 45, 100)
    ax.plot(xx, slope*xx, color="#263744", lw=2,
            label=f"Fit: {slope:.3f} balls/mm · centred R²={centered_r2:.3f}")
    ax.set(xlim=(0, 46), ylim=(0, 56), xlabel="Pin distance from junction (mm)",
           ylabel="Balls stored in Branch A", title="Queue size increases with available corridor length")
    ax.legend(fontsize=8); ax.grid(alpha=.18)
    save_figure("03_unit_queue_scaling.png")

    records = []
    for root in (CV_RESULTS / "processed_trials", CV_RESULTS / "iris_20261120"):
        for path in root.glob("*/trial_record.json"):
            record = json.loads(path.read_text(encoding="utf-8"))
            record["analysis_folder"] = str(path.parent.resolve())
            record["review_video"] = str((path.parent / "overlay_browser.mp4").resolve())
            records.append(record)
    # Three earlier analysis folders were removed after their records were audited.
    # Keep their archived records and crossing tables in the judges pack for a stable 41-run cohort.
    archive = HERE / "IRIS_JUDGES_PACK" / "04_Data" / "full_grid_trial_index.json"
    if archive.is_file():
        current_ids = {r.get("control_log_id") for r in records}
        for old in json.loads(archive.read_text(encoding="utf-8")):
            if old.get("control_log_id") and old["control_log_id"] not in current_ids:
                records.append(old)
    records.sort(key=lambda r: (r.get("display_name") or r["trial"]))
    (HERE / "full_grid_trials.json").write_text(json.dumps(records, indent=2) + "\n", encoding="utf-8")
    logged = [r for r in records if r.get("control_log_id") and r.get("metadata_source") == "matched_control_log"]
    # The same clip may be processed more than once; count each control log once.
    by_log = {r["control_log_id"]: r for r in logged}
    logged = sorted(by_log.values(), key=lambda r: r["control_log_id"])
    baseline_grid = [r for r in logged if r.get("magnet_used") is False]
    magnet_grid = [r for r in logged if r.get("magnet_used") is True]
    audit_rows = read_csv(HERE / "end_frame_visual_audit.csv")
    audit_by_log = {row["control_log_id"]: row for row in audit_rows}
    if set(audit_by_log) != set(by_log):
        raise ValueError("End-frame audit does not match current unique control logs; review new trials before rebuilding")

    clips = []
    clip_dir = HERE / "processed_trial_clips"
    clip_dir.mkdir(exist_ok=True)
    for index, (trial_id, title, caption) in enumerate(PROCESSED_TRIAL_CLIPS, 1):
        record = by_log[trial_id]
        source = Path(record["review_video"])
        if not source.is_file():
            raise FileNotFoundError(f"Processed review video missing: {source}")
        target = clip_dir / f"{index:02d}_{trial_id}.mp4"
        shutil.copy2(source, target)
        clips.append({"trial_id": trial_id, "file": f"processed_trial_clips/{target.name}",
                      "title": title, "caption": caption, "stage": "12-corridor processed trial"})

    def crossing_count(trial_id: str, corridor: str) -> int:
        path = Path(by_log[trial_id]["analysis_folder"]) / "crossings.csv"
        if not path.is_file():
            path = HERE / "IRIS_JUDGES_PACK" / "04_Data" / "raw_trial_records" / trial_id / "crossings.csv"
        if not path.is_file():
            raise FileNotFoundError(f"Crossing data missing for {trial_id}")
        return sum(row["segment"] == corridor for row in read_csv(path))

    c9_id = "20261121_010057_885c"
    baseline_c9_counts = [crossing_count(r["control_log_id"], "C9") for r in baseline_grid]
    baseline_c1_counts = [crossing_count(r["control_log_id"], "C1") for r in baseline_grid]
    baseline_c7_counts = [crossing_count(r["control_log_id"], "C7") for r in baseline_grid]
    c9_count = crossing_count(c9_id, "C9")
    c9_status = audit_by_log[c9_id]
    if c9_status["settled_end_recorded"] != "True" or c9_status["visible_multi_bead_group"] != "False":
        raise ValueError("C9 clear-case audit changed; review interpretation")

    fig, ax = plt.subplots(figsize=(8, 4.5))
    trial_numbers = np.arange(1, len(baseline_grid) + 1)
    for corridor, values, color in (("C9", baseline_c9_counts, "#d88339"),
                                    ("C1", baseline_c1_counts, "#157e95"),
                                    ("C7", baseline_c7_counts, "#764b91")):
        ax.plot(trial_numbers, values, marker="o", linewidth=1.5, color=color, label=f"{corridor} no magnet")
    ax.axhline(c9_count, color="#d88339", linestyle="--", alpha=.8,
               label=f"C9 magnet-on clear trial: {c9_count}")
    ax.set(xlabel="No-magnet trial (time order)", ylabel="Recorded crossing events",
           title="C9 carries less traffic than C1 and C7 in every baseline run",
           xticks=trial_numbers)
    ax.grid(alpha=.18); ax.legend(fontsize=8, ncol=2)
    save_figure("14_c9_traffic_context.png")

    def audit_status(row: dict) -> str:
        if row["settled_end_recorded"] != "True":
            return "incomplete ending"
        return "visible group" if row["visible_multi_bead_group"] == "True" else "clear"

    def outcome(r: dict) -> str:
        if not r.get("end_settled") or r.get("retained_candidates") is None:
            return "unassessable"
        return "retained candidates" if r["retained_candidates"] > 0 else "clear"

    cohorts = {"No magnet": baseline_grid}
    for corridor in ("C3", "C6", "C7", "C8"):
        cohorts[f"Magnet {corridor}"] = [r for r in magnet_grid if r.get("target_corridor") == corridor]
    cohorts["Other magnet"] = [r for r in magnet_grid if r.get("target_corridor") not in ("C3", "C6", "C7", "C8")]
    categories = ["clear", "retained candidates", "unassessable"]
    palette = {"clear": "#3e9b8d", "retained candidates": "#cf7640", "unassessable": "#8793a0"}
    fig, ax = plt.subplots(figsize=(9, 4.6))
    left = np.zeros(len(cohorts))
    for cat in categories:
        values = np.array([sum(outcome(r) == cat for r in rr) for rr in cohorts.values()])
        ax.barh(list(cohorts), values, left=left, color=palette[cat], label=cat)
        for i, value in enumerate(values):
            if value: ax.text(left[i]+value/2, i, str(value), ha="center", va="center", color="white", weight="bold")
        left += values
    ax.invert_yaxis(); ax.set_xlabel("Logged trial recordings")
    ax.set_title("12-corridor end-state classifications · exploratory CV")
    ax.legend(loc="lower right", fontsize=8); ax.grid(axis="x", alpha=.18); ax.set_axisbelow(True)
    save_figure("04_grid_outcomes.png")

    c7 = [r for r in magnet_grid if r.get("target_corridor") == "C7"]
    fig, ax = plt.subplots(figsize=(9, 4.5))
    for i, r in enumerate(c7):
        count = r.get("retained_candidates")
        if outcome(r) == "unassessable":
            ax.bar(i, 1, color=palette["unassessable"])
            ax.text(i, 2, "?", ha="center", color="#555")
        else:
            ax.bar(i, count, color=palette[outcome(r)])
            ax.text(i, max(count, 0)+1.2, str(count), ha="center", fontsize=8)
    ax.set_xticks(range(len(c7)), [str(i) for i in range(1, len(c7)+1)])
    ax.set(xlabel="C7 magnet trial in control-log order", ylabel="Retained-circle candidates",
           title="Same target corridor, different observed endings · 10 C7 trials")
    ax.grid(axis="y", alpha=.18); ax.set_axisbelow(True)
    save_figure("05_c7_variability.png")

    audit_cohorts = {"No magnet": baseline_grid}
    for corridor in ("C3", "C6", "C7", "C8"):
        audit_cohorts[f"Magnet {corridor}"] = [r for r in magnet_grid if r.get("target_corridor") == corridor]
    audit_cohorts["Other magnet"] = [r for r in magnet_grid if r.get("target_corridor") not in ("C3", "C6", "C7", "C8")]
    audit_categories = ["clear", "visible group", "incomplete ending"]
    audit_palette = {"clear": "#3e9b8d", "visible group": "#cf7640", "incomplete ending": "#8793a0"}
    fig, ax = plt.subplots(figsize=(9.8, 4.8))
    left = np.zeros(len(audit_cohorts))
    for category in audit_categories:
        values = np.array([sum(audit_status(audit_by_log[r["control_log_id"]]) == category for r in rows)
                           for rows in audit_cohorts.values()])
        ax.barh(list(audit_cohorts), values, left=left, color=audit_palette[category], label=category)
        for i, value in enumerate(values):
            if value:
                ax.text(left[i] + value/2, i, str(value), ha="center", va="center", color="white", weight="bold")
        left += values
    ax.invert_yaxis(); ax.set_xlabel("Unique control-logged recordings")
    ax.set_title("Last-frame visual audit · 41 full-grid recordings")
    ax.legend(loc="lower right", fontsize=8); ax.grid(axis="x", alpha=.18); ax.set_axisbelow(True)
    save_figure("07_grid_visual_audit.png")

    dense_targets = ("C3", "C6", "C7", "C8")
    dense_counts = [sum(row["dense_group_at_least_20_visible"] == "True" and row["target"] == target
                        for row in audit_rows) for target in dense_targets]
    fig, ax = plt.subplots(figsize=(8.7, 4.4))
    bars = ax.bar(dense_targets, dense_counts, color=["#dda955", "#d6793a", "#db9350", "#dda955"], width=.62)
    ax.bar_label(bars, padding=5, fontsize=13, fontweight="bold")
    ax.set(ylim=(0, 6.2), ylabel="Settled recordings with ≥20 visibly distinct beads",
           xlabel="Magnet target corridor", title="Dense retained groups appeared in 11 settled magnet recordings")
    ax.grid(axis="y", alpha=.18); ax.set_axisbelow(True)
    save_figure("09_dense_group_lower_bound.png")

    examples = [("20261121_003210_0d10", "C7: CV marked 1 candidate\nVisual audit: no bead group"),
                ("20261120_231756_4f07", "C8: CV marked 0 candidates\nVisual audit: bead group visible")]
    if all((Path(by_log[log_id]["analysis_folder"]) / "end_circle_candidates.png").is_file()
           for log_id, _ in examples):
        fig, axes = plt.subplots(1, 2, figsize=(9.5, 4.8))
        for ax, (log_id, title) in zip(axes, examples):
            record = by_log[log_id]
            frame = Path(record["analysis_folder"]) / "end_circle_candidates.png"
            x0, y0, x1, y1 = record["plate_box_px"]
            with Image.open(frame) as im:
                ax.imshow(im.crop((x0, y0, x1, y1)))
            ax.set_title(title, fontsize=11); ax.axis("off")
        fig.suptitle("Why automated retained counts require a visual check", fontsize=14)
        save_figure("08_cv_audit_examples.png")

    corridor_rows = read_csv(CV_RESULTS / "processed_trials" / "corridors.csv")
    corridor_by_trial = defaultdict(dict)
    for row in corridor_rows:
        corridor_by_trial[row["trial"]][row["segment"]] = row
    grid_heat = []
    for cohort in (baseline_grid, [r for r in c7 if outcome(r) != "unassessable"]):
        values = []
        for n in range(1, 13):
            segment = f"C{n}"
            samples = [float(corridor_by_trial[r["trial"]][segment]["integrated_motion_fraction_s"])
                       for r in cohort if r["trial"] in corridor_by_trial and segment in corridor_by_trial[r["trial"]]]
            values.append(float(np.mean(samples)) if samples else float("nan"))
        grid_heat.append(values)
    fig, ax = plt.subplots(figsize=(9, 2.9))
    image = ax.imshow(grid_heat, cmap="YlGnBu", aspect="auto", vmin=0)
    ax.set_xticks(range(12), [f"C{i}" for i in range(1, 13)])
    ax.set_yticks([0, 1], [f"No magnet (n={len(baseline_grid)})", f"Magnet C7 (n={sum(outcome(r) != 'unassessable' for r in c7)})"])
    ax.set_title("Mean visible motion integral by corridor · exploratory, not bead flux")
    for i in range(2):
        for j in range(12):
            ax.text(j, i, f"{grid_heat[i][j]:.2f}", ha="center", va="center", fontsize=8,
                    color="white" if grid_heat[i][j] > .22 else "#172633")
    fig.colorbar(image, ax=ax, label="Integrated motion fraction · seconds")
    save_figure("06_grid_motion_map.png")

    source_figures = {"fig1_baseline_split.png", "fig2_queue_vs_gate.png", "fig3_load_redistribution.png",
                      "fig4_sensor_states.png", "fig5_baseline_flux.png", "fig7_magnet_card.png"}
    visuals_dest = HERE / "proposal_figures"
    visuals_dest.mkdir(exist_ok=True)
    for name in source_figures:
        source = VISUALS / name
        if source.is_file(): shutil.copy2(source, visuals_dest / name)
    evidence_dest = HERE / "visual_evidence"
    evidence_dest.mkdir(exist_ok=True)
    visual_evidence = []
    for item in VISUAL_EVIDENCE:
        source = VISUALS / item["file"]
        if not source.is_file():
            continue
        shutil.copy2(source, evidence_dest / item["file"])
        visual_evidence.append({**item, "file": f"visual_evidence/{item['file']}"})
    geometry = PROJECT.parent / "CV" / "geometry_overlay.jpg"
    if geometry.is_file(): shutil.copy2(geometry, HERE / "network_corridor_map.jpg")
    data_dest = HERE / "source_tables"
    data_dest.mkdir(exist_ok=True)
    for name in ("trials.csv", "corridors.csv", "baseline_variation.csv", "relative_to_baseline.csv"):
        source = CV_RESULTS / "processed_trials" / name
        if source.is_file():
            try:
                shutil.copy2(source, data_dest / f"current_{name}")
            except PermissionError:
                if not (data_dest / f"current_{name}").is_file(): raise
    for name in ("trials.csv", "corridors.csv", "iris_metrics.csv"):
        source = CV_RESULTS / "iris_20261120" / name
        if source.is_file():
            try:
                shutil.copy2(source, data_dest / f"early_{name}")
            except PermissionError:
                if not (data_dest / f"early_{name}").is_file(): raise
    for label, trial in (("c7_clear", "20261120_222311_16ca__N160_est__magnet_C7__tilt25deg"),
                         ("c7_retained", "20261120_235943_2890__N160_est__magnet_C7__tilt25deg")):
        folder = CV_RESULTS / "processed_trials" / trial
        source = folder / "end_circle_candidates.png"
        destination = HERE / f"{label}_end_frame.png"
        if source.is_file():
            record = json.loads((folder / "trial_record.json").read_text(encoding="utf-8"))
            x0, y0, x1, y1 = record["plate_box_px"]
            with Image.open(source) as image:
                image.crop((max(0, x0-4), max(0, y0-4), min(image.width, x1+5),
                            min(image.height, y1+5))).save(destination)
        else:
            destination.unlink(missing_ok=True)

    baseline_clear = sum(audit_status(audit_by_log[r["control_log_id"]]) == "clear" for r in baseline_grid)
    magnet_clear = sum(audit_status(audit_by_log[r["control_log_id"]]) == "clear" for r in magnet_grid)
    magnet_group = sum(audit_status(audit_by_log[r["control_log_id"]]) == "visible group" for r in magnet_grid)
    magnet_incomplete = sum(audit_status(audit_by_log[r["control_log_id"]]) == "incomplete ending" for r in magnet_grid)
    retention_p = float(stats.fisher_exact([[magnet_group, magnet_clear], [0, baseline_clear]],
                                         alternative="greater").pvalue)
    retention_p_conservative = float(stats.fisher_exact(
        [[magnet_group, magnet_clear + magnet_incomplete], [0, baseline_clear]],
        alternative="greater").pvalue)
    magnet_rate = magnet_group / (magnet_group + magnet_clear)
    magnet_wilson = stats.binomtest(magnet_group, magnet_group + magnet_clear).proportion_ci(method="wilson")
    baseline_wilson = stats.binomtest(0, baseline_clear).proportion_ci(method="wilson")
    retention_difference_ci = [float(magnet_rate - math.sqrt((magnet_rate - magnet_wilson.low) ** 2 + baseline_wilson.high ** 2)),
                               float(magnet_rate + math.sqrt((magnet_wilson.high - magnet_rate) ** 2))]
    fig, ax = plt.subplots(figsize=(9.2, 5.0), constrained_layout=True)
    rates = [0.0, magnet_rate]
    lower = [0.0, magnet_rate - magnet_wilson.low]
    upper = [baseline_wilson.high, magnet_wilson.high - magnet_rate]
    bars = ax.bar([0, 1], [r * 100 for r in rates], width=.52,
                  color=["#47768a", "#d2763d"], zorder=3)
    ax.errorbar([0, 1], [r * 100 for r in rates],
                yerr=[[v * 100 for v in lower], [v * 100 for v in upper]],
                fmt="none", ecolor="#1d2930", capsize=9, linewidth=2.1, zorder=4)
    for bar, whisker, label in zip(bars, upper, [f"0/{baseline_clear}", f"{magnet_group}/{magnet_group+magnet_clear}"]):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + whisker*100 + 3, label,
                ha="center", va="bottom", fontsize=20, fontweight="bold")
    ax.set_xticks([0, 1], ["No magnet", "Magnet on\n(all targets)"])
    ax.set_ylim(0, 88)
    ax.set_ylabel("Settled trials with a visible bead group (%)")
    ax.set_title("Visible retention in the 12-corridor network")
    ax.grid(axis="y", alpha=.18)
    ax.set_axisbelow(True)
    save_figure("13_grid_retention_effect.png")
    c6_audited = [audit_status(audit_by_log[r["control_log_id"]]) for r in magnet_grid if r.get("target_corridor") == "C6"]
    c7_audited = [audit_status(audit_by_log[r["control_log_id"]]) for r in magnet_grid if r.get("target_corridor") == "C7"]
    c6_group, c6_clear = c6_audited.count("visible group"), c6_audited.count("clear")
    c7_group, c7_clear = c7_audited.count("visible group"), c7_audited.count("clear")
    c6_c7_p = float(stats.fisher_exact([[c6_group, c6_clear], [c7_group, c7_clear]],
                                          alternative="two-sided").pvalue)
    hypotheses = [
        {"id": "H0", "question": "Is the Y-junction split exactly 50/50?", "null": "Mean Branch A share = 50%",
         "alternative": "Mean Branch A share ≠ 50%", "test": "Two-sided one-sample t-test, n=25",
         "status": "Reject equality; measured mean 54.1% (95% CI 53.5–54.8%)."},
        {"id": "H7", "question": "Does queue storage scale with blockage distance?",
         "null": "The proportional fit is adequate (for the lack-of-fit check)",
         "alternative": "The proportional fit has detectable lack of fit",
         "test": "Through-origin slope and lack-of-fit check, three gate positions",
         "status": "Observed slope 1.090 balls/mm; centred R² 0.974. Lack-of-fit p=0.40 does not reject proportionality; it does not prove an exact law."},
        {"id": "Full grid", "question": "Does energizing the magnet increase visible retention?",
         "null": "Retention probability with magnet ≤ no-magnet probability",
         "alternative": "Retention probability with magnet > no-magnet probability",
         "test": "Exploratory one-sided Fisher exact comparison of visually audited settled endings",
         "status": f"Visible groups: {magnet_group}/{magnet_group+magnet_clear} magnet versus 0/{baseline_clear} no magnet (p={retention_p:.4f}). Association only: target and trial order were not randomized."},
        {"id": "H1/H2", "question": "Does field strength change clogging, and does the process cease to be memoryless?",
         "null": "No field effect; Weibull shape k=1", "alternative": "Throughput falls with field; k>1 above a boundary",
         "test": "Field sweep and escape-count survival analysis", "status": "Untested: no calibrated multi-strength sweep or sufficient escape counts."},
        {"id": "C6/C7", "question": "Does targeting C6 yield more visible retention than targeting C7?",
         "null": "The two target corridors have the same visible-retention probability",
         "alternative": "Their visible-retention probabilities differ",
         "test": "Exploratory two-sided Fisher exact test of settled end frames",
         "status": f"C6 {c6_group}/{c6_group+c6_clear} versus C7 {c7_group}/{c7_group+c7_clear}; p={c6_c7_p:.3f}. Post hoc and not statistically established."},
        {"id": "C9 traffic", "question": "Did low traffic through C9 explain its clear magnet-on ending?",
         "null": "C9 traffic does not change clog probability", "alternative": "Lower C9 traffic reduces clog probability",
         "test": "Matched repeated C9 trials with local crossing counts and end-state labels",
         "status": "Untested with one C9 magnet-on trial. It ended clear with 16 recorded C9 crossings; local traffic was lower than in C1 and C7, but a clog threshold was not measured."},
        {"id": "H3/H5", "question": "Does buffered flow predict failure timing and order better than unbuffered models?",
         "null": "No improvement in predictive accuracy", "alternative": "Buffered model predicts better",
         "test": "Predeclared model predictions versus held-out cascades", "status": "Untested: validated corridor flux and failure timestamps are still needed."},
    ]
    summary = {
        "generated_from": "Proposal Appendix A plus current processed and early CV trial records",
        "unit_cell": {"trials": 85, "baseline_trials": 25, "gated_trials": 60,
                      "branch_a_share_mean": mean_share, "branch_a_share_ci95": list(ci_share),
                      "split_t": float(split_test.statistic), "split_p_two_sided": float(split_test.pvalue),
                      "queue_slope_balls_per_mm": slope, "queue_slope_ci95": list(slope_ci),
                      "queue_centered_r2": centered_r2,
                      "gate_branch_b_means": branch_b, "gate_stored_means": stored},
        "full_grid": {"processed_records_including_early_and_duplicate_entries": len(records), "logged_unique_trials": len(logged),
                      "logged_baseline_trials": len(baseline_grid), "logged_magnet_trials": len(magnet_grid),
                      "experimenter_corrected_loaded_balls_per_trial": 160,
                      "experimenter_corrected_tilt_angle_deg": 25,
                      "experimenter_corrected_feed_duration_s": 3,
                      "audited_logged_outcomes": dict(Counter(audit_status(audit_by_log[r["control_log_id"]]) for r in logged)),
                      "audited_c7_outcomes": dict(Counter(audit_status(audit_by_log[r["control_log_id"]]) for r in c7))},
        "end_frame_audit": {
            "method": "Manual inspection of the last available annotated network frame for each unique control-logged recording; this records visible multi-bead groups, not exact counts or magnetic causation.",
            "exploratory_fisher_one_sided_p_settled": retention_p,
            "exploratory_fisher_one_sided_p_incomplete_as_clear": retention_p_conservative,
            "visible_group_rate_difference": magnet_rate,
            "visible_group_rate_difference_newcombe_ci95": retention_difference_ci,
            "test_note": "Fisher p-values describe an association in the recorded cohorts. Target corridor, time order and end-frame availability were not randomized; the p-values do not establish a causal magnetic effect.",
            "settled_baseline_clear": sum(audit_status(audit_by_log[r["control_log_id"]]) == "clear" for r in baseline_grid),
            "settled_magnet_clear": sum(audit_status(audit_by_log[r["control_log_id"]]) == "clear" for r in magnet_grid),
            "settled_magnet_visible_group": sum(audit_status(audit_by_log[r["control_log_id"]]) == "visible group" for r in magnet_grid),
            "magnet_incomplete_endings": sum(audit_status(audit_by_log[r["control_log_id"]]) == "incomplete ending" for r in magnet_grid),
            "incomplete_with_visible_group": sum(audit_by_log[r["control_log_id"]]["visible_multi_bead_group"] == "True" and audit_status(audit_by_log[r["control_log_id"]]) == "incomplete ending" for r in magnet_grid),
            "dense_groups_at_least_20_visible": sum(row["dense_group_at_least_20_visible"] == "True" for row in audit_rows),
            "by_target": {label: dict(Counter(audit_status(audit_by_log[r["control_log_id"]]) for r in rows)) for label, rows in audit_cohorts.items()},
            "cv_corrections": ["C7 run 20261121_003210_0d10: one CV circle is on a floor patch, with no visible bead group.",
                               "C8 run 20261120_231756_4f07: a multi-bead group is visible although CV returned zero circles."],
        },
        "corridor_target_comparison": {
            "c6_visible_group": c6_group, "c6_settled": c6_group + c6_clear,
            "c7_visible_group": c7_group, "c7_settled": c7_group + c7_clear,
            "fisher_two_sided_p": c6_c7_p,
            "shared_unweighted_edge_betweenness": 0.148148,
            "interpretation": "C6 has a higher observed retention frequency than C7 despite equal simple unweighted edge betweenness. The corridor difference is a post hoc hypothesis, not an established result. Six later C7 crossing-only tables lack end-state labels and do not change these counts."
        },
        "c9_clear_case": {
            "trial_id": c9_id, "magnet_on": True, "target": "C9", "settled_clear": True,
            "recorded_crossings": {"C9": c9_count, "C1": crossing_count(c9_id, "C1"),
                                   "C7": crossing_count(c9_id, "C7")},
            "no_magnet_c9_median_crossings": float(np.median(baseline_c9_counts)),
            "no_magnet_c9_range_crossings": [min(baseline_c9_counts), max(baseline_c9_counts)],
            "no_magnet_c1_median_crossings": float(np.median(baseline_c1_counts)),
            "no_magnet_c7_median_crossings": float(np.median(baseline_c7_counts)),
            "no_magnet_c9_below_c1_runs": sum(a < b for a, b in zip(baseline_c9_counts, baseline_c1_counts)),
            "no_magnet_c9_below_c7_runs": sum(a < b for a, b in zip(baseline_c9_counts, baseline_c7_counts)),
            "no_magnet_trials": len(baseline_c9_counts),
            "interpretation": "C9 recorded fewer crossings than C1 and C7 in all ten no-magnet runs. Its 16 events in the sole C9 magnet-on trial were near its baseline median of 14, and that trial cleared. Lower local traffic is a plausible explanation, but one C9 magnet-on run cannot establish a clog threshold or a C9-specific magnetic effect."
        },
        "processed_trial_clips": clips,
        "figures": [
            {"file": "01_unit_baseline_split.png", "title": "Baseline split", "caption": "Individual Y-junction trials, mean and 95% confidence interval."},
            {"file": "02_unit_redistribution.png", "title": "Load redistribution", "caption": "Branch B diversion and stored queue, mean ± sample SD."},
            {"file": "03_unit_queue_scaling.png", "title": "Queue scaling", "caption": "All 60 gated trials with a proportional fit through zero."},
            {"file": "06_grid_motion_map.png", "title": "Corridor motion", "caption": "Exploratory visible-motion metric; this is not bead flux."},
            {"file": "07_grid_visual_audit.png", "title": "Audited full-grid endings", "caption": "Manual last-frame classification; incomplete endings are kept separate."},
            {"file": "13_grid_retention_effect.png", "title": "Magnet-on versus no-magnet retention", "caption": "Visible group frequency in settled recordings, with Wilson 95% intervals and an exploratory exact test."},
            {"file": "09_dense_group_lower_bound.png", "title": "Dense retained groups", "caption": "Conservative visual lower bound: at least 20 distinct beads in each of 11 settled recordings."},
            {"file": "14_c9_traffic_context.png", "title": "C9 traffic context", "caption": "In all ten no-magnet runs, C9 had fewer recorded crossings than C1 and C7. The sole C9 magnet-on trial was clear and had C9 traffic near its baseline median."},
        ],
        "visual_evidence": visual_evidence,
        "visual_evidence_note": "These clips and stills are qualitative demonstrations. Static photographs alone do not establish magnet state, cause, persistence time, trial ID, or exact bead counts. Exported video playback time is not necessarily experiment time.",
        "visual_findings": [
            "The Y-junction baseline clip shows both branches carrying beads and clearing; the Gate 3 clip shows a stored queue in one branch while the alternate branch continues carrying beads.",
            "The gate-open clip shows the stored Gate 3 queue draining after release. This makes temporary storage and recovery visible, while the 85 trial rows supply the quantitative comparison.",
            "The 12-corridor photographs show accumulation in an upper corridor, along side corridors, and at the outlet throat. These are different retention locations. Outlet-junction arches should be recorded separately from queues at a target magnet patch.",
        ],
        "hypotheses": hypotheses,
        "limitations": ["On 2026-11-22 the experimenter corrected all recorded 12-corridor trials to exactly 160 loaded balls, 25° tilt, and 3 s feeding. Original logged values are preserved in pre_correction fields; historical filenames retain their original text.",
                        "C6 versus C7 retention was compared after observing the corridor results; the two-sided p-value is 0.075, and target-specific fields/gaps were not independently documented.",
                        "Retained-circle candidates have not been validated against labeled dense-clog frames.",
                        "The manual audit records a visible bead group in the last available frame; incomplete endings do not establish a settled final state.",
                        "Current trials do not support a Weibull fit or a Motter–Lai versus DC versus buffered-model ranking.",
                        "The proposal describes a 40° and 12-coil design; the built full-grid trials used 25° and one movable magnet."],
    }
    lines = ["# Magneto-Grid · IRIS results pack", "", "## Where to start", "",
             "Open the app's Results tab for the visual overview. This folder contains every plotted result and the underlying source tables.",
             "The 85 Y-junction trial rows were extracted from Appendix A of the proposal into `unit_cell_trials.json`.",
             "`full_grid_trials.json` indexes all processed 12-corridor trial records, with paths to source MP4s and review videos.",
             "`source_tables/` holds copies of the current and early CV result tables; `proposal_figures/` holds the original proposal visuals.",
             "`visual_evidence/` holds the three Y-junction demonstration videos and nine supplied stills.",
             "The three small Y-junction demonstration MP4s are copied here. Full-grid trial MP4s remain in the video library to avoid duplicating hundreds of megabytes.", "",
             "## Main findings", "",
             f"- Y-junction: {len(unit)} trials. Baseline Branch A share {mean_share*100:.1f}% "
             f"(95% CI {ci_share[0]*100:.1f}–{ci_share[1]*100:.1f}%). Equality with 50% is rejected in a two-sided test.",
             f"- Queue storage: {slope:.3f} balls/mm (95% CI {slope_ci[0]:.3f}–{slope_ci[1]:.3f}); "
             f"centred R² {centered_r2:.3f} across 60 gated trials at three positions.",
             f"- Full grid: {len(logged)} unique control-logged videos: {len(baseline_grid)} no-magnet and {len(magnet_grid)} magnet-on.",
             f"- End-frame visual audit: {summary['end_frame_audit']['settled_baseline_clear']}/{len(baseline_grid)} no-magnet recordings clear; "
             f"{summary['end_frame_audit']['settled_magnet_visible_group']} of "
             f"{summary['end_frame_audit']['settled_magnet_visible_group'] + summary['end_frame_audit']['settled_magnet_clear']} "
             f"magnet recordings with a settled ending show a visible multi-bead group; "
             f"{summary['end_frame_audit']['magnet_incomplete_endings']} magnet recordings have incomplete endings.",
             f"- Exploratory one-sided Fisher comparison of settled end frames: p={retention_p:.4f}. Treating all {magnet_incomplete} incomplete magnet endings as clear still gives p={retention_p_conservative:.4f}; neither test establishes causation without matched randomized controls.",
             f"- C6 versus C7 visible retention: {c6_group}/{c6_group+c6_clear} versus {c7_group}/{c7_group+c7_clear} settled endings (exploratory two-sided Fisher p={c6_c7_p:.3f}). Their simple unweighted edge betweenness is the same, but the observed corridor difference is not statistically established.",
             f"- Dense groups: {summary['end_frame_audit']['dense_groups_at_least_20_visible']} settled magnet recordings have at least 20 individually visible beads in the last frame (conservative visual lower bound, not exact retained count).",
             "- Experimenter correction: all recorded 12-corridor trials used exactly 160 balls, 25° tilt, and 3 s feeding. Earlier logged values are preserved in pre_correction fields; historical video filenames are unchanged.",
             f"- C7 magnet target, control-logged videos only: {len(c7)} runs; {c7_clear} settled clear, "
             f"{c7_group} settled with a visible group, "
             f"{c7_audited.count('incomplete ending')} incomplete endings.",
             f"- C9 traffic pattern: C9 had fewer recorded crossings than C1 and C7 in all {len(baseline_grid)} no-magnet trials (medians {np.median(baseline_c9_counts):.0f}, {np.median(baseline_c1_counts):.0f}, {np.median(baseline_c7_counts):.1f}, respectively). The only C9 magnet-on trial cleared, with {c9_count} C9 events, close to its no-magnet median. Lower local traffic is a plausible explanation; a clog threshold remains untested.", "",
             "## Interpretation limits", ""]
    lines.extend(f"- {item}" for item in summary["limitations"])
    lines += ["", "## Full-grid visual audit", "", summary["end_frame_audit"]["method"], "",
              "See `end_frame_visual_audit.csv` for one row per unique control log, with source end-frame paths and correction notes.",
              "The two documented CV classification errors are illustrated in `08_cv_audit_examples.png`.", ""]
    lines.extend(f"- {label}: {counts.get('clear', 0)} settled clear, {counts.get('visible group', 0)} settled with a visible group, {counts.get('incomplete ending', 0)} incomplete endings"
                 for label, counts in summary["end_frame_audit"]["by_target"].items())
    lines += ["", "## Qualitative visual evidence", "", summary["visual_evidence_note"], ""]
    lines.extend(f"- {finding}" for finding in summary["visual_findings"])
    lines.append("")
    lines.extend(f"- **{item['title']}** (`{item['file']}`): {item['caption']}" for item in visual_evidence)
    lines += ["", "## Five processed trial examples", ""]
    lines.extend(f"- **{item['title']}** (`{item['file']}`): {item['caption']}" for item in clips)
    lines += ["", "## Hypotheses", "", "See `results_summary.json` or the app Results tab for each null, alternative and status.", "",
              "## Source provenance", "", "Y-junction data: MAGNETO-GRID - Research Proposal.pdf, Appendix A, pages 19–21.",
              "Full-grid data: `CV/results/processed_trials/` and `CV/results/iris_20261120/` trial records.",
              "All timing statements assume the phone capture was 120 fps; the exported video playback rate can differ.", ""]
    integrate_manual_c7(summary, lines)
    (HERE / "results_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    (HERE / "README.md").write_text("\n".join(lines), encoding="utf-8")
    return summary


if __name__ == "__main__":
    result = build()
    print(f"Built {len(result['figures'])} figures; {result['full_grid']['logged_unique_trials']} unique logged trials")
