import io

import streamlit as st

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
st.caption(f"{df.shape[0]:,} rows × {df.shape[1]} columns")
st.dataframe(df.head())