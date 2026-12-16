"""Build the JSON report and render it as Markdown."""

from __future__ import annotations

from .cleaner import CleanResult


def build_report(source: str, profile: dict, result: CleanResult) -> dict:
    return {
        "source": source,
        "rows_before": result.rows_before,
        "rows_after": len(result.data),
        "profile": profile,
        "types": result.types,
        "changes": result.changes,
        "warnings": result.warnings,
    }


def _cell(value) -> str:
    return str(value).replace("|", "\\|") if value not in (None, "", []) else "-"


def to_markdown(report: dict) -> str:
    p = report["profile"]
    lines = [
        f"# Data cleaning report: `{report['source']}`",
        "",
        "## Overview",
        "",
        "| | Before | After |",
        "|---|---|---|",
        f"| Rows | {report['rows_before']} | {report['rows_after']} |",
        f"| Columns | {p['columns']} | {p['columns']} |",
        f"| Empty rows | {p['empty_rows']} | 0 |",
        f"| Duplicate rows | {p['duplicate_rows']} | 0 |",
        "",
        "## Column profile (before cleaning)",
        "",
        "| Column | Detected type | Missing | Unique | Bad values | Extra spaces | Case variants |",
        "|---|---|---|---|---|---|---|",
    ]
    for c in p["column_profiles"]:
        bad = f"{c['invalid']} ({', '.join(c['invalid_examples'])})" if c["invalid"] else "0"
        lines.append(
            f"| `{c['clean_name']}` | {c['type']} | {c['missing']} ({c['missing_pct']}%) | {c['unique']} "
            f"| {_cell(bad)} | {c['extra_spaces']} | {c['case_variants']} |"
        )
    lines += ["", "## Changes made", ""]
    lines += [f"{i}. {change}" for i, change in enumerate(report["changes"], 1)]
    lines += ["", "## Worth checking by hand", ""]
    lines += [f"- {w}" for w in report["warnings"]] or ["- Nothing flagged."]
    if report.get("summary"):
        lines += ["", f"## Summary ({report.get('summary_mode', 'offline')} mode)", "", report["summary"]]
    return "\n".join(lines) + "\n"
