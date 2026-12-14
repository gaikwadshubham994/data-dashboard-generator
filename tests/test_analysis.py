import pandas as pd

from src.analysis import (
    basic_kpis,
    get_column_types,
    missing_report,
    numeric_summary,
)


def test_get_column_types_splits_correctly():
    df = pd.DataFrame(
        {
            "amount": [1.5, 2.5, 3.5],
            "when": ["2026-01-01", "2026-01-02", "2026-01-03"],
            "name": ["a", "b", "c"],
        }
    )
    types = get_column_types(df)
    assert types["numeric"] == ["amount"]
    assert types["datetime"] == ["when"]
    assert types["categorical"] == ["name"]


def test_real_datetime_dtype_is_detected():
    df = pd.DataFrame({"when": pd.to_datetime(["2026-01-01", "2026-01-02"])})
    assert get_column_types(df)["datetime"] == ["when"]


def test_bool_column_is_categorical():
    df = pd.DataFrame({"flag": [True, False, True]})
    types = get_column_types(df)
    assert types["categorical"] == ["flag"]
    assert types["numeric"] == []


def test_basic_kpis_counts_missing_and_duplicates():
    df = pd.DataFrame({"a": [1, 1, None], "b": ["x", "x", "y"]})
    kpis = basic_kpis(df)
    assert kpis["rows"] == 3
    assert kpis["columns"] == 2
    assert kpis["missing_cells"] == 1
    assert kpis["missing_pct"] == 16.67
    assert kpis["duplicate_rows"] == 1


def test_missing_report_sorted_worst_first():
    df = pd.DataFrame(
        {"a": [1, None, None], "b": [1, 2, None], "c": [1, 2, 3]}
    )
    report = missing_report(df)
    assert list(report["column"]) == ["a", "b", "c"]
    assert report.loc[0, "missing"] == 2
    assert report.loc[0, "missing_pct"] == 66.67


def test_numeric_summary_values():
    df = pd.DataFrame({"x": [1, 2, 3], "label": ["a", "b", "c"]})
    summary = numeric_summary(df)
    assert list(summary.columns) == ["x"]
    assert summary.loc["mean", "x"] == 2.0


def test_numeric_summary_empty_when_no_numeric_columns():
    df = pd.DataFrame({"label": ["a", "b"]})
    assert numeric_summary(df).empty