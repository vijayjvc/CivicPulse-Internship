import duckdb
from pathlib import Path


def test_monthly_statement_reconciles_and_preserves_april():
    con = duckdb.connect()

    try:
        sql = Path(
            "sql/monthly_operational_statement.sql"
        ).read_text(encoding="utf-8")

        con.execute(sql)

        result = con.execute("""
            SELECT
                SUM(received),
                SUM(closed_by_month_end),
                SUM(pending_at_month_end)
            FROM monthly_operational_statement
        """).fetchone()

        received, closed, pending = result

        assert received == 30428
        assert closed + pending == received

        months = con.execute("""
            SELECT COUNT(DISTINCT reporting_month)
            FROM monthly_operational_statement
        """).fetchone()[0]

        assert months == 12

        april = con.execute("""
            SELECT *
            FROM monthly_operational_statement
            WHERE reporting_month = DATE '2026-04-01'
            ORDER BY nature, subdivision
        """).fetchall()

        assert len(april) == 89

        con.execute(sql)

        april_after = con.execute("""
            SELECT *
            FROM monthly_operational_statement
            WHERE reporting_month = DATE '2026-04-01'
            ORDER BY nature, subdivision
        """).fetchall()

        assert april == april_after

    finally:
        con.close()