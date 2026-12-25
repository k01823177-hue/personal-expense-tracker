"""Charts: daily spending, share by category and month by month."""

from datetime import date

import altair as alt
import pandas as pd
import streamlit as st

from frontend.api_client import get_categories, get_expenses
from frontend.ui import money, month_name

STATUS_COLOURS = alt.Scale(domain=["Paid", "Planned"], range=["#2FB391", "#E0A23C"])
CATEGORY_COLOURS = ["#6C8CF5", "#C77DD6", "#57B8D9", "#E5707A", "#A6B36B"]
RUPEES = alt.Axis(labelExpr="'₹' + format(datum.value, ',')", tickCount=5)


def draw(chart):
    st.altair_chart(chart.properties(background="transparent"), use_container_width=True)


def render():
    st.markdown(
        '<h1>Charts <span class="accent">Insights</span></h1>',
        unsafe_allow_html=True,
    )
    expenses, err1 = get_expenses()
    cats, err2 = get_categories()
    if err1 or err2:
        st.error(err1 or err2)
        return
    if not expenses:
        st.markdown(
            '<div class="glass sheet" style="text-align:center; padding: 2.5rem 1rem;">'
            '<div class="section-label">Get started</div>'
            '<h3 style="color:#F8FAFC; margin-bottom:0.5rem;">Add an expense to see charts.</h3>'
            '</div>',
            unsafe_allow_html=True,
        )
        return

    names = {c["name"]: c["id"] for c in cats}
    data = pd.DataFrame({
        "date": [e["expense_date"] for e in expenses],
        "month": [e["expense_date"][:7] for e in expenses],
        "category": [names.get(e["category_id"], "") for e in expenses],
        "status": [e["status"] for e in expenses],
        "amount": [float(e["amount"]) for e in expenses],
    })

    months = sorted(data["month"].unique(), reverse=True)
    current = date.today().strftime("%Y-%m")
    month = st.selectbox(
        "Month",
        months,
        format_func=month_name,
        index=months.index(current) if current in months else 0,
    )
    chosen = data[data["month"] == month]

    # Three equal-width chart cards
    c1, c2, c3 = st.columns(3)
    with c1, st.container(key="glass_daily"):
        st.markdown('<div class="section-label">Spending by day</div>', unsafe_allow_html=True)
        daily = chosen.groupby(["date", "status"], as_index=False)["amount"].sum()
        daily["day"] = [date.fromisoformat(d).strftime("%d %b") for d in daily["date"]]
        draw(
            alt.Chart(daily)
            .mark_bar(cornerRadius=6, size=16)
            .encode(
                x=alt.X("day:N", title=None, sort=alt.SortField("date"), axis=alt.Axis(labelAngle=0)),
                y=alt.Y("amount:Q", title=None, axis=RUPEES),
                color=alt.Color("status:N", title=None, scale=STATUS_COLOURS, legend=alt.Legend(orient="top")),
                tooltip=["day", "status", alt.Tooltip("amount:Q", format=",.2f")],
            )
            .properties(height=220)
        )

    with c2, st.container(key="glass_share"):
        st.markdown('<div class="section-label">Share by category</div>', unsafe_allow_html=True)
        share = chosen.groupby("category", as_index=False)["amount"].sum()
        draw(
            alt.Chart(share)
            .mark_arc(innerRadius=45, outerRadius=70, cornerRadius=6, padAngle=0.02)
            .encode(
                theta="amount:Q",
                color=alt.Color("category:N", title=None, scale=alt.Scale(range=CATEGORY_COLOURS), legend=alt.Legend(orient="bottom", columns=3)),
                tooltip=["category", alt.Tooltip("amount:Q", format=",.2f")],
            )
            .properties(height=220)
        )
        if len(share) > 0:
            top = share.loc[share["amount"].idxmax()]
            st.caption(f"Biggest: {top['category']}, {money(top['amount'])}")

    with c3, st.container(key="glass_months"):
        st.markdown('<div class="section-label">Month by month</div>', unsafe_allow_html=True)
        monthly = chosen.groupby(["month", "status"], as_index=False)["amount"].sum()
        monthly["name"] = [date.fromisoformat(m + "-01").strftime("%b %Y") for m in monthly["month"]]
        draw(
            alt.Chart(monthly)
            .mark_bar(cornerRadius=6, size=20)
            .encode(
                x=alt.X("name:N", title=None, sort=alt.SortField("month"), axis=alt.Axis(labelAngle=0)),
                y=alt.Y("amount:Q", title=None, axis=RUPEES),
                color=alt.Color("status:N", title=None, scale=STATUS_COLOURS, legend=alt.Legend(orient="bottom")),
                tooltip=["name", "status", alt.Tooltip("amount:Q", format=",.2f")],
            )
            .properties(height=220)
        )
        st.caption(f"All months together: {money(data['amount'].sum())}")

