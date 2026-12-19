
from pathlib import Path
import polars as pl
import pandera.polars as pa

PROJECT_ROOT = Path(__file__).resolve().parents[1]

INPUT_FILE = PROJECT_ROOT / "data/clean/cleaned_dockets.parquet"
VALID_FILE = PROJECT_ROOT / "data/clean/validated_dockets.parquet"
QUARANTINE_FILE = PROJECT_ROOT / "data/quarantine/invalid_dockets.parquet"

# Read dataset
df = pl.read_parquet(INPUT_FILE)

# Identify status column
status_col = "status" if "status" in df.columns else "STATUS"

if status_col not in df.columns:
    raise ValueError("STATUS column is missing from the dataset")

# Normalize complaint status for business-rule checks
df = df.with_columns(
    pl.col(status_col)
    .cast(pl.String)
    .str.strip_chars()
    .str.to_uppercase()
    .alias("_status_norm")
)

# Business validation rules
# 1. CLOSED complaints must have a closing date.
# 2. Closing date cannot be earlier than logged date.
invalid_condition = (
    (
        (pl.col("_status_norm") == "CLOSED")
        & pl.col("closed_at").is_null()
    )
    |
    (
        pl.col("closed_at").is_not_null()
        & (pl.col("closed_at") < pl.col("logged_at"))
    )
)

# Separate valid and invalid records
invalid = df.filter(invalid_condition).drop("_status_norm")

valid = df.filter(~invalid_condition).drop("_status_norm")

# Define Pandera schema
schema = pa.DataFrameSchema(
    {
        "DOCKET_NO": pa.Column(pl.String, nullable=False),
        status_col: pa.Column(pl.String, nullable=True),
        "logged_at": pa.Column(pl.Datetime, nullable=False),
        "closed_at": pa.Column(pl.Datetime, nullable=True),
        "restore_hours": pa.Column(
            pl.Float64,
            nullable=True,
            checks=pa.Check.ge(0)
        ),
        "eligible": pa.Column(pl.Boolean),
    },
    strict=False,
)

# Validate accepted records
validated = schema.validate(valid, lazy=True)

# Save validated and quarantined records
VALID_FILE.parent.mkdir(parents=True, exist_ok=True)
QUARANTINE_FILE.parent.mkdir(parents=True, exist_ok=True)

validated.write_parquet(VALID_FILE)
invalid.write_parquet(QUARANTINE_FILE)

print("\nPANDERA VALIDATION COMPLETED")
print("--------------------------------")
print(f"Original records: {df.height}")
print(f"Validated records: {validated.height}")
print(f"Quarantined records: {invalid.height}")
print("--------------------------------")
print("Business rules:")
print("1. CLOSED complaints must have CLOSED_AT.")
print("2. CLOSED_AT cannot precede LOGGED_AT.")
print("3. OPEN and IN PROGRESS can have missing CLOSED_AT.")
