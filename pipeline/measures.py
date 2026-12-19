
import pandas as pd


def _eligible_rows(df):
    """Return records marked eligible by the existing data pipeline."""
    required = {"eligible"}

    if not required.issubset(df.columns):
        raise ValueError("Dataset must contain an 'eligible' column.")

    return df.loc[df["eligible"].eq(True)].copy()


def _closed_rows(df):
    """Return eligible closed complaints with a valid closure duration."""
    required = {"status", "restore_hours"}

    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")

    rows = _eligible_rows(df)
    rows["status"] = rows["status"].astype("string").str.strip().str.upper()
    rows["restore_hours"] = pd.to_numeric(
        rows["restore_hours"], errors="coerce"
    )

    return rows.loc[
        rows["status"].eq("CLOSED")
        & rows["restore_hours"].notna()
        & rows["restore_hours"].ge(0)
    ].copy()


def calculate_volume(df):
    """
    Count all records marked eligible.

    Returns:
        int: Eligible complaint count.
    """
    return len(_eligible_rows(df))


def calculate_median_time_to_close(df):
    """
    Calculate median closure duration in hours for eligible closed complaints.

    Note:
        Uses restore_hours as a provisional closure-time measure.
        The BRD's restoration-time definition remains subject to confirmation.

    Returns:
        float: Median hours, or None if no valid durations exist.
    """
    rows = _closed_rows(df)

    if rows.empty:
        return None

    return float(rows["restore_hours"].median())


def calculate_p90_time_to_close(df):
    """
    Calculate the 90th percentile closure duration in hours.

    Uses linear interpolation, consistent with continuous quantile calculation.

    Returns:
        float: P90 hours, or None if no valid durations exist.
    """
    rows = _closed_rows(df)

    if rows.empty:
        return None

    return float(rows["restore_hours"].quantile(0.90, interpolation="linear"))


def calculate_open_backlog(df):
    """
    Count eligible complaints whose status is OPEN or IN PROGRESS.

    Returns:
        int: Open backlog count.
    """
    if "status" not in df.columns:
        raise ValueError("Dataset must contain a 'status' column.")

    rows = _eligible_rows(df)
    status = rows["status"].astype("string").str.strip().str.upper()

    return int(status.isin(["OPEN", "IN PROGRESS"]).sum())


def calculate_on_time_closure_share(
    df,
    targets_df,
    area_column="area_type"
):
    """
    Calculate the percentage of eligible closed complaints meeting their SLA.

    targets_df must contain NATURE, URBAN_HRS and RURAL_HRS.
    The complaint dataset must contain nature and an urban/rural area column.

    Returns:
        float: On-time percentage from 0 to 100.

    Raises:
        ValueError: If area classification or target data is unavailable.
    """
    required_data = {"nature", area_column}
    required_targets = {"NATURE", "URBAN_HRS", "RURAL_HRS"}

    missing_data = required_data - set(df.columns)
    missing_targets = required_targets - set(targets_df.columns)

    if missing_data:
        raise ValueError(
            f"Missing required dataset columns: {sorted(missing_data)}"
        )

    if missing_targets:
        raise ValueError(
            f"Missing target columns: {sorted(missing_targets)}"
        )

    rows = _closed_rows(df)

    if rows.empty:
        return None

    rows["nature"] = rows["nature"].astype("string").str.strip().str.upper()
    rows[area_column] = (
        rows[area_column].astype("string").str.strip().str.upper()
    )

    targets = targets_df.copy()
    targets["NATURE"] = (
        targets["NATURE"].astype("string").str.strip().str.upper()
    )

    target_map = targets.set_index("NATURE").to_dict("index")

    def get_allowed_hours(row):
        target = target_map.get(row["nature"])

        if target is None:
            return None

        if row[area_column] == "URBAN":
            return pd.to_numeric(target["URBAN_HRS"], errors="coerce")

        if row[area_column] == "RURAL":
            return pd.to_numeric(target["RURAL_HRS"], errors="coerce")

        return None

    rows["allowed_hours"] = rows.apply(get_allowed_hours, axis=1)

    # Do not silently include records with unknown area or target.
    rows = rows.loc[rows["allowed_hours"].notna()].copy()

    if rows.empty:
        return None

    on_time = rows["restore_hours"] <= rows["allowed_hours"]

    return float(on_time.mean() * 100)
