"""Rename inspected source clips while recording their original names."""
from __future__ import annotations

import csv
from pathlib import Path

SOURCE = Path(__file__).resolve().parent.parent / "Data" / "captures"
MANIFEST = Path(__file__).resolve().parent / "renamed_videos_20261120.csv"
ROWS = [
    ("VID_20261119_224750_01_01_01.mp4", "20261119_224750__clear_network.mp4", "clear_network", "unverified", "", ""),
    ("VID_20261120_143149_01_01.mp4", "20261120_143149__clear_network_portrait.mp4", "clear_network", "unverified", "", ""),
    ("VID_20261120_144528_01.mp4", "20261120_144528__clear_network.mp4", "clear_network", "unverified", "", ""),
    ("VID_20261120_145635_01_01.mp4", "20261120_145635__clear_network.mp4", "clear_network", "unverified", "", ""),
    ("VID_20261120_150141_01_01.mp4", "20261120_150141__retained_clog_C7.mp4", "retained_clog", "unverified", "C7", ""),
    ("VID_20261120_162058_01_01.mp4", "20261120_162058__retained_clog_C8.mp4", "retained_clog", "unverified", "C8", ""),
    ("VID_20261120_171707_01.mp4", "20261120_171707__magnet_C8__retained_clog.mp4", "retained_clog", "confirmed_on", "C8", "20261120_114704_af0e"),
    ("VID_20261120_180513_01_01.mp4", "20261120_180513__magnet_C7__retained_clog.mp4", "retained_clog", "confirmed_on", "C7", "20261120_123509_d113"),
]


def main() -> None:
    for old, new, *_ in ROWS:
        if not (SOURCE / old).is_file() or (SOURCE / new).exists():
            raise RuntimeError(f"Expected original without a conflicting target: {old} -> {new}")
    for old, new, *_ in ROWS:
        (SOURCE / old).rename(SOURCE / new)
        print(f"{old} -> {new}")
    with MANIFEST.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(("original_name", "new_name", "visible_outcome",
                         "magnet_status", "observed_retained_corridor", "control_log_id"))
        writer.writerows(ROWS)


if __name__ == "__main__":
    main()
