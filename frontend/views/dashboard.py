"""Overview: monthly totals by category and record counts by status."""

from datetime import date
from html import escape

import streamlit as st

from frontend.api_client import (get_categories, get_expenses,
                                 get_monthly_by_category, get_status_counts)
from frontend.ui import money, month_name, nice_date


def render():
    counts, err1 = get_status_counts()
    monthly, err2 = get_monthly_by_category()
    expenses, err3 = get_expenses()
    cats, err4 = get_categories()
    error = err1 or err2 or err3 or err4
    if error:
        st.error(error)
        return

    if not expenses:
        st.title("No expenses yet")
        st.write("Open **Add expense** in the top menu to record your first one.")
        return

    months = sorted(monthly, reverse=True)
    current = date.today().strftime("%Y-%m")
    month = st.selectbox("Month", months, format_func=month_name,
                         index=months.index(current) if current in months else 0)

    rows = []
    for name, by_status in monthly[month].items():
        paid = float(by_status.get("Paid", 0))
        planned = float(by_status.get("Planned", 0))
        rows.append((name, paid, planned))
    rows.sort(key=lambda r: r[1] + r[2], reverse=True)

    paid_total = sum(r[1] for r in rows)
    planned_total = sum(r[2] for r in rows)
    total = paid_total + planned_total
    biggest = max(r[1] + r[2] for r in rows)

    st.html(
        f'<div class="hero"><div class="total">{money(total)}</div>'
        f'<div class="sub">paid and planned in {month_name(month)}</div>'
        f'<div class="split" role="img" aria-label="Paid {money(paid_total)}, planned {money(planned_total)}">'
        f'<div class="paid" style="width:{paid_total / total * 100}%"></div>'
        f'<div class="planned" style="width:{planned_total / total * 100}%"></div></div>'
        f'<div class="key"><span><i class="paid"></i>Paid {money(paid_total)}</span>'
        f'<span><i class="planned"></i>Planned {money(planned_total)}</span></div></div>'
    )

    st.subheader("By category")
    body = '<div class="row head"><span>Category</span><span></span><span class="num">Paid</span><span class="num">Planned</span></div>'
    for name, paid, planned in rows:
        body += (
            f'<div class="row"><span>{escape(name)}</span><span class="bar">'
            f'<span class="paid" style="width:{paid / biggest * 100}%"></span>'
            f'<span class="planned" style="width:{planned / biggest * 100}%"></span></span>'
            f'<span class="num">{money(paid)}</span><span class="num">{money(planned)}</span></div>'
        )
    st.html(f'<div class="sheet">{body}</div>')

    st.subheader("All records by status")
    a, b, c = st.columns(3)
    a.metric("Total records", sum(counts.values()))
    b.metric("Paid", counts.get("Paid", 0))
    c.metric("Planned", counts.get("Planned", 0))

    st.subheader("Latest expenses")
    names = {c["id"]: c["name"] for c in cats}
    latest = sorted(expenses, key=lambda e: (e["expense_date"], e["id"]), reverse=True)[:5]
    body = ""
    for e in latest:
        body += (
            f'<div class="row recent"><span class="muted">{nice_date(e["expense_date"])}</span>'
            f'<span>{escape(e["title"])} <span class="muted">in {escape(names.get(e["category_id"], ""))}</span></span>'
            f'<span class="muted">{e["status"]}</span><span class="num">{money(e["amount"])}</span></div>'
        )
    st.html(f'<div class="sheet">{body}</div>')
