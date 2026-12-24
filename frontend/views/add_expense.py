"""Add expense form."""

import streamlit as st

from frontend.api_client import create_expense, get_categories
from frontend.ui import money


def render():
    st.title("Add expense")
    if "added" in st.session_state:
        st.success(st.session_state.pop("added"))

    cats, err = get_categories()
    if err:
        st.error(err)
        return
    ids = {c["name"]: c["id"] for c in cats}

    # A new form number empties the fields after a successful save
    n = st.session_state.get("form_number", 0)
    if "prefill_amount" in st.session_state:
        st.session_state[f"new_amount_{n}"] = st.session_state.pop("prefill_amount")
    with st.form(f"add_{n}"):
        title = st.text_input("Title", placeholder="For example: Bus pass", key=f"new_title_{n}")
        left, right = st.columns(2)
        category = left.selectbox("Category", list(ids), key=f"new_cat_{n}")
        amount = right.number_input("Amount (₹)", value=None, min_value=0.0, step=1.0,
                                    format="%.2f", placeholder="0.00", key=f"new_amount_{n}")
        day = left.date_input("Date", format="DD/MM/YYYY", key=f"new_date_{n}")
        status = right.radio("Status", ["Planned", "Paid"], horizontal=True, key=f"new_status_{n}")
        sent = st.form_submit_button("Add expense", type="primary", use_container_width=True)

    if not sent:
        return
    if not title.strip():
        st.error("Enter a title.")
    elif amount is None or amount <= 0:
        st.error("Enter an amount greater than 0.")
    elif day is None:
        st.error("Choose a date.")
    else:
        data, err = create_expense(title.strip(), ids[category], round(float(amount), 2),
                                   day.isoformat(), status)
        if err:
            st.error(err)
        else:
            st.session_state["added"] = f"Added {data['title']}, {money(data['amount'])}"
            st.session_state["form_number"] = n + 1
            st.rerun()
