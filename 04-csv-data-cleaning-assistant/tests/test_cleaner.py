import pandas as pd

from csvclean import clean, profile


def frame(rows, columns):
    return pd.DataFrame(rows, columns=columns, dtype=object)


def test_profile_finds_problems(raw):
    p = profile(raw)
    assert p["rows"] == 17
    assert p["empty_rows"] == 1
    assert p["duplicate_rows"] == 1
    cols = {c["clean_name"]: c for c in p["column_profiles"]}
    assert cols["order_date"]["type"] == "date"
    assert cols["order_date"]["invalid_examples"] == ["not sure"]
    assert cols["qty"]["invalid_examples"] == ["three"]
    assert cols["city"]["case_variants"] == 2
    assert cols["delivered_on"]["missing"] == 7


def test_clean_sample_file(raw):
    result = clean(raw)
    df = result.data
    assert len(df) == 15
    assert list(df.columns)[:3] == ["order_id", "order_date", "customer_id"]
    assert df["order_id"].is_unique
    assert str(df["qty"].dtype) == "Int64"
    assert df["unit_price"].dtype == "float64"
    assert pd.api.types.is_datetime64_any_dtype(df["order_date"])
    assert set(df["city"].dropna()) == {"Kuala Lumpur", "Petaling Jaya", "Shah Alam", "Cyberjaya", "Putrajaya"}
    assert set(df["status"]) == {"Delivered", "Shipped", "Pending", "Cancelled"}
    assert df.loc[df["order_id"] == 1002, "unit_price"].item() == 1049.0


def test_bad_values_become_blank_and_are_logged(raw):
    result = clean(raw)
    df = result.data
    assert pd.isna(df.loc[df["order_id"] == 1004, "qty"].item())
    assert pd.isna(df.loc[df["order_id"] == 1008, "order_date"].item())
    assert any("'three'" in change for change in result.changes)


def test_warnings_flag_but_do_not_change(raw):
    result = clean(raw)
    text = "\n".join(result.warnings)
    assert "negative value(s) (-5)" in text
    assert "1049" in text
    assert "'customer_id' looks like an ID column but has 1 blank" in text
    assert "repeat" not in text  # customers order more than once, that is fine
    assert -5 in result.data["qty"].dropna().tolist()


def test_duplicates_found_after_cleaning():
    df = frame([["a", "Shipped "], ["a", "shipped"], ["b", "Pending"]], ["Name", "Status"])
    result = clean(df)
    assert len(result.data) == 2
    assert "Removed 1 duplicate row(s)." in result.changes


def test_repeated_key_is_warned():
    rows = [[str(i), "x"] for i in range(1, 11)] + [["5", "y"]]
    result = clean(frame(rows, ["Order ID", "Item"]))
    assert any("1 value(s) repeat" in w for w in result.warnings)


def test_clean_file_reports_no_changes():
    df = frame([["a", "1"], ["b", "2"]], ["name", "score"])
    result = clean(df)
    assert result.changes == ["Converted 'score' to integers."]
    assert result.warnings == []


def test_duplicate_column_names_are_made_unique():
    df = pd.DataFrame([["1", "2"]], columns=["Price", "price "], dtype=object)
    assert list(clean(df).data.columns) == ["price", "price_2"]
