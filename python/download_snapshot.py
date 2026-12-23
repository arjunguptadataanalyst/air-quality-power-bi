"""Download the hourly snapshot that the tests and the report's offline mode use.

Run: python python/download_snapshot.py
"""
import csv
import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
API = "https://air-quality-api.open-meteo.com/v1/air-quality"
START, END = "2025-12-01", "2026-11-30"  # 12 complete months


def fetch_city(city: dict) -> dict:
    query = urllib.parse.urlencode({
        "latitude": city["latitude"],
        "longitude": city["longitude"],
        "hourly": "pm2_5,pm10",
        "start_date": START,
        "end_date": END,
        "timezone": "Asia/Kolkata",
    })
    with urllib.request.urlopen(f"{API}?{query}", timeout=60) as response:
        return json.load(response)


def to_rows(city_id: int, payload: dict) -> list[tuple]:
    """The API returns one list per field. Line them up into one row per hour."""
    hourly = payload["hourly"]
    return [
        (city_id, timestamp, pm25, pm10)
        for timestamp, pm25, pm10 in zip(
            hourly["time"], hourly["pm2_5"], hourly["pm10"], strict=True
        )
    ]


def main() -> None:
    with open(DATA / "cities.csv", newline="", encoding="utf-8") as f:
        cities = list(csv.DictReader(f))
    with open(DATA / "air_quality_hourly.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["city_id", "timestamp", "pm2_5", "pm10"])
        for city in cities:
            rows = to_rows(int(city["city_id"]), fetch_city(city))
            writer.writerows(rows)
            print(f"{city['city']}: {len(rows)} hours")
            time.sleep(1)


if __name__ == "__main__":
    main()
