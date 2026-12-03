"""Build a visual-first 15-slide Canva import bundle from the audited results."""
from __future__ import annotations

import json
import shutil
import zipfile
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
OUT = HERE / "canva_deck_v2"
ASSETS = OUT / "assets"
OLD = HERE / "canva_deck" / "assets"
CV = HERE.parent.parent / "CV" / "results" / "processed_trials"


def copy(name: str, source: Path) -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, ASSETS / name)


def frame(log_id: str, name: str) -> None:
    path = next(CV.glob(f"{log_id}*/trial_record.json"))
    record = json.loads(path.read_text(encoding="utf-8"))
    x0, y0, x1, y1 = record["plate_box_px"]
    with Image.open(path.parent / "end_circle_candidates.png") as im:
        im.crop((x0, y0, x1, y1)).convert("RGB").save(ASSETS / name, quality=91)


def slide(index: int, label: str, notes: str, body: str, dark: bool = False) -> str:
    return (f'<section class="slide{" dark" if dark else ""}" data-document-role="page" '
            f'data-label="{label}" data-speaker-notes="{notes}">{body}'
            f'<div class="num">{index:02d}</div></section>')


def main() -> None:
    for name in ("rig.jpg", "corridor_map.jpg", "y_baseline.png", "y_blocked.png",
                 "upper_clog.jpg", "side_clog.jpg", "outlet_arch.jpg"):
        copy(name, OLD / name)
    for name, source in (
        ("baseline_graph.png", "01_unit_baseline_split.png"),
        ("queue_graph.png", "03_unit_queue_scaling.png"),
        ("redistribution_graph.png", "02_unit_redistribution.png"),
        ("audit_graph.png", "07_grid_visual_audit.png"),
        ("retention_graph.png", "13_grid_retention_effect.png"),
        ("topology_graph.png", "10_c6_c7_topology_vs_clog.png"),
        ("dense_graph.png", "09_dense_group_lower_bound.png"),
        ("c7_crossing_graph.png", "12_c7_crossing_comparison.png"),
        ("c7_clear.png", "c7_clear_end_frame.png"),
        ("c7_retained.png", "c7_retained_end_frame.png"),
    ):
        copy(name, HERE / source)
    frame("20261121_003644_0b0e", "c6_dense.jpg")
    frame("20261121_005006_e3ec", "c3_dense.jpg")
    frame("20261121_014945_c6dc", "c8_dense.jpg")

    pages = []
    pages.append(slide(1, "MAGNETO-GRID", "Hi, I’m Aarush, and this is MAGNETO-GRID. I wanted to study a simple question: when one route in a network blocks, where does the incoming flow go, and how much gets trapped before it can take another route?",
        '<img class="hero-image" src="assets/rig.jpg"><div class="hero-copy"><div class="eyebrow">IRIS NATIONAL FAIR</div><div class="rule"></div><h1>MAGNETO<br>GRID</h1><p class="subtitle">Where does flow go when a route blocks?</p><p class="presenter">Aarush</p></div>', True))
    pages.append(slide(2, "Where does blocked flow go?", "The question matters in systems such as traffic and power networks, although steel balls are only a physical analogue, not a miniature power grid. Models can calculate how load redistributes. I built a track where I could see a queue form, measure what it stores, and watch the other route carry flow. Point from the open Y to the stored queue and open branch.",
        '<div class="eyebrow">RESEARCH QUESTION</div><h2>Where does flow go, and how much is stored?</h2><div class="two" style="margin-top:22px"><div><img class="photo" src="assets/y_baseline.png"><div class="photo-label">Both branches open</div></div><div><img class="photo" src="assets/y_blocked.png"><div class="photo-label">A queue forms; the other branch carries flow</div></div></div>'))
    pages.append(slide(3, "Baseline measured over 25 trials", "I started with a two-branch Y-junction and ran 85 trials. In 25 open trials, Branch A received an average of 54.1% of the recovered balls. I measured the track’s natural bias before testing a blockage. Point at the mean and confidence band.",
        '<div class="eyebrow">Y-JUNCTION · 25 OPEN TRIALS</div><h2>First, measure the track’s natural split</h2><img class="wide-chart" src="assets/baseline_graph.png"><div class="note">Branch A mean 54.1% of recovered balls · 95% CI 53.5–54.8%</div>'))
    pages.append(slide(4, "Storage grows with corridor length", "I placed a gate 12, 34, or 42 millimetres from the junction, with 20 trials at each position. The farther the gate was from the junction, the more balls collected behind it. Queue size increased by about 1.09 balls per millimetre, while the other branch continued carrying flow. This measures storage, not the timing of diversion.",
        '<div class="eyebrow">Y-JUNCTION · 60 GATED TRIALS</div><h2>More corridor space held more balls</h2><div class="split-chart"><img src="assets/queue_graph.png"><div><div class="big">1.09</div><div class="big-caption">stored balls / mm</div><div class="minor">Gates at 12, 34 and 42 mm<br>20 trials at each position<br>Centred R² = 0.974</div><img class="mini-chart" src="assets/redistribution_graph.png"></div></div>'))
    pages.append(slide(5, "The built 12-corridor network", "Explain 25-degree tilt, one movable magnet, servo release, stepper and phone capture.",
        '<div class="eyebrow">FROM TWO ROUTES TO TWELVE</div><h2>The built 12-corridor network</h2><div class="two apparatus"><img src="assets/rig.jpg"><img src="assets/corridor_map.jpg"></div><div class="footer">3 mm balls　·　25° tilt　·　one movable electromagnet　·　automated release and recording</div>', True))
    pages.append(slide(6, "Trial design and exact input batches", "41 unique control-logged trials plus six later C7 crossing tables. The six tables have no source video or end-state label.",
        '<div class="eyebrow">12-CORRIDOR DATASET</div><h2>41 trials with control logs and video</h2><div class="metrics"><div><b>10</b><span>No magnet</span></div><div><b>31</b><span>Magnet active</span></div><div><b>160</b><span>Exact balls in every batch*</span></div></div><div class="method"><b>Additional crossing data</b><span>Six C7 CSV tables, kept separate from the video-audited counts</span></div><div class="tiny">* Experimenter correction: 160 balls, 25° tilt, 3-second feed. Six later tables have CSV only.</div>'))
    pages.append(slide(7, "Audited end states across 41 trials", "Point to the 0/10 and 14/26 bars. The difference is 53.8 percentage points. Exploratory Fisher p=0.0025 describes association, not magnetic causation; five incomplete magnet recordings are excluded.",
        '<div class="eyebrow">12-CORRIDOR · END-FRAME REVIEW</div><h2>Visible groups appeared more often with the magnet on</h2><img class="wide-chart audit" src="assets/retention_graph.png"><div class="note"><strong>0/10</strong> no magnet　　<strong>14/26</strong> settled magnet　　<strong>5</strong> incomplete magnet endings excluded</div>'))
    pages.append(slide(8, "Target location changes the pattern", "C6 had 5/5 settled with groups; C3 and C8 3/5; C7 3/8. C6 versus C7 two-sided Fisher p=0.075, post hoc. Their simple unweighted edge betweenness is equal. This is a hypothesis for a controlled repeat, not an established corridor effect.",
        '<div class="eyebrow">TARGET CORRIDOR COMPARISON</div><h2>C6: a visible group in all 5 settled trials</h2><div class="target-row"><img src="assets/c6_dense.jpg"><div class="target-metrics"><div><b>5 / 5</b><span>C6</span></div><div><b>3 / 5</b><span>C3 and C8 each</span></div><div><b>3 / 8</b><span>C7</span></div></div></div><div class="tiny">C6 vs C7: p = 0.075 (post hoc) · same simple edge betweenness · more matched runs needed</div>'))
    pages.append(slide(9, "Dense groups of at least 20 beads", "At least 20 individually visible spheres in 11 settled magnet recordings. A lower bound, not an exact count.",
        '<div class="eyebrow">RETENTION MAGNITUDE · CONSERVATIVE VISUAL LOWER BOUND</div><h2>At least 20 visible beads in 11 runs</h2><div class="dense-layout"><img class="dense-chart" src="assets/dense_graph.png"><div class="dense-frames"><img src="assets/c3_dense.jpg"><img src="assets/c8_dense.jpg"></div></div><div class="note">≥20 beads is ≥12.5% of the 160-ball input batch. Exact retained totals are not claimed.</div>'))
    pages.append(slide(10, "C7 target, two different endings", "Point to the clear and retained frames. Across settled C7: five clear, three groups.",
        '<div class="eyebrow">SAME TARGET · DIFFERENT ENDINGS</div><h2>Targeting C7 did not guarantee a clog</h2><div class="two compare"><div><img src="assets/c7_clear.png"><div class="photo-label">C7 run: clear</div></div><div><img src="assets/c7_retained.png"><div class="photo-label">C7 run: retained group</div></div></div><div class="note">Across eight settled C7 trials: 5 clear · 3 with visible groups</div>'))
    pages.append(slide(11, "C7 crossing comparison", "Point to the three trial groups. The combined C7 mean is 50.1 percent versus 50.8 percent without magnet. The six new runs have crossing CSVs only. This endpoint does not show an overall rerouting shift; a brief clog-window effect remains untested.",
        '<div class="eyebrow">C7 ROUTING · 26 CROSSING TABLES</div><h2>No overall shift toward the alternate inlet branch</h2><img class="wide-chart" src="assets/c7_crossing_graph.png"><div class="note">16 C7 magnet trials vs 10 no-magnet · mean difference −0.7 points · p = 0.844</div>'))
    pages.append(slide(12, "Retention location matters", "Upper corridor, side corridor, outlet throat are distinct physical locations. Do not label all as one failure mode.",
        '<div class="eyebrow">SPATIAL EVIDENCE</div><h2>Where balls stop matters too</h2><div class="three"><div><img src="assets/upper_clog.jpg"><div class="photo-label">Upper corridor</div></div><div><img src="assets/side_clog.jpg"><div class="photo-label">Side route</div></div><div><img src="assets/outlet_arch.jpg"><div class="photo-label">Outlet throat</div></div></div>'))
    pages.append(slide(13, "What the experiment establishes", "The Y-junction quantified queue storage. The full grid showed visible retention in some magnet runs, but the C7 crossing comparison showed no overall inlet-branch shift. Explain this difference directly.",
        '<div class="eyebrow">CONCLUSION</div><h2>What the experiment establishes</h2><div class="conclusion"><div><div class="caps">CONTROLLED Y-JUNCTION</div><b>1.09 balls/mm</b><p>Queue size scaled with available corridor length across 60 gated trials.</p></div><div><div class="caps">12-CORRIDOR END STATES</div><b>14 / 26</b><p>Settled magnet runs with a visible group; 0 / 10 no-magnet runs.</p></div></div><div class="next">C7 crossing result: no measured overall split change. Next: check rerouting during the actual clog window.</div>', True))
    pages.append(slide(14, "Appendix: C6 versus C7 topology", "Use only if asked about model comparison. The simple unweighted edge betweenness is equal, but C6 versus C7 retention is not statistically established: two-sided p=0.075. This graph is not a direct Motter-Lai test.",
        '<div class="eyebrow">APPENDIX · EXPLORATORY TARGET COMPARISON</div><h2>Same simple topology score, different observed endings</h2><img class="wide-chart" src="assets/topology_graph.png"><div class="note">C6: 5/5 visible groups　　C7: 3/8　　two-sided p = 0.075</div>'))
    pages.append(slide(15, "Appendix: all target outcomes", "Show the full audit if asked for all corridors. It includes ten no-magnet videos and 31 magnet videos, including five incomplete endings. Six later C7 crossing-only tables are not included because no end frame was supplied.",
        '<div class="eyebrow">APPENDIX · ALL VIDEO-AUDITED RUNS</div><h2>Every magnet target and the no-magnet control</h2><img class="wide-chart audit" src="assets/audit_graph.png"><div class="note">41 control-logged videos · 5 magnet endings incomplete · 6 later C7 CSV-only trials excluded</div>'))

    css = '''*{box-sizing:border-box}html,body{margin:0;background:#dce2e4;font-family:Arial,Helvetica,sans-serif;color:#14242d}.slide{position:relative;width:1280px;height:720px;overflow:hidden;padding:42px 58px;background:#f7f8f4;page-break-after:always}.dark{background:#14242d;color:white}.eyebrow{font-size:18px;letter-spacing:3.5px;font-weight:700;color:#007b82}.dark .eyebrow{color:#efd749}h1{font-size:82px;line-height:1.0;letter-spacing:-3px;margin:0}h2{font-size:42px;line-height:1.08;margin:9px 0 22px}.num{position:absolute;right:50px;bottom:20px;color:#829399;font-size:16px;font-weight:700}.dark .num{color:#b8c9cc}.hero-image{position:absolute;left:0;top:0;width:535px;height:720px;object-fit:cover;background:#e5d324}.hero-copy{position:absolute;left:590px;top:110px;width:620px}.rule{width:96px;height:5px;background:#e8d43a;margin:30px 0}.subtitle{font-size:28px;line-height:1.3;margin-top:34px}.presenter{font-size:23px;margin-top:100px}.two{display:grid;grid-template-columns:1fr 1fr;gap:25px}.two .photo{width:100%;height:455px;object-fit:contain;background:white;box-shadow:0 8px 26px #20323924}.photo-label{font-size:22px;font-weight:700;margin-top:12px}.wide-chart{display:block;width:1100px;height:510px;object-fit:contain;background:white;margin:auto;box-shadow:0 8px 24px #2032391b}.wide-chart.audit{height:495px}.note{font-size:20px;color:#39545d;margin-top:13px;text-align:center}.note strong{color:#007b82}.split-chart{display:grid;grid-template-columns:710px 400px;gap:30px}.split-chart>img{width:710px;height:510px;object-fit:contain;background:white}.big{font-size:82px;font-weight:800;color:#007b82;margin-top:6px}.big-caption{font-size:26px;font-weight:700}.minor{font-size:20px;color:#52676b;margin-top:8px}.mini-chart{width:400px;height:240px;object-fit:contain;background:white;margin-top:20px}.apparatus{grid-template-columns:435px 645px;gap:30px}.apparatus img{width:100%;height:495px;object-fit:contain;background:#fff}.footer{position:absolute;bottom:25px;left:58px;color:#c7d6d8;font-size:18px}.metrics{display:grid;grid-template-columns:220px 220px 1fr;gap:35px;margin:84px 0 70px}.metrics>div{background:#e8efea;border-top:7px solid #dfc739;padding:28px 22px;min-height:155px}.metrics b{display:block;color:#007b82;font-size:67px;line-height:1}.metrics span{display:block;font-size:20px;margin-top:10px}.method{border-top:2px solid #cbd7d5;padding-top:25px;font-size:21px}.method b{display:block;margin-bottom:15px}.method span{color:#39545d}.tiny{position:absolute;bottom:31px;left:58px;color:#6d7e80;font-size:16px}.target-row{display:grid;grid-template-columns:720px 1fr;gap:42px}.target-row>img{width:720px;height:490px;object-fit:contain;background:white}.target-metrics{display:flex;flex-direction:column;gap:22px;margin-top:12px}.target-metrics div{border-bottom:2px solid #cddbd6;padding-bottom:13px}.target-metrics b{display:block;color:#007b82;font-size:53px;line-height:1}.target-metrics span{font-size:21px}.dense-layout{display:grid;grid-template-columns:680px 420px;gap:25px}.dense-chart{width:680px;height:465px;object-fit:contain;background:white}.dense-frames{display:flex;flex-direction:column;gap:10px}.dense-frames img{width:420px;height:225px;object-fit:contain;background:white}.compare img{width:100%;height:462px;object-fit:contain;background:white}.three{display:grid;grid-template-columns:1fr 1fr 1fr;gap:23px;margin-top:26px}.three img{width:100%;height:453px;object-fit:cover;background:white}.conclusion{display:grid;grid-template-columns:1fr 1fr;gap:70px;margin-top:70px}.caps{font-size:19px;letter-spacing:2px;color:#ead645;font-weight:700}.conclusion b{display:block;font-size:63px;color:#efd749;margin:18px 0}.conclusion p{font-size:24px;line-height:1.3}.next{position:absolute;left:58px;bottom:65px;border-top:2px solid #4c696e;padding-top:22px;width:1120px;font-size:21px}'''
    html = '<!doctype html><html lang="en"><head><meta charset="utf-8"><title>MAGNETO-GRID | IRIS presentation</title><style>' + css + '</style></head><body>' + '\n'.join(pages) + '</body></html>'
    (OUT / "deck.html").write_text(html, encoding="utf-8")
    bundle = HERE / "MAGNETO_GRID_IRIS_Canva_revised.zip"
    with zipfile.ZipFile(bundle, "w", zipfile.ZIP_DEFLATED) as z:
        z.write(OUT / "deck.html", "deck.html")
        for path in ASSETS.iterdir():
            z.write(path, f"assets/{path.name}")
    print(f"Built {len(pages)} slides: {bundle}")


if __name__ == "__main__":
    main()
