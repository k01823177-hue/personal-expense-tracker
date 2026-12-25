"""Expenses: table of all records with search, filters, edit and delete."""

from datetime import date
import csv
import io

import pandas as pd
import streamlit as st

from frontend.api_client import (
    create_category,
    delete_expense,
    delete_receipt,
    get_categories,
    get_expenses,
    import_expenses,
    list_receipts,
    update_expense,
    upload_receipt,
)
from frontend.ui import money


def finish(message: str):
    """Show a short message, clear the row selection and reload."""
    st.session_state["flash"] = message
    st.session_state["table_version"] = st.session_state.get("table_version", 0) + 1
    st.rerun()


@st.dialog("Edit expense")
def edit_dialog(exp: dict, cats: list):
    """Edit an existing expense."""
    names = [c["name"] for c in cats]
    ids = {c["name"]: c["id"] for c in cats}
    current = next((c["name"] for c in cats if c["id"] == exp["category_id"]), names[0])
    key = exp["id"]

    st.markdown('<div class="section-label">Edit expense</div>', unsafe_allow_html=True)
    title = st.text_input("Title", value=exp["title"], key=f"title_{key}")
    category = st.selectbox("Category", names, index=names.index(current), key=f"cat_{key}")
    amount = st.number_input(
        "Amount (₹)",
        value=float(exp["amount"]),
        min_value=0.01,
        step=1.0,
        format="%.2f",
        key=f"amount_{key}",
    )
    day = st.date_input(
        "Date",
        value=date.fromisoformat(exp["expense_date"]),
        format="DD/MM/YYYY",
        key=f"date_{key}",
    )
    status = st.radio("Status", ["Planned", "Paid"], horizontal=True,
                      index=0 if exp["status"] == "Planned" else 1, key=f"status_{key}")

    if st.button("Save changes", type="primary", use_container_width=True, key=f"save_{key}"):
        if not title.strip():
            st.error("Enter a title.")
            return
        _, err = update_expense(
            key,
            {
                "title": title.strip(),
                "category_id": ids[category],
                "amount": round(float(amount), 2),
                "expense_date": day.isoformat(),
                "status": status,
            },
        )
        if err:
            st.error(err)
        else:
            finish("Changes saved")


@st.dialog("Delete expense")
def delete_dialog(exp: dict):
    """Confirm deletion of an expense."""
    st.markdown(
        f'<div class="glass sheet" style="padding:1.5rem; text-align:center;">'
        f'<div class="section-label">Confirm delete</div>'
        f'<p style="color:#F8FAFC; margin-bottom:1.5rem;">'
        f'Delete <strong>{exp["title"]}</strong> ({money(exp["amount"])}). You cannot undo this.</p>'
        f'</div>',
        unsafe_allow_html=True,
    )
    yes, no = st.columns(2)
    if yes.button("Delete", type="primary", use_container_width=True):
        _, err = delete_expense(exp["id"])
        if err:
            st.error(err)
        else:
            finish("Expense deleted")
    if no.button("Keep it", use_container_width=True):
        st.rerun()


@st.dialog("Add category")
def add_category_dialog():
    """Add a new category."""
    st.markdown('<div class="section-label">New category</div>', unsafe_allow_html=True)
    new_name = st.text_input("Category name", placeholder="For example: Utilities")
    if st.button("Create category", type="primary", use_container_width=True):
        if not new_name.strip():
            st.error("Enter a category name.")
            return
        _, err = create_category(new_name.strip())
        if err:
            st.error(err)
        else:
            st.success(f"Added category '{new_name.strip()}'.")
            st.rerun()


@st.dialog("Receipt details")
def receipt_dialog(expense_id: int, receipts: list):
    """Show receipts for an expense."""
    st.markdown('<div class="section-label">Receipts</div>', unsafe_allow_html=True)
    st.write(f"Receipts for expense {expense_id}:")
    for r in receipts:
        st.write(f"- {r['filename']} ({r['uploaded_at']})")


def render():
    st.markdown(
        '<h1>Expenses <span class="accent">Tracker</span></h1>',
        unsafe_allow_html=True,
    )
    if "flash" in st.session_state:
        st.toast(st.session_state.pop("flash"))

    cats, err = get_categories()
    if err:
        st.error(err)
        return
    names = {c["id"]: c["name"] for c in cats}

    # --- Category management ---
    with st.expander("Manage categories", expanded=False):
        st.markdown('<div class="section-label">Categories</div>', unsafe_allow_html=True)
        col_add, col_btn = st.columns([4, 1])
        col_add.text_input("New category name", key="new_cat_name", placeholder="For example: Utilities")
        if col_add.button("Add", use_container_width=True, key="add_cat_btn"):
            name = st.session_state.get("new_cat_name", "").strip()
            if not name:
                st.error("Enter a category name.")
            else:
                _, err = create_category(name)
                if err:
                    st.error(err)
                else:
                    st.success(f"Added category '{name}'.")
                    st.session_state["new_cat_name"] = ""
                    st.rerun()
        st.caption("Current: " + ", ".join(sorted(names.values())))

    st.divider()

    # --- Search & filters ---
    st.markdown('<div class="section-label">Search & filters</div>', unsafe_allow_html=True)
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
        st.markdown(
            '<div class="glass sheet" style="text-align:center; padding: 2.5rem 1rem;">'
            '<div class="section-label">No results</div>'
            '<h3 style="color:#F8FAFC; margin-bottom:0.5rem;">Nothing to show</h3>'
            '<p class="sub">Change the search or filters, or add an expense.</p>'
            '</div>',
            unsafe_allow_html=True,
        )
        return

    total = sum(float(e["amount"]) for e in expenses)
    st.markdown(
        f'<div class="glass sheet" style="padding:0.75rem 1rem; margin-bottom:1rem;">'
        f'<span style="font-weight:600; color:#E2E8F0;">{len(expenses)}</span> '
        f'<span class="muted">shown, adding up to</span> '
        f'<span class="total" style="font-size:1.25rem;">{money(total)}</span>'
        f'</div>',
        unsafe_allow_html=True,
    )

    # --- Export CSV ---
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["Date", "Title", "Category", "Status", "Amount (₹)"])
    for e in expenses:
        writer.writerow([
            e["expense_date"],
            e["title"],
            names.get(e["category_id"], ""),
            e["status"],
            f"{float(e['amount']):,.2f}",
        ])
    csv_data = buf.getvalue()
    st.download_button(
        "Export CSV",
        data=csv_data,
        file_name="expenses.csv",
        mime="text/csv",
        use_container_width=True,
    )

    # --- Import CSV ---
    st.divider()
    st.subheader("Import expenses from CSV")
    st.caption("CSV columns: Date, Title, Category, Amount, Status (Planned/Paid)")
    sample_csv = """Date,Title,Category,Amount,Status
2026-12-25,Coffee,Food,4.50,Paid
2026-12-25,Bus pass,Travel,20.00,Planned"""
    st.download_button(
        "Download CSV template",
        data=sample_csv,
        file_name="expenses_template.csv",
        mime="text/csv",
        use_container_width=True,
    )
    uploaded = st.file_uploader("Import expenses CSV", type=["csv"], key="import_csv_uploader")
    if uploaded is not None:
        file_bytes = uploaded.read()
        result, err = import_expenses(file_bytes, uploaded.name)
        if err:
            st.error(err)
        else:
            st.success(f"Imported {result['created']} expenses.")
            if result.get("error_rows"):
                st.warning(f"{result['errors']} rows had errors:")
                for er in result["error_rows"]:
                    st.caption(f"Row {er['row']} ({er['title']}): {', '.join(er['errors'])}")
            st.rerun()

    table = pd.DataFrame({
        "Date": [date.fromisoformat(e["expense_date"]) for e in expenses],
        "Title": [e["title"] for e in expenses],
        "Category": [names.get(e["category_id"], "") for e in expenses],
        "Status": [e["status"] for e in expenses],
        "Amount (₹)": [float(e["amount"]) for e in expenses],
    })
    colours = {"Paid": "color: #6EE7B7", "Planned": "color: #FCD34D"}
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
        st.markdown(
            '<p class="muted" style="font-size:0.85rem;">Tick the box beside a row to edit or delete it.</p>',
            unsafe_allow_html=True,
        )
        return
    exp = expenses[picked[0]]
    st.markdown('<div class="glass sheet" style="padding:1rem 1.25rem; margin-top:1rem;">', unsafe_allow_html=True)
    col_l, col_e, col_d = st.columns([3, 1, 1], vertical_alignment="center")
    col_l.markdown(f"Selected: <strong>{exp['title']}</strong>", unsafe_allow_html=True)
    if col_e.button("Edit", use_container_width=True):
        edit_dialog(exp, cats)
    if col_d.button("Delete", type="primary", use_container_width=True):
        _, err = delete_expense(exp["id"])
        if err:
            st.error(err)
        else:
            finish("Expense deleted")
    st.markdown('</div>', unsafe_allow_html=True)

    # --- Receipts for selected expense ---
    st.divider()
    st.subheader("Receipts")
    receipts, rerr = list_receipts(exp["id"])
    if rerr:
        st.error(rerr)
    elif receipts:
        for r in receipts:
            col_r, col_d = st.columns([6, 1])
            col_r.markdown(
                f'<span style="color:#CBD5E1;">📄 {r["filename"]}</span> '
                f'<span class="muted" style="font-size:0.8rem;">({r["uploaded_at"]})</span>',
                unsafe_allow_html=True,
            )
            if col_d.button("Delete", key=f"del_receipt_{r['id']}", use_container_width=True):
                _, err = delete_receipt(r["id"])
                if err:
                    st.error(err)
                else:
                    st.rerun()
    else:
        st.caption("No receipts attached yet.")

    uploaded = st.file_uploader("Attach receipt", type=["png", "jpg", "jpeg", "pdf"], key=f"receipt_upload_{exp['id']}")
    if uploaded is not None:
        file_bytes = uploaded.read()
        _, err = upload_receipt(exp["id"], file_bytes, uploaded.name)
        if err:
            st.error(err)
        else:
            st.success("Receipt attached.")
            st.rerun()

