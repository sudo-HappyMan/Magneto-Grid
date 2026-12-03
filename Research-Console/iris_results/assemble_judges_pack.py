"""Build a self-contained, honest offline pack for the IRIS judges."""
from __future__ import annotations

import csv
import html
import json
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
PACK = HERE / "IRIS_JUDGES_PACK"
DECK = HERE / "canva_deck_v2"
VIDEO_EXAMPLES = [
    ("01_no_magnet_baseline", "20261120_195645_5b01", "No magnet, clear ending"),
    ("02_C6_magnet_retained", "20261121_003644_0b0e", "C6 magnet, visible retained group"),
    ("03_C7_magnet_clear", "20261120_222311_16ca", "C7 magnet, clear ending"),
    ("04_C7_magnet_retained", "20261120_235943_2890", "C7 magnet, visible retained group"),
]
FIGURES = [
    "01_unit_baseline_split.png", "02_unit_redistribution.png", "03_unit_queue_scaling.png",
    "06_grid_motion_map.png", "07_grid_visual_audit.png", "09_dense_group_lower_bound.png",
    "10_c6_c7_topology_vs_clog.png", "12_c7_crossing_comparison.png",
    "13_grid_retention_effect.png", "network_corridor_map.jpg",
    "14_c9_traffic_context.png",
]


def copy(source: Path, destination: Path) -> None:
    if not source.is_file():
        raise FileNotFoundError(source)
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, destination)


def csv_write(path: Path, rows: list[dict], fields: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    summary = json.loads((HERE / "results_summary.json").read_text(encoding="utf-8"))
    records = json.loads((HERE / "full_grid_trials.json").read_text(encoding="utf-8"))
    logged = {r["control_log_id"]: r for r in records
              if r.get("control_log_id") and r.get("metadata_source") == "matched_control_log"}
    if len(logged) != 41:
        raise ValueError(f"Expected 41 unique control-logged videos; found {len(logged)}")
    audit = list(csv.DictReader((HERE / "end_frame_visual_audit.csv").open(encoding="utf-8", newline="")))
    if len(audit) != 41:
        raise ValueError("Visual audit no longer has 41 rows")

    presentation = PACK / "01_Presentation"
    videos = PACK / "02_Videos"
    figures = PACK / "03_Figures"
    data = PACK / "04_Data"
    talk = PACK / "05_Talk"
    for directory in (presentation, videos, figures, data, talk):
        directory.mkdir(parents=True, exist_ok=True)

    copy(DECK / "deck.html", presentation / "deck.html")
    for source in (DECK / "assets").iterdir():
        if source.is_file():
            copy(source, presentation / "assets" / source.name)
    copy(HERE / "MAGNETO_GRID_IRIS_Canva_revised.zip", presentation / "Canva_import.zip")
    for name in FIGURES:
        copy(HERE / name, figures / name)
    for source in (HERE / "visual_evidence").iterdir():
        if source.suffix.lower() in {".jpg", ".jpeg", ".png"}:
            copy(source, figures / source.name)

    video_manifest = []
    for clean_name, trial_id, description in VIDEO_EXAMPLES:
        record = logged[trial_id]
        original = Path(record["video_file"])
        review = Path(record["analysis_folder"]) / "overlay_browser.mp4"
        raw_name = f"{clean_name}__{trial_id}__RAW.mp4"
        review_name = f"{clean_name}__{trial_id}__REVIEW.mp4"
        copy(original, videos / raw_name)
        copy(review, videos / review_name)
        video_manifest.append({"trial_id": trial_id, "description": description,
                               "included_raw": f"02_Videos/{raw_name}",
                               "included_review": f"02_Videos/{review_name}",
                               "original_path": str(original)})
    for filename in ("BaselineFlow.mp4", "Gaate3Blocked2.mp4", "Gate3BlockOpen.mp4"):
        copy(HERE / "visual_evidence" / filename, videos / filename)
    for item in summary.get("processed_trial_clips", []):
        copy(HERE / item["file"], videos / "Processed_Trial_Clips" / Path(item["file"]).name)
    csv_write(data / "representative_video_manifest.csv", video_manifest, list(video_manifest[0]))

    unit = json.loads((HERE / "unit_cell_trials.json").read_text(encoding="utf-8"))
    csv_write(data / "y_junction_85_trials.csv", unit, list(unit[0]))
    for source, target in [
        (HERE / "unit_cell_trials.json", "unit_cell_85_trials.json"),
        (HERE / "end_frame_visual_audit.csv", "full_grid_41_end_frame_audit.csv"),
        (HERE / "c7_crossing_comparison_26_trials.csv", "c7_crossing_comparison_26_trials.csv"),
        (HERE / "topology_clog_comparison.csv", "c6_c7_topology_comparison.csv"),
        (HERE / "source_tables" / "manually_supervised_6_trials.csv", "six_c7_csv_only_trials_original.csv"),
        (HERE / "results_summary.json", "results_summary.json"),
        (HERE / "full_grid_trials.json", "full_grid_trial_index.json"),
    ]:
        copy(source, data / target)

    source_manifest = []
    for trial_id, record in sorted(logged.items()):
        source_folder = Path(record["analysis_folder"])
        target = data / "raw_trial_records" / trial_id
        for source, dest in [
            (source_folder / "crossings.csv", target / "crossings.csv"),
            (source_folder / "trial_record.json", target / "trial_record.json"),
            (PROJECT.parent / "Data" / "trial-logs" / f"{trial_id}.json", target / "control_log.json"),
        ]:
            if source.is_file():
                copy(source, dest)
            elif not dest.is_file():
                raise FileNotFoundError(source)
        source_manifest.append({"trial_id": trial_id, "target": record.get("target_corridor") or "No magnet",
                                "magnet_used": record.get("magnet_used"),
                                "raw_video_original_path": record.get("video_file", ""),
                                "raw_video_in_pack": next((r["included_raw"] for r in video_manifest if r["trial_id"] == trial_id), ""),
                                "crossings_in_pack": f"04_Data/raw_trial_records/{trial_id}/crossings.csv"})
    csv_write(data / "all_41_trial_sources.csv", source_manifest, list(source_manifest[0]))
    for number in range(1, 7):
        copy(HERE / "manual_c7_trials" / f"trial_{number:02d}" / "crossings.csv",
             data / "manual_c7_crossings" / f"manual_C7_{number:02d}_crossings.csv")

    copy(HERE / "IRIS_presentation_script.txt", talk / "MAIN_PRESENTATION_SCRIPT.txt")
    copy(HERE / "topology_clog_comparison.md", talk / "C6_C7_EXPLORATORY_FINDING.md")
    copy(HERE / "README.md", talk / "FULL_RESULTS_GUIDE.md")

    u = summary["unit_cell"]
    a = summary["end_frame_audit"]
    c = summary["c7_crossing_comparison"]
    t = summary["corridor_target_comparison"]
    key_results = f"""# The results to tell judges

1. **Y-junction baseline:** 25 open trials gave a mean Branch A share of {u['branch_a_share_mean']*100:.1f}% (95% CI {u['branch_a_share_ci95'][0]*100:.1f}–{u['branch_a_share_ci95'][1]*100:.1f}%). The track has a measurable natural asymmetry. Show `03_Figures/01_unit_baseline_split.png`.
2. **Y-junction storage:** 60 gated trials gave a proportional queue-size slope of {u['queue_slope_balls_per_mm']:.2f} beads/mm (95% CI {u['queue_slope_ci95'][0]:.2f}–{u['queue_slope_ci95'][1]:.2f}); centred R² = {u['queue_centered_r2']:.3f}. Show `03_Figures/03_unit_queue_scaling.png` and the blocked-flow video.
3. **12-corridor visible retention:** {a['settled_magnet_visible_group']}/{a['settled_magnet_visible_group']+a['settled_magnet_clear']} settled magnet recordings had visible bead groups, versus 0/{a['settled_baseline_clear']} no-magnet recordings. Difference {a['visible_group_rate_difference']*100:.1f} percentage points (Newcombe 95% interval {a['visible_group_rate_difference_newcombe_ci95'][0]*100:.1f}–{a['visible_group_rate_difference_newcombe_ci95'][1]*100:.1f}); exploratory one-sided Fisher p = {a['exploratory_fisher_one_sided_p_settled']:.4f}. Five magnet videos ended before a settled classification. Show `03_Figures/13_grid_retention_effect.png` and the raw baseline/C6 videos. This is an association, not a randomized causal result.
4. **Magnitude:** 11 settled magnet recordings visibly contained at least 20 beads in a final group, a lower bound of 12.5% of the 160-bead batch. Show `03_Figures/09_dense_group_lower_bound.png` and a close-up. It is not an exact retained count.
5. **C6 versus C7 lead:** {t['c6_visible_group']}/{t['c6_settled']} versus {t['c7_visible_group']}/{t['c7_settled']} settled endings had groups. Their simple unweighted edge betweenness is equal, but the post hoc two-sided comparison has p = {t['fisher_two_sided_p']:.3f}. Show `03_Figures/10_c6_c7_topology_vs_clog.png` only if asked. The corridor difference is not established.
6. **C7 routing check:** {c['total_c7_n']} magnet-on C7 crossing tables versus {c['no_magnet_n']} no-magnet tables had mean C1 shares of {c['combined_c7_mean']*100:.1f}% and {c['no_magnet_mean']*100:.1f}% (difference {c['difference_percentage_points']:+.1f} points, p = {c['permutation_p_two_sided']:.3f}). Show `03_Figures/12_c7_crossing_comparison.png`. This does not show an overall C1 shift.
7. **C9 traffic context:** In all {summary['c9_clear_case']['no_magnet_trials']} no-magnet runs, C9 had fewer recorded crossings than C1 and C7. The only C9 magnet-on run cleared, with {summary['c9_clear_case']['recorded_crossings']['C9']} C9 crossings, near its no-magnet median of {summary['c9_clear_case']['no_magnet_c9_median_crossings']:.0f}. Show `03_Figures/14_c9_traffic_context.png` and the C9 clip in `02_Videos/Processed_Trial_Clips/`. Lower traffic is a plausible explanation, not a measured clog threshold.

All recorded full-grid trials were corrected by the experimenter to 160 input beads, 25° tilt and 3-second feeding. Six later C7 runs have CSV crossings only, with no MP4 or end-frame label. They contribute only to result 6. The asserted 40 mT field has no saved patch-by-patch calibration table. The C1 share is a ratio of recorded C1 and C7 crossing events; their totals do not always equal 160.
"""
    (PACK / "KEY_RESULTS.md").write_text(key_results, encoding="utf-8")

    show_order = """# Show this order to the judges

Open the saved Canva presentation using `01_Presentation/CANVA_PRESENTATION.txt`, or open `01_Presentation/deck.html` in Chrome without internet. Use slides 1–13 for the main talk. Slides 14–15 are for questions. Keep this file beside the deck.

| When | Open this file | Say this |
|---|---|---|
| Slide 1 | The physical 12-corridor rig on screen | “When one route blocks, where does the incoming flow go, and how much gets trapped before it can take another route?” |
| Slide 2 | Open and blocked Y-junction images; optionally `02_Videos/BaselineFlow.mp4` and `02_Videos/Gaate3Blocked2.mp4` | “Traffic and power networks inspired the question. Steel balls are a physical analogue. This track lets me see a queue form, measure its storage, and watch the other route carry flow.” |
| Slides 3–4 | `03_Figures/01_unit_baseline_split.png`, then `03_Figures/03_unit_queue_scaling.png` | “I ran 85 Y-junction trials. The 25 open trials showed a natural 54.1% Branch A share. At gates 12, 34 and 42 mm from the junction, 60 more trials showed storage rising by about 1.09 balls per millimetre.” |
| Slides 5–6 | `03_Figures/network_corridor_map.jpg`, the physical rig | “I expanded to 12 corridors, 160 balls, 25 degrees and a three-second feed. I have 41 video-logged trials plus six later C7 crossing-only tables.” |
| Slide 7 | `03_Figures/13_grid_retention_effect.png`; compare `02_Videos/01_no_magnet_baseline__20261120_195645_5b01__RAW.mp4` with `02_Videos/02_C6_magnet_retained__20261121_003644_0b0e__RAW.mp4` | “Visible groups remained in 14 of 26 settled magnet runs and none of ten no-magnet runs. The exploratory p-value is 0.0025. It is a strong association in these recordings; randomized matching is the next step for a causal test.” |
| Slide 8 | `03_Figures/10_c6_c7_topology_vs_clog.png` if asked | “C6 had groups in five of five settled runs, C7 in three of eight. Their simple topology score is equal, but this difference is not yet statistically established.” |
| Slides 9–10 | `03_Figures/09_dense_group_lower_bound.png`; compare the two C7 raw videos in `02_Videos/` | “Eleven settled magnet runs had at least 20 visibly retained beads. The same C7 target also gave both clear and retained endings.” |
| Slide 11 | `03_Figures/12_c7_crossing_comparison.png` | “The whole-trial first split did not shift reliably with the C7 magnet: 50.1% versus 50.8%. A shorter effect during clog formation remains to be tested.” |
| Slides 12–13 | Retention photos in `03_Figures/`; then stop on the conclusion | “Different retention locations may have different mechanisms. I measured storage and a strong retention association; I have not yet established a Weibull law or a winning routing model.” |

If a video takes too long, pause at the visible ending. Use **RAW** videos as primary visual evidence. The **REVIEW** videos are optional CV overlays. Raw filenames in this pack are simplified; `04_Data/representative_video_manifest.csv` preserves their original paths.
"""
    (PACK / "SHOW_THIS_ORDER.md").write_text(show_order, encoding="utf-8")

    qa = """# Short answers to likely judge questions

**Did the magnet cause the retained groups?** The magnet-on recordings showed many more visible groups than the no-magnet recordings. The comparison was not randomized across corridor, time and field position, so I describe an association and propose a matched on/off experiment for causation.

**Is C6 harder or easier to clog than C7?** In the existing settled videos, C6 was 5/5 and C7 3/8 for visible groups. The two-sided p-value is 0.075 and the comparison was noticed after seeing the data. It is a hypothesis, not a confirmed corridor ranking.

**Did the 12-corridor network reroute?** The full-run C7 first-split analysis did not detect a shift. A transient shift during the actual clog window has not been measured separately. The Y-junction does show storage with alternate-branch flow.

**Were exactly 20 balls retained?** No. “At least 20” is a conservative visual lower bound in 11 settled magnet runs. Exact retained totals were not established from every video.

**Where are the 160 balls in the crossing CSVs?** 160 was the experimenter-confirmed loaded batch. Crossings count events at selected lines, and C1+C7 event totals are not consistently 160. Therefore the C1 share is described as a share of recorded events, not a complete mass balance.

**What about Motter–Lai, DC flow and Weibull?** The simplified C6/C7 edge betweenness comparison is an exploratory topology benchmark. The current 12-corridor data do not validate or reject those models, and do not support a Weibull fit. The next experiment would measure time-resolved flux and clog intervals at each route.

**What do the six later C7 tables add?** They bring the C7 routing comparison to 16 magnet-on trials versus ten no-magnet trials. No source MP4s or end-frame labels came with them, so they do not add to the retention counts.
"""
    (talk / "JUDGE_QUESTIONS.md").write_text(qa, encoding="utf-8")

    canva_edit = "https://www.canva.com/d/ekZuxR1ErNXf_AD"
    canva_view = "https://www.canva.com/d/qXfWEtpDCXjrtIv"
    (presentation / "CANVA_PRESENTATION.txt").write_text(
        "Editable Canva presentation: " + canva_edit + "\nView-only presentation: " + canva_view + "\n"
        "The offline deck.html and all evidence remain available without internet.\n", encoding="utf-8")
    index = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>MAGNETO-GRID | IRIS judges pack</title><style>
    *{{box-sizing:border-box}}body{{margin:0;background:#edf1ef;color:#142a31;font:18px/1.45 Arial,sans-serif}}header{{background:#142a31;color:#fff;padding:38px max(35px,6vw)}}h1{{font-size:46px;margin:0 0 6px}}header p{{max-width:850px;margin:0;color:#d4e5df}}main{{max-width:1160px;margin:auto;padding:35px}}.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(290px,1fr));gap:18px}}.card{{background:white;padding:25px;border-radius:12px;box-shadow:0 4px 18px #18303a12}}.card strong{{font-size:34px;color:#007f85}}.card p{{font-size:16px;margin-bottom:0}}.buttons a{{display:inline-block;background:#007f85;color:white;text-decoration:none;padding:13px 18px;border-radius:8px;margin:8px 10px 8px 0;font-weight:bold}}a{{color:#006f7b}}h2{{margin-top:34px}}img{{max-width:100%;border-radius:9px}}small{{color:#546c71}}ul{{line-height:1.7}}
    </style></head><body><header><h1>MAGNETO-GRID</h1><p>IRIS National Fair · Offline judges pack. Open the presentation first; use the files below for demonstrations and questions.</p></header><main>
    <div class="buttons"><a href="01_Presentation/deck.html">Open offline 15-slide presentation</a><a href="{canva_edit}">Edit in Canva</a><a href="SHOW_THIS_ORDER.md">Show order and exact words</a><a href="KEY_RESULTS.md">Results in one page</a></div>
    <div class="grid"><div class="card"><strong>85</strong><p>Y-junction trials: measured baseline and queue storage</p></div><div class="card"><strong>14 / 26</strong><p>Settled magnet videos with visible retention; 0 / 10 no-magnet videos</p></div><div class="card"><strong>p = {a['exploratory_fisher_one_sided_p_settled']:.4f}</strong><p>Exploratory retention association; historical trials were not randomized</p></div></div>
    <h2>Show these first</h2><div class="grid"><div class="card"><h3>1. The mechanism</h3><p><a href="02_Videos/BaselineFlow.mp4">Open Y-junction baseline</a><br><a href="02_Videos/Gaate3Blocked2.mp4">Open blocked Y-junction</a></p></div><div class="card"><h3>2. The 12-corridor finding</h3><p><a href="03_Figures/13_grid_retention_effect.png">Open retention result</a><br><a href="02_Videos/02_C6_magnet_retained__20261121_003644_0b0e__RAW.mp4">Open C6 raw example</a></p></div><div class="card"><h3>3. Full evidence</h3><p><a href="04_Data/full_grid_41_end_frame_audit.csv">Open 41-video audit</a><br><a href="04_Data/y_junction_85_trials.csv">Open Y-junction data</a><br><a href="04_Data/c7_crossing_comparison_26_trials.csv">Open C7 crossing data</a></p></div></div>
    <h2>Results at a glance</h2><img src="03_Figures/13_grid_retention_effect.png" alt="Visible retention comparison"><p><small>The six new C7 crossing-only tables are separate from the 41 video-logged trials. See the speaker script and source manifest for exact provenance.</small></p>
    <h2>Folder map</h2><ul><li><a href="01_Presentation/deck.html">01_Presentation</a>: offline slides and Canva import ZIP</li><li>02_Videos: three Y-junction demonstrations and four representative full-grid raw/review pairs</li><li>03_Figures: the charts, corridor map and photographs</li><li>04_Data: summary CSVs, all 41 logged trial crossing tables and logs, and six manual C7 crossing tables</li><li>05_Talk: full script, likely questions and the detailed results guide</li></ul></main></body></html>"""
    (PACK / "OPEN_ME_FIRST.html").write_text(index, encoding="utf-8")
    (PACK / "README.txt").write_text(
        "Open OPEN_ME_FIRST.html in Chrome. The presentation is 01_Presentation/deck.html. "
        "Read SHOW_THIS_ORDER.md for the exact files and words to use. The four included full-grid raw videos are representative; "
        "all 41 trial logs and crossing tables are in 04_Data, and their original video locations are listed in 04_Data/all_41_trial_sources.csv.\n",
        encoding="utf-8")
    print(f"Judges pack ready: {PACK}")
    print(f"Included: {len(logged)} logged trial data records, 6 manual C7 tables, {len(video_manifest)} full-grid raw/review video pairs")


if __name__ == "__main__":
    main()
