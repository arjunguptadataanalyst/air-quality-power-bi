"""Checks on the figures that Power BI is compared with."""
import pandas as pd
import pytest

from kpis import DATA, city_kpis, load


def make(rows):
    return pd.DataFrame(rows, columns=["city", "hour", "pm2_5"])


def test_figures_worked_out_by_hand():
    # Hour 3 is outside working hours: it counts in the average and nowhere else.
    row = city_kpis(make([("A", 3, 200), ("A", 9, 80), ("A", 9, 60), ("A", 14, 35)])).iloc[0]
    assert row["average_pm25"] == pytest.approx(93.75)
    assert row["working_hours_above_limit"] == pytest.approx(1 / 3)  # 60 is not above 60
    assert (row["cleanest_hour"], row["worst_hour"]) == ("14:00", "09:00")
    assert row["drop_worst_to_cleanest"] == pytest.approx(0.5)  # 70 down to 35


def test_missing_readings_are_skipped_not_counted_as_zero():
    row = city_kpis(make([("A", 9, 80), ("A", 10, None), ("A", 11, 40)])).iloc[0]
    assert row["average_pm25"] == 60
    assert row["cleanest_hour"] == "11:00"
    assert row["working_hours_above_limit"] == 0.5


def test_a_tie_goes_to_the_earlier_hour():
    row = city_kpis(make([("A", 8, 50), ("A", 7, 50)])).iloc[0]
    assert (row["cleanest_hour"], row["worst_hour"]) == ("07:00", "07:00")


def test_saved_figures_are_up_to_date():
    saved = pd.read_csv(DATA / "expected_kpis.csv")
    pd.testing.assert_frame_equal(city_kpis(load()).round(4), saved, check_dtype=False)
