"""Apply the experimenter's 2026-11-22 exact-count correction with provenance.

The original count type is retained in each record. Historical MP4 filenames are
left unchanged so existing paths and review videos continue to resolve.
"""
import csv
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
LOGS = PROJECT.parent / "Data" / "trial-logs"
RESULTS = PROJECT.parent / "CV" / "results"
AUDIT = HERE / "end_frame_visual_audit.csv"
SOURCE = "experimenter_confirmed_exact_2026-11-22"

# Conservative last-frame visual lower bound. Each listed settled frame shows
# substantially more than twenty distinct metallic spheres in the network.
DENSE_20 = {
    "20261120_235943_2890", "20261121_003644_0b0e",
    "20261121_003938_5fbf", "20261121_004540_3823",
    "20261121_005006_e3ec", "20261121_010533_280c",
    "20261121_011929_b3e8", "20261121_014017_40e1",
    "20261121_014945_c6dc", "20261121_015309_bb5e",
    "20261121_015801_a5ca",
}


def update_json(path: Path, log_ids: set[str]) -> bool:
    data = json.loads(path.read_text(encoding="utf-8"))
    log_id = data.get("control_log_id") or data.get("id")
    if log_id not in log_ids or not isinstance(data.get("loaded_balls"), int):
        return False
    if "original_count_type" not in data:
        data["original_count_type"] = data.get("count_type", "exact" if data.get("loaded_balls_verified") else "estimated")
    if "original_loaded_balls_verified" not in data and "loaded_balls_verified" in data:
        data["original_loaded_balls_verified"] = data["loaded_balls_verified"]
    data["count_type"] = "exact"
    data["loaded_balls_verified"] = True
    data["loaded_count_source"] = SOURCE
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    return True


def main() -> None:
    with AUDIT.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    log_ids = {r["control_log_id"] for r in rows}
    for r in rows:
        if "original_loaded_count_verified" not in r:
            r["original_loaded_count_verified"] = r["loaded_count_verified"]
        r["loaded_count_verified"] = "True"
        r["loaded_count_source"] = SOURCE
        r["dense_group_at_least_20_visible"] = str(r["control_log_id"] in DENSE_20)
    assert sum(r["dense_group_at_least_20_visible"] == "True" for r in rows) == 11
    with AUDIT.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    changed_logs = sum(update_json(LOGS / f"{log_id}.json", log_ids) for log_id in log_ids)
    changed_records = sum(update_json(path, log_ids) for root in (RESULTS / "processed_trials", RESULTS / "iris_20261120") for path in root.glob("*/trial_record.json"))
    changed_tables = 0
    for path in (RESULTS / "processed_trials" / "trials.csv", RESULTS / "iris_20261120" / "trials.csv",
                 HERE / "source_tables" / "current_trials.csv", HERE / "source_tables" / "early_trials.csv"):
        if not path.is_file():
            continue
        with path.open(newline="", encoding="utf-8") as f:
            table = list(csv.DictReader(f))
        if not table:
            continue
        for row in table:
            if row.get("control_log_id") not in log_ids:
                continue
            if "original_loaded_balls_verified" not in row:
                row["original_loaded_balls_verified"] = row.get("loaded_balls_verified", "")
            row["loaded_balls_verified"] = "True"
            row["loaded_count_source"] = SOURCE
            changed_tables += 1
        fieldnames = list(dict.fromkeys(key for row in table for key in row))
        with path.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(table)
    print(f"Updated {changed_logs} control logs, {changed_records} analysis records, {changed_tables} table rows, and {len(rows)} audit rows")


if __name__ == "__main__":
    main()
