"""Command line entry point: python -m csvclean messy.csv -o cleaned.csv --report report.md"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .cleaner import clean
from .io import read_raw_csv
from .profile import profile
from .report import build_report, to_markdown
from .summary import summarise


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="csvclean", description="Profile a messy CSV file, clean it and write a report."
    )
    parser.add_argument("input", type=Path, help="the CSV file to clean")
    parser.add_argument("-o", "--output", type=Path, help="where to write the cleaned CSV (default: <input>_cleaned.csv)")
    parser.add_argument("--report", type=Path, help="write a Markdown report to this path")
    parser.add_argument("--json", type=Path, dest="json_path", help="write the full report as JSON to this path")
    parser.add_argument("--profile-only", action="store_true", help="only report problems, do not write a cleaned file")
    parser.add_argument("--month-first", action="store_true", help="read 03/11/2026 as 11 March (default is day first)")
    parser.add_argument("--offline", action="store_true", help="never call the API; use the rule-based summary")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    if not args.input.exists():
        print(f"File not found: {args.input}", file=sys.stderr)
        return 1
    try:
        from dotenv import load_dotenv

        load_dotenv()
    except ImportError:
        pass

    dayfirst = not args.month_first
    raw = read_raw_csv(args.input)
    before = profile(raw, dayfirst)
    result = clean(raw, dayfirst)
    report = build_report(args.input.name, before, result)
    report["summary"], report["summary_mode"] = summarise(report, offline=args.offline)

    print(f"Read {report['rows_before']} rows x {before['columns']} columns from {args.input.name}")
    print("\nChanges:")
    for change in report["changes"]:
        print(f"  - {change}")
    print("\nWorth checking:")
    for warning in report["warnings"] or ["Nothing flagged."]:
        print(f"  ! {warning}")
    print(f"\nSummary ({report['summary_mode']} mode):\n{report['summary']}")

    if not args.profile_only:
        output = args.output or args.input.with_name(f"{args.input.stem}_cleaned.csv")
        result.data.to_csv(output, index=False, date_format="%Y-%m-%d")
        print(f"\nCleaned file: {output} ({report['rows_after']} rows)")
    if args.report:
        args.report.write_text(to_markdown(report), encoding="utf-8")
        print(f"Report: {args.report}")
    if args.json_path:
        args.json_path.write_text(json.dumps(report, indent=2, default=str), encoding="utf-8")
        print(f"JSON report: {args.json_path}")
    return 0
