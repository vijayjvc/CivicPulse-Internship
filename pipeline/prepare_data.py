
from pathlib import Path
import polars as pl

# 1. Define project paths
PROJECT_ROOT = Path(__file__).resolve().parents[1]

SOURCE_FILE = PROJECT_ROOT / "cleaned_dockets_privacy_safe.csv"

OUTPUT_FILE = (
    PROJECT_ROOT
    / "data"
    / "clean"
    / "cleaned_dockets.parquet"
)

# 2. Read the existing cleaned CSV
print("Reading source dataset...")

df = pl.read_csv(SOURCE_FILE)

original_rows = df.height
original_columns = df.width

print(f"Original rows: {original_rows}")
print(f"Original columns: {original_columns}")

# 3. Convert date columns into Datetime
date_columns = ["logged_at", "closed_at"]

df = df.with_columns(
    [
        pl.col(column).str.to_datetime(
            format="%Y-%m-%d %H:%M:%S",
            strict=True
        )
        for column in date_columns
    ]
)

# 4. Save as Parquet
OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

df.write_parquet(
    OUTPUT_FILE,
    compression="zstd"
)

# 5. Read Parquet again to verify
verified_df = pl.read_parquet(OUTPUT_FILE)

if verified_df.shape != df.shape:
    raise ValueError("Row or column count mismatch!")

print("\nPipeline completed successfully!")
print(f"Rows: {verified_df.height}")
print(f"Columns: {verified_df.width}")
print(f"Output file: {OUTPUT_FILE}")
print("\nFinal schema:")
print(verified_df.schema)
