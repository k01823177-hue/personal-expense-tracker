"""Expenses: table of all records with search, filters, edit and delete."""

from datetime import date

import pandas as pd
import streamlit as st

from frontend.api_client import delete_expense, get_categories, get_expenses, update_expense
from frontend.ui import money


def finish(message: str):
    """Show a short message, clear the row selection and reload."""
    st.session_state["flash"] = message
    st.session_state["table_version"] = st.session_state.get("table_version", 0) + 1
    st.rerun()


@st.dialog("Edit expense")
def edit_dialog(exp, cats):
    names = [c["name"] for c in cats]
    ids = {c["name"]: c["id"] for c in cats}
    current = next((c["name"] for c in cats if c["id"] == exp["category_id"]), names[0])
    key = exp["id"]

    title = st.text_input("Title", value=exp["title"], key=f"title_{key}")
    category = st.selectbox("Category", names, index=names.index(current), key=f"cat_{key}")
    amount = st.number_input("Amount (₹)", value=float(exp["amount"]), min_value=0.01,
                             step=1.0, format="%.2f", key=f"amount_{key}")
    day = st.date_input("Date", value=date.fromisoformat(exp["expense_date"]),
                        format="DD/MM/YYYY", key=f"date_{key}")
    status = st.radio("Status", ["Planned", "Paid"], horizontal=True,
                      index=0 if exp["status"] == "Planned" else 1, key=f"status_{key}")

    if st.button("Save changes", type="primary", use_container_width=True, key=f"save_{key}"):
        if not title.strip():
            st.error("Enter a title.")
            return
        _, err = update_expense(key, {
            "title": title.strip(),
            "category_id": ids[category],
            "amount": round(float(amount), 2),
            "expense_date": day.isoformat(),
            "status": status,
        })
        if err:
            st.error(err)
        else:
            finish("Changes saved")


@st.dialog("Delete expense")
def delete_dialog(exp):
    st.write(f"Delete **{exp['title']}** ({money(exp['amount'])})? You cannot undo this.")
    yes, no = st.columns(2)
    if yes.button("Delete", type="primary", use_container_width=True):
        _, err = delete_expense(exp["id"])
        if err:
            st.error(err)
        else:
            finish("Expense deleted")
    if no.button("Keep it", use_container_width=True):
        st.rerun()


def render():
    st.title("Expenses")
    if "flash" in st.session_state:
        st.toast(st.session_state.pop("flash"))

    cats, err = get_categories()
    if err:
        st.error(err)
        return
    names = {c["id"]: c["name"] for c in cats}

    search, category, status = st.columns([3, 2, 2])
    text = search.text_input("Search title", placeholder="For example: lunch")
    chosen_category = category.selectbox("Category", ["All"] + list(names.values()))
    chosen_status = status.selectbox("Status", ["All", "Planned", "Paid"])
    with st.expander("Filter by date or amount"):
        a, b = st.columns(2)
        date_from = a.date_input("From date", value=None, format="DD/MM/YYYY")
        date_to = b.date_input("To date", value=None, format="DD/MM/YYYY")
        amount_min = a.number_input("Smallest amount (₹)", value=None, min_value=0.0)
        amount_max = b.number_input("Largest amount (₹)", value=None, min_value=0.0)

    expenses, err = get_expenses(
        text=text.strip() or None,
        category=None if chosen_category == "All" else chosen_category,
        status=None if chosen_status == "All" else chosen_status,
        date_from=date_from.isoformat() if date_from else None,
        date_to=date_to.isoformat() if date_to else None,
        amount_min=amount_min,
        amount_max=amount_max,
    )
    if err:
        st.error(err)
        return
    if not expenses:
        st.info("Nothing to show. Change the search or filters, or add an expense.")
        return

    total = sum(float(e["amount"]) for e in expenses)
    st.markdown(f"**{len(expenses)}** shown, adding up to **{money(total)}**")

    table = pd.DataFrame({
        "Date": [date.fromisoformat(e["expense_date"]) for e in expenses],
        "Title": [e["title"] for e in expenses],
        "Category": [names.get(e["category_id"], "") for e in expenses],
        "Status": [e["status"] for e in expenses],
        "Amount (₹)": [float(e["amount"]) for e in expenses],
    })
    colours = {"Paid": "color: #0F6B50", "Planned": "color: #8A5A10"}
    styled = table.style.map(colours.get, subset=["Status"]).format({"Amount (₹)": "{:,.2f}"})
    # A new key when the filters change keeps a ticked row from pointing at another record
    shown = ",".join(str(e["id"]) for e in expenses)
    event = st.dataframe(
        styled,
        hide_index=True,
        use_container_width=True,
        on_select="rerun",
        selection_mode="single-row",
        column_config={"Date": st.column_config.DateColumn(format="DD MMM YYYY")},
        key=f"table_{st.session_state.get('table_version', 0)}_{hash(shown)}",
    )

    picked = event.selection.rows
    if not picked:
        st.caption("Tick the box beside a row to edit or delete it.")
        return
    exp = expenses[picked[0]]
    label, edit, delete = st.columns([4, 1, 1], vertical_alignment="center")
    label.markdown(f"Selected: **{exp['title']}**")
    if edit.button("Edit", use_container_width=True):
        edit_dialog(exp, cats)
    if delete.button("Delete", use_container_width=True):
        delete_dialog(exp)
