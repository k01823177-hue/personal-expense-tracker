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
        st.title("No expenses yet")
        st.write("Open **Add expense** in the top menu to record your first one.")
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

    st.html(
        f'<div class="hero"><div class="total">{money(total)}</div>'
        f'<div class="sub">paid and planned in {month_name(month)}</div>'
        f'<div class="split" role="img" aria-label="Paid {money(paid_total)}, planned {money(planned_total)}">'
        f'<div class="paid" style="width:{paid_total / total * 100 if total > 0 else 0}%"></div>'
        f'<div class="planned" style="width:{planned_total / total * 100 if total > 0 else 0}%"></div></div>'
        f'<div class="key"><span><i class="paid"></i>Paid {money(paid_total)}</span>'
        f'<span><i class="planned"></i>Planned {money(planned_total)}</span></div></div>'
    )

    st.subheader("By category")
    body = '<div class="row head"><span>Category</span><span></span><span class="num">Paid</span><span class="num">Planned</span></div>'
    for name, paid, planned in rows:
        body += (
            f'<div class="row"><span>{escape(name)}</span><span class="bar">'
            f'<span class="paid" style="width:{paid / biggest * 100 if biggest > 0 else 0}%"></span>'
            f'<span class="planned" style="width:{planned / biggest * 100 if biggest > 0 else 0}%"></span></span>'
            f'<span class="num">{money(paid)}</span><span class="num">{money(planned)}</span></div>'
        )
    st.html(f'<div class="sheet">{body}</div>')

    st.subheader("Budgets vs spending")
    budgets, berr = get_budgets()
    spending, serr = get_budget_spending(month)
    if not berr and not serr and budgets:
        body = '<div class="row head"><span>Category</span><span></span><span class="num">Limit</span><span class="num">Spent</span><span class="num">Left</span></div>'
        for b in budgets:
            cat_name = names.get(b["category_id"], "?")
            limit_amt = float(b["limit_amount"])
            spent = float(spending.get(str(b["category_id"]), 0))
            left = limit_amt - spent
            pct = min(spent / limit_amt * 100, 100) if limit_amt > 0 else 0
            bar_color = "#E0A23C" if pct < 80 else "#C0392B"
            body += (
                f'<div class="row"><span>{escape(cat_name)}</span><span class="bar">'
                f'<span class="paid" style="width:{pct}%; background:{bar_color}"></span></span>'
                f'<span class="num">{money(limit_amt)}</span><span class="num">{money(spent)}</span>'
                f'<span class="num">{money(left)}</span></div>'
            )
        st.html(f'<div class="sheet">{body}</div>')
        st.caption("Set a budget below.")

    col_b, col_add = st.columns([4, 1])
    col_b.text_input("Category name", key="new_budget_cat", placeholder="For example: Food")
    if col_add.button("Set budget", use_container_width=True, key="add_budget_btn"):
        set_budget_dialog(cats, month)

    st.divider()

    st.subheader("All records by status")
    a, b, c = st.columns(3)
    a.metric("Total records", sum(counts.values()))
    b.metric("Paid", counts.get("Paid", 0))
    c.metric("Planned", counts.get("Planned", 0))

    st.subheader("Latest expenses")
    latest = sorted(expenses, key=lambda e: (e["expense_date"], e["id"]), reverse=True)[:5]
    body = ""
    for e in latest:
        body += (
            f'<div class="row recent"><span class="muted">{nice_date(e["expense_date"])}</span>'
            f'<span>{escape(e["title"])} <span class="muted">in {escape(names.get(e["category_id"], ""))}</span></span>'
            f'<span class="muted">{e["status"]}</span><span class="num">{money(e["amount"])}</span></div>'
        )
    st.html(f'<div class="sheet">{body}</div>')
