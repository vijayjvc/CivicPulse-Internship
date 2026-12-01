import streamlit as st
import pandas as pd

st.set_page_config(page_title="CivicPulse | VUVL Service Analytics", layout="wide")
st.title("CivicPulse – VUVL Service Analytics")
st.caption("Internship prototype | Based on supplied Nov 2025–Oct 2026 docket exports")
df = pd.read_csv("cleaned_dockets_privacy_safe.csv", parse_dates=["logged_at", "closed_at"])
df = df[df["eligible"] == True].copy()

months = sorted(df["month"].dropna().unique())
cats = sorted(df["nature"].dropna().unique())
subs = sorted(df["subdivision"].dropna().unique())
c1,c2,c3 = st.columns(3)
with c1: selected_months = st.multiselect("Month", months, default=months)
with c2: selected_cats = st.multiselect("Complaint category", cats, default=cats)
with c3: selected_subs = st.multiselect("Subdivision", subs, default=subs)

f = df[df["month"].isin(selected_months) & df["nature"].isin(selected_cats) & df["subdivision"].isin(selected_subs)]
closed = f[f["status"].eq("CLOSED")]
valid_times = closed["restore_hours"].dropna()
k1,k2,k3,k4 = st.columns(4)
k1.metric("Eligible dockets", f"{len(f):,}")
k2.metric("Closed", f"{len(closed):,}")
k3.metric("Open / in progress", f"{len(f)-len(closed):,}")
k4.metric("Median restoration (hrs)", "—" if valid_times.empty else f"{valid_times.median():.1f}")

left,right = st.columns(2)
with left:
    st.subheader("Dockets by month")
    st.bar_chart(f.groupby("month").size())
with right:
    st.subheader("Dockets by subdivision")
    st.bar_chart(f.groupby("subdivision").size().sort_values(ascending=False))
st.subheader("Complaint category")
st.dataframe(f.groupby("nature").agg(Dockets=("DOCKET_NO","count")).sort_values("Dockets",ascending=False), use_container_width=True)
st.subheader("Data limitations")
st.warning("Urban/rural SLA results are not calculated: the supplied materials do not include the subdivision urban/rural mapping. Planned-shutdown exclusions and feeder-event grouping also require client-provided shutdown data and decisions on missing feeder codes.")
st.caption("Privacy: consumer names and phone numbers are not included in this prototype dataset.")
