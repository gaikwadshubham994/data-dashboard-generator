import pandas as pd
import pytest

from src.charts import build_chart
from src.dashboard import suggest_charts


@pytest.fixture
def df():
    return pd.DataFrame(
        {
            "date": ["2026-01-05", "2026-01-12", "2026-02-03", "2026-02-18", "2026-03-07"],
            "region": ["North", "South", "East", "West", "North"],
            "category": ["Electronics", "Clothing", "Electronics", "Grocery", "Clothing"],
            "sales": [1200.50, 450.00, 980.75, 300.20, 610.00],
            "units": [10, 25, 8, 40, 30],
        }
    )


def test_full_dataset_chart_types(df):
    types = [c["chart_type"] for c in suggest_charts(df)]
    assert types == ["line", "bar", "pie", "scatter", "histogram", "histogram"]


def test_line_chart_uses_first_date_and_first_number(df):
    line = suggest_charts(df)[0]
    assert (line["x"], line["y"]) == ("date", "sales")
    assert line["title"] == "sales over time"


def test_bar_chart_uses_first_category(df):
    bar = suggest_charts(df)[1]
    assert (bar["x"], bar["y"]) == ("region", "sales")


def test_pie_prefers_a_different_column_than_bar(df):
    pie = suggest_charts(df)[2]
    assert pie["x"] == "category"
    assert pie["y"] is None


def test_scatter_is_coloured_by_first_category(df):
    scatter = suggest_charts(df)[3]
    assert (scatter["x"], scatter["y"], scatter["color"]) == ("sales", "units", "region")


def test_only_numeric_columns():
    df = pd.DataFrame({"a": [1, 2, 3], "b": [4, 5, 6]})
    types = [c["chart_type"] for c in suggest_charts(df)]
    assert types == ["scatter", "histogram", "histogram"]


def test_only_one_text_column():
    df = pd.DataFrame({"c": ["a", "b", "a"]})
    types = [c["chart_type"] for c in suggest_charts(df)]
    assert types == ["pie"]


def test_id_like_column_is_skipped():
    df = pd.DataFrame({"id": list(range(1, 11)), "value": [1.5 * i for i in range(10)]})
    charts = suggest_charts(df)
    assert [c["chart_type"] for c in charts] == ["histogram"]
    assert charts[0]["x"] == "value"


def test_high_cardinality_text_column_is_skipped():
    df = pd.DataFrame(
        {
            "name": [f"person_{i}" for i in range(20)],
            "amount": [i + 0.5 for i in range(20)],
        }
    )
    charts = suggest_charts(df)
    assert [c["chart_type"] for c in charts] == ["histogram"]
    assert charts[0]["x"] == "amount"


def test_max_charts_limits_the_result(df):
    assert len(suggest_charts(df, max_charts=2)) == 2


def test_nothing_chartable_returns_empty_list():
    df = pd.DataFrame({"c": ["a", "a", "a"]})
    assert suggest_charts(df) == []


def test_every_suggestion_can_be_built(df):
    for c in suggest_charts(df):
        fig = build_chart(
            df,
            c["chart_type"],
            x=c["x"],
            y=c["y"],
            color=c["color"],
            agg=c["agg"],
            title=c["title"],
        )
        assert fig.layout.title.text == c["title"]