#!/usr/bin/env python3
"""Aggregate raw block-scaled PTQ benchmark observations from CSV."""

import argparse
import csv
import io
import math
import statistics
import sys
from pathlib import Path
from typing import Dict, Iterable, List, Sequence, TextIO, Tuple


IDENTITY_COLUMNS = [
    "method",
    "level",
    "gpu",
    "architecture",
    "dtype",
    "shape",
    "metric",
    "unit",
]
REQUIRED_COLUMNS = IDENTITY_COLUMNS + ["value", "run"]
SUMMARY_COLUMNS = IDENTITY_COLUMNS + ["count", "mean", "stdev", "min", "median", "max"]


def read_groups(stream: TextIO) -> Dict[Tuple[str, ...], List[float]]:
    reader = csv.DictReader(stream)
    if reader.fieldnames is None:
        raise ValueError("CSV is missing a header")
    missing = [column for column in REQUIRED_COLUMNS if column not in reader.fieldnames]
    if missing:
        raise ValueError("CSV is missing required columns: %s" % ", ".join(missing))

    groups: Dict[Tuple[str, ...], List[float]] = {}
    for line_number, row in enumerate(reader, start=2):
        empty = [column for column in REQUIRED_COLUMNS if not str(row.get(column, "")).strip()]
        if empty:
            raise ValueError("line %d has empty fields: %s" % (line_number, ", ".join(empty)))
        try:
            value = float(row["value"])
        except (TypeError, ValueError):
            raise ValueError("line %d has a non-numeric value" % line_number)
        if not math.isfinite(value):
            raise ValueError("line %d has a non-finite value" % line_number)
        key = tuple(str(row[column]).strip() for column in IDENTITY_COLUMNS)
        groups.setdefault(key, []).append(value)
    if not groups:
        raise ValueError("CSV contains no benchmark rows")
    return groups


def format_number(value: float) -> str:
    return "%.12g" % value


def write_summary(groups: Dict[Tuple[str, ...], List[float]], stream: TextIO) -> None:
    writer = csv.DictWriter(stream, fieldnames=SUMMARY_COLUMNS, lineterminator="\n")
    writer.writeheader()
    for key in sorted(groups):
        values = groups[key]
        row = dict(zip(IDENTITY_COLUMNS, key))
        row.update(
            {
                "count": str(len(values)),
                "mean": format_number(statistics.mean(values)),
                "stdev": format_number(statistics.stdev(values)) if len(values) > 1 else "0",
                "min": format_number(min(values)),
                "median": format_number(statistics.median(values)),
                "max": format_number(max(values)),
            }
        )
        writer.writerow(row)


def run_self_test() -> int:
    raw = io.StringIO(
        "method,level,gpu,architecture,dtype,shape,metric,value,unit,run\n"
        "candidate,single-kernel,GPU,sm120a,NVFP4,m1n1k1,latency_us,10,us,1\n"
        "candidate,single-kernel,GPU,sm120a,NVFP4,m1n1k1,latency_us,14,us,2\n"
    )
    groups = read_groups(raw)
    output = io.StringIO()
    write_summary(groups, output)
    rows = list(csv.DictReader(io.StringIO(output.getvalue())))
    if len(rows) != 1 or rows[0]["count"] != "2" or rows[0]["mean"] != "12":
        print("self-test failed", file=sys.stderr)
        return 1
    print("self-test passed")
    return 0


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", nargs="?", type=Path, help="Raw benchmark CSV.")
    parser.add_argument("--output", type=Path, help="Summary CSV (default: stdout).")
    parser.add_argument("--self-test", action="store_true", help="Run built-in aggregation tests.")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if args.self_test:
        return run_self_test()
    if args.input is None:
        print("error: provide an input CSV path or --self-test", file=sys.stderr)
        return 2

    try:
        with args.input.open("r", encoding="utf-8", newline="") as source:
            groups = read_groups(source)
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            with args.output.open("w", encoding="utf-8", newline="") as destination:
                write_summary(groups, destination)
        else:
            write_summary(groups, sys.stdout)
    except (OSError, ValueError) as error:
        print("error: %s" % error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
