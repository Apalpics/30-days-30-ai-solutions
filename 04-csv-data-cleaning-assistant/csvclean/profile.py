"""Profile a raw (all-text) DataFrame: what is wrong with each column, before any change."""

from __future__ import annotations

from collections import defaultdict

import pandas as pd

from .detect import infer_kind, is_id_column, is_missing, parse_date, parse_number, to_snake

MAX_EXAMPLES = 3


def _fits(value: str, kind: str, dayfirst: bool) -> bool:
    if kind in ("integer", "number"):
        return parse_number(value) is not None
    if kind == "date":
        return parse_date(value, dayfirst) is not None
    return True


def case_variants(values: list[str]) -> dict[str, list[str]]:
    """Group values that only differ by case or spacing, e.g. 'Shipped' / 'SHIPPED '."""
    groups: dict[str, set[str]] = defaultdict(set)
    for value in values:
        groups[" ".join(value.split()).casefold()].add(value.strip())
    return {key: sorted(found) for key, found in groups.items() if len(found) > 1}


def profile_column(name: str, raw: pd.Series, dayfirst: bool = True) -> dict:
    values = [str(v) for v in raw]
    present = [v.strip() for v in values if not is_missing(v)]
    kind = infer_kind(present, dayfirst)
    invalid = [v for v in present if not _fits(v, kind, dayfirst)]
    padded = sum(1 for v in values if v != v.strip())
    variants = case_variants(present) if kind == "text" and not is_id_column(name) else {}
    missing = len(values) - len(present)
    return {
        "name": name,
        "clean_name": to_snake(name),
        "type": kind,
        "missing": missing,
        "missing_pct": round(100 * missing / len(values), 1) if values else 0.0,
        "unique": len(set(present)),
        "invalid": len(invalid),
        "invalid_examples": sorted(set(invalid))[:MAX_EXAMPLES],
        "extra_spaces": padded,
        "case_variants": len(variants),
        "case_examples": list(variants.values())[:MAX_EXAMPLES],
    }


def profile(df: pd.DataFrame, dayfirst: bool = True) -> dict:
    """Return a JSON-friendly profile of a raw DataFrame read with read_raw_csv()."""
    stripped = df.apply(lambda col: col.map(lambda v: "" if is_missing(str(v)) else str(v).strip()))
    empty_rows = int((stripped == "").all(axis=1).sum())
    non_empty = stripped[~(stripped == "").all(axis=1)]
    return {
        "rows": len(df),
        "columns": len(df.columns),
        "empty_rows": empty_rows,
        "duplicate_rows": int(non_empty.duplicated().sum()),
        "column_profiles": [profile_column(c, df[c], dayfirst) for c in df.columns],
    }
