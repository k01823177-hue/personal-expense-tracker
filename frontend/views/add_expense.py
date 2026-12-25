"""Add expense form."""

import streamlit as st

from frontend.api_client import create_expense, get_categories, upload_receipt, mark_recurring, generate_recurring
from frontend.ui import money


def render():
    st.markdown(
        '<h1>Add expense <span class="accent">Tracker</span></h1>',
        unsafe_allow_html=True,
    )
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

    # Add expense form card
    st.markdown('<div class="glass sheet" style="padding:1.5rem 1.75rem;">', unsafe_allow_html=True)
    st.markdown('<div class="section-label">New expense</div>', unsafe_allow_html=True)
    with st.form(f"add_{n}"):
        title = st.text_input("Title", placeholder="For example: Bus pass", key=f"new_title_{n}")
        left, right = st.columns(2)
        category = left.selectbox("Category", list(ids), key=f"new_cat_{n}")
        amount = right.number_input("Amount (₹)", value=None, min_value=0.0, step=1.0,
                                    format="%.2f", placeholder="0.00", key=f"new_amount_{n}")
        day = left.date_input("Date", format="DD/MM/YYYY", key=f"new_date_{n}")
        status = right.radio("Status", ["Planned", "Paid"], horizontal=True, key=f"new_status_{n}")
        recurring = st.checkbox("Recurring expense", key=f"new_recurring_{n}", help="Mark this as a recurring expense (e.g., monthly rent)")
        recurrence_type = st.selectbox("Recurrence", ["monthly"], key=f"new_recurrence_{n}", disabled=not recurring) if recurring else "monthly"
        sent = st.form_submit_button("Add expense", type="primary", use_container_width=True)

    st.markdown('</div>', unsafe_allow_html=True)

    if not sent:
        return
    if not title.strip():
        st.error("Enter a title.")
    elif amount is None or amount <= 0:
        st.error("Enter an amount greater than 0.")
    elif day is None:
        st.error("Choose a date.")
    else:
        st.session_state["pending_receipt_title"] = title.strip()
        data, err = create_expense(
            title.strip(),
            ids[category],
            round(float(amount), 2),
            day.isoformat(),
            status,
            recurring=recurring,
            recurrence_type=recurrence_type if recurring else None,
        )
        if err:
            st.error(err)
        else:
            st.session_state["added"] = f"Added {data['title']}, {money(data['amount'])}"
            st.session_state["form_number"] = n + 1
            st.session_state["pending_receipt_expense_id"] = data["id"]
            st.rerun()

    st.divider()
    st.markdown('<div class="section-label">Recurring expenses</div>', unsafe_allow_html=True)
    st.markdown(
        '<p class="muted" style="font-size:0.85rem;">'
        'Create next month&#39;s instances for recurring expenses (e.g., rent, subscriptions).'
        '</p>',
        unsafe_allow_html=True,
    )
    if st.button("Generate recurring expenses", use_container_width=True, key="gen_recurring_btn"):
        _, err = generate_recurring()
        if err:
            st.error(err)
        else:
            st.success("Recurring expenses generated for next month.")
            st.rerun()

