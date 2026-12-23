# AI log

Claude, an AI assistant, drafted the first version of this project: the Power Query, DAX, report files, Python, tests and documents. This log records what was wrong along the way and how the work was checked.

## Corrected while building

| First draft | Problem | Fix |
| --- | --- | --- |
| The report could also read the saved CSV through a file path | Power BI asked for a privacy level for the whole C: drive, even when only the API was in use. Arjun found this on the first refresh | Removed the file route. The CSV is now only for the Python checks |
| Slicers were 62 pixels high | Microsoft's report checker warned that their headers could be cut off | Raised to 76 pixels |
| The measures table was called `Measures` | Power BI Desktop refused to open the report, because that name is reserved. The library and schema checks had not caught it. Arjun found it by opening the file | Renamed to `Key Measures`, with a test for the reserved name |
| The API call let the server choose the compression | The refresh failed with "Found invalid data while decoding". Open-Meteo replies with zlib-wrapped deflate, which Power Query can't unpack. Arjun reported the error; a test call showed the cause | Ask for gzip in the request, as [Chris Webb describes](https://blog.crossjoin.co.uk/2023/02/05/the-block-length-does-not-match-with-its-complement-error-in-power-query-in-power-bi-and-excel/) |
| Chart headline said "early afternoon" is cleanest | The data says 15:00 | Headline now names the hour |
| The summary sentence told readers to avoid the "worst" hour in every city | In Chennai the best and worst hours differ by 3 µg/m³, and part of the evening rise seems to come from the source model | Neutral wording, with a line for gaps under 5 µg/m³ and a note when even the cleanest hour is above the limit |

## How it was checked

| Part | Check | Result |
| --- | --- | --- |
| Data | Every city has all 8,760 hours, with no duplicates or gaps | Passed |
| Saved data | Compared with a fresh API download on 23 December 2026 | All 52,560 rows matched |
| Main figures | Recalculated in pandas, with small examples worked out by hand | Passed |
| Data model | Loaded in Microsoft's Tabular Object Model library | No errors |
| Power Query | Parsed with Microsoft's Power Query parser. This checks grammar only | No errors |
| Report files | Checked against Microsoft's published JSON schemas | No errors |
| DAX results and page layout | Open in Power BI Desktop, refresh and compare with `expected_kpis.csv` | **Not done yet** |

## Checked by Arjun

To be filled in after opening the report: what was compared, what was wrong, and what was changed.
