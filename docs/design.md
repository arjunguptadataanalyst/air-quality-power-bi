# Design note

## Who it is for

Someone who schedules outdoor work, such as a facilities or site manager. They have a minute to answer one question: which hours should I avoid in this city?

## Page 1: Compare cities

| Element | Why this one |
| --- | --- |
| Bar chart, share of working hours above the limit | Ranks the cities. One colour, because length already carries the value. |
| Six small line charts, PM2.5 by hour | The shape of the day is the finding. Six lines on one chart would tangle, so each city gets its own chart on the same scale. |
| Table, cleanest and worst hour | Gives exact values to act on, and is used to check the report against `expected_kpis.csv`. |

## Page 2: City detail

| Element | Why this one |
| --- | --- |
| One-sentence summary | Answers the question before any chart is read. It says so when timing hardly matters, and when even the cleanest hour is above the limit. |
| Four figures | Average, share above the limit, the gain from moving work, and data completeness. The last one tells the reader whether to trust the rest. |
| Heatmap, month by hour | Shows that the best hour changes with the season. One blue scale, because the values run from low to high. Numbers stay in the cells so colour is never the only signal. |

## Choices that apply to both pages

- The PM2.5 limit and month stay in step across pages. The city filter is only on page 2, because page 1 compares cities.
- "Cleanest hour" is blank when several cities are selected. An hour averaged over Delhi and Mumbai would be wrong for both.
- The source note is on both pages, because modelled data can be mistaken for station readings.
- Every chart has alt text for screen readers.
