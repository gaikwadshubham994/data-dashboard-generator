import pandas as pd
import pytest

from src.filters import (
    apply_filters,
    filter_categories,
    filter_date_range,
    filter_numeric_range,
)


@pytest.fixture
def df():
    return pd.DataFrame(
        {
            "date": ["2026-01-05", "2026-01-12", "2026-02-03", "2026-02-18", "2026-03-07"],
            "region": ["North", "South", "East", "West", "North"],
            "sales": [1200.50, 450.00, 980.75, 300.20, 610.00],
            "units": [10, 25, 8, 40, 30],
        }
    )


def test_numeric_range_is_inclusive(df):
    result = filter_numeric_range(df, "sales", 450.0, 980.75)
    assert sorted(result["sales"]) == [450.0, 610.0, 980.75]


def test_numeric_range_drops_missing_values():
    df = pd.DataFrame({"x": [1.0, None, 3.0]})
    assert len(filter_numeric_range(df, "x", 0, 10)) == 2


def test_numeric_range_on_text_column_raises(df):
    with pytest.raises(ValueError, match="not a numeric"):
        filter_numeric_range(df, "region", 0, 1)


def test_numeric_range_min_greater_than_max_raises(df):
    with pytest.raises(ValueError, match="cannot be greater"):
        filter_numeric_range(df, "sales", 10, 5)


def test_numeric_range_unknown_column_raises(df):
    with pytest.raises(ValueError, match="not found"):
        filter_numeric_range(df, "nope", 0, 1)


def test_date_range_on_text_dates(df):
    result = filter_date_range(df, "date", "2026-02-01", "2026-02-28")
    assert list(result["region"]) == ["East", "West"]


def test_date_range_includes_whole_end_day():
    df = pd.DataFrame({"when": ["2026-02-18 15:30:00", "2026-02-19 00:00:00"]})
    result = filter_date_range(df, "when", "2026-02-01", "2026-02-18")
    assert len(result) == 1


def test_date_range_start_after_end_raises(df):
    with pytest.raises(ValueError, match="cannot be after"):
        filter_date_range(df, "date", "2026-03-01", "2026-02-01")


def test_date_range_ignores_unparseable_values():
    df = pd.DataFrame({"d": ["2026-01-01", "not a date"]})
    result = filter_date_range(df, "d", "2025-01-01", "2027-01-01")
    assert len(result) == 1


def test_filter_categories(df):
    result = filter_categories(df, "region", ["North"])
    assert len(result) == 2


def test_filter_categories_unknown_column_raises(df):
    with pytest.raises(ValueError, match="not found"):
        filter_categories(df, "nope", ["x"])


def test_apply_filters_combined(df):
    result = apply_filters(
        df,
        numeric={"sales": (400, 1000)},
        categories={"region": ["North", "South"]},
    )
    assert list(result["region"]) == ["South", "North"]


def test_apply_filters_without_filters_returns_everything(df):
    assert len(apply_filters(df)) == 5


def test_apply_filters_does_not_change_original(df):
    apply_filters(df, categories={"region": ["North"]})
    assert len(df) == 5