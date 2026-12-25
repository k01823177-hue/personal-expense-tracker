"""Overview: monthly totals by category and record counts by status."""

import streamlit as st
from datetime import date
from html import escape

from frontend.api_client import (
    create_budget,
    get_budget_spending,
    get_budgets,
    get_categories,
    get_expenses,
    summary_monthly_by_category as get_monthly_by_category,
    summary_status_counts as get_status_counts,
    update_budget,
)
from frontend.ui import money, month_name, nice_date


@st.dialog("Set budget")
def set_budget_dialog(cats: list, month: str):
    """Open a dialog to set a monthly budget for a category."""
    names = [c["name"] for c in cats]
    ids = {c["name"]: c["id"] for c in cats}

    category = st.selectbox("Category", names)
    limit_amount = st.number_input("Limit (₹)", value=None, min_value=0.01, step=100.0, format="%.2f")

    if st.button("Set budget", type="primary", use_container_width=True):
        if limit_amount is None or limit_amount <= 0:
            st.error("Enter a limit greater than 0.")
            return
        _, err = create_budget(ids[category], month, round(float(limit_amount), 2))
        if err:
            st.error(err)
        else:
            st.success("Budget set")
            st.rerun()


def render():
    cats, err = get_categories()
    if err:
        st.error(err)
        return
    names = {c["id"]: c["name"] for c in cats}

    counts, err1 = get_status_counts()
    monthly, err2 = get_monthly_by_category()
    expenses, err3 = get_expenses()
    error = err1 or err2 or err3
    if error:
        st.error(error)
        return

    if not expenses:
        st.markdown(
            '<div class="glass sheet" style="text-align:center; padding: 3rem 1rem;">'
            '<div class="section-label">Get started</div>'
            '<h2 style="color:#F8FAFC; margin-bottom:0.5rem;">No expenses yet</h2>'
            '<p class="sub" style="margin-bottom:1.5rem;">Open <strong>Add expense</strong> in the top navigation to record your first one.</p>'
            '</div>',
            unsafe_allow_html=True,
        )
        return

    months = sorted(monthly, reverse=True)
    current = date.today().strftime("%Y-%m")
    month = st.selectbox(
        "Month",
        months,
        format_func=month_name,
        index=months.index(current) if current in months else 0,
    )

    rows = []
    for name, by_status in monthly[month].items():
        paid = float(by_status.get("Paid", 0))
        planned = float(by_status.get("Planned", 0))
        rows.append((name, paid, planned))
    rows.sort(key=lambda r: r[1] + r[2], reverse=True)

    paid_total = sum(r[1] for r in rows)
    planned_total = sum(r[2] for r in rows)
    total = paid_total + planned_total
    biggest = max(r[1] + r[2] for r in rows) if rows else 0

    # Hero section
    st.html(
        f'<div class="hero">'
        f'<div class="total">{money(total)}</div>'
        f'<div class="sub">paid and planned in {month_name(month)}</div>'
        f'<div class="split" role="img" aria-label="Paid {money(paid_total)}, planned {money(planned_total)}">'
        f'<div class="paid" style="width:{paid_total / total * 100 if total > 0 else 0}%"></div>'
        f'<div class="planned" style="width:{planned_total / total * 100 if total > 0 else 0}%"></div></div>'
        f'<div class="key"><span><span class="status-badge status-paid">Paid</span> {money(paid_total)}</span>'
        f'<span><span class="status-badge status-planned">Planned</span> {money(planned_total)}</span></div>'
        f'</div>'
    )

    # Metric cards row
    st.markdown('<div class="section-label">Overview</div>', unsafe_allow_html=True)
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric(label="Total records", value=sum(counts.values()))
    with col2:
        st.metric(label="Paid", value=counts.get("Paid", 0))
    with col3:
        st.metric(label="Planned", value=counts.get("Planned", 0))

    # Category breakdown
    st.subheader("By category")
    body = '<div class="sheet">'
    body += '<div class="row head"><span>Category</span><span></span><span class="num">Paid</span><span class="num">Planned</span><span class="num">Total</span></div>'
    for name, paid, planned in rows:
        body += (
            f'<div class="row">'
            f'<span>{escape(name)}</span>'
            f'<span class="bar">'
            f'<span class="paid" style="width:{paid / biggest * 100 if biggest > 0 else 0}%"></span>'
            f'<span class="planned" style="width:{planned / biggest * 100 if biggest > 0 else 0}%"></span>'
            f'</span>'
            f'<span class="num">{money(paid)}</span>'
            f'<span class="num">{money(planned)}</span>'
            f'<span class="num">{money(paid + planned)}</span>'
            f'</div>'
        )
    body += '</div>'
    st.html(body)

    # Budgets section
    st.markdown('<div class="section-label">Budgets vs spending</div>', unsafe_allow_html=True)
    budgets, berr = get_budgets()
    spending, serr = get_budget_spending(month)
    if not berr and not serr and budgets:
        body = '<div class="sheet">'
        body += '<div class="row head"><span>Category</span><span></span><span class="num">Limit</span><span class="num">Spent</span><span class="num">Left</span></div>'
        for b in budgets:
            cat_name = names.get(b["category_id"], "?")
            limit_amt = float(b["limit_amount"])
            spent = float(spending.get(str(b["category_id"]), 0))
            left = limit_amt - spent
            pct = min(spent / limit_amt * 100, 100) if limit_amt > 0 else 0
            bar_color = "#10B981" if pct < 70 else "#F59E0B" if pct < 90 else "#EF4444"
            body += (
                f'<div class="row">'
                f'<span>{escape(cat_name)}</span>'
                f'<span class="bar">'
                f'<span class="paid" style="width:{pct}%; background:{bar_color}"></span>'
                f'</span>'
                f'<span class="num">{money(limit_amt)}</span>'
                f'<span class="num">{money(spent)}</span>'
                f'<span class="num">{money(left)}</span>'
                f'</div>'
            )
        body += '</div>'
        st.html(body)

    # Set budget form in a glass card
    st.markdown('<div class="glass sheet" style="padding:1.25rem 1.75rem;">', unsafe_allow_html=True)
    st.markdown('<div class="section-label">Set new budget</div>', unsafe_allow_html=True)
    col_b, col_add = st.columns([4, 1])
    col_b.text_input("Category name", key="new_budget_cat", placeholder="For example: Food")
    if col_add.button("Set budget", use_container_width=True, key="add_budget_btn"):
        set_budget_dialog(cats, month)
    st.markdown('</div>', unsafe_allow_html=True)

    st.divider()

    # Latest expenses
    st.subheader("Latest expenses")
    latest = sorted(expenses, key=lambda e: (e["expense_date"], e["id"]), reverse=True)[:5]
    body = '<div class="sheet">'
    body += '<div class="row head"><span>Date</span><span>Title</span><span>Category</span><span>Status</span><span>Amount</span></div>'
    for e in latest:
        status_class = "status-paid" if e["status"] == "Paid" else "status-planned"
        body += (
            f'<div class="recent-row">'
            f'<span class="recent-date">{nice_date(e["expense_date"])}</span>'
            f'<span class="recent-title">{escape(e["title"])}</span>'
            f'<span class="recent-category">{escape(names.get(e["category_id"], ""))}</span>'
            f'<span class="recent-status"><span class="status-badge {status_class}">{e["status"]}</span></span>'
            f'<span class="recent-amount">{money(e["amount"])}</span>'
            f'</div>'
        )
    body += '</div>'
    st.html(body)

