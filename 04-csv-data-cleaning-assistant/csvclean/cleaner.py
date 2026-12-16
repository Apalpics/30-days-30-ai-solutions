"""Clean a raw (all-text) DataFrame step by step and record every change."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field

import pandas as pd

from .detect import infer_kind, is_id_column, is_missing, parse_date, parse_number, to_snake

MAX_EXAMPLES = 3


@dataclass
class CleanResult:
    data: pd.DataFrame
    types: dict[str, str]
    changes: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    rows_before: int = 0


def _unique_names(names: list[str]) -> list[str]:
    seen: Counter[str] = Counter()
    result = []
    for name in names:
        seen[name] += 1
        result.append(name if seen[name] == 1 else f"{name}_{seen[name]}")
    return result


def _canonical(variants: Counter[str]) -> str:
    """Pick the most common spelling; on a tie prefer mixed case ('Kuala Lumpur')."""
    def key(item: tuple[str, int]) -> tuple:
        value, count = item
        mixed = value not in (value.upper(), value.lower())
        return (-count, not mixed, value)

    return sorted(variants.items(), key=key)[0][0]


def _convert(series: pd.Series, kind: str, dayfirst: bool) -> tuple[pd.Series, list[str]]:
    """Convert text to numbers or dates. Values that do not fit become missing."""
    bad: list[str] = []

    def number(value):
        if pd.isna(value):
            return None
        parsed = parse_number(value)
        if parsed is None:
            bad.append(value)
        return parsed

    def as_date(value):
        if pd.isna(value):
            return None
        parsed = parse_date(value, dayfirst)
        if parsed is None:
            bad.append(value)
        return parsed

    if kind == "date":
        return pd.to_datetime(series.map(as_date)), bad
    converted = pd.to_numeric(series.map(number), errors="coerce")
    if kind == "integer":
        converted = converted.round().astype("Int64")
    return converted, bad


def _is_category(present: pd.Series, distinct: int) -> bool:
    """A short list of repeated labels, like a status or city column."""
    return distinct <= 20 and distinct <= 0.5 * len(present)


def _mostly_title_case(groups: dict[str, Counter[str]]) -> bool:
    forms = [_canonical(variants) for variants in groups.values()]
    mixed = [f for f in forms if f not in (f.lower(), f.upper())]
    return len(mixed) >= 0.6 * len(forms)


def _examples(values: list[str]) -> str:
    unique = list(dict.fromkeys(values))[:MAX_EXAMPLES]
    return ", ".join(f"'{v}'" for v in unique)


def clean(raw: pd.DataFrame, dayfirst: bool = True) -> CleanResult:
    """Run every cleaning step on a DataFrame from read_raw_csv()."""
    df = raw.copy()
    result = CleanResult(data=df, types={}, rows_before=len(df))
    log = result.changes

    # 1. Column names
    new_names = _unique_names([to_snake(c) for c in df.columns])
    renamed = [f"'{old.strip()}' -> {new}" for old, new in zip(df.columns, new_names) if old != new]
    df.columns = new_names
    if renamed:
        log.append(f"Renamed {len(renamed)} column(s) to snake_case: {'; '.join(renamed)}.")

    # 2. Extra spaces
    padded = 0
    for col in df.columns:
        text = df[col].map(str)
        squeezed = text.map(lambda v: " ".join(v.split()))
        padded += int((text != squeezed).sum())
        df[col] = squeezed
    if padded:
        log.append(f"Trimmed extra spaces in {padded} cell(s).")

    # 3. Missing-value markers
    markers = Counter(v for col in df.columns for v in df[col] if v and is_missing(v))
    df = df.map(lambda v: None if is_missing(v) else v)
    if markers:
        shown = ", ".join(f"'{m}' x{n}" for m, n in markers.most_common())
        log.append(f"Turned {sum(markers.values())} missing-value marker(s) into real blanks ({shown}).")

    # 4. Empty rows
    empty = df.isna().all(axis=1)
    if empty.any():
        df = df[~empty]
        log.append(f"Removed {int(empty.sum())} completely empty row(s).")

    # 5. Types
    for col in df.columns:
        present = [v for v in df[col] if not pd.isna(v)]
        kind = infer_kind(present, dayfirst)
        result.types[col] = kind
        if kind in ("integer", "number", "date"):
            df[col], bad = _convert(df[col], kind, dayfirst)
            label = "dates (YYYY-MM-DD)" if kind == "date" else f"{kind}s"
            note = f" {len(bad)} value(s) could not be read and were left blank: {_examples(bad)}." if bad else ""
            log.append(f"Converted '{col}' to {label}.{note}")

    # 6. Inconsistent spelling of categories
    for col, kind in result.types.items():
        if kind != "text" or is_id_column(col):
            continue
        present = df[col].dropna()
        groups: dict[str, Counter[str]] = {}
        for value in present:
            groups.setdefault(value.casefold(), Counter())[value] += 1
        mapping = {}
        for variants in groups.values():
            if len(variants) > 1:
                target = _canonical(variants)
                mapping.update({v: target for v in variants if v != target})
        if _is_category(present, len(groups)) and _mostly_title_case(groups):
            for variants in groups.values():
                (only,) = variants if len(variants) == 1 else (None,)
                if only and only in (only.lower(), only.upper()) and only.title() != only:
                    mapping[only] = only.title()
        if mapping:
            changed = int(present.isin(mapping.keys()).sum())
            df[col] = df[col].map(lambda v: mapping.get(v, v) if not pd.isna(v) else None)
            targets = sorted(set(mapping.values()))
            log.append(
                f"Unified spelling in '{col}': {changed} value(s) changed to a single form "
                f"({', '.join(targets[:MAX_EXAMPLES])}{', ...' if len(targets) > MAX_EXAMPLES else ''})."
            )

    # 7. Duplicate rows (after cleaning, so 'Shipped ' and 'shipped' rows also match)
    duplicated = df.duplicated()
    if duplicated.any():
        df = df[~duplicated]
        log.append(f"Removed {int(duplicated.sum())} duplicate row(s).")

    df = df.reset_index(drop=True)
    result.data = df
    result.warnings = find_warnings(df, result.types)
    if not log:
        log.append("No changes were needed. The file was already clean.")
    return result


def find_warnings(df: pd.DataFrame, types: dict[str, str]) -> list[str]:
    """Things a person should look at. These are reported, never changed automatically."""
    warnings = []
    for col, kind in types.items():
        series = df[col]
        if is_id_column(col):
            missing = int(series.isna().sum())
            present = series.dropna()
            # Only a column that is almost all unique is meant to be a key; customer IDs repeat on purpose.
            repeats = int(present.duplicated().sum()) if present.nunique() >= 0.9 * len(present) else 0
            if missing:
                warnings.append(f"'{col}' looks like an ID column but has {missing} blank value(s).")
            if repeats:
                warnings.append(f"'{col}' looks like an ID column but {repeats} value(s) repeat.")
            continue
        if kind not in ("integer", "number"):
            continue
        values = series.dropna().astype(float)
        negatives = values[values < 0]
        if len(values) and 0 < len(negatives) <= 0.2 * len(values):
            warnings.append(f"'{col}' has {len(negatives)} negative value(s) ({_numbers(negatives)}) in a mostly positive column.")
        if len(values) >= 4:
            q1, q3 = values.quantile(0.25), values.quantile(0.75)
            spread = q3 - q1
            outliers = values[(values < q1 - 3 * spread) | (values > q3 + 3 * spread)] if spread else values[values != q1]
            outliers = outliers[outliers >= 0]
            if 0 < len(outliers) <= 0.2 * len(values):
                warnings.append(f"'{col}' has {len(outliers)} unusual value(s) worth checking ({_numbers(outliers)}).")
    return warnings


def _numbers(values: pd.Series) -> str:
    return ", ".join(f"{v:g}" for v in list(dict.fromkeys(values))[:MAX_EXAMPLES])
