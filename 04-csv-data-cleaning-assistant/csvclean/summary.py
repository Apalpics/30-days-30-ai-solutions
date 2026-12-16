"""A short plain-English summary of the clean-up, from Claude or from offline rules."""

from __future__ import annotations

import json
import os

MODEL = "claude-sonnet-5-5"

SYSTEM_PROMPT = (
    "You are a careful data analyst. You receive a JSON report about a CSV file that was cleaned "
    "automatically. Write a short summary for the person who owns the file: 3 to 5 sentences on the "
    "state of the data and what was fixed, then 'Next steps:' with 2 or 3 bullet points about the "
    "warnings a human should check. Only use facts in the report. Do not invent numbers."
)


def offline_summary(report: dict) -> str:
    """Rule-based summary used when there is no API key, in tests and in the demo."""
    before, after = report["rows_before"], report["rows_after"]
    columns = report["profile"]["columns"]
    invalid = sum(c["invalid"] for c in report["profile"]["column_profiles"])
    missing_cols = [c for c in report["profile"]["column_profiles"] if c["missing_pct"] >= 10]
    lines = [
        f"The file had {before} rows and {columns} columns; {after} rows are left after cleaning.",
        f"I applied {len(report['changes'])} cleaning steps, and {invalid} value(s) did not match their column's type and were left blank.",
    ]
    if missing_cols:
        names = ", ".join(f"'{c['clean_name']}' ({c['missing_pct']}%)" for c in missing_cols)
        lines.append(f"Columns with 10% or more missing values: {names}.")
    if report["warnings"]:
        lines.append("Next steps:")
        lines += [f"- Check: {w}" for w in report["warnings"][:3]]
    else:
        lines.append("Nothing else needs a manual check.")
    return "\n".join(lines)


def ai_summary(report: dict, client=None) -> str:
    """Ask Claude for the summary. `client` can be a fake in tests."""
    if client is None:
        from anthropic import Anthropic

        client = Anthropic()
    facts = {k: report[k] for k in ("rows_before", "rows_after", "changes", "warnings")}
    facts["columns"] = [
        {k: c[k] for k in ("clean_name", "type", "missing_pct", "invalid", "invalid_examples")}
        for c in report["profile"]["column_profiles"]
    ]
    message = client.messages.create(
        model=MODEL,
        max_tokens=500,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": json.dumps(facts, indent=2, default=str)}],
    )
    return "".join(block.text for block in message.content if block.type == "text").strip()


def summarise(report: dict, offline: bool = False, client=None) -> tuple[str, str]:
    """Return (summary, mode). Falls back to the offline summary if the API call fails."""
    if offline or (client is None and not os.getenv("ANTHROPIC_API_KEY")):
        return offline_summary(report), "offline"
    try:
        return ai_summary(report, client), "claude"
    except Exception as error:  # network, auth or rate limit: the report must still be written
        return offline_summary(report) + f"\n\n(AI summary unavailable: {type(error).__name__})", "offline"
