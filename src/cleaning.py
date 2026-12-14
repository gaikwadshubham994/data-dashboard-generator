"""Data cleaning helpers. Every function returns a new DataFrame; the input is never changed."""
import warnings

import pandas as pd
from pandas.api import types as pdt

FILL_STRATEGIES = ("mean", "median", "mode", "constant")
TARGET_TYPES = ("number", "text", "date")


def _check_column(df: pd.DataFrame, column: str) -> None:
    if column not in df.columns:
        raise ValueError(f"Column '{column}' not found.")


def drop_duplicate_rows(df: pd.DataFrame) -> pd.DataFrame:
    """Remove fully duplicate rows (keeps the first one)."""
    return df.drop_duplicates().reset_index(drop=True)


def drop_rows_with_missing(df: pd.DataFrame, columns=None) -> pd.DataFrame:
    """Drop rows that have missing values (in the given columns, or in any column)."""
    return df.dropna(subset=columns).reset_index(drop=True)


def fill_missing(df: pd.DataFrame, column: str, strategy: str, value=None) -> pd.DataFrame:
    """Fill missing values in one column using mean, median, mode or a constant."""
    _check_column(df, column)
    if strategy not in FILL_STRATEGIES:
        raise ValueError(f"Unknown strategy '{strategy}'. Choose from {FILL_STRATEGIES}.")

    result = df.copy()
    series = result[column]

    if strategy in ("mean", "median"):
        if not pdt.is_numeric_dtype(series):
            raise ValueError(f"'{strategy}' works only on numeric columns.")
        fill_value = series.mean() if strategy == "mean" else series.median()
    elif strategy == "mode":
        modes = series.mode(dropna=True)
        if modes.empty:
            raise ValueError(f"Column '{column}' has no values to take a mode from.")
        fill_value = modes.iloc[0]
    else:  # constant
        if value is None or value == "":
            raise ValueError("Provide a value for the 'constant' strategy.")
        fill_value = value
        if pdt.is_numeric_dtype(series):
            try:
                fill_value = float(value)
            except (TypeError, ValueError):
                raise ValueError("Enter a number for a numeric column.")

    result[column] = series.fillna(fill_value)
    return result


def drop_columns(df: pd.DataFrame, columns) -> pd.DataFrame:
    """Remove the given columns."""
    columns = list(columns)
    for col in columns:
        _check_column(df, col)
    return df.drop(columns=columns)


def convert_type(df: pd.DataFrame, column: str, target: str) -> pd.DataFrame:
    """Convert a column to number, text or date. Values that can't be converted become missing."""
    _check_column(df, column)
    if target not in TARGET_TYPES:
        raise ValueError(f"Unknown type '{target}'. Choose from {TARGET_TYPES}.")

    result = df.copy()
    if target == "number":
        result[column] = pd.to_numeric(result[column], errors="coerce")
    elif target == "date":
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            result[column] = pd.to_datetime(result[column], errors="coerce")
    else:  # text
        result[column] = result[column].map(lambda v: v if pd.isna(v) else str(v))
    return result