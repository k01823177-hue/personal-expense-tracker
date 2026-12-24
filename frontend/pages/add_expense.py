"""Add Expense screen."""

import streamlit as st
from frontend.api_client import get_categories, create_expense


def render():
    st.header("Add Expense")

    cats, err = get_categories()
    if err:
        st.error(err)
        return

    if not cats:
        st.warning("No categories available. Add a category first.")
        return

    cat_options = {c["name"]: c["id"] for c in cats}

    with st.form("add_expense_form", clear_on_submit=True):
        title = st.text_input("Title", placeholder="e.g. Coffee")
        category_name = st.selectbox("Category", options=list(cat_options.keys()))
        amount = st.number_input("Amount", min_value=0.01, step=0.01, format="%.2f")
        expense_date = st.date_input("Date")
        status = st.selectbox("Status", options=["Planned", "Paid"], index=0)
        submitted = st.form_submit_button("Add Expense")

    if submitted:
        if not title or not title.strip():
            st.error("Title is required.")
            return
        if amount <= 0:
            st.error("Amount must be positive.")
            return
        data, err = create_expense(
            title=title.strip(),
            category_id=cat_options[category_name],
            amount=float(amount),
            expense_date=expense_date.isoformat(),
            status=status,
        )
        if err:
            st.error(err)
        else:
            st.success(f"Expense '{data['title']}' added successfully.")
            st.rerun()
