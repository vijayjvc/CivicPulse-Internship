

import streamlit as st
import pandas as pd
import duckdb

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

st.title("CivicPulse - VUVL Service Analytics")
st.caption(
    "Internship prototype | Reporting period: Nov 2025 - Oct 2026"
)

df = pd.read_parquet(
    "data/clean/validated_dockets.parquet"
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
    selected_cats = st.multiselect(
        "Complaint category", cats, default=cats
    )

with c3:
    selected_subs = st.multiselect(
        "Subdivision", subs, default=subs
    )

f = df[
    df["month"].isin(selected_months)
    & df["nature"].isin(selected_cats)
    & df["subdivision"].isin(selected_subs)
].copy()

# Centralised business measures
volume = calculate_volume(f)
median_hours = calculate_median_time_to_close(f)
p90_hours = calculate_p90_time_to_close(f)
backlog = calculate_open_backlog(f)

status = f["status"].astype("string").str.strip().str.upper()

closed_count = int(status.eq("CLOSED").sum())

k1, k2, k3, k4, k5 = st.columns(5)

k1.metric("Eligible dockets", f"{volume:,}")
k2.metric("Closed", f"{closed_count:,}")
k3.metric("Open / in progress", f"{backlog:,}")

k4.metric(
    "Median time to close (hrs)",
    "-" if median_hours is None else f"{median_hours:.1f}"
)

k5.metric(
    "P90 time to close (hrs)",
    "-" if p90_hours is None else f"{p90_hours:.1f}"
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


# Daily operational metrics with historical carry-forward.
# Month selection controls displayed dates, not historical backlog inputs.

st.subheader("Daily complaints and backlog trend")

daily_source = df[
    df["nature"].isin(selected_cats)
    & df["subdivision"].isin(selected_subs)
].copy()

daily_source["logged_at"] = pd.to_datetime(
    daily_source["logged_at"], errors="coerce"
)
daily_source["closed_at"] = pd.to_datetime(
    daily_source["closed_at"], errors="coerce"
)

daily_source = daily_source[
    daily_source["logged_at"].notna()
].copy()

report_start = pd.Timestamp("2025-11-01")
report_end = pd.Timestamp("2026-10-31")
calendar = pd.date_range(report_start, report_end, freq="D")

daily_rows = []

for day in calendar:
    cutoff = day + pd.Timedelta(days=1)

    logged_count = int(
        daily_source["logged_at"].between(
            day, cutoff, inclusive="left"
        ).sum()
    )

    closed_count_day = int(
        daily_source["closed_at"].between(
            day, cutoff, inclusive="left"
        ).sum()
    )

    pending = daily_source[
        (daily_source["logged_at"] < cutoff)
        & (
            daily_source["closed_at"].isna()
            | (daily_source["closed_at"] >= cutoff)
        )
    ].copy()

    age_hours = (
        cutoff - pending["logged_at"]
    ).dt.total_seconds() / 3600.0

    daily_rows.append({
        "Date": day,
        "Complaints logged": logged_count,
        "Complaints closed": closed_count_day,
        "End-of-day backlog": len(pending),
        "Under 24 hours": int((age_hours < 24).sum()),
        "24 to 72 hours": int(
            ((age_hours >= 24) & (age_hours < 72)).sum()
        ),
        "Over 72 hours": int((age_hours >= 72).sum()),
    })

daily_df = pd.DataFrame(daily_rows).set_index("Date")

# Apply month selection to displayed dates only.
daily_display_df = daily_df[
    daily_df.index.strftime("%Y-%m").isin(selected_months)
]

st.line_chart(
    daily_display_df[
        ["Complaints logged", "Complaints closed"]
    ]
)

st.line_chart(
    daily_display_df[["End-of-day backlog"]]
)

st.subheader("Daily backlog aging")

st.area_chart(
    daily_display_df[
        ["Under 24 hours", "24 to 72 hours", "Over 72 hours"]
    ]
)

st.caption(
    "Backlog includes unresolved eligible complaints carried forward "
    "from earlier dates. Aging bands are descriptive operational "
    "categories, not approved regulatory SLA thresholds."
)


# Daily reporting grouped by complaint nature and subdivision.
st.subheader("Daily reporting by category and subdivision")

dimension_sql = open(
    "sql/daily_backlog_metrics_by_dimension.sql",
    encoding="utf-8"
).read()

dimension_con = duckdb.connect(":memory:")

try:
    dimension_con.execute(dimension_sql)

    dimension_df = dimension_con.execute("""
        SELECT
            report_date,
            nature,
            subdivision,
            complaints_logged,
            complaints_closed,
            pending_end_of_day,
            pending_under_24_hours,
            pending_24_to_72_hours,
            pending_over_72_hours
        FROM daily_backlog_metrics_by_dimension
        ORDER BY report_date, nature, subdivision
    """).fetchdf()

finally:
    dimension_con.close()

dimension_df["report_date"] = pd.to_datetime(
    dimension_df["report_date"]
)

# Apply the same dashboard filters.
dimension_df["month"] = (
    dimension_df["report_date"].dt.strftime("%Y-%m")
)

dimension_filtered = dimension_df[
    dimension_df["month"].isin(selected_months)
    & dimension_df["nature"].isin(selected_cats)
    & dimension_df["subdivision"].isin(selected_subs)
].copy()

st.caption(
    "Daily operational measures grouped by complaint nature "
    "and subdivision. All figures use eligible dockets."
)

st.dataframe(
    dimension_filtered.drop(columns=["month"]),
    width="stretch",
    height=450
)

st.download_button(
    label="Download daily category and subdivision report",
    data=dimension_filtered.drop(columns=["month"]).to_csv(index=False),
    file_name="daily_category_subdivision_report.csv",
    mime="text/csv"
)

st.caption(
    f"Displayed {len(dimension_filtered):,} daily dimension records."
)


st.subheader("Reporting-period reconciliation")

october_backlog = int(
    daily_df.loc[pd.Timestamp("2026-10-31"), "End-of-day backlog"]
)

st.metric(
    "Backlog at 31 October 2026",
    f"{october_backlog:,}"
)

st.caption(
    "The full eligible dataset contains 96 additional closures after "
    "October 2026. The later remaining backlog is 2,564; this is not "
    "the 31 October reporting-period backlog."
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
    "in this prototype dashboard."
)
