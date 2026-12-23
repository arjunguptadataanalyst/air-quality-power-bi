"""Recalculate the figures quoted under "Limits" in the README.

Run: python python/limits_check.py
"""
import pandas as pd

from kpis import WORKING_HOURS, load

JUMP_HOUR = 17  # 12:00 UTC, when a new forecast run appears to take over from the last one


def smooth_jump(by_hour: pd.Series, hour: int = JUMP_HOUR) -> pd.Series:
    """Replace the step into `hour` with the average of the steps before and after it.

    Later hours move by the same amount, so the shape of the evening is kept.
    """
    step = by_hour.diff()
    excess = step[hour] - (step[hour - 1] + step[hour + 1]) / 2
    return by_hour.where(by_hour.index < hour, by_hour - excess)


def days_above(hours: pd.DataFrame, city: str, month: str, level: float) -> int:
    """Number of days in a month (such as "2026-11") whose average is above a level."""
    rows = hours[(hours["city"] == city) & (hours["timestamp"].dt.strftime("%Y-%m") == month)]
    return int((rows.groupby(rows["timestamp"].dt.date)["pm2_5"].mean() > level).sum())


def main() -> None:
    hours = load()
    result = []
    for city, rows in hours.groupby("city"):
        by_hour = rows.groupby("hour")["pm2_5"].mean()
        before = by_hour.loc[list(WORKING_HOURS)]
        after = smooth_jump(by_hour).loc[list(WORKING_HOURS)]
        result.append({
            "city": city,
            "step_16": by_hour.diff()[16], "step_17": by_hour.diff()[17], "step_18": by_hour.diff()[18],
            "cleanest": before.idxmin(), "cleanest_smoothed": after.idxmin(),
            "worst": before.idxmax(), "worst_smoothed": after.idxmax(),
            "at_07_smoothed": after[7], "at_21_smoothed": after[21],
            "drop": 1 - before.min() / before.max(), "drop_smoothed": 1 - after.min() / after.max(),
        })
    print(pd.DataFrame(result).set_index("city").round(2).T.to_string())
    print("\nDelhi days above 120 in November 2026:", days_above(hours, "Delhi", "2026-11", 120), "of 30")


if __name__ == "__main__":
    main()
