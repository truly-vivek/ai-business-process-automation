from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from analytics import calculate_kpis, load_operations_data

st.set_page_config(page_title="Operations Intelligence", page_icon="📊", layout="wide")
st.title("Operations Intelligence")
st.caption("Service operations overview · Synthetic demonstration dataset")

DATA_PATH = Path(__file__).parent / "data" / "operations.csv"

try:
    data = load_operations_data(DATA_PATH)
except (OSError, ValueError) as exc:
    st.error(f"Could not load dashboard data: {exc}")
    st.stop()

with st.sidebar:
    st.header("Filters")
    min_date = data["created_at"].min().date()
    max_date = data["created_at"].max().date()
    date_range = st.date_input("Created between", value=(min_date, max_date),
                               min_value=min_date, max_value=max_date)
    teams = st.multiselect("Team", sorted(data["team"].unique()), default=sorted(data["team"].unique()))
    categories = st.multiselect("Category", sorted(data["category"].unique()),
                                default=sorted(data["category"].unique()))

filtered = data.copy()
if isinstance(date_range, tuple) and len(date_range) == 2:
    start, end = pd.Timestamp(date_range[0]), pd.Timestamp(date_range[1]) + pd.Timedelta(days=1)
    filtered = filtered[(filtered["created_at"] >= start) & (filtered["created_at"] < end)]
if teams:
    filtered = filtered[filtered["team"].isin(teams)]
else:
    filtered = filtered.iloc[0:0]
if categories:
    filtered = filtered[filtered["category"].isin(categories)]
else:
    filtered = filtered.iloc[0:0]

kpis = calculate_kpis(filtered)
c1, c2, c3, c4 = st.columns(4)
c1.metric("Requests", f"{kpis['total_requests']:,}")
c2.metric("Completion rate", f"{kpis['completion_rate']:.1f}%")
c3.metric("SLA attainment", f"{kpis['sla_attainment']:.1f}%")
c4.metric("Avg. resolution", f"{kpis['average_resolution_hours']:.1f} hrs")

left, right = st.columns(2)
with left:
    st.subheader("Request volume")
    if filtered.empty:
        st.info("No records match the selected filters.")
    else:
        daily = (filtered.assign(day=filtered["created_at"].dt.date)
                 .groupby("day", as_index=False).size().rename(columns={"size": "requests"}))
        st.plotly_chart(px.line(daily, x="day", y="requests", markers=True,
                                title="Requests created per day"), use_container_width=True)
with right:
    st.subheader("Requests by category")
    if not filtered.empty:
        mix = filtered.groupby("category", as_index=False).size().rename(columns={"size": "requests"})
        st.plotly_chart(px.pie(mix, names="category", values="requests", hole=0.55),
                        use_container_width=True)

st.subheader("Team performance")
if not filtered.empty:
    team_stats = (filtered.groupby("team", as_index=False)
                  .agg(requests=("request_id", "count"), sla_attainment=("sla_met", "mean")))
    team_stats["sla_attainment"] *= 100
    st.plotly_chart(px.bar(team_stats, x="team", y="requests", color="sla_attainment",
                           color_continuous_scale="Blues", hover_data={"sla_attainment": ":.1f"}),
                    use_container_width=True)

st.subheader("Filtered request records")
display = filtered.sort_values("created_at", ascending=False).copy()
display["created_at"] = display["created_at"].dt.strftime("%Y-%m-%d %H:%M")
display["resolved_at"] = display["resolved_at"].dt.strftime("%Y-%m-%d %H:%M")
st.dataframe(display, use_container_width=True, hide_index=True)
st.download_button("Download filtered CSV", filtered.to_csv(index=False).encode("utf-8"),
                   file_name="filtered_operations.csv", mime="text/csv")

st.caption("Demo data only. Replace it with an approved, privacy-reviewed export before business use.")
