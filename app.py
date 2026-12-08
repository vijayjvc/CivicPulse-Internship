
import streamlit as st
import pandas as pd

from pipeline.measures import (
    calculate_volume,
    calculate_median_time_to_close,
    calculate_p90_time_to_close,
    calculate_open_backlog,
)

st.set_page_config(
    page_title="CivicPulse | VUVL Service Analytics",
    layout="wide"
)

st.title("CivicPulse – VUVL Service Analytics")
st.caption("Internship prototype | Based on supplied Nov 2025–Oct 2026 docket exports")

df = pd.read_csv(
    "cleaned_dockets_privacy_safe.csv",
    parse_dates=["logged_at", "closed_at"]
)

# Keep the existing eligibility filter.
df = df[df["eligible"] == True].copy()

months = sorted(df["month"].dropna().unique())
cats = sorted(df["nature"].dropna().unique())
subs = sorted(df["subdivision"].dropna().unique())

c1, c2, c3 = st.columns(3)

with c1:
    selected_months = st.multiselect("Month", months, default=months)

with c2:
    selected_cats = st.multiselect("Complaint category", cats, default=cats)

with c3:
    selected_subs = st.multiselect("Subdivision", subs, default=subs)

f = df[
    df["month"].isin(selected_months)
    & df["nature"].isin(selected_cats)
    & df["subdivision"].isin(selected_subs)
].copy()

# Centralised measures
volume = calculate_volume(f)
median_hours = calculate_median_time_to_close(f)
p90_hours = calculate_p90_time_to_close(f)
backlog = calculate_open_backlog(f)

closed_count = int(
    f["status"].astype("string").str.strip().str.upper().eq("CLOSED").sum()
)

k1, k2, k3, k4, k5 = st.columns(5)

k1.metric("Eligible dockets", f"{volume:,}")
k2.metric("Closed", f"{closed_count:,}")
k3.metric("Open / in progress", f"{backlog:,}")

k4.metric(
    "Median time to close (hrs)",
    "—" if median_hours is None else f"{median_hours:.1f}"
)

k5.metric(
    "P90 time to close (hrs)",
    "—" if p90_hours is None else f"{p90_hours:.1f}"
)

left, right = st.columns(2)

with left:
    st.subheader("Dockets by month")
    st.bar_chart(f.groupby("month").size())

with right:
    st.subheader("Dockets by subdivision")
    st.bar_chart(
        f.groupby("subdivision")
        .size()
        .sort_values(ascending=False)
    )

st.subheader("Complaint category")

st.dataframe(
    f.groupby("nature")
    .agg(Dockets=("DOCKET_NO", "count"))
    .sort_values("Dockets", ascending=False),
    width="stretch"
)

st.subheader("Data limitations")

st.warning(
    "On-time closure share is not calculated because the supplied dataset "
    "does not contain an approved urban/rural classification for subdivisions. "
    "The BRD also has an unresolved question about whether CLOSED_AT represents "
    "actual restoration time. Median and P90 therefore use provisional "
    "time-to-close values. Planned-shutdown exclusions and feeder-event "
    "grouping also require client-provided data and decisions."
)

st.caption(
    "Privacy: consumer names and phone numbers are not included "
    "in this prototype dataset."
)
