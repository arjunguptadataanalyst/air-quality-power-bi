"""Checks on the figures quoted under "Limits" in the README."""
import pandas as pd
import pytest

from limits_check import days_above, smooth_jump


def test_jump_is_replaced_by_the_average_of_its_neighbours():
    # Steps are 2, 18 and 4. The 18 becomes 3, so 17:00 and later drop by 15.
    by_hour = pd.Series({15: 10.0, 16: 12.0, 17: 30.0, 18: 34.0})
    assert smooth_jump(by_hour).to_dict() == pytest.approx({15: 10, 16: 12, 17: 15, 18: 19})


def test_days_above_uses_the_daily_average():
    hours = pd.DataFrame({
        "city": ["Delhi"] * 4 + ["Mumbai"],
        "timestamp": pd.to_datetime(["2026-11-01 00:00", "2026-11-01 01:00",
                                     "2026-11-02 00:00", "2026-11-02 01:00", "2026-11-01 00:00"]),
        "pm2_5": [100, 160, 100, 140, 500],  # Delhi's daily averages: 130 and exactly 120
    })
    assert days_above(hours, "Delhi", "2026-11", 120) == 1
