import io

import streamlit as st

from src.analysis import basic_kpis, get_column_types, missing_report, numeric_summary
from src.loader import DataLoadError, load_data

st.set_page_config(page_title="Data Dashboard Generator", page_icon="📊", layout="wide")

st.title("📊 Data Dashboard Generator")
st.markdown("**Upload your CSV or Excel file and instantly generate interactive dashboards.**")


@st.cache_data(show_spinner="Reading file...")
def cached_load(file_bytes: bytes, filename: str):
    buffer = io.BytesIO(file_bytes)
    buffer.size = len(file_bytes)  # lets the loader run its size check
    return load_data(buffer, filename)


uploaded_file = st.file_uploader("Upload a CSV or Excel file", type=["csv", "xlsx"])

if uploaded_file is None:
    st.info("👆 Upload a file to get started.")
    st.stop()

try:
    df = cached_load(uploaded_file.getvalue(), uploaded_file.name)
except DataLoadError as e:
    st.error(f"❌ {e}")
    st.stop()

st.success("✅ File uploaded successfully!")

col_types = get_column_types(df)

(tab_overview,) = st.tabs(["📋 Overview"])

with tab_overview:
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