# Air quality in six Indian cities: a Power BI report on the best hours for outdoor work

**Arjun Gupta · [Arjun Analyst](https://arjunguptadataanalyst.github.io/)**

15:00 is the cleanest working hour in Delhi, Kolkata, Hyderabad and Bengaluru. In Mumbai the afternoon is the worst time. This two-page Power BI report loads 52,560 hourly PM2.5 estimates from the Open-Meteo API and compares the hours in each city. The values are modelled estimates, not station readings.

![15:00 is the cleanest working hour in four of the six cities. Mumbai peaks in the afternoon.](docs/india-pm25-by-hour-six-cities.png)

*This chart is drawn in Python from the saved data. It is not a screenshot of the Power BI report.*

> **Status:** the report files pass Microsoft's schemas and the model loads in Microsoft's Tabular Object Model library. It opens in Power BI Desktop. Its DAX results are still to be checked against the table below.

## Findings, December 2025 to November 2026

| City | Average PM2.5 (µg/m³) | Working hours above 60 | Cleanest hour | Worst hour | Drop, worst to cleanest |
| --- | ---: | ---: | --- | --- | ---: |
| Delhi | 89.0 | 64.3% | 15:00 (62.8) | 21:00 (105.4) | 40% |
| Kolkata | 61.1 | 34.5% | 15:00 (42.3) | 21:00 (75.5) | 44% |
| Mumbai | 37.5 | 21.3% | 06:00 (33.7) | 13:00 (44.4) | 24% |
| Hyderabad | 31.7 | 6.5% | 15:00 (24.9) | 21:00 (38.7) | 36% |
| Chennai | 23.4 | 2.0% | 09:00 (22.1) | 18:00 (25.1) | 12% |
| Bengaluru | 22.9 | 2.1% | 15:00 (17.8) | 20:00 (28.3) | 37% |

- **One rule doesn't fit every city.** Mid-afternoon is cleanest in Delhi, Kolkata, Hyderabad and Bengaluru. In Mumbai the afternoon is the worst time.
- **Timing helps Delhi but doesn't solve it.** Even its cleanest working hour averages above 60. In January and November, 90% of working hours were above that line.
- **The best hour changes with the season.** Delhi's cleanest working hour was 15:00 in winter but 09:00 in July and August. The report has a month filter for this reason.
- **Timing hardly matters in Chennai.** The gap between its best and worst hour is about 3 µg/m³.

Working hours are the hours starting 06:00 to 21:00. Treat the evening "worst hour" figures with care: part of the rise at 17:00 seems to come from the source model, not the air. See [Limits](#limits).

## Open the report

You need [Power BI Desktop](https://www.microsoft.com/power-platform/products/power-bi/desktop) on Windows.

1. Clone the repository and open `powerbi/AirQuality.pbip`.
2. Select **Refresh**. If asked, choose **Anonymous** access for `air-quality-api.open-meteo.com`. No API key is needed.
3. Compare the city table with [data/expected_kpis.csv](data/expected_kpis.csv).

To load other dates, go to **Transform data > Edit parameters** and change `StartDate` and `EndDate`. The figures will then differ from `expected_kpis.csv`.

## How it works

```
Open-Meteo API ─┬─ GetCityHours (once per city) ── Air Quality ── DAX measures ── 2 report pages
                │                                                                  │ compare
                └─ data/air_quality_hourly.csv ── kpis.py ── expected_kpis.csv ────┘
```

The model is a star schema. `Air Quality` has one row per city per hour and links to `City`, `Date` and `Hour`. `Limit` has no relationships: it only feeds the PM2.5 limit slicer.

| File | Purpose |
| --- | --- |
| [expressions.tmdl](powerbi/AirQuality.SemanticModel/definition/expressions.tmdl) | Parameters and the API function in Power Query |
| [Key Measures.tmdl](powerbi/AirQuality.SemanticModel/definition/tables/Key%20Measures.tmdl) | All DAX measures |
| [download_snapshot.py](python/download_snapshot.py) | Saves the API data to CSV |
| [kpis.py](python/kpis.py) | Recalculates the main figures in pandas |
| [limits_check.py](python/limits_check.py) | Recalculates the figures quoted under Limits |
| [docs/design.md](docs/design.md) | Who the report is for and why each chart was chosen |
| [docs/ai_log.md](docs/ai_log.md) | How AI was used and how its work was checked |

## Tests

```
pip install -r requirements.txt
python -m pytest
```

The tests check that every city has every hour exactly once, that the pandas figures match hand-worked examples, and that every field used in a chart or a measure exists in the model. They can't run DAX, which is why step 3 above matters.

## Limits

- **Modelled, not measured.** The values come from the CAMS global model, on a grid of about 45 km. They are not station readings and can't describe one street or site.
- **Three-hour steps.** The global model has a 3-hour step, so treat an hour as the middle of a 3-hour window. India is 5.5 hours ahead of UTC, so the value labelled 15:00 is the estimate for 15:30.
- **A jump at 17:00.** The model is [run again every 12 hours](https://open-meteo.com/en/docs/air-quality-api), and PM2.5 jumps where one run appears to hand over to the next. Delhi's average rises 12 µg/m³ from 16:00 to 17:00, against 2 in the hour before and 9 in the hour after. With that jump smoothed out, 15:00 is still cleanest in the same four cities. But Delhi's 21:00 peak is then almost level with 07:00, Mumbai's cleanest hour moves from 06:00 to 21:00, and Chennai's 12% gap halves.
- **Lower than stations on bad days.** In November 2026, monitoring stations put Delhi's daily average above 120 µg/m³ on [23 of 30 days](https://energyandcleanair.org/india-monthly-ambient-air-quality-snapshot-november-2026/). This data does so on 14.
- **The 60 line is a reference.** 60 µg/m³ is India's 24-hour standard. No hourly standard is implied, and this is not health advice.
- **PM2.5 only.** PM10 is loaded but not charted. Ozone, which often rises in the afternoon, is not included.

## Data credit

Data from the [Open-Meteo air quality API](https://open-meteo.com/en/docs/air-quality-api), which is free for non-commercial use, under the [CC BY 4.0 licence](https://open-meteo.com/en/licence). The saved CSV holds the API's values, rearranged into one row per city per hour. The data is based on forecasts from the Copernicus Atmosphere Monitoring Service (CAMS).
