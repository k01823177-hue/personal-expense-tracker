"""Search and Filter screen."""

import streamlit as st
from frontend.api_client import get_expenses, get_categories


def render():
    st.header("Search and Filter")

    cats, err = get_categories()
    if err:
        st.error(err)
        return

    col1, col2 = st.columns(2)
    with col1:
        text_filter = st.text_input("Search by title", placeholder="Enter keywords")
        status_filter = st.selectbox("Status", options=["All", "Planned", "Paid"], index=0)
        cat_names = ["All"] + [c["name"] for c in (cats or [])]
        cat_filter = st.selectbox("Category", options=cat_names, index=0)
    with col2:
        date_from = st.date_input("From date", value=None, key="search_from")
        date_to = st.date_input("To date", value=None, key="search_to")
        amount_min = st.number_input("Min amount", min_value=0.0, value=0.0, step=0.01, format="%.2f")
        amount_max = st.number_input("Max amount", min_value=0.0, value=0.0, step=0.01, format="%.2f")

    if st.button("Apply filters"):
        params = {}
        if text_filter:
            params["text"] = text_filter
        if status_filter != "All":
            params["status"] = status_filter
        if cat_filter != "All":
            params["category"] = cat_filter
        if date_from:
            params["date_from"] = date_from.isoformat()
        if date_to:
            params["date_to"] = date_to.isoformat()
        if amount_min > 0:
            params["amount_min"] = amount_min
        if amount_max > 0:
            params["amount_max"] = amount_max

        expenses, err = get_expenses(**params)
        if err:
            st.error(err)
            return
        st.session_state["filtered_expenses"] = expenses
        st.session_state["filter_applied"] = True

    if st.button("Clear filters"):
        st.session_state.pop("filtered_expenses", None)
        st.session_state.pop("filter_applied", None)
        st.rerun()

    expenses = st.session_state.get("filtered_expenses")
    if st.session_state.get("filter_applied") and expenses is not None:
        st.subheader(f"Results: {len(expenses)} expense(s)")
        if not expenses:
            st.info("No expenses match your filters.")
    elif expenses is None:
        expenses, err = get_expenses()
        if err:
            st.error(err)
            return
        st.subheader(f"All expenses: {len(expenses)}")

    if expenses:
        for exp in expenses:
            with st.container(border=True):
                c1, c2, c3 = st.columns([3, 2, 2])
                with c1:
                    st.write(f"**{exp['title']}**")
                    st.caption(f"Date: {exp['expense_date']}  |  Status: {exp['status']}")
                with c2:
                    st.write(f"**{exp['amount']}**")
                    st.caption(f"Category ID: {exp['category_id']}")
                with c3:
                    pass
