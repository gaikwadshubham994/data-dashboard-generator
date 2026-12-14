"""Row filters used by the sidebar. Every function returns a new DataFrame."""
import warnings

import pandas as pd
from pandas.api import types as pdt


def _check_column(df: pd.DataFrame, column: str) -> None:
    if column not in df.columns:
        raise ValueError(f"Column '{column}' not found.")


def filter_numeric_range(df: pd.DataFrame, column: str, min_value, max_value) -> pd.DataFrame:
    """Keep rows where the column is between min and max (both included). Missing values are dropped."""
    _check_column(df, column)
    if not pdt.is_numeric_dtype(df[column]):
        raise ValueError(f"'{column}' is not a numeric column.")
    if min_value > max_value:
        raise ValueError("Minimum cannot be greater than maximum.")
    return df[df[column].between(min_value, max_value)]


def filter_date_range(df: pd.DataFrame, column: str, start, end) -> pd.DataFrame:
    """Keep rows whose date is between start and end (end day is included). Works on text or date columns."""
    _check_column(df, column)
    start_ts = pd.Timestamp(start)
    end_ts = pd.Timestamp(end)
    if start_ts > end_ts:
        raise ValueError("Start date cannot be after end date.")

    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        parsed = pd.to_datetime(df[column], errors="coerce")

    mask = (parsed >= start_ts) & (parsed < end_ts + pd.Timedelta(days=1))
    return df[mask]


def filter_categories(df: pd.DataFrame, column: str, values) -> pd.DataFrame:
    """Keep rows whose value is one of the given values."""
    _check_column(df, column)
    return df[df[column].isin(list(values))]


def apply_filters(df: pd.DataFrame, numeric=None, dates=None, categories=None) -> pd.DataFrame:
    """Apply several filters together.

    numeric:    {column: (min, max)}
    dates:      {column: (start, end)}
    categories: {column: [values]}
    """
    result = df
    for column, (low, high) in (numeric or {}).items():
        result = filter_numeric_range(result, column, low, high)
    for column, (start, end) in (dates or {}).items():
        result = filter_date_range(result, column, start, end)
    for column, values in (categories or {}).items():
        result = filter_categories(result, column, values)
    return result.reset_index(drop=True)