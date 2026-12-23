"""Checks on the saved API data."""
import pandas as pd
import pytest

from download_snapshot import END, START, to_rows
from kpis import load


@pytest.fixture(scope="module")
def hours():
    return load()


def test_every_city_has_every_hour_exactly_once(hours):
    expected = set(pd.date_range(START, f"{END} 23:00", freq="h"))
    assert hours["city"].nunique() == 6
    for city, rows in hours.groupby("city"):
        assert not rows["timestamp"].duplicated().any(), city
        assert set(rows["timestamp"]) == expected, city


def test_readings_are_present_and_plausible(hours):
    assert hours["pm2_5"].notna().all()
    assert hours["pm2_5"].between(0, 1500).all()


def test_api_lists_become_rows_and_keep_missing_values():
    payload = {"hourly": {"time": ["2026-01-01T00:00", "2026-01-01T01:00"],
                          "pm2_5": [12.5, None], "pm10": [20.0, 21.0]}}
    assert to_rows(3, payload) == [(3, "2026-01-01T00:00", 12.5, 20.0),
                                   (3, "2026-01-01T01:00", None, 21.0)]


def test_lists_of_different_length_are_rejected():
    payload = {"hourly": {"time": ["2026-01-01T00:00"], "pm2_5": [], "pm10": [20.0]}}
    with pytest.raises(ValueError):
        to_rows(1, payload)
