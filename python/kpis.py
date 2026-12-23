"""Recalculate the report's main figures in pandas, without using Power BI.

The city table in Power BI should show the same numbers as data/expected_kpis.csv.
Run: python python/kpis.py
"""
from pathlib import Path

import pandas as pd

DATA = Path(__file__).resolve().parent.parent / "data"
LIMIT = 60                    # India's 24-hour PM2.5 standard, the slicer default
WORKING_HOURS = range(6, 22)  # hours starting 06:00 to 21:00


def load() -> pd.DataFrame:
    hours = pd.read_csv(DATA / "air_quality_hourly.csv", parse_dates=["timestamp"])
    cities = pd.read_csv(DATA / "cities.csv")[["city_id", "city"]]
    hours = hours.merge(cities, on="city_id", validate="many_to_one")
    hours["hour"] = hours["timestamp"].dt.hour
    return hours


def city_kpis(hours: pd.DataFrame, limit: float = LIMIT) -> pd.DataFrame:
    """One row per city, matching the city table on the first report page."""
    result = []
    for city, rows in hours.groupby("city"):
        readings = rows.dropna(subset=["pm2_5"])
        working = readings[readings["hour"].isin(WORKING_HOURS)]
        by_hour = working.groupby("hour")["pm2_5"].mean()
        # idxmin and idxmax return the first match, so a tie goes to the earlier hour.
        cleanest, worst = by_hour.idxmin(), by_hour.idxmax()
        result.append({
            "city": city,
            "average_pm25": readings["pm2_5"].mean(),
            "working_hours_above_limit": (working["pm2_5"] > limit).mean(),
            "cleanest_hour": f"{cleanest:02d}:00",
            "pm25_at_cleanest": by_hour[cleanest],
            "worst_hour": f"{worst:02d}:00",
            "pm25_at_worst": by_hour[worst],
            "drop_worst_to_cleanest": 1 - by_hour[cleanest] / by_hour[worst],
        })
    table = pd.DataFrame(result).sort_values("average_pm25", ascending=False)
    return table.reset_index(drop=True)


if __name__ == "__main__":
    kpis = city_kpis(load())
    kpis.round(4).to_csv(DATA / "expected_kpis.csv", index=False, lineterminator="\n")
    print(kpis.round(3).to_string(index=False))
