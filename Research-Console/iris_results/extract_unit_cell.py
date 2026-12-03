"""Extract the 85 individual unit-cell trials from Appendix A of the proposal.

Run with a Python environment containing pypdf. Extraction fails if the table
shape changes, rather than silently publishing a partial set of trials.
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

from pypdf import PdfReader


def extract(pdf: Path) -> list[dict]:
    pages = PdfReader(str(pdf)).pages
    text = re.sub(r"\s+", " ", " ".join(page.extract_text() or "" for page in pages[18:21]))
    first_gate = text.index("Gate 1 (x = 12 mm)")
    baseline = re.findall(
        r"\b(\d{2})\s+(\d{2})\s+(\d{2})\s+(\d{3})\s+\d+\.\d+\s+\(\d+/\d+\)\s+(\d+\.\d+)\s+(\d+\.\d+)",
        text[:first_gate],
    )
    if len(baseline) != 25:
        raise ValueError(f"Expected 25 baseline rows, found {len(baseline)}")
    rows = []
    for run, branch_a, branch_b, total, duration, flux in baseline:
        a, b, recovered = int(branch_a), int(branch_b), int(total)
        if a + b != recovered:
            raise ValueError(f"Baseline run {run}: count mismatch")
        rows.append({"condition": "baseline", "run": int(run), "branch_a": a,
                     "branch_b": b, "stored_queue_a": 0, "total_recovered": recovered,
                     "duration_s": float(duration), "reported_flux_beads_s": float(flux),
                     "gate_distance_mm": None, "sensor_a": None})
    for gate, distance in ((1, 12), (2, 34), (3, 42)):
        start = text.index(f"Gate {gate} (x = {distance} mm)")
        end = text.find(f"Gate {gate + 1} (x = ", start + 1) if gate < 3 else len(text)
        found = re.findall(r"\b(\d{2})\s+(\d{2,3})\s+(\d{2})\s+(STARVED|CLOGGED)\s+(\d{3})\b",
                           text[start:end])
        if len(found) != 20:
            raise ValueError(f"Gate {gate}: expected 20 rows, found {len(found)}")
        for run, branch_b, stored, sensor, total in found:
            b, queue, recovered = int(branch_b), int(stored), int(total)
            if b + queue != recovered:
                raise ValueError(f"Gate {gate} run {run}: count mismatch")
            rows.append({"condition": f"gate_{gate}", "run": int(run), "branch_a": None,
                         "branch_b": b, "stored_queue_a": queue,
                         "total_recovered": recovered, "duration_s": None,
                         "reported_flux_beads_s": None, "gate_distance_mm": distance,
                         "sensor_a": sensor})
    if len(rows) != 85:
        raise ValueError(f"Expected 85 unit-cell trials, found {len(rows)}")
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("proposal", type=Path)
    parser.add_argument("--output", type=Path, default=Path(__file__).with_name("unit_cell_trials.json"))
    args = parser.parse_args()
    args.output.write_text(json.dumps(extract(args.proposal), indent=2) + "\n", encoding="utf-8")
    print(f"Extracted 85 rows to {args.output}")
