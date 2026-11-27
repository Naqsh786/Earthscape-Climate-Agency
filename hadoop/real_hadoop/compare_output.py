"""Compare the real Hadoop Streaming output with the local simulation baseline.

The baseline is data/aggregates.csv, produced by hadoop/run_mapreduce.py from
data/clean_data.csv. The Hadoop run reads the same 9,130 records out of the 25
partitions in hadoop/hdfs_storage, so the 300 aggregate rows must match.

Usage, from the repository root:

    python hadoop/real_hadoop/compare_output.py
    python hadoop/real_hadoop/compare_output.py path/to/hadoop_output.csv path/to/baseline.csv

Why the loader is defensive: the baseline lines end with "\\r\\r\\n" (written by a
Windows text-mode handle) and Hadoop Streaming appends a TAB to every output line
(the reducer emits a CSV line as the key with an empty value). Both are stripped
here, then pandas sees a clean CSV.

Exit codes: 0 = PASS, 1 = FAIL.
"""

from __future__ import annotations

import io
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
PROJECT_ROOT = HERE.parents[1]

DEFAULT_HADOOP_OUTPUT = HERE / "output" / "hadoop_output.csv"
DEFAULT_BASELINE = PROJECT_ROOT / "data" / "aggregates.csv"

COLUMNS = [
    "region",
    "year_month",
    "avg_temp",
    "min_temp",
    "max_temp",
    "total_rain",
    "avg_rain",
    "avg_co2",
    "record_count",
]
NUMERIC = COLUMNS[2:]
KEY = ["region", "year_month"]
TOLERANCE = 0.01
MAX_SHOWN = 10


def load_csv(path: Path) -> pd.DataFrame:
    """Read a CSV whose lines may carry CR, CRCR or a trailing TAB."""
    if not path.is_file():
        raise SystemExit(f"[FAIL] file not found: {path}")

    text = path.read_bytes().decode("utf-8-sig")
    lines = [line.strip() for line in text.splitlines()]
    lines = [line for line in lines if line]
    if not lines:
        raise SystemExit(f"[FAIL] file is empty: {path}")

    frame = pd.read_csv(io.StringIO("\n".join(lines)))
    frame.columns = [str(name).strip() for name in frame.columns]
    for column in frame.columns:
        if frame[column].dtype == object:
            frame[column] = frame[column].astype(str).str.strip()
    return frame


def main(argv: list[str]) -> int:
    hadoop_path = Path(argv[1]) if len(argv) > 1 else DEFAULT_HADOOP_OUTPUT
    baseline_path = Path(argv[2]) if len(argv) > 2 else DEFAULT_BASELINE

    print("Hadoop output :", hadoop_path)
    print("baseline      :", baseline_path)
    print()

    hadoop = load_csv(hadoop_path)
    baseline = load_csv(baseline_path)

    problems: list[str] = []

    for label, frame in (("hadoop", hadoop), ("baseline", baseline)):
        missing = [c for c in COLUMNS if c not in frame.columns]
        extra = [c for c in frame.columns if c not in COLUMNS]
        if missing:
            problems.append(f"{label}: missing columns {missing}")
        if extra:
            problems.append(f"{label}: unexpected columns {extra}")

    if problems:
        print("Column comparison")
        for line in problems:
            print("  -", line)
        print()
        print("FAIL")
        return 1

    hadoop = hadoop[COLUMNS].copy()
    baseline = baseline[COLUMNS].copy()

    unparsable = 0
    for column in NUMERIC:
        before = hadoop[column].notna().sum()
        hadoop[column] = pd.to_numeric(hadoop[column], errors="coerce")
        unparsable += int(before - hadoop[column].notna().sum())
    for column in NUMERIC:
        baseline[column] = pd.to_numeric(baseline[column], errors="coerce")

    if unparsable:
        problems.append(f"hadoop: {unparsable} numeric value(s) could not be parsed")

    hadoop = hadoop.dropna(subset=NUMERIC[1:]) if len(hadoop) else hadoop
    baseline = baseline.dropna(subset=NUMERIC[1:]) if len(baseline) else baseline

    print(f"hadoop rows   : {len(hadoop)}")
    print(f"baseline rows : {len(baseline)}")
    print()

    if len(hadoop) != len(baseline):
        problems.append(f"row count differs: hadoop {len(hadoop)} vs baseline {len(baseline)}")

    for label, frame in (("hadoop", hadoop), ("baseline", baseline)):
        duplicates = frame.duplicated(subset=KEY, keep=False)
        if duplicates.any():
            sample = frame.loc[duplicates, KEY].head(5).to_dict("records")
            problems.append(f"{label}: duplicate keys, e.g. {sample}")

    hadoop_keys = set(map(tuple, hadoop[KEY].to_numpy()))
    baseline_keys = set(map(tuple, baseline[KEY].to_numpy()))
    only_hadoop = sorted(hadoop_keys - baseline_keys)
    only_baseline = sorted(baseline_keys - hadoop_keys)
    if only_hadoop:
        problems.append(f"keys only in hadoop output {len(only_hadoop)}, e.g. {only_hadoop[:5]}")
    if only_baseline:
        problems.append(f"keys only in baseline {len(only_baseline)}, e.g. {only_baseline[:5]}")

    merged = hadoop.merge(baseline, on=KEY, how="inner", suffixes=("_h", "_b"))
    print(f"matched keys  : {len(merged)}")

    differences: list[dict] = []
    for column in NUMERIC:
        left = merged[f"{column}_h"]
        right = merged[f"{column}_b"]
        delta = (left - right).abs()
        bad = delta > TOLERANCE
        for _, row in merged.loc[bad, KEY + [f"{column}_h", f"{column}_b"]].iterrows():
            differences.append(
                {
                    "region": row["region"],
                    "year_month": row["year_month"],
                    "column": column,
                    "hadoop": row[f"{column}_h"],
                    "baseline": row[f"{column}_b"],
                    "delta": abs(row[f"{column}_h"] - row[f"{column}_b"]),
                }
            )
        worst = delta.max() if len(delta) else float("nan")
        print(f"  {column:<12} max |delta| = {worst:.4f}  over tolerance: {int(bad.sum())}")

    print()
    if differences:
        differences.sort(key=lambda item: item["delta"], reverse=True)
        problems.append(f"{len(differences)} value(s) differ by more than {TOLERANCE}")
        print(f"First differences (max {MAX_SHOWN}):")
        for item in differences[:MAX_SHOWN]:
            print(
                f"  {item['region']} {item['year_month']} {item['column']}: "
                f"hadoop={item['hadoop']:.2f} baseline={item['baseline']:.2f} "
                f"delta={item['delta']:.4f}"
            )
        print()

    if problems:
        print("Problems")
        for line in problems:
            print("  -", line)
        print()
        print("FAIL")
        return 1

    print(f"All {len(hadoop)} rows match on keys and on every value within {TOLERANCE}")
    print("PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
