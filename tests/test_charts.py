import pandas as pd
import pytest

from src.charts import build_chart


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


def test_bar_sum_groups_by_x(df):
    fig = build_chart(df, "bar", x="region", y="sales", agg="sum")
    assert list(fig.data[0].x) == ["East", "North", "South", "West"]
    assert [float(v) for v in fig.data[0].y] == pytest.approx([980.75, 1810.5, 450.0, 300.2])


def test_bar_mean(df):
    fig = build_chart(df, "bar", x="region", y="sales", agg="mean")
    assert [float(v) for v in fig.data[0].y] == pytest.approx([980.75, 905.25, 450.0, 300.2])


def test_bar_count_without_y(df):
    fig = build_chart(df, "bar", x="region")
    assert [int(v) for v in fig.data[0].y] == [1, 2, 1, 1]


def test_line_is_sorted_by_x(df):
    fig = build_chart(df, "line", x="date", y="sales")
    assert list(fig.data[0].x) == [
        "2026-01-05",
        "2026-01-12",
        "2026-02-03",
        "2026-02-18",
        "2026-03-07",
    ]


def test_pie_chart(df):
    fig = build_chart(df, "pie", x="region", y="sales")
    assert fig.data[0].type == "pie"
    assert list(fig.data[0].labels) == ["East", "North", "South", "West"]


def test_histogram(df):
    fig = build_chart(df, "histogram", x="sales")
    assert fig.data[0].type == "histogram"


def test_scatter(df):
    fig = build_chart(df, "scatter", x="units", y="sales")
    assert fig.data[0].type == "scatter"


def test_box_with_only_y(df):
    fig = build_chart(df, "box", y="sales")
    assert fig.data[0].type == "box"


def test_color_splits_into_one_trace_per_value(df):
    fig = build_chart(df, "bar", x="region", y="sales", color="category")
    assert len(fig.data) == 3


def test_color_same_as_x_is_ignored(df):
    fig = build_chart(df, "bar", x="region", y="sales", color="region")
    assert len(fig.data) == 1


def test_default_title(df):
    fig = build_chart(df, "bar", x="region", y="sales", agg="sum")
    assert fig.layout.title.text == "Sum of sales by region"


def test_count_title(df):
    fig = build_chart(df, "bar", x="region")
    assert fig.layout.title.text == "Count by region"


def test_custom_title(df):
    fig = build_chart(df, "bar", x="region", y="sales", title="My chart")
    assert fig.layout.title.text == "My chart"


def test_scatter_needs_y(df):
    with pytest.raises(ValueError, match="needs a Y column"):
        build_chart(df, "scatter", x="units")


def test_box_needs_y(df):
    with pytest.raises(ValueError, match="needs a Y column"):
        build_chart(df, "box", x="region")


def test_unknown_chart_type(df):
    with pytest.raises(ValueError, match="Unknown chart type"):
        build_chart(df, "donut", x="region")


def test_unknown_aggregation(df):
    with pytest.raises(ValueError, match="Unknown aggregation"):
        build_chart(df, "bar", x="region", y="sales", agg="median")


def test_missing_x_raises(df):
    with pytest.raises(ValueError, match="Choose an X column"):
        build_chart(df, "bar", y="sales")


def test_unknown_column_raises(df):
    with pytest.raises(ValueError, match="not found"):
        build_chart(df, "bar", x="nope", y="sales")


def test_sum_on_text_column_raises(df):
    with pytest.raises(ValueError, match="numeric"):
        build_chart(df, "bar", x="region", y="category", agg="sum")