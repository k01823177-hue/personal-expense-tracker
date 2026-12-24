"""Dashboard screen with status counts and monthly totals."""

import streamlit as st
from frontend.api_client import get_status_counts, get_monthly_by_category


def render():
    st.header("Dashboard")

    counts, err = get_status_counts()
    if err:
        st.error(err)
        return

    total = sum(counts.values()) if counts else 0
    c1, c2, c3 = st.columns(3)
    with c1:
        st.metric("Total expenses", total)
    with c2:
        st.metric("Planned", counts.get("Planned", 0))
    with c3:
        st.metric("Paid", counts.get("Paid", 0))

    st.divider()

    # Status counts chart
    if counts:
        st.subheader("Expenses by Status")
        st.bar_chart(counts)

    # Monthly totals by category
    monthly, err = get_monthly_by_category()
    if err:
        st.error(err)
        return

    st.divider()
    st.subheader("Monthly Totals by Category")

    if not monthly:
        st.info("No data available.")
        return

    # Build a table: one row per month and category, with Paid and Planned separate
    import pandas as pd

    rows = []
    for month, cats in monthly.items():
        for cat, statuses in cats.items():
            paid = statuses.get("Paid", 0)
            planned = statuses.get("Planned", 0)
            rows.append({"Month": month, "Category": cat, "Paid": paid,
                         "Planned": planned, "Total": paid + planned})

    df = pd.DataFrame(rows)
    st.dataframe(df, use_container_width=True, hide_index=True)

    # Chart of monthly totals
    chart_data = []
    for month, cats in monthly.items():
        for cat, statuses in cats.items():
            chart_data.append({"Month": month, "Category": cat, "Total": sum(statuses.values())})
    if chart_data:
        chart_df = pd.DataFrame(chart_data)
        st.bar_chart(chart_df, x="Month", y="Total", color="Category")
