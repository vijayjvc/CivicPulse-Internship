
import argparse
import uuid
import time
from pathlib import Path
from datetime import datetime, timezone

import duckdb
import pandas as pd


# --------------------------------------------------
# 1. CONFIGURATION
# --------------------------------------------------

SOURCE_FILE = Path(
    r"C:\Users\jdine\Downloads\VUVL_dockets_Nov25_Oct26\VUVL_dockets_2025_11.csv"
)

DB_FILE = Path("data/warehouse.duckdb")

REQUIRED_COLUMNS = [
    "DOCKET_NO",
    "LOGGED_AT",
    "CLOSED_AT",
    "NATURE",
    "SUBDIVISION",
    "STATUS",
    "MODE",
    "CONSUMER_NAME",
    "CONTACT",
    "FEEDER",
    "CONS_CAT",
]

PRIVATE_COLUMNS = ["CONSUMER_NAME", "CONTACT"]


# --------------------------------------------------
# 2. HELPER FUNCTIONS
# --------------------------------------------------

def quote_columns(columns):
    """Safely quote column names for DuckDB SQL."""
    return ", ".join(
        '"' + str(column).replace('"', '""') + '"'
        for column in columns
    )


def validate_row_reconciliation(
    rows_read,
    rows_loaded,
    rows_set_aside
):
    """Ensure every input row is either loaded or set aside."""

    if rows_read != rows_loaded + rows_set_aside:
        raise ValueError(
            f"Row count reconciliation failed: "
            f"{rows_read} != {rows_loaded} + {rows_set_aside}"
        )


# --------------------------------------------------
# 3. MAIN LOADING FUNCTION
# --------------------------------------------------

def main(source_file: Path = SOURCE_FILE):

    start_time = time.perf_counter()

    DB_FILE.parent.mkdir(parents=True, exist_ok=True)

    if not source_file.exists():
        raise FileNotFoundError(
            f"Source file not found: {source_file}"
        )

    print("\nReading monthly source file...")

    df = pd.read_csv(
        source_file,
        dtype={"DOCKET_NO": "string"}
    )

    rows_read = len(df)

    # --------------------------------------------------
    # 4. CHECK REQUIRED COLUMNS
    # --------------------------------------------------

    missing_columns = [
        column
        for column in REQUIRED_COLUMNS
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    df = df.copy()

    df["source_file"] = source_file.name
    df["source_row_number"] = df.index + 2

    # --------------------------------------------------
    # 5. VALIDATE DATE COLUMNS
    # --------------------------------------------------

    

    # --------------------------------------------------
    # 5. VALIDATE DATE COLUMNS
    # --------------------------------------------------

    logged_original = df["LOGGED_AT"].copy()
    closed_original = df["CLOSED_AT"].copy()

    def parse_dates(values):
        values = values.astype("string").str.strip()

        parsed = pd.Series(
            pd.NaT,
            index=values.index,
            dtype="datetime64[ns]"
        )

        non_empty = values.notna() & values.ne("")

        # ISO format: YYYY-MM-DD or YYYY-MM-DDTHH:MM:SS
        iso = non_empty & values.str.match(
            r"^\d{4}-\d{2}-\d{2}",
            na=False
        )

        # Remaining formats use day-first interpretation
        day_first = non_empty & ~iso

        if iso.any():
            parsed.loc[iso] = pd.to_datetime(
                values.loc[iso],
                format="ISO8601",
                errors="coerce"
            )

        if day_first.any():
            parsed.loc[day_first] = pd.to_datetime(
                values.loc[day_first],
                format="mixed",
                dayfirst=True,
                errors="coerce"
            )

        return parsed

    logged_parsed = parse_dates(logged_original)
    closed_parsed = parse_dates(closed_original)

    logged_text = logged_original.astype("string").str.strip()
    closed_text = closed_original.astype("string").str.strip()

    logged_invalid = (
        logged_original.isna()
        | logged_text.eq("").fillna(True)
        | logged_parsed.isna()
    )

    closed_invalid = (
        closed_original.notna()
        & closed_text.ne("").fillna(False)
        & closed_parsed.isna()
    )

    invalid_close_order = (
        logged_parsed.notna()
        & closed_parsed.notna()
        & (closed_parsed < logged_parsed)
    )


    # --------------------------------------------------
    # 6. VALIDATE DOCKET NUMBERS
    # --------------------------------------------------

    docket_text = df["DOCKET_NO"].astype("string").str.strip()

    missing_docket = (
        df["DOCKET_NO"].isna()
        | docket_text.eq("").fillna(True)
    )

    duplicate_mask = docket_text.duplicated(
        keep="first"
    )

    # --------------------------------------------------
    # 7. ASSIGN REJECTION REASONS
    # --------------------------------------------------

    df["set_aside_reason"] = pd.NA

    df.loc[
        missing_docket,
        "set_aside_reason"
    ] = "MISSING_DOCKET_NO"

    df.loc[
        logged_invalid & df["set_aside_reason"].isna(),
        "set_aside_reason"
    ] = "INVALID_LOGGED_AT"

    df.loc[
        closed_invalid & df["set_aside_reason"].isna(),
        "set_aside_reason"
    ] = "INVALID_CLOSED_AT"

    df.loc[
        invalid_close_order & df["set_aside_reason"].isna(),
        "set_aside_reason"
    ] = "INVALID_CLOSE_DATE"

    df.loc[
        duplicate_mask & df["set_aside_reason"].isna(),
        "set_aside_reason"
    ] = "DUPLICATE_DOCKET"

    # --------------------------------------------------
    # 8. SEPARATE ACCEPTED AND REJECTED RECORDS
    # --------------------------------------------------

    aside_df = df[
        df["set_aside_reason"].notna()
    ].copy()

    loaded_df = df[
        df["set_aside_reason"].isna()
    ].copy()

    loaded_df["LOGGED_AT"] = logged_parsed.loc[loaded_df.index]
    loaded_df["CLOSED_AT"] = closed_parsed.loc[loaded_df.index]

    aside_df["LOGGED_AT"] = logged_parsed.loc[aside_df.index]
    aside_df["CLOSED_AT"] = closed_parsed.loc[aside_df.index]

    loaded_df = loaded_df.drop(
        columns=["set_aside_reason"]
    )

    # --------------------------------------------------
    # 9. ADD AUDIT INFORMATION
    # --------------------------------------------------

    run_id = str(uuid.uuid4())
    loaded_at = datetime.now(timezone.utc)

    loaded_df["run_id"] = run_id
    loaded_df["loaded_at"] = loaded_at

    aside_df["run_id"] = run_id
    aside_df["loaded_at"] = loaded_at

    # Remove personal information before database storage.
    loaded_df = loaded_df.drop(
        columns=PRIVATE_COLUMNS,
        errors="ignore"
    )

    aside_df = aside_df.drop(
        columns=PRIVATE_COLUMNS,
        errors="ignore"
    )

    rows_loaded = len(loaded_df)
    rows_set_aside = len(aside_df)

    # --------------------------------------------------
    # 10. ROW COUNT RECONCILIATION
    # --------------------------------------------------

    validate_row_reconciliation(
        rows_read,
        rows_loaded,
        rows_set_aside
    )

    print("\nVALIDATION COMPLETED")
    print("Rows read:", rows_read)
    print("Rows accepted:", rows_loaded)
    print("Rows rejected:", rows_set_aside)

    # --------------------------------------------------
    # 11. CONNECT TO DUCKDB
    # --------------------------------------------------

    con = duckdb.connect(str(DB_FILE))

    try:

        con.register("loaded_df", loaded_df)
        con.register("aside_df", aside_df)

        con.execute("BEGIN TRANSACTION")

        # --------------------------------------------------
        # 12. CREATE TABLES
        # --------------------------------------------------

        con.execute("""
            CREATE TABLE IF NOT EXISTS monthly_dockets
            AS SELECT * FROM loaded_df WHERE 1=0
        """)

        con.execute("""
            CREATE TABLE IF NOT EXISTS set_aside_rows
            AS SELECT * FROM aside_df WHERE 1=0
        """)

        con.execute("""
            CREATE TABLE IF NOT EXISTS run_log (
                run_id VARCHAR,
                source_file VARCHAR,
                run_timestamp TIMESTAMP,
                rows_read BIGINT,
                rows_loaded BIGINT,
                rows_set_aside BIGINT,
                elapsed_seconds DOUBLE,
                status VARCHAR
            )
        """)

        con.execute("""
            ALTER TABLE run_log
            ADD COLUMN IF NOT EXISTS elapsed_seconds DOUBLE
        """)

        # --------------------------------------------------
        # 13. REMOVE PRIVATE COLUMNS FROM OLD TABLES
        # --------------------------------------------------

        for table_name in [
            "monthly_dockets",
            "set_aside_rows"
        ]:

            existing_columns = con.execute("""
                SELECT column_name
                FROM information_schema.columns
                WHERE table_name = ?
            """, [table_name]).fetchall()

            existing_names = [
                row[0] for row in existing_columns
            ]

            private_existing = [
                column
                for column in PRIVATE_COLUMNS
                if column in existing_names
            ]

            if private_existing:

                remaining_columns = [
                    column
                    for column in existing_names
                    if column not in PRIVATE_COLUMNS
                ]

                selected_columns = quote_columns(
                    remaining_columns
                )

                safe_table = f"{table_name}_safe"

                con.execute(
                    f"""
                    CREATE OR REPLACE TABLE "{safe_table}" AS
                    SELECT {selected_columns}
                    FROM "{table_name}"
                    """
                )

                con.execute(
                    f'DROP TABLE "{table_name}"'
                )

                con.execute(
                    f'ALTER TABLE "{safe_table}" '
                    f'RENAME TO "{table_name}"'
                )

        # --------------------------------------------------
        # 14. SAFE MONTHLY RELOADING
        # --------------------------------------------------

        con.execute(
            """
            DELETE FROM monthly_dockets
            WHERE source_file = ?
            """,
            [source_file.name]
        )

        con.execute(
            """
            DELETE FROM set_aside_rows
            WHERE source_file = ?
            """,
            [source_file.name]
        )

        # --------------------------------------------------
        # 15. INSERT ACCEPTED RECORDS
        # --------------------------------------------------

        loaded_columns = list(loaded_df.columns)
        loaded_column_sql = quote_columns(loaded_columns)

        con.execute(
            f"""
            INSERT INTO monthly_dockets ({loaded_column_sql})
            SELECT {loaded_column_sql}
            FROM loaded_df
            """
        )

        # --------------------------------------------------
        # 16. INSERT REJECTED RECORDS
        # --------------------------------------------------

        aside_columns = list(aside_df.columns)
        aside_column_sql = quote_columns(aside_columns)

        con.execute(
            f"""
            INSERT INTO set_aside_rows ({aside_column_sql})
            SELECT {aside_column_sql}
            FROM aside_df
            """
        )

        # --------------------------------------------------
        # 17. SAVE RUN HISTORY
        # --------------------------------------------------

        elapsed_seconds = time.perf_counter() - start_time

        con.execute("""
            INSERT INTO run_log (
                run_id,
                source_file,
                run_timestamp,
                rows_read,
                rows_loaded,
                rows_set_aside,
                elapsed_seconds,
                status
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, [
            run_id,
            source_file.name,
            loaded_at.replace(tzinfo=None),
            rows_read,
            rows_loaded,
            rows_set_aside,
            elapsed_seconds,
            "SUCCESS"
        ])

        con.execute("COMMIT")

        # --------------------------------------------------
        # 18. DISPLAY RESULTS
        # --------------------------------------------------

        print("\nMONTHLY LOAD COMPLETED")
        print("=" * 45)

        print("Source file:", source_file.name)
        print("Rows read:", rows_read)
        print("Rows loaded:", rows_loaded)
        print("Rows set aside:", rows_set_aside)

        print(
            "Reconciliation:",
            rows_read,
            "=",
            rows_loaded,
            "+",
            rows_set_aside
        )

        print("Elapsed seconds:", round(elapsed_seconds, 2))
        print("Run ID:", run_id)
        print("Database:", DB_FILE)

        print("\nREJECTION REASONS")
        print("-" * 45)

        if rows_set_aside > 0:

            print(
                con.execute("""
                    SELECT
                        set_aside_reason,
                        COUNT(*) AS rejected_count
                    FROM set_aside_rows
                    WHERE source_file = ?
                    GROUP BY set_aside_reason
                    ORDER BY set_aside_reason
                """, [source_file.name]).df().to_string(index=False)
            )

        else:
            print("No rejected records.")

        print("\nLATEST RUN LOG")
        print("-" * 45)

        print(
            con.execute("""
                SELECT
                    source_file,
                    rows_read,
                    rows_loaded,
                    rows_set_aside,
                    elapsed_seconds,
                    status
                FROM run_log
                ORDER BY run_timestamp DESC
                LIMIT 1
            """).df().to_string(index=False)
        )

    except Exception:

        con.execute("ROLLBACK")
        raise

    finally:

        con.close()


# --------------------------------------------------
# 19. EXECUTION
# --------------------------------------------------

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Load a monthly VUVL CSV file into DuckDB."
    )

    parser.add_argument(
        "--source",
        type=Path,
        default=SOURCE_FILE,
        help="Path to the monthly VUVL CSV file."
    )

    args = parser.parse_args()
    main(args.source)
