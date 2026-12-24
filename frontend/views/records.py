"""All Expenses screen with edit and delete."""

from datetime import date

import streamlit as st

from frontend.api_client import get_expenses, get_categories, update_expense, delete_expense


@st.dialog("Edit expense")
def edit_dialog(exp, cats):
    names = [c["name"] for c in cats]
    ids = {c["name"]: c["id"] for c in cats}
    current = next((c["name"] for c in cats if c["id"] == exp["category_id"]), names[0])
    key = exp["id"]

    title = st.text_input("Title", value=exp["title"], key=f"title_{key}")
    category = st.selectbox("Category", names, index=names.index(current), key=f"cat_{key}")
    amount = st.number_input("Amount", value=float(exp["amount"]), min_value=0.01,
                             step=0.01, format="%.2f", key=f"amount_{key}")
    status = st.selectbox("Status", ["Planned", "Paid"],
                          index=0 if exp["status"] == "Planned" else 1, key=f"status_{key}")
    day = st.date_input("Date", value=date.fromisoformat(exp["expense_date"]), key=f"date_{key}")

    save, cancel = st.columns(2)
    if save.button("Save", type="primary", use_container_width=True, key=f"save_{key}"):
        if not title.strip():
            st.error("Title is required.")
            return
        _, err = update_expense(key, {
            "title": title.strip(),
            "category_id": ids[category],
            "amount": float(amount),
            "expense_date": day.isoformat(),
            "status": status,
        })
        if err:
            st.error(err)
        else:
            st.rerun()
    if cancel.button("Cancel", use_container_width=True, key=f"cancel_{key}"):
        st.rerun()


@st.dialog("Delete expense")
def delete_dialog(exp):
    st.write(f"Are you sure you want to delete **{exp['title']}**?")
    st.caption(f"Amount: {exp['amount']} | Date: {exp['expense_date']}")
    yes, no = st.columns(2)
    if yes.button("Yes, delete", type="primary", use_container_width=True):
        _, err = delete_expense(exp["id"])
        if err:
            st.error(err)
        else:
            st.rerun()
    if no.button("Cancel", use_container_width=True):
        st.rerun()


def render():
    st.subheader("All expenses")

    expenses, err = get_expenses()
    if err:
        st.error(err)
        return
    if not expenses:
        st.info("No expenses yet. Add one from the Add Expense screen.")
        return

    cats, err = get_categories()
    if err:
        st.error(err)
        return
    names = {c["id"]: c["name"] for c in cats}

    st.write(f"{len(expenses)} expense(s)")
    for exp in expenses:
        with st.container(border=True):
            c1, c2, c3, c4 = st.columns([3, 2, 2, 2])
            c1.write(f"**{exp['title']}**")
            c1.caption(f"{names.get(exp['category_id'], exp['category_id'])}  |  {exp['expense_date']}")
            c2.write(f"**{exp['amount']}**")
            c2.caption(exp["status"])
            if c3.button("Edit", key=f"edit_{exp['id']}", use_container_width=True):
                edit_dialog(exp, cats)
            if c4.button("Delete", key=f"delete_{exp['id']}", use_container_width=True):
                delete_dialog(exp)
