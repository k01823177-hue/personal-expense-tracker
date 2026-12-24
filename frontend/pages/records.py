"""All Expenses screen with edit and delete."""

import streamlit as st
from frontend.api_client import get_expenses, get_categories, update_expense, delete_expense


def render():
    st.header("All Expenses")

    expenses, err = get_expenses()
    if err:
        st.error(err)
        return

    if not expenses:
        st.info("No expenses yet. Add one from the Add Expense screen.")
        return

    cats, _ = get_categories()
    cat_map = {c["id"]: c["name"] for c in cats} if cats else {}

    st.subheader(f"{len(expenses)} expense(s)")

    for exp in expenses:
        with st.container(border=True):
            col1, col2, col3 = st.columns([3, 2, 2])
            with col1:
                st.write(f"**{exp['title']}**")
                st.caption(f"Category: {cat_map.get(exp['category_id'], exp['category_id'])}  |  Date: {exp['expense_date']}")
            with col2:
                st.write(f"**{exp['amount']}**")
                st.caption(f"Status: {exp['status']}")
            with col3:
                if st.button("Edit", key=f"edit_{exp['id']}"):
                    st.session_state["editing_expense"] = exp
                    st.rerun()
                if st.button("Delete", key=f"delete_{exp['id']}", type="secondary"):
                    st.session_state["deleting_expense"] = exp
                    st.rerun()

    # Edit dialog
    if "editing_expense" in st.session_state:
        exp = st.session_state["editing_expense"]
        with st.dialog(f"Edit Expense #{exp['id']}"):
            new_title = st.text_input("Title", value=exp["title"], key="edit_title")
            amounts = [c["name"] for c in (cats or []) if c["id"] == exp["category_id"]]
            current_cat = amounts[0] if amounts else ""
            new_cat = st.selectbox(
                "Category",
                options=[c["name"] for c in (cats or [])],
                index=[c["name"] for c in (cats or [])].index(current_cat) if current_cat in [c["name"] for c in (cats or [])] else 0,
                key="edit_cat",
            )
            new_amount = st.number_input("Amount", value=float(exp["amount"]), min_value=0.01, step=0.01, format="%.2f", key="edit_amount")
            new_status = st.selectbox("Status", options=["Planned", "Paid"], index=0 if exp["status"] == "Planned" else 1, key="edit_status")
            new_date = st.date_input("Date", value=__import__("datetime").date.fromisoformat(exp["expense_date"]), key="edit_date")

            cat_options = {c["name"]: c["id"] for c in (cats or [])}
            col_save, col_cancel = st.columns(2)
            with col_save:
                if st.button("Save", type="primary"):
                    if not new_title or not new_title.strip():
                        st.error("Title is required.")
                    else:
                        data, err = update_expense(exp["id"], {
                            "title": new_title.strip(),
                            "category_id": cat_options[new_cat],
                            "amount": float(new_amount),
                            "expense_date": new_date.isoformat(),
                            "status": new_status,
                        })
                        if err:
                            st.error(err)
                        else:
                            st.success("Expense updated.")
                            del st.session_state["editing_expense"]
                            st.rerun()
            with col_cancel:
                if st.button("Cancel"):
                    del st.session_state["editing_expense"]
                    st.rerun()

    # Delete confirmation dialog
    if "deleting_expense" in st.session_state:
        exp = st.session_state["deleting_expense"]
        with st.dialog(f"Delete Expense #{exp['id']}"):
            st.write(f"Are you sure you want to delete **'{exp['title']}'**?")
            st.caption(f"Amount: {exp['amount']} | Date: {exp['expense_date']}")
            col_del, col_can = st.columns(2)
            with col_del:
                if st.button("Delete", type="primary"):
                    ok, err = delete_expense(exp["id"])
                    if err:
                        st.error(err)
                    else:
                        st.success("Expense deleted.")
                        del st.session_state["deleting_expense"]
                        st.rerun()
            with col_can:
                if st.button("Cancel"):
                    del st.session_state["deleting_expense"]
                    st.rerun()
