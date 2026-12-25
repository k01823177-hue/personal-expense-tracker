"""Settings page: currency, date format, theme."""

import streamlit as st

from frontend.api_client import get_setting, get_settings, set_setting


CURRENCY_SYMBOLS = {"₹": "₹ (Indian Rupee)", "$": "$ (US Dollar)", "£": "£ (British Pound)", "€": "€ (Euro)"}
DATE_FORMATS = {"DD/MM/YYYY": "DD/MM/YYYY", "MM/DD/YYYY": "MM/DD/YYYY", "YYYY-MM-DD": "YYYY-MM-DD"}


def render():
    st.markdown(
        '<h1>Settings <span class="accent">Preferences</span></h1>',
        unsafe_allow_html=True,
    )

    # Load current settings
    settings, err = get_settings()
    if err:
        st.error(err)
        settings = {}

    current_currency = settings.get("currency", "₹")
    current_date_format = settings.get("date_format", "DD/MM/YYYY")

    # Settings card
    st.markdown('<div class="glass sheet" style="padding:1.5rem 1.75rem;">', unsafe_allow_html=True)

    st.markdown('<div class="section-label">Currency</div>', unsafe_allow_html=True)
    currency = st.selectbox(
        "Currency symbol",
        options=list(CURRENCY_SYMBOLS.keys()),
        format_func=lambda c: CURRENCY_SYMBOLS[c],
        index=list(CURRENCY_SYMBOLS.keys()).index(current_currency) if current_currency in CURRENCY_SYMBOLS else 0,
        key="settings_currency",
    )

    st.markdown('<div class="section-label">Date format</div>', unsafe_allow_html=True)
    date_format = st.selectbox(
        "Date format",
        options=list(DATE_FORMATS.keys()),
        format_func=lambda f: f,
        index=list(DATE_FORMATS.keys()).index(current_date_format) if current_date_format in DATE_FORMATS else 0,
        key="settings_date_format",
    )

    col1, col2 = st.columns(2)
    if col1.button("Save settings", type="primary", use_container_width=True):
        _, err = set_setting("currency", currency)
        if err:
            st.error(err)
        _, err = set_setting("date_format", date_format)
        if err:
            st.error(err)
        if not err:
            st.success("Settings saved.")

    st.markdown('</div>', unsafe_allow_html=True)

    st.divider()

    st.markdown(
        '<div class="glass sheet" style="padding:1.5rem;">'
        '<div class="section-label">About</div>'
        '<p style="color:#CBD5E1; font-size:0.875rem; margin-bottom:0.5rem;">'
        'Personal Expense Tracker — Skill Lab project (1BCSK307)</p>'
        '<p style="color:#CBD5E1; font-size:0.875rem;">Built with Streamlit, FastAPI, and SQLite.</p>'
        '</div>',
        unsafe_allow_html=True,
    )

