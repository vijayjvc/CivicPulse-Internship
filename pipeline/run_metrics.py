
from pathlib import Path
import pandas as pd

from pipeline.measures import (
    calculate_volume,
    calculate_median_time_to_close,
    calculate_p90_time_to_close,
    calculate_open_backlog,
    calculate_on_time_closure_share,
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATA_FILE = PROJECT_ROOT / "cleaned_dockets_privacy_safe.csv"

if not DATA_FILE.exists():
    raise FileNotFoundError(f"Dataset not found: {DATA_FILE}")

df = pd.read_csv(DATA_FILE)

volume = calculate_volume(df)
median_hours = calculate_median_time_to_close(df)
p90_hours = calculate_p90_time_to_close(df)
backlog = calculate_open_backlog(df)

print("\nCIVICPULSE - CENTRAL METRICS REPORT")
print("=" * 45)

print(f"Eligible docket volume: {volume:,}")
print(f"Median time to close: {median_hours}")
print(f"P90 time to close: {p90_hours}")
print(f"Open backlog: {backlog:,}")

# The current dataset does not contain an approved area classification.
if "area_type" in df.columns:
    targets_file = (
        PROJECT_ROOT.parent
        / "VUVL_dockets_Nov25_Oct26"
        / "VUVL_dockets_targets.csv"
    )

    if targets_file.exists():
        targets = pd.read_csv(targets_file)

        on_time_share = calculate_on_time_closure_share(
            df,
            targets
        )

        print(f"On-time closure share: {on_time_share}")
    else:
        print("On-time closure share: UNAVAILABLE - targets file not found")
else:
    print(
        "On-time closure share: UNAVAILABLE - "
        "approved urban/rural classification is missing"
    )

print("=" * 45)
print("Metrics calculated using pipeline.measures")
