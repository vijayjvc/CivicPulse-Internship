
from pathlib import Path
import os
import duckdb

# 1. Identify project directory
PROJECT_ROOT = Path(__file__).resolve().parents[1]

SQL_FILE = PROJECT_ROOT / "sql" / "complaint_metrics.sql"
PARQUET_FILE = (
    PROJECT_ROOT
    / "data"
    / "clean"
    / "cleaned_dockets.parquet"
)

# 2. Check required files
if not SQL_FILE.exists():
    raise FileNotFoundError(f"SQL file not found: {SQL_FILE}")

if not PARQUET_FILE.exists():
    raise FileNotFoundError(f"Parquet file not found: {PARQUET_FILE}")

# 3. Set project root as working directory
os.chdir(PROJECT_ROOT)

# 4. Read SQL queries
sql_content = SQL_FILE.read_text(encoding="utf-8")
queries = [
    query.strip()
    for query in sql_content.split(";")
    if query.strip()
]

# 5. Connect to DuckDB
con = duckdb.connect(database=":memory:")

try:
    print("CivicPulse - DuckDB Metrics")
    print("=" * 45)

    for index, query in enumerate(queries, start=1):
        print(f"\nQUERY {index}")
        print("-" * 45)

        result = con.execute(query)
        print(result.fetchdf().to_string(index=False))

    print("\nAll SQL queries executed successfully!")

finally:
    con.close()
