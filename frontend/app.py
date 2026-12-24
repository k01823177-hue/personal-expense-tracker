"""Streamlit frontend for Personal Expense Tracker."""

import streamlit as st

from frontend.api_client import health_check
from frontend.pages.add_expense import render as render_add
from frontend.pages.records import render as render_records
from frontend.pages.search import render as render_search
from frontend.pages.dashboard import render as render_dashboard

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
        st.success("API is running", icon=":white_check_mark:")
    else:
        st.error(f"API is not running: {err}", icon=":warning:")
        st.info("Start the backend: run.bat or `python -m uvicorn backend.main:app --port 8000`")


def render_sidebar():
    st.sidebar.title(":moneybag: Expense Tracker")
    selection = st.sidebar.radio("Go to", list(PAGES.keys()))
    st.sidebar.divider()
    st.sidebar.caption("Personal Expense Tracker — Karthik P, 1TD25CS139")
    return selection


def main():
    st.set_page_config(page_title="Personal Expense Tracker", page_icon=":moneybag:", layout="wide")
    st.markdown(PAGE_CSS, unsafe_allow_html=True)
    selection = render_sidebar()

    st.title(selection)
    render_api_banner()
    st.divider()

    page_func = PAGES[selection]
    page_func()


if __name__ == "__main__":
    main()
