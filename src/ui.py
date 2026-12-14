"""Shared UI helpers: custom styling for the Streamlit app."""
import streamlit as st

CUSTOM_CSS = """
<style>
    /* Metric cards */
    [data-testid="stMetric"] {
        background: #161b22;
        border: 1px solid #00ffcc55;
        border-radius: 10px;
        padding: 12px 16px;
    }

    /* Buttons */
    .stButton > button, .stDownloadButton > button {
        background-color: #00ffcc;
        color: #0d0d0d;
        border: none;
        border-radius: 10px;
        font-weight: bold;
    }
    .stButton > button:hover, .stDownloadButton > button:hover {
        background-color: #ff66cc;
        color: #0d0d0d;
    }
    .stButton > button:disabled, .stDownloadButton > button:disabled {
        background-color: #2a2f3a;
        color: #6b7280;
    }

    /* File uploader */
    [data-testid="stFileUploader"] section {
        border: 2px dashed #00ffcc;
        border-radius: 10px;
    }

    /* Tabs */
    button[data-baseweb="tab"] {
        font-weight: bold;
    }

    /* Headings */
    h1, h2, h3 {
        color: #00ffcc;
    }
</style>
"""


def apply_theme() -> None:
    """Inject the custom CSS. Call once, right after st.set_page_config()."""
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)