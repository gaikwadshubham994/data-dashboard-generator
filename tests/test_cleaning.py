import pandas as pd
import pytest

from src.cleaning import (
    convert_type,
    drop_columns,
    drop_duplicate_rows,
    drop_rows_with_missing,
    fill_missing,
)


def test_drop_duplicate_rows():
    df = pd.DataFrame({"a": [1, 1, 2], "b": ["x", "x", "y"]})
    result = drop_duplicate_rows(df)
    assert len(result) == 2
    assert list(result.index) == [0, 1]


def test_drop_rows_with_missing_any_column():
    df = pd.DataFrame({"a": [1, None, 3], "b": ["x", "y", None]})
    assert len(drop_rows_with_missing(df)) == 1


def test_drop_rows_with_missing_in_subset():
    df = pd.DataFrame({"a": [1, None, 3], "b": ["x", "y", None]})
    assert len(drop_rows_with_missing(df, columns=["a"])) == 2


def test_fill_missing_mean():
    df = pd.DataFrame({"x": [1.0, None, 3.0]})
    result = fill_missing(df, "x", "mean")
    assert list(result["x"]) == [1.0, 2.0, 3.0]


def test_fill_missing_median():
    df = pd.DataFrame({"x": [1.0, None, 2.0, 100.0]})
    result = fill_missing(df, "x", "median")
    assert result["x"].iloc[1] == 2.0


def test_fill_missing_mode():
    df = pd.DataFrame({"c": ["a", "a", "b", None]})
    result = fill_missing(df, "c", "mode")
    assert result["c"].iloc[3] == "a"


def test_fill_missing_constant_text():
    df = pd.DataFrame({"c": ["a", None]})
    result = fill_missing(df, "c", "constant", "Unknown")
    assert result["c"].iloc[1] == "Unknown"


def test_fill_missing_constant_numeric():
    df = pd.DataFrame({"x": [1.0, None]})
    result = fill_missing(df, "x", "constant", "5")
    assert result["x"].iloc[1] == 5.0


def test_fill_missing_mean_on_text_raises():
    df = pd.DataFrame({"c": ["a", None]})
    with pytest.raises(ValueError, match="numeric"):
        fill_missing(df, "c", "mean")


def test_fill_missing_unknown_strategy_raises():
    df = pd.DataFrame({"x": [1.0, None]})
    with pytest.raises(ValueError, match="Unknown strategy"):
        fill_missing(df, "x", "magic")


def test_fill_missing_constant_without_value_raises():
    df = pd.DataFrame({"x": [1.0, None]})
    with pytest.raises(ValueError, match="Provide a value"):
        fill_missing(df, "x", "constant")


def test_fill_missing_unknown_column_raises():
    df = pd.DataFrame({"x": [1.0, None]})
    with pytest.raises(ValueError, match="not found"):
        fill_missing(df, "nope", "mean")


def test_fill_missing_does_not_change_original():
    df = pd.DataFrame({"x": [1.0, None]})
    fill_missing(df, "x", "mean")
    assert df["x"].isnull().sum() == 1


def test_drop_columns():
    df = pd.DataFrame({"a": [1], "b": [2], "c": [3]})
    result = drop_columns(df, ["a", "c"])
    assert list(result.columns) == ["b"]


def test_drop_columns_unknown_raises():
    df = pd.DataFrame({"a": [1]})
    with pytest.raises(ValueError, match="not found"):
        drop_columns(df, ["nope"])


def test_convert_to_number():
    df = pd.DataFrame({"x": ["1", "2", "abc"]})
    result = convert_type(df, "x", "number")
    assert result["x"].iloc[0] == 1.0
    assert pd.isna(result["x"].iloc[2])


def test_convert_to_date():
    df = pd.DataFrame({"d": ["2026-01-01", "not a date"]})
    result = convert_type(df, "d", "date")
    assert pd.api.types.is_datetime64_any_dtype(result["d"])
    assert pd.isna(result["d"].iloc[1])


def test_convert_to_text():
    df = pd.DataFrame({"x": [1, 2, 3]})
    result = convert_type(df, "x", "text")
    assert list(result["x"]) == ["1", "2", "3"]


def test_convert_unknown_type_raises():
    df = pd.DataFrame({"x": [1]})
    with pytest.raises(ValueError, match="Unknown type"):
        convert_type(df, "x", "banana")