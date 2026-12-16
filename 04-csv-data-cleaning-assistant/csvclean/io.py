"""Reading CSV files as plain text, so the cleaner decides what every value means."""

from __future__ import annotations

from pathlib import Path

import pandas as pd


def read_raw_csv(path: str | Path) -> pd.DataFrame:
    """Read every cell as a string and keep blanks as ''. Nothing is guessed by pandas."""
    df = pd.read_csv(path, dtype=str, keep_default_na=False, skip_blank_lines=False)
    return df.astype(object).fillna("")
