
import duckdb
import pandas as pd
from pathlib import Path


def run_dimension_sql(tmp_path):
    sample = pd.DataFrame({
        "DOCKET_NO": ["D1", "D2", "D3", "D4"],
        "logged_at": pd.to_datetime([
            "2025-11-01 08:00",
            "2025-11-01 10:00",
            "2025-11-01 12:00",
            "2025-11-02 09:00",
        ]),
        "closed_at": pd.to_datetime([
            "2025-11-01 09:00",
            None,
            "2025-11-02 14:00",
            None,
        ]),
        "nature": [
            "NO SUPPLY",
            "NO SUPPLY",
            "VOLTAGE",
            "VOLTAGE",
        ],
        "subdivision": [
            "MAHAL",
            "MAHAL",
            "SADAR",
            "SADAR",
        ],
        "eligible": [True, True, True, True],
    })

    parquet_path = tmp_path / "sample.parquet"
    sample.to_parquet(parquet_path, index=False)

    sql = Path(
        "sql/daily_backlog_metrics_by_dimension.sql"
    ).read_text(encoding="utf-8")

    sql = sql.replace(
        "data/clean/validated_dockets.parquet",
        str(parquet_path).replace("\\", "/")
    )

    con = duckdb.connect(":memory:")
    con.execute(sql)

    return con


def test_daily_dimensions_logged_and_closed(tmp_path):
    con = run_dimension_sql(tmp_path)

    result = con.execute("""
        SELECT
            SUM(complaints_logged),
            SUM(complaints_closed)
        FROM daily_backlog_metrics_by_dimension
    """).fetchone()

    assert result == (4, 2)
    con.close()


def test_daily_dimensions_separate_nature_and_subdivision(tmp_path):
    con = run_dimension_sql(tmp_path)

    rows = con.execute("""
        SELECT
            nature,
            subdivision,
            SUM(complaints_logged)
        FROM daily_backlog_metrics_by_dimension
        GROUP BY 1, 2
        ORDER BY 1, 2
    """).fetchall()

    assert rows == [
        ("NO SUPPLY", "MAHAL", 2),
        ("VOLTAGE", "SADAR", 2),
    ]
    con.close()


def test_daily_dimensions_backlog_ageing_reconciles(tmp_path):
    con = run_dimension_sql(tmp_path)

    result = con.execute("""
        SELECT
            SUM(pending_end_of_day),
            SUM(pending_under_24_hours)
              + SUM(pending_24_to_72_hours)
              + SUM(pending_over_72_hours)
        FROM daily_backlog_metrics_by_dimension
        WHERE report_date = DATE '2025-11-01'
    """).fetchone()

    assert result == (2, 2)
    con.close()
