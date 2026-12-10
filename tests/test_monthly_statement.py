
import duckdb
from pathlib import Path


def test_monthly_statement_reconciles_and_repeat_build_is_stable(
    tmp_path, monkeypatch
):
    project_root = Path(__file__).resolve().parents[1]
    sql = (
        project_root / "sql" / "monthly_operational_statement.sql"
    ).read_text(encoding="utf-8")

    # Create an isolated test dataset for GitHub Actions.
    data_dir = tmp_path / "data" / "clean"
    data_dir.mkdir(parents=True)

    parquet_path = data_dir / "validated_dockets.parquet"

    con = duckdb.connect()

    try:
        con.execute("""
            CREATE TABLE source_data (
                DOCKET_NO VARCHAR,
                logged_at TIMESTAMP,
                closed_at TIMESTAMP,
                nature VARCHAR,
                subdivision VARCHAR,
                status VARCHAR,
                eligible BOOLEAN
            )
        """)

        con.execute("""
            INSERT INTO source_data VALUES
            ('N001', '2025-11-10 09:00:00',
             '2025-11-12 10:00:00', 'NO SUPPLY',
             'MAHAL', 'CLOSED', TRUE),

            ('N002', '2025-11-20 09:00:00',
             '2025-12-05 10:00:00', 'VOLTAGE',
             'SADAR', 'CLOSED', TRUE),

            ('A001', '2026-04-05 09:00:00',
             '2026-04-10 10:00:00', 'NO SUPPLY',
             'MAHAL', 'CLOSED', TRUE),

            ('A002', '2026-04-20 09:00:00',
             '2026-05-02 10:00:00', 'VOLTAGE',
             'SADAR', 'CLOSED', TRUE),

            ('A003', '2026-04-25 09:00:00',
             NULL, 'METER', 'HINGNA', 'OPEN', TRUE),

            ('O001', '2026-10-03 09:00:00',
             NULL, 'NO SUPPLY', 'UMRED',
             'IN PROGRESS', TRUE)
        """)

        con.execute(
            "COPY source_data TO ? (FORMAT PARQUET)",
            [str(parquet_path)]
        )

        # Run the SQL against the temporary dataset.
        monkeypatch.chdir(tmp_path)
        con.execute(sql)

        totals = con.execute("""
            SELECT
                SUM(received),
                SUM(closed_by_month_end),
                SUM(pending_at_month_end)
            FROM monthly_operational_statement
        """).fetchone()

        received, closed, pending = totals

        assert received == 6
        assert closed == 2
        assert pending == 4
        assert closed + pending == received

        months = con.execute("""
            SELECT COUNT(DISTINCT reporting_month)
            FROM monthly_operational_statement
        """).fetchone()[0]

        assert months == 3

        april = con.execute("""
            SELECT
                SUM(received),
                SUM(closed_by_month_end),
                SUM(pending_at_month_end)
            FROM monthly_operational_statement
            WHERE reporting_month = DATE '2026-04-01'
        """).fetchone()

        assert april == (3, 1, 2)

        april_before = con.execute("""
            SELECT *
            FROM monthly_operational_statement
            WHERE reporting_month = DATE '2026-04-01'
            ORDER BY nature, subdivision
        """).fetchall()

        # Rebuild from the same source and compare April.
        con.execute(sql)

        april_after = con.execute("""
            SELECT *
            FROM monthly_operational_statement
            WHERE reporting_month = DATE '2026-04-01'
            ORDER BY nature, subdivision
        """).fetchall()

        assert april_before == april_after

    finally:
        con.close()
