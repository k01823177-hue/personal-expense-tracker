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

    # Calculator keypad polish — injected after page.run() to override emotion CSS
    st.markdown("""
    <style>
    div[data-testid="stKey-glass_calc"] button[data-testid="stBaseButton-secondary"],
    div[data-testid="stKey-glass_calc"] button[data-testid="stBaseButton-primary"],
    div[data-testid="stKey-glass_calc"] .stButton > button[kind="secondary"],
    div[data-testid="stKey-glass_calc"] .stButton > button[kind="primary"] {
        box-sizing: border-box !important;
        width: 100% !important;
        max-width: 100% !important;
        overflow: hidden !important;
        text-overflow: ellipsis !important;
        white-space: nowrap !important;
        padding: 0.6rem 0.7rem !important;
        font-size: 0.875rem !important;
        border-radius: 8px !important;
        margin: 0 !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
    }
    </style>
    """, unsafe_allow_html=True)

    # Navigation polish — inline styles with !important to override emotion CSS
    st.markdown("""
    <script>
    (function() {
        function styleNav() {
            var links = document.querySelectorAll('a[data-testid="stSidebarNavLink"]');
            links.forEach(function(link) {
                link.setAttribute('style', 'background: transparent !important; border: none !important; border-radius: 8px !important; color: #94A3B8 !important; font-weight: 500 !important; font-size: 0.875rem !important; padding: 0.6rem 1rem !important; margin: 0 0.25rem !important; display: block !important; transition: all 0.2s ease !important;');
                link.onmouseover = function() {
                    this.setAttribute('style', 'background: rgba(255, 255, 255, 0.06) !important; border: none !important; border-radius: 8px !important; color: #E2E8F0 !important; font-weight: 500 !important; font-size: 0.875rem !important; padding: 0.6rem 1rem !important; margin: 0 0.25rem !important; display: block !important; transition: all 0.2s ease !important;');
                };
                link.onmouseout = function() {
                    if (!this.classList.contains('nav-active')) {
                        this.setAttribute('style', 'background: transparent !important; border: none !important; border-radius: 8px !important; color: #94A3B8 !important; font-weight: 500 !important; font-size: 0.875rem !important; padding: 0.6rem 1rem !important; margin: 0 0.25rem !important; display: block !important; transition: all 0.2s ease !important;');
                    }
                };
            });
            // Mark active link
            links.forEach(function(link) {
                if (window.location.pathname.includes(link.getAttribute('href').replace('http://127.0.0.1:8501', '')) ||
                    link.getAttribute('href') === window.location.href) {
                    link.classList.add('nav-active');
                    link.setAttribute('style', 'background: linear-gradient(135deg, #22D3EE 0%, #10B981 100%) !important; border: none !important; border-radius: 8px !important; color: #fff !important; font-weight: 500 !important; font-size: 0.875rem !important; padding: 0.6rem 1rem !important; margin: 0 0.25rem !important; display: block !important; transition: all 0.2s ease !important; box-shadow: 0 4px 12px -2px rgba(16, 185, 129, 0.35) !important;');
                }
            });
        }
        styleNav();
        var observer = new MutationObserver(styleNav);
        observer.observe(document.body, { childList: true, subtree: true });
    })();
    </script>
    """, unsafe_allow_html=True)

    st.html('<div class="foot">Personal Expense Tracker by Karthik P (1TD25CS139)</div>')


if __name__ == "__main__":
    main()
