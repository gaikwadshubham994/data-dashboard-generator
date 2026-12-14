"""Plotly chart builders for the Charts tab."""
import pandas as pd
import plotly.express as px
from pandas.api import types as pdt

CHART_TYPES = ("bar", "line", "scatter", "histogram", "box", "pie")
AGGREGATIONS = ("sum", "mean", "count", "min", "max")
THEME = "plotly_dark"
NEON_COLORS = ["#00ffcc", "#ff66cc", "#ffd166", "#6c9eff", "#b388ff", "#ff6b6b", "#7dff6b"]

def _aggregate(df: pd.DataFrame, x: str, y, color, agg: str):
    """Group by x (and color) and aggregate y. Returns (data, value_column)."""
    keys = [x] + ([color] if color and color != x else [])

    if y is None or agg == "count":
        data = df.groupby(keys, dropna=False).size().reset_index(name="count")
        return data, "count"

    if not pdt.is_numeric_dtype(df[y]):
        raise ValueError(f"'{agg}' needs a numeric Y column. Choose a numeric column or use 'count'.")

    data = df.groupby(keys, dropna=False)[y].agg(agg).reset_index()
    return data, y


def build_chart(df: pd.DataFrame, chart_type: str, x=None, y=None, color=None, agg: str = "sum", title=None):
    """Build a Plotly figure. Raises ValueError with a friendly message on bad input."""
    if chart_type not in CHART_TYPES:
        raise ValueError(f"Unknown chart type '{chart_type}'. Choose from {CHART_TYPES}.")
    if agg not in AGGREGATIONS:
        raise ValueError(f"Unknown aggregation '{agg}'. Choose from {AGGREGATIONS}.")
    if x is None and chart_type != "box":
        raise ValueError("Choose an X column.")

    for col in (x, y, color):
        if col is not None and col not in df.columns:
            raise ValueError(f"Column '{col}' not found.")

    if color == x:
        color = None

    if chart_type == "histogram":
        fig = px.histogram(df, x=x, color=color)

    elif chart_type == "box":
        if y is None:
            raise ValueError("A box plot needs a Y column (numeric).")
        fig = px.box(df, x=x, y=y, color=color)

    elif chart_type == "scatter":
        if y is None:
            raise ValueError("A scatter plot needs a Y column.")
        fig = px.scatter(df, x=x, y=y, color=color)

    elif chart_type == "bar":
        data, value = _aggregate(df, x, y, color, agg)
        fig = px.bar(data, x=x, y=value, color=color, barmode="group")

    elif chart_type == "line":
        data, value = _aggregate(df, x, y, color, agg)
        fig = px.line(data.sort_values(x), x=x, y=value, color=color, markers=True)

    else:  # pie
        data, value = _aggregate(df, x, y, None, agg)
        fig = px.pie(data, names=x, values=value)

    fig.update_layout(
        template=THEME,
        title=title or _default_title(chart_type, x, y, agg),
        colorway=NEON_COLORS,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
    )
    return fig


def _default_title(chart_type: str, x, y, agg: str) -> str:
    if chart_type == "histogram":
        return f"Distribution of {x}"
    if chart_type in ("scatter", "box") and y:
        return f"{y} vs {x}" if x else f"{y}"
    if y and agg != "count":
        return f"{agg.title()} of {y} by {x}"
    return f"Count by {x}"