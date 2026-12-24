"""Streamlit frontend for Personal Expense Tracker."""

import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from frontend.api_client import health_check
from frontend.views.add_expense import render as render_add
from frontend.views.records import render as render_records
from frontend.views.search import render as render_search
from frontend.views.dashboard import render as render_dashboard

PAGES = {
    "Dashboard": render_dashboard,
    "Add Expense": render_add,
    "All Expenses": render_records,
    "Search and Filter": render_search,
}

PAGE_CSS = """
<style>
.block-container { padding-top: 1.5rem; }
.stAlert { margin-top: 1rem; }
div[data-testid="stMetricValue"] { font-size: 1.8rem; }
</style>
"""


def render_api_banner():
    ok, err = health_check()
    if ok:
        st.success("API is running", icon="✅")
    else:
        st.error(f"API is not running: {err}", icon="⚠️")
        st.info("Start the backend: run.bat or `python -m uvicorn backend.main:app --port 8000`")


def render_sidebar():
    st.sidebar.title(":moneybag: Expense Tracker")
    selection = st.sidebar.radio("Go to", list(PAGES.keys()))
    st.sidebar.divider()
    st.sidebar.caption("Personal Expense Tracker — Karthik P, 1TD25CS139")
    return selection


def main():
    st.set_page_config(page_title="Personal Expense Tracker", page_icon="💰", layout="wide")
    st.markdown(PAGE_CSS, unsafe_allow_html=True)
    selection = render_sidebar()

    st.title(selection)
    render_api_banner()
    st.divider()

    page_func = PAGES[selection]
    page_func()


if __name__ == "__main__":
    main()
