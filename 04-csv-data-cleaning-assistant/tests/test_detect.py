from datetime import date

import pytest

from csvclean.detect import infer_kind, is_id_column, is_missing, parse_date, parse_number, to_snake


@pytest.mark.parametrize(
    "name, expected",
    [(" Order Date ", "order_date"), ("Unit Price (RM)", "unit_price_rm"), ("customerID", "customer_id"), ("???", "column")],
)
def test_to_snake(name, expected):
    assert to_snake(name) == expected


@pytest.mark.parametrize("value", ["", " ", "N/A", "null", "-", "None", "unknown"])
def test_missing_markers(value):
    assert is_missing(value)


def test_real_values_are_not_missing():
    assert not is_missing("0")
    assert not is_missing("no")


@pytest.mark.parametrize(
    "value, expected",
    [("RM 1,049.00", 1049.0), ("$3", 3.0), ("-5", -5.0), ("4.2", 4.2), (".5", 0.5), ("three", None), ("1,2", None), ("12abc", None)],
)
def test_parse_number(value, expected):
    assert parse_number(value) == expected


def test_parse_date_day_first_and_month_first():
    assert parse_date("03/11/2026") == date(2026, 11, 3)
    assert parse_date("03/11/2026", dayfirst=False) == date(2026, 3, 11)
    assert parse_date("4 Nov 2026") == date(2026, 11, 4)
    assert parse_date("2026/11/06") == date(2026, 11, 6)
    assert parse_date("not sure") is None


def test_infer_kind():
    assert infer_kind(["1", "2", "3"]) == "integer"
    assert infer_kind(["1.5", "RM 2", "3", "4", "x"]) == "number"
    assert infer_kind(["2026-01-01", "02/01/2026"]) == "date"
    assert infer_kind(["Kuala Lumpur", "Shah Alam"]) == "text"
    assert infer_kind([]) == "empty"


def test_leading_zero_codes_stay_text():
    assert infer_kind(["0123", "0456", "789"]) == "text"


def test_id_columns():
    assert is_id_column("Order ID")
    assert is_id_column("product_code")
    assert not is_id_column("paid")
