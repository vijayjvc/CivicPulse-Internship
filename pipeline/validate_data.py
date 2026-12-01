
from pathlib import Path
import polars as pl
import pandera.polars as pa

PROJECT_ROOT = Path(__file__).resolve().parents[1]

INPUT_FILE = PROJECT_ROOT / "data/clean/cleaned_dockets.parquet"
VALID_FILE = PROJECT_ROOT / "data/clean/validated_dockets.parquet"
QUARANTINE_FILE = PROJECT_ROOT / "data/quarantine/invalid_dockets.parquet"

# Read dataset
df = pl.read_parquet(INPUT_FILE)

# Identify records with invalid closing dates
invalid = df.filter(
    pl.col("closed_at").is_not_null()
    & (pl.col("closed_at") < pl.col("logged_at"))
)

valid = df.filter(
    pl.col("closed_at").is_null()
    | (pl.col("closed_at") >= pl.col("logged_at"))
)

# Define Pandera schema
schema = pa.DataFrameSchema(
    {
        "DOCKET_NO": pa.Column(pl.String, nullable=False),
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

print("Pandera validation successful!")
print(f"Original records: {df.height}")
print(f"Validated records: {validated.height}")
print(f"Quarantined records: {invalid.height}")
