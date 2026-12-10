from datetime import datetime
from pathlib import Path

import duckdb
import pandas as pd


def build_daily_table(tmp_path):
    """Run daily backlog SQL against a small isolated test dataset."""

    records = pd.DataFrame(
        [
            {
                "DOCKET_NO": "VU100001",
                "logged_at": datetime(2025, 11, 1, 0, 0),
                "closed_at": datetime(2025, 11, 2, 12, 0),
                "nature": "NO SUPPLY",
                "subdivision": "HINGNA",
                "eligible": True,
            },
            {
                "DOCKET_NO": "VU100002",
                "logged_at": datetime(2025, 11, 1, 12, 0),
                "closed_at": None,
                "nature": "VOLTAGE",
                "subdivision": "UMRED",
                "eligible": True,
            },
            {
                "DOCKET_NO": "VU100003",
                "logged_at": datetime(2025, 11, 2, 0, 0),
                "closed_at": datetime(2025, 11, 3, 23, 0),
                "nature": "METER",
                "subdivision": "SAONER",
                "eligible": True,
            },
            {
                "DOCKET_NO": "VU100004",
                "logged_at": datetime(2025, 11, 3, 23, 0),
                "closed_at": datetime(2025, 11, 5, 10, 0),
                "nature": "METER",
                "subdivision": "KATOL",
                "eligible": True,
            },
            {
                "DOCKET_NO": "VU100005",
                "logged_at": datetime(2025, 11, 2, 8, 0),
                "closed_at": None,
                "nature": "TEST",
                "subdivision": "HINGNA",
                "eligible": False,
            },
        ]
    )

    parquet_path = tmp_path / "test_dockets.parquet"

    con = duckdb.connect()
    con.register("test_records", records)
    con.execute(
        "COPY test_records TO ? (FORMAT PARQUET)",
        [str(parquet_path)],
    )

    sql_path = Path("sql/daily_backlog_metrics.sql")
    sql = sql_path.read_text(encoding="utf-8")

    sql = sql.replace(
        "data/clean/validated_dockets.parquet",
        str(parquet_path).replace("\\", "/"),
    )

    con.execute(sql)
    return con


def test_daily_logged_and_closed_counts(tmp_path):
    con = build_daily_table(tmp_path)

    result = con.execute("""
        SELECT
            SUM(complaints_logged),
            SUM(complaints_closed),
            COUNT(*)
        FROM daily_backlog_metrics
    """).fetchone()

    assert result == (4, 2, 3)


def test_end_of_day_backlog_and_aging_bands(tmp_path):
    con = build_daily_table(tmp_path)

    result = con.execute("""
        SELECT
            pending_end_of_day,
            pending_under_24_hours,
            pending_24_to_72_hours,
            pending_over_72_hours
        FROM daily_backlog_metrics
        WHERE report_date = DATE '2025-11-01'
    """).fetchone()

    assert result == (2, 1, 1, 0)


def test_later_closure_remains_pending_at_reporting_end(tmp_path):
    con = build_daily_table(tmp_path)

    result = con.execute("""
        SELECT
            report_date,
            pending_end_of_day
        FROM daily_backlog_metrics
        ORDER BY report_date DESC
        LIMIT 1
    """).fetchone()

    assert result == (datetime(2025, 11, 3).date(), 2)


def test_aging_bands_reconcile_to_pending_backlog(tmp_path):
    con = build_daily_table(tmp_path)

    result = con.execute("""
        SELECT COUNT(*)
        FROM daily_backlog_metrics
        WHERE pending_end_of_day <>
            pending_under_24_hours
            + pending_24_to_72_hours
            + pending_over_72_hours
    """).fetchone()[0]

    assert result == 0
