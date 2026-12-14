"""Column type detection, KPIs and data quality helpers."""
import warnings

import pandas as pd
from pandas.api import types as pdt


def _is_datetime_column(series: pd.Series) -> bool:
    if pdt.is_datetime64_any_dtype(series):
        return True
    if not (pdt.is_object_dtype(series) or pdt.is_string_dtype(series)):
        return False

    sample = series.dropna().astype(str).head(100)
    if sample.empty:
        return False

    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        parsed = pd.to_datetime(sample, errors="coerce")
    return parsed.notna().mean() >= 0.9


def get_column_types(df: pd.DataFrame) -> dict:
    """Split columns into numeric, datetime and categorical."""
    numeric, datetime_cols, categorical = [], [], []

    for col in df.columns:
        series = df[col]
        if pdt.is_bool_dtype(series):
            categorical.append(col)
        elif pdt.is_numeric_dtype(series):
            numeric.append(col)
        elif _is_datetime_column(series):
            datetime_cols.append(col)
        else:
            categorical.append(col)

    return {"numeric": numeric, "datetime": datetime_cols, "categorical": categorical}


def basic_kpis(df: pd.DataFrame) -> dict:
    """Headline numbers for the Overview tab."""
    total_cells = df.shape[0] * df.shape[1]
    missing_cells = int(df.isnull().sum().sum())

    return {
        "rows": int(df.shape[0]),
        "columns": int(df.shape[1]),
        "missing_cells": missing_cells,
        "missing_pct": round(missing_cells / total_cells * 100, 2) if total_cells else 0.0,
        "duplicate_rows": int(df.duplicated().sum()),
    }


def missing_report(df: pd.DataFrame) -> pd.DataFrame:
    """Missing values per column, worst first."""
    report = pd.DataFrame(
        {
            "column": df.columns,
            "missing": df.isnull().sum().values,
            "missing_pct": (df.isnull().mean() * 100).round(2).values,
        }
    )
    return report.sort_values("missing", ascending=False).reset_index(drop=True)


def numeric_summary(df: pd.DataFrame) -> pd.DataFrame:
    """describe() for numeric columns, rounded to 2 decimals."""
    numeric_cols = get_column_types(df)["numeric"]
    if not numeric_cols:
        return pd.DataFrame()
    return df[numeric_cols].describe().round(2)