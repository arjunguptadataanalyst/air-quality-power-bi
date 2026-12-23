# AI log

Claude, an AI assistant, drafted the first version of this project: the Power Query, DAX, report files, Python, tests and documents. This log records what was wrong along the way and how the work was checked.

## Corrected while building

| First draft | Problem | Fix |
| --- | --- | --- |
| The report could also read the saved CSV through a file path | Power BI asked for a privacy level for the whole C: drive, even when only the API was in use. Arjun found this on the first refresh | Removed the file route. The CSV is now only for the Python checks |
| Slicers were 62 pixels high | Microsoft's report checker warned that their headers could be cut off | Raised to 76 pixels |
| The measures table was called `Measures` | Power BI Desktop refused to open the report, because that name is reserved. The library and schema checks had not caught it. Arjun found it by opening the file | Renamed to `Key Measures`, with a test for the reserved name |
| The API call let the server choose the compression | The refresh failed with "Found invalid data while decoding". Open-Meteo replies with zlib-wrapped deflate, which Power Query can't unpack. Arjun reported the error; a test call showed the cause | Ask for gzip in the request, as [Chris Webb describes](https://blog.crossjoin.co.uk/2023/02/05/the-block-length-does-not-match-with-its-complement-error-in-power-query-in-power-bi-and-excel/) |
| Every column in the city table was marked the same way as a chart field | Power BI showed only the City column. The schema checks had passed; opening the report showed it | Removed the "active" marker, which is meant for drill levels, and added a test |
| Chart headline said "early afternoon" is cleanest | The data says 15:00 | Headline now names the hour |

## How it was checked

| Part | Check | Result |
| --- | --- | --- |
| Data | Every city has all 8,760 hours, with no duplicates or gaps | Passed |
| Main figures | Recalculated in pandas, with small examples worked out by hand | Passed |
| Data model | Loaded in Microsoft's Tabular Object Model library | No errors |
| Power Query | Parsed with Microsoft's Power Query parser. This checks grammar only | No errors |
| Report files | Checked against Microsoft's published JSON schemas | No errors |
| DAX results and page layout | Opened and refreshed by Arjun in Power BI Desktop on 23 December 2026. Claude then compared the city table with `expected_kpis.csv`, and tried the city, limit and month filters | All figures matched |

## Checked by Arjun

To be filled in after opening the report: what was compared, what was wrong, and what was changed.
