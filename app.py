import io

import pandas as pd
import streamlit as st

from src.analysis import basic_kpis, get_column_types, missing_report, numeric_summary
from src.charts import AGGREGATIONS, CHART_TYPES, build_chart
from src.cleaning import (
    convert_type,
    drop_columns,
    drop_duplicate_rows,
    drop_rows_with_missing,
    fill_missing,
)
from src.dashboard import suggest_charts
from src.filters import apply_filters
from src.loader import DataLoadError, load_data
from src.ui import apply_theme

st.set_page_config(page_title="Data Dashboard Generator", page_icon="📊", layout="wide")
apply_theme()

st.title("📊 Data Dashboard Generator")
st.markdown("**Upload your CSV or Excel file and instantly generate interactive dashboards.**")


@st.cache_data(show_spinner="Reading file...")
def cached_load(file_bytes: bytes, filename: str):
    buffer = io.BytesIO(file_bytes)
    buffer.size = len(file_bytes)  # lets the loader run its size check
    return load_data(buffer, filename)


def apply_change(new_df, message):
    """Save the cleaned data, log what was done, and refresh the page."""
    st.session_state.df = new_df
    st.session_state.log.append(message)
    st.rerun()


uploaded_file = st.file_uploader("Upload a CSV or Excel file", type=["csv", "xlsx"])

if uploaded_file is None:
    st.info("👆 Upload a file to get started.")
    st.stop()

try:
    loaded_df = cached_load(uploaded_file.getvalue(), uploaded_file.name)
except DataLoadError as e:
    st.error(f"❌ {e}")
    st.stop()

# Keep the working (cleaned) data in session_state so cleaning survives reruns
file_key = f"{uploaded_file.name}-{uploaded_file.size}"
if st.session_state.get("file_key") != file_key:
    st.session_state.file_key = file_key
    st.session_state.original_df = loaded_df
    st.session_state.df = loaded_df
    st.session_state.log = []

df = st.session_state.df
col_types = get_column_types(df)

st.success("✅ File uploaded successfully!")


# ---------------------------------------------------------------- Sidebar filters
numeric_filters, date_filters, category_filters = {}, {}, {}

with st.sidebar:
    st.header("🔎 Filters")
    st.caption("Filters apply to the Charts tab and the download below.")

    if col_types["numeric"]:
        with st.expander("Numeric ranges"):
            for col in col_types["numeric"]:
                series = df[col].dropna()
                if series.empty:
                    continue
                if pd.api.types.is_integer_dtype(df[col]):
                    lo, hi = int(series.min()), int(series.max())
                else:
                    lo, hi = float(series.min()), float(series.max())
                if lo == hi:
                    continue
                picked = st.slider(col, lo, hi, (lo, hi))
                if picked != (lo, hi):
                    numeric_filters[col] = picked

    if col_types["datetime"]:
        with st.expander("Date ranges"):
            for col in col_types["datetime"]:
                parsed = pd.to_datetime(df[col], errors="coerce").dropna()
                if parsed.empty:
                    continue
                d_min, d_max = parsed.min().date(), parsed.max().date()
                if d_min == d_max:
                    continue
                picked = st.date_input(col, value=(d_min, d_max), min_value=d_min, max_value=d_max)
                if len(picked) == 2 and tuple(picked) != (d_min, d_max):
                    date_filters[col] = tuple(picked)

    if col_types["categorical"]:
        with st.expander("Categories"):
            for col in col_types["categorical"]:
                options = sorted(df[col].dropna().unique(), key=str)
                if not options or len(options) > 50:
                    continue  # skip empty columns and ID-like columns
                picked = st.multiselect(col, options)
                if picked:
                    category_filters[col] = picked

    try:
        filtered_df = apply_filters(
            df, numeric=numeric_filters, dates=date_filters, categories=category_filters
        )
    except ValueError as e:
        st.error(str(e))
        filtered_df = df

    st.divider()
    st.write(f"Showing **{len(filtered_df):,}** of **{len(df):,}** rows")
    st.download_button(
        "⬇️ Download filtered data (CSV)",
        data=filtered_df.to_csv(index=False).encode("utf-8"),
        file_name="filtered_data.csv",
        mime="text/csv",
        disabled=filtered_df.empty,
    )

tab_dashboard, tab_overview, tab_cleaning, tab_charts = st.tabs(
    ["🚀 Dashboard", "📋 Overview", "🧹 Cleaning", "📊 Charts"]
)

# ---------------------------------------------------------------- Dashboard
with tab_dashboard:
    st.subheader("Auto dashboard")
    if filtered_df.empty:
        st.warning("No rows match the current filters.")
    else:
        if len(filtered_df) < len(df):
            st.caption(f"Using {len(filtered_df):,} of {len(df):,} rows (filters applied)")

        suggestions = suggest_charts(filtered_df)
        if not suggestions:
            st.info("Couldn't find columns to chart automatically. Try the Charts tab to build your own.")
        else:
            left, right = st.columns(2)
            for i, s in enumerate(suggestions):
                target = left if i % 2 == 0 else right
                try:
                    fig = build_chart(
                        filtered_df,
                        s["chart_type"],
                        x=s["x"],
                        y=s["y"],
                        color=s["color"],
                        agg=s["agg"],
                        title=s["title"],
                    )
                except ValueError as e:
                    target.warning(str(e))
                else:
                    target.plotly_chart(fig, key=f"auto_chart_{i}")

# ---------------------------------------------------------------- Overview
with tab_overview:
    if st.session_state.log:
        st.caption(f"Showing cleaned data ({len(st.session_state.log)} change(s) applied)")

    kpis = basic_kpis(df)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Rows", f"{kpis['rows']:,}")
    c2.metric("Columns", kpis["columns"])
    c3.metric(
        "Missing cells",
        f"{kpis['missing_cells']:,}",
        delta=f"{kpis['missing_pct']}% of all cells",
        delta_color="off",
    )
    c4.metric("Duplicate rows", f"{kpis['duplicate_rows']:,}")

    st.subheader("Data preview")
    st.dataframe(df.head(10))

    st.subheader("Column types")
    t1, t2, t3 = st.columns(3)
    t1.markdown("**🔢 Numeric**")
    t1.write(", ".join(col_types["numeric"]) or "None")
    t2.markdown("**📅 Date / time**")
    t2.write(", ".join(col_types["datetime"]) or "None")
    t3.markdown("**🔤 Categorical**")
    t3.write(", ".join(col_types["categorical"]) or "None")

    st.subheader("Data quality")
    if kpis["missing_cells"] == 0:
        st.success("No missing values found.")
    else:
        report = missing_report(df)
        st.dataframe(report[report["missing"] > 0])

    summary = numeric_summary(df)
    if not summary.empty:
        st.subheader("Numeric summary")
        st.dataframe(summary)

# ---------------------------------------------------------------- Cleaning
with tab_cleaning:
    # 1. Duplicates
    st.subheader("Duplicate rows")
    dup_count = int(df.duplicated().sum())
    st.write(f"Duplicate rows found: **{dup_count}**")
    if st.button("Remove duplicate rows", disabled=dup_count == 0):
        apply_change(drop_duplicate_rows(df), f"Removed {dup_count} duplicate row(s)")

    st.divider()

    # 2. Missing values
    st.subheader("Missing values")
    missing_cols = [c for c in df.columns if df[c].isnull().any()]
    if not missing_cols:
        st.success("No missing values.")
    else:
        fill_col = st.selectbox("Column", missing_cols, key="fill_col")
        n_missing = int(df[fill_col].isnull().sum())
        st.caption(f"{n_missing} missing value(s) in '{fill_col}'")

        is_numeric = fill_col in col_types["numeric"]
        strategies = ["mean", "median", "mode", "constant"] if is_numeric else ["mode", "constant"]
        strategy = st.selectbox("Fill with", strategies, key="fill_strategy")

        fill_value = None
        if strategy == "constant":
            fill_value = st.text_input("Value", key="fill_value")

        b1, b2 = st.columns(2)
        if b1.button("Fill missing values"):
            try:
                new_df = fill_missing(df, fill_col, strategy, fill_value)
            except ValueError as e:
                st.error(str(e))
            else:
                detail = f"'{fill_value}'" if strategy == "constant" else strategy
                apply_change(new_df, f"Filled {n_missing} missing value(s) in '{fill_col}' with {detail}")

        if b2.button("Drop rows with missing in this column"):
            apply_change(
                drop_rows_with_missing(df, [fill_col]),
                f"Dropped {n_missing} row(s) with missing '{fill_col}'",
            )

    st.divider()

    # 3. Change column type
    st.subheader("Change column type")
    conv_col = st.selectbox("Column", list(df.columns), key="conv_col")
    conv_type = st.selectbox("Convert to", ["number", "text", "date"], key="conv_type")
    st.caption("Values that can't be converted become missing.")
    if st.button("Convert"):
        apply_change(convert_type(df, conv_col, conv_type), f"Converted '{conv_col}' to {conv_type}")

    st.divider()

    # 4. Drop columns
    st.subheader("Drop columns")
    cols_to_drop = st.multiselect("Columns to remove", list(df.columns), key="drop_cols")
    if st.button("Drop selected columns", disabled=not cols_to_drop):
        apply_change(drop_columns(df, cols_to_drop), f"Dropped column(s): {', '.join(cols_to_drop)}")

    st.divider()

    # 5. Change log + reset
    st.subheader("Changes applied")
    if st.session_state.log:
        for i, entry in enumerate(st.session_state.log, start=1):
            st.write(f"{i}. {entry}")
    else:
        st.caption("No changes yet.")

    if st.button("↩️ Reset to original data", disabled=not st.session_state.log):
        st.session_state.df = st.session_state.original_df
        st.session_state.log = []
        st.rerun()


# ---------------------------------------------------------------- Charts
with tab_charts:
    st.subheader("Chart builder")
    NONE = "(none)"
    all_cols = list(df.columns)
    numeric_cols = col_types["numeric"]

    chart_type = st.selectbox("Chart type", CHART_TYPES, key="chart_type")

    c1, c2, c3 = st.columns(3)

    # X axis (optional only for box plots)
    if chart_type == "box":
        x = c1.selectbox("X axis (optional group)", [NONE] + all_cols, key="chart_x_box")
        x = None if x == NONE else x
    else:
        x = c1.selectbox("X axis", all_cols, key="chart_x")

    # Y axis (not used by histograms)
    y = None
    if chart_type != "histogram":
        y_default = all_cols.index(numeric_cols[0]) + 1 if numeric_cols else 0
        if chart_type in ("scatter", "box"):
            y_label = "Y axis"
        else:
            y_label = "Y axis (none = count rows)"
        y = c2.selectbox(y_label, [NONE] + all_cols, index=y_default, key="chart_y")
        y = None if y == NONE else y

    # Aggregation (only for charts that group data)
    agg = "sum"
    if chart_type in ("bar", "line", "pie"):
        agg = c3.selectbox("Aggregation", AGGREGATIONS, key="chart_agg")

    # Colour split (not for pie)
    color = None
    if chart_type != "pie":
        color = st.selectbox("Color by (optional)", [NONE] + col_types["categorical"], key="chart_color")
        color = None if color == NONE else color

    title = st.text_input("Chart title (optional)", key="chart_title")

    if filtered_df.empty:
        st.warning("No rows match the current filters.")
    else:

        if len(filtered_df) < len(df):
            st.caption(f"Using {len(filtered_df):,} of {len(df):,} rows (filters applied)")
        try:
            fig = build_chart(filtered_df, chart_type, x=x, y=y, color=color, agg=agg, title=title or None)
        except ValueError as e:
            st.warning(str(e))
        else:
            st.plotly_chart(fig)

