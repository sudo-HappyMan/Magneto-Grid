"""Prepare a cautious, reproducible research summary of processed trial videos."""
from __future__ import annotations

import argparse
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def read_csv(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def value(text: str):
    return None if text in ("", "None") else float(text)


def write_csv(path: Path, rows: list[dict]) -> None:
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def build(output: Path) -> None:
    trials = read_csv(output / "trials.csv")
    corridors = read_csv(output / "corridors.csv")
    corridor_index = {(row["trial"], row["segment"]): row for row in corridors}
    metrics = []
    for row in trials:
        retained = int(row["retained_candidates"])
        batch = value(row["loaded_balls"])
        location = row["dominant_retained_corridor"] or ""
        segment = corridor_index.get((row["trial"], location), {})
        complete = row["trial_complete_in_video"] == "True"
        metrics.append({
            "trial": row["trial"],
            "video_name": row.get("display_name") or row["trial"],
            "visible_end_state": "retained_clog" if retained else "clear_network",
            "magnet_state": "confirmed_on" if row["magnet_used"] == "True" else
                            "confirmed_off" if row["magnet_used"] == "False" else "unverified",
            "magnet_target": row["target_corridor"],
            "loaded_balls": row["loaded_balls"],
            "loaded_exact": row["loaded_balls_verified"],
            "retained_circle_candidates": retained,
            "retained_component_candidates": row["retained_component_candidates"],
            "dominant_retained_corridor": location,
            "accumulation_onset_s_assumed": row["accumulation_onset_s"],
            "retained_corridor_active_duration_s_assumed": segment.get("active_bin_duration_s", ""),
            "retained_corridor_integrated_motion_fraction_s_assumed": segment.get("integrated_motion_fraction_s", ""),
            "network_integrated_motion_fraction_s_assumed": row["network_integrated_motion_fraction_s"],
            "quiet_outlet_tail_s_assumed": row["outlet_quiet_tail_s"],
            "trial_complete_in_video": complete,
            "conditional_outlet_estimate": round(batch - retained) if batch is not None else "",
            "outlet_estimate_if_complete": round(batch - retained) if batch is not None and complete else "",
            "conditional_retained_fraction": round(retained / batch, 3) if batch else "",
            "count_validated": False,
        })
    write_csv(output / "iris_metrics.csv", metrics)

    clogs = [row for row in metrics if row["visible_end_state"] == "retained_clog"]
    fig, axes = plt.subplots(2, 2, figsize=(11, 7), sharex=True, constrained_layout=True)
    for ax, metric in zip(axes.flat, clogs):
        rows = read_csv(output / metric["trial"] / "frame_metrics.csv")
        occupancy = np.array([float(row["foreground_px"]) for row in rows
                              if row["segment"] == metric["dominant_retained_corridor"]])
        samples = 12  # 0.1 s at the assumed 120 capture frames/s
        time = np.arange(0, len(occupancy), samples) / 120
        smoothed = [np.median(occupancy[i:i+samples]) for i in range(0, len(occupancy), samples)]
        ax.plot(time, smoothed, color="#245d8f", linewidth=1.7)
        onset = value(metric["accumulation_onset_s_assumed"])
        if onset is not None:
            ax.axvline(onset, color="#d45525", linestyle="--", label="Estimated accumulation onset")
        ax.set_title(f"{metric['trial'][:15]} · {metric['dominant_retained_corridor']} · {metric['magnet_state'].replace('_', ' ')}")
        ax.set_ylabel("Changed pixels in corridor")
        ax.grid(alpha=0.2)
    for ax in axes[-1]:
        ax.set_xlabel("Assumed capture time (s)")
    fig.suptitle("Visible retained-corridor buildup in four recordings")
    fig.savefig(output / "clog_growth.png", dpi=170)
    plt.close(fig)

    lines = ["# IRIS research summary: eight Magneto-Grid recordings", "",
             "This is an exploratory video analysis. The experimenter corrected each recorded 12-corridor trial to an exact 160-ball batch, 25-degree tilt and 3-second feed on 2026-11-22."
             " Two recordings have matching control logs confirming an energized electromagnet;"
             " the magnet state of the other six is unverified.", "",
             "## End states and candidate counts", "",
             "| Recording | Magnet | Visible ending | Retained circle candidates | Clog corridor | Accumulation onset* | Outlet estimate* |",
             "| --- | --- | --- | ---: | --- | ---: | ---: |"]
    for row in metrics:
        magnet = row["magnet_target"] if row["magnet_state"] == "confirmed_on" else "unverified"
        onset = f"{float(row['accumulation_onset_s_assumed']):.2f} s" if row["accumulation_onset_s_assumed"] else "—"
        outlet = f"≈{row['outlet_estimate_if_complete']}" if row["outlet_estimate_if_complete"] != "" else "—"
        lines.append(f"| {row['video_name']} | {magnet} | {row['visible_end_state'].replace('_', ' ')} | "
                     f"{row['retained_circle_candidates']} | {row['dominant_retained_corridor'] or '—'} | {onset} | {outlet} |")
    lines += ["", "*Seconds assume capture at a uniform 120 frames/s; the exported MP4 files play at 30 frames/s."
              " The outlet figure is N_loaded minus retained circle candidates, shown only when the"
              " visible network settled and the outlet was quiet for at least 0.2 assumed seconds.", "",
              "## Findings these recordings support", "",
              "- Four endings are visibly clear and four retain a cluster. The two logged magnet trials retain"
              " clusters in their logged target corridors, C8 and C7.",
              "- Updated circle localization gives " + ", ".join(
                  str(row["retained_circle_candidates"]) for row in clogs) +
              " candidates in the retained clusters. These are not manually verified bead counts.",
              "- The accompanying plot shows how visible occupancy develops in the retained corridor."
              " This is a reproducible buildup measure and can be compared with future controlled repeats.",
              "- `iris_metrics.csv` contains the trial-level values; `corridors.csv` contains all 12 corridor"
              " activity summaries; each trial folder contains frame-level CSVs and review images.", "",
              "![Visible clog buildup](clog_growth.png)", "",
              "## Limits and next validation", "",
              "Circle candidates have not been checked against manually labeled beads in dense clogs."
              " The corrected 160-ball input is experimenter-confirmed, but retained-circle candidates are not validated exact bead totals, so outlet and retained fractions remain approximate."
              " Motion and changed pixels are not bead flux or a direct test of flow conservation.",
              "The four clear clips do not by themselves form a confirmed no-magnet control group."
              " More trials with logged magnet state and fixed angle, feeder dose, and lighting are required"
              " before attributing changed routing to the magnet or fitting a Weibull distribution."
              " A Weibull fit needs a defined failure quantity and enough independent repeated observations.",
              "The 120 frames/s capture rate and temporal mapping should be checked against original camera metadata.",
              ""]
    (output / "iris_summary.md").write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    build(parser.parse_args().output)
