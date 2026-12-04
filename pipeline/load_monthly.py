import os
import uuid
from datetime import datetime, timezone

import duckdb
import pandas as pd

SOURCE_FILE = r"C:\Users\jdine\Downloads\VUVL_dockets_Nov25_Oct26\VUVL_dockets_2025_11.csv"
DB_FILE = "data/warehouse.duckdb"

def main():
    os.makedirs("data", exist_ok=True)

    if not os.path.exists(SOURCE_FILE):
        raise FileNotFoundError(SOURCE_FILE)

    # Read source file
    df = pd.read_csv(SOURCE_FILE)
    rows_read = len(df)

    # Identify exact duplicate rows (keep first occurrence)
    duplicate_mask = df.duplicated(keep="first")

    loaded_df = df.loc[~duplicate_mask].copy()
    aside_df = df.loc[duplicate_mask].copy()

    run_id = str(uuid.uuid4())
    source_name = os.path.basename(SOURCE_FILE)
    loaded_at = datetime.now(timezone.utc)

    # Add audit information
    loaded_df["source_file"] = source_name
    loaded_df["source_row_number"] = loaded_df.index + 2
    loaded_df["run_id"] = run_id
    loaded_df["loaded_at"] = loaded_at

    aside_df["source_file"] = source_name
    aside_df["source_row_number"] = aside_df.index + 2
    aside_df["run_id"] = run_id
    aside_df["set_aside_reason"] = "EXACT_DUPLICATE"
    aside_df["loaded_at"] = loaded_at

    rows_loaded = len(loaded_df)
    rows_set_aside = len(aside_df)

    if rows_read != rows_loaded + rows_set_aside:
        raise ValueError("Row count reconciliation failed!")

    # Connect to DuckDB
    con = duckdb.connect(DB_FILE)

    try:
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
                status VARCHAR
            )
        """)

        # Make reruns safe for this source file
        con.execute(
            "DELETE FROM monthly_dockets WHERE source_file = ?",
            [source_name]
        )
        con.execute(
            "DELETE FROM set_aside_rows WHERE source_file = ?",
            [source_name]
        )

        con.register("loaded_df", loaded_df)
        con.register("aside_df", aside_df)

        con.execute("INSERT INTO monthly_dockets SELECT * FROM loaded_df")
        con.execute("INSERT INTO set_aside_rows SELECT * FROM aside_df")

        con.execute("""
            INSERT INTO run_log VALUES (?, ?, ?, ?, ?, ?, ?)
        """, [
            run_id,
            source_name,
            loaded_at.replace(tzinfo=None),
            rows_read,
            rows_loaded,
            rows_set_aside,
            "SUCCESS"
        ])

        print("\nMONTHLY LOAD COMPLETED")
        print("----------------------")
        print("Source file:", source_name)
        print("Rows read:", rows_read)
        print("Rows loaded:", rows_loaded)
        print("Rows set aside:", rows_set_aside)
        print("Reconciliation:", rows_read, "=", rows_loaded, "+", rows_set_aside)
        print("Run ID:", run_id)
        print("Database:", DB_FILE)

        print("\nLATEST RUN LOG:")
        print(con.execute("""
            SELECT source_file, rows_read, rows_loaded,
                   rows_set_aside, status
            FROM run_log
            ORDER BY run_timestamp DESC
            LIMIT 1
        """).df().to_string(index=False))

    finally:
        con.close()

if __name__ == "__main__":
    main()
