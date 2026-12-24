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


def render_sidebar():
    st.sidebar.title("Expense Tracker")
    selection = st.sidebar.radio("Go to", list(PAGES.keys()))
    st.sidebar.divider()
    ok, err = health_check()
    if ok:
        st.sidebar.success("API: running")
    else:
        st.sidebar.error(f"API: {err}")
    return selection


def main():
    st.set_page_config(page_title="Personal Expense Tracker", page_icon=":moneybag:", layout="wide")
    selection = render_sidebar()
    page_func = PAGES[selection]
    page_func()


if __name__ == "__main__":
    main()
