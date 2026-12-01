
from pathlib import Path
import polars as pl

# 1. Locate the Parquet dataset
PROJECT_ROOT = Path(__file__).resolve().parents[1]

PARQUET_FILE = (
    PROJECT_ROOT
    / "data"
    / "clean"
    / "cleaned_dockets.parquet"
)

# 2. Read the dataset
df = pl.read_parquet(PARQUET_FILE)

print("=" * 55)
print("CIVICPULSE - DATA QUALITY PROFILE")
print("=" * 55)

# 3. Basic dataset information
print(f"\nTotal rows: {df.height}")
print(f"Total columns: {df.width}")

# 4. Missing values by column
print("\nMISSING VALUES")
print("-" * 55)

null_counts = df.null_count()

for column in df.columns:
    count = null_counts[column][0]
    if count > 0:
        print(f"{column}: {count}")

if sum(null_counts.row(0)) == 0:
    print("No missing values found.")

# 5. Duplicate docket numbers
duplicates = df.select(
    pl.col("DOCKET_NO").is_duplicated().sum()
).item()

print(f"\nDuplicate docket records: {duplicates}")

# 6. Negative restoration hours
negative_hours = df.filter(
    pl.col("restore_hours") < 0
).height

print(f"Negative restoration hours: {negative_hours}")

# 7. Complaints closed before logged date
invalid_dates = df.filter(
    pl.col("closed_at") < pl.col("logged_at")
).height

print(f"Closed before logged: {invalid_dates}")

# 8. Existing quality flags
print("\nEXISTING QUALITY FLAGS")
print("-" * 55)

flag_columns = [
    "is_test",
    "out_of_scope",
    "invalid_close",
    "feeder_blank"
]

for column in flag_columns:
    count = df.filter(pl.col(column) == True).height
    print(f"{column}: {count}")

print("\nQuality profiling completed!")
