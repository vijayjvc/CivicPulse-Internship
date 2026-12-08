
import pandas as pd
import pytest

from pipeline.measures import (
    calculate_volume,
    calculate_median_time_to_close,
    calculate_p90_time_to_close,
    calculate_open_backlog,
    calculate_on_time_closure_share,
)


@pytest.fixture
def sample_data():
    return pd.DataFrame({
        "eligible": [True, True, True, True, True, False],
        "status": [
            "CLOSED", "CLOSED", "CLOSED",
            "OPEN", "IN PROGRESS", "CLOSED"
        ],
        "restore_hours": [2.0, 4.0, 6.0, None, None, 1.0],
        "nature": [
            "NO SUPPLY", "NO SUPPLY", "LINE SNAPPED",
            "NO SUPPLY", "NO SUPPLY", "NO SUPPLY"
        ],
        "area_type": [
            "URBAN", "URBAN", "RURAL",
            "URBAN", "RURAL", "URBAN"
        ],
    })


@pytest.fixture
def sample_targets():
    return pd.DataFrame({
        "NATURE": ["NO SUPPLY", "LINE SNAPPED"],
        "URBAN_HRS": [4, 6],
        "RURAL_HRS": [24, 24],
    })


def test_volume(sample_data):
    assert calculate_volume(sample_data) == 5


def test_median_time_to_close(sample_data):
    assert calculate_median_time_to_close(sample_data) == 4.0


def test_p90_time_to_close(sample_data):
    assert calculate_p90_time_to_close(sample_data) == 5.6


def test_open_backlog(sample_data):
    assert calculate_open_backlog(sample_data) == 2


def test_on_time_closure_share(sample_data, sample_targets):
    # 2, 4 and 6 hours all meet their applicable targets.
    assert calculate_on_time_closure_share(
        sample_data, sample_targets
    ) == 100.0


def test_on_time_excludes_unknown_area(sample_data, sample_targets):
    sample_data.loc[0, "area_type"] = "UNKNOWN"

    result = calculate_on_time_closure_share(
        sample_data, sample_targets
    )

    # Two of the three closed eligible records remain in the calculation.
    assert result == 100.0


def test_on_time_requires_area_classification(sample_data, sample_targets):
    sample_data = sample_data.drop(columns=["area_type"])

    with pytest.raises(ValueError, match="area_type"):
        calculate_on_time_closure_share(sample_data, sample_targets)
