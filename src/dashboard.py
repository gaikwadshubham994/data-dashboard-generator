"""Suggest a starter set of charts based on the columns in a DataFrame."""
import pandas as pd
from pandas.api import types as pdt

from src.analysis import get_column_types

MAX_CATEGORIES = 12
MAX_PIE_CATEGORIES = 8


def _is_id_like(series: pd.Series) -> bool:
    """Integer columns where every value is unique (IDs) make poor charts."""
    return pdt.is_integer_dtype(series) and len(series) >= 10 and series.nunique() == len(series)


def _chart(chart_type, x, y=None, color=None, agg="sum", title=None) -> dict:
    return {"chart_type": chart_type, "x": x, "y": y, "color": color, "agg": agg, "title": title}


def suggest_charts(df: pd.DataFrame, max_charts: int = 6) -> list:
    """Return a list of chart settings that can be passed straight to build_chart()."""
    types = get_column_types(df)
    numeric = [c for c in types["numeric"] if not _is_id_like(df[c])]
    dates = types["datetime"]
    cats = [c for c in types["categorical"] if 2 <= df[c].nunique() <= MAX_CATEGORIES]
    pie_cats = [c for c in cats if df[c].nunique() <= MAX_PIE_CATEGORIES]

    charts = []

    # 1. Trend over time
    if dates and numeric:
        charts.append(_chart("line", dates[0], numeric[0], title=f"{numeric[0]} over time"))

    # 2. Total of the first measure per category
    if cats and numeric:
        charts.append(_chart("bar", cats[0], numeric[0], title=f"Total {numeric[0]} by {cats[0]}"))

    # 3. Share of rows per category (prefer a different column than the bar chart)
    if pie_cats:
        pie_col = pie_cats[1] if len(pie_cats) > 1 else pie_cats[0]
        charts.append(_chart("pie", pie_col, title=f"Share of rows by {pie_col}"))

    # 4. Relationship between the first two measures
    if len(numeric) >= 2:
        color = cats[0] if cats and df[cats[0]].nunique() <= MAX_PIE_CATEGORIES else None
        charts.append(_chart("scatter", numeric[0], numeric[1], color=color, title=f"{numeric[1]} vs {numeric[0]}"))

    # 5. Distribution of the first two measures
    for col in numeric[:2]:
        charts.append(_chart("histogram", col, title=f"Distribution of {col}"))

    return charts[:max_charts]