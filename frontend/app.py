"""Streamlit frontend for Personal Expense Tracker."""

import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from frontend.api_client import health_check
from frontend.ui import CSS
from frontend.views import add_expense, calculator, charts, dashboard, records, settings


def main():
    st.set_page_config(page_title="Expense Tracker", page_icon="₹", layout="centered")
    st.markdown(CSS, unsafe_allow_html=True)

    add_page = st.Page(add_expense.render, title="Add expense", url_path="add")
    st.session_state["add_page"] = add_page
    page = st.navigation(
        [
            st.Page(dashboard.render, title="Overview", default=True),
            st.Page(charts.render, title="Charts", url_path="charts"),
            st.Page(records.render, title="Expenses", url_path="expenses"),
            add_page,
            st.Page(calculator.render, title="Calculator", url_path="calculator"),
            st.Page(settings.render, title="Settings", url_path="settings"),
        ],
        position="top",
    )

    ok, err = health_check()
    if not ok:
        st.error(f"The app cannot reach its server. {err}.")
        st.write("Close this tab, then double-click **run.bat** in the project folder.")
        st.stop()

    page.run()
    st.html('<div class="foot">Personal Expense Tracker by Karthik P (1TD25CS139)</div>')


if __name__ == "__main__":
    main()
