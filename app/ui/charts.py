"""Dashboard charts, built from the same records as the table."""

import altair as alt
import pandas as pd
import streamlit as st

STATUS_COLORS = {"paid": "#4ADE9A", "partly paid": "#FFB454", "unpaid": "#FF6B81",
                 "not calculated": "#64708B", "overpaid": "#5EE0FF"}


def dashboard_charts(items):
    if not items:
        return
    data = pd.DataFrame(items)
    left, right = st.columns([3, 2])
    money = data.assign(Collected=data.paid_paisa / 100,
                        Outstanding=data.outstanding_paisa.fillna(0).clip(lower=0) / 100)
    money = money.melt("client", ["Collected", "Outstanding"], "Type", "Rupees")
    with left.container(border=True):
        st.subheader("Balance by client")
        st.altair_chart(alt.Chart(money).mark_bar(cornerRadius=4, size=22).encode(
            x=alt.X("sum(Rupees):Q", title="Rupees"),
            y=alt.Y("client:N", title=None),
            color=alt.Color("Type:N", title=None, legend=alt.Legend(orient="bottom"),
                            scale=alt.Scale(range=["#5EE0FF", "#FFB454"])),
            tooltip=["client", "Type", "sum(Rupees)"]).properties(height=260), width="stretch")
    counts = data.status.value_counts().rename_axis("Status").reset_index(name="Records")
    with right.container(border=True):
        st.subheader("Payment status")
        st.altair_chart(alt.Chart(counts).mark_arc(innerRadius=70, cornerRadius=4).encode(
            theta="Records:Q",
            color=alt.Color("Status:N", title=None, legend=alt.Legend(orient="bottom"),
                            scale=alt.Scale(domain=list(counts.Status),
                                            range=[STATUS_COLORS[s] for s in counts.Status])),
            tooltip=["Status", "Records"]).properties(height=260), width="stretch")
