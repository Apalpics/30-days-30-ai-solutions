"""Small, testable helpers for recognising missing values, numbers and dates."""

from __future__ import annotations

import re
from datetime import date, datetime

MISSING_TOKENS = {"", "na", "n/a", "nan", "null", "none", "nil", "-", "--", "?", "unknown"}

CURRENCY_PREFIXES = ("rm", "myr", "usd", "us$", "$", "€", "£")

DAY_FIRST_FORMATS = ("%Y-%m-%d", "%Y/%m/%d", "%d/%m/%Y", "%d-%m-%Y", "%d.%m.%Y", "%d %b %Y", "%d %B %Y")
MONTH_FIRST_FORMATS = ("%Y-%m-%d", "%Y/%m/%d", "%m/%d/%Y", "%m-%d-%Y", "%b %d %Y", "%B %d %Y")

# A value has to match the column's type this often before the column is converted.
TYPE_THRESHOLD = 0.8

_ID_NAME = re.compile(r"(^|_)(id|code|no)$")


def to_snake(name: str) -> str:
    """'  Order Date ' -> 'order_date', 'Unit Price (RM)' -> 'unit_price_rm'."""
    name = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", name.strip())
    name = re.sub(r"[^0-9a-zA-Z]+", "_", name).strip("_").lower()
    return name or "column"


def is_missing(value: str) -> bool:
    return value.strip().lower() in MISSING_TOKENS


def is_id_column(name: str) -> bool:
    return bool(_ID_NAME.search(to_snake(name)))


def parse_number(value: str) -> float | None:
    """Parse '1,049.00', 'RM 15.90', '$3' or '-5'. Returns None if it is not a number."""
    text = value.strip().lower().replace(" ", "")
    for prefix in CURRENCY_PREFIXES:
        if text.startswith(prefix):
            text = text[len(prefix):]
            break
    if re.fullmatch(r"-?\d{1,3}(,\d{3})+(\.\d+)?", text):
        text = text.replace(",", "")
    if not re.fullmatch(r"-?(\d+(\.\d*)?|\.\d+)", text):
        return None
    return float(text)


def has_leading_zero(value: str) -> bool:
    """Values like '0123' are codes or phone numbers, so they should stay text."""
    text = value.strip()
    return len(text) > 1 and text.startswith("0") and text.isdigit()


def parse_date(value: str, dayfirst: bool = True) -> date | None:
    text = re.sub(r"\s+", " ", value.strip())
    for fmt in DAY_FIRST_FORMATS if dayfirst else MONTH_FIRST_FORMATS:
        try:
            return datetime.strptime(text, fmt).date()
        except ValueError:
            continue
    return None


def infer_kind(values: list[str], dayfirst: bool = True) -> str:
    """Guess 'integer', 'number', 'date' or 'text' for a list of non-missing strings."""
    if not values:
        return "empty"
    if any(has_leading_zero(v) for v in values):
        return "text"
    numbers = [parse_number(v) for v in values]
    parsed = [n for n in numbers if n is not None]
    if len(parsed) / len(values) >= TYPE_THRESHOLD:
        return "integer" if all(n.is_integer() for n in parsed) else "number"
    dates = [parse_date(v, dayfirst) for v in values]
    if sum(d is not None for d in dates) / len(values) >= TYPE_THRESHOLD:
        return "date"
    return "text"
