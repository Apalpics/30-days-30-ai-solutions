import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from csvclean.io import read_raw_csv  # noqa: E402


@pytest.fixture
def sample_path() -> Path:
    return ROOT / "data" / "messy_orders.csv"


@pytest.fixture
def raw(sample_path):
    return read_raw_csv(sample_path)
