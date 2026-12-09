
from datetime import datetime

import polars as pl
import pandera.polars as pa
import pytest

from pipeline.load_monthly import validate_row_reconciliation


def create_schema():
    return pa.DataFrameSchema(
        {
            "DOCKET_NO": pa.Column(pl.String, nullable=False),
            "logged_at": pa.Column(pl.Datetime, nullable=False),
            "closed_at": pa.Column(pl.Datetime, nullable=True),
            "restore_hours": pa.Column(
                pl.Float64,
                nullable=True,
                checks=pa.Check.ge(0),
            ),
            "eligible": pa.Column(pl.Boolean),
        },
        strict=False,
    )


def sample_data():
    return pl.DataFrame(
        {
            "DOCKET_NO": ["VU100001", "VU100002"],
            "logged_at": [
                datetime(2026, 1, 1, 10, 0),
                datetime(2026, 1, 2, 10, 0),
            ],
            "closed_at": [
                datetime(2026, 1, 1, 12, 0),
                None,
            ],
            "restore_hours": [2.0, None],
            "eligible": [True, True],
        }
    )


def test_valid_records_pass_schema():
    df = sample_data()
    validated = create_schema().validate(df)
    assert validated.height == 2


def test_negative_restoration_hours_fail():
    df = sample_data().with_columns(
        pl.Series("restore_hours", [-2.0, None])
    )

    with pytest.raises(Exception):
        create_schema().validate(df)


def test_invalid_closure_dates_are_detected():
    df = sample_data().with_columns(
        pl.Series(
            "closed_at",
            [
                datetime(2025, 12, 31, 10, 0),
                None,
            ],
        )
    )

    invalid = df.filter(
        pl.col("closed_at").is_not_null()
        & (pl.col("closed_at") < pl.col("logged_at"))
    )

    assert invalid.height == 1


def test_closed_complaint_requires_closure_date():
    df = pl.DataFrame(
        {
            "status": ["CLOSED"],
            "logged_at": [datetime(2026, 1, 1, 10, 0)],
            "closed_at": [None],
        }
    )

    invalid = df.filter(
        (pl.col("status") == "CLOSED")
        & pl.col("closed_at").is_null()
    )

    assert invalid.height == 1


def test_open_complaint_can_have_missing_closure_date():
    df = pl.DataFrame(
        {
            "status": ["OPEN"],
            "logged_at": [datetime(2026, 1, 1, 10, 0)],
            "closed_at": [None],
        }
    )

    invalid = df.filter(
        (pl.col("status") == "CLOSED")
        & pl.col("closed_at").is_null()
    )

    assert invalid.height == 0


def test_in_progress_complaint_can_have_missing_closure_date():
    df = pl.DataFrame(
        {
            "status": ["IN PROGRESS"],
            "logged_at": [datetime(2026, 1, 1, 10, 0)],
            "closed_at": [None],
        }
    )

    invalid = df.filter(
        (pl.col("status") == "CLOSED")
        & pl.col("closed_at").is_null()
    )

    assert invalid.height == 0


def test_row_reconciliation_passes():
    validate_row_reconciliation(
        rows_read=2356,
        rows_loaded=2238,
        rows_set_aside=118,
    )


def test_row_reconciliation_fails_when_rows_are_missing():
    with pytest.raises(
        ValueError,
        match="Row count reconciliation failed",
    ):
        validate_row_reconciliation(
            rows_read=2356,
            rows_loaded=2238,
            rows_set_aside=117,
        )
