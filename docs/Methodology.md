# ClimateLens 3D — methodology and findings

## Problem statement and objectives

Weather varies naturally from day to day and year to year. The project examines whether a multi-decade record contains measurable shifts in temperature, precipitation and selected extreme indicators for six Indian city locations, alongside the NASA global temperature anomaly series.

Objectives: obtain traceable data; clean and aggregate it with Pandas; calculate summary statistics, correlations and linear trends; build usable interactive visualisations; communicate findings with their limitations.

## Sources and data dictionary

| Dataset | Coverage / values | Meaning |
| --- | --- | --- |
| Open-Meteo Archive API, ERA5-Land | 1995–2024 daily values at Bengaluru, Mumbai, Delhi, Chennai, Hyderabad and Kolkata coordinates | Model-based reanalysis estimates: daily 2 m mean/max/min °C and precipitation sum mm. Grid point coordinates and provider metadata are retained. |
| NASA GISTEMP v4 LOTI | Global monthly and annual anomaly table; analysis is limited to complete years through 2024 | Land-ocean temperature index anomaly in °C relative to 1951–1980. |

A daily row has date, city, coordinates, mean/max/min temperature, precipitation, year, month, season and indicator flags. Processed JSON includes daily, monthly, annual and seasonal summaries plus metadata and calculated findings.

## System architecture and data flow

```text
NASA GISTEMP CSV ─┐
                  ├─> analysis/preprocess.py ─> public/data/*.json ─> React + Plotly charts
Open-Meteo API ─> raw daily CSVs ──────────────┘                         └─> Three.js globe
```

Browser interactions change a year, city, threshold or period and re-select/re-aggregate from locally loaded JSON. The website has no backend or database. Data collection is a separate reproducible Python step.

## Preprocessing

1. Download the NASA table and one daily historical response per city; preserve those source CSVs.
2. Parse dates and numeric values, sort by city and date, and remove duplicate city-date keys (keeping the first copy).
3. Leave missing values missing. No imputation is applied and extreme observations are not dropped as outliers.
4. Derive calendar year, month, season and threshold flags. Aggregate city-year, city-month and city-season values.
5. Annual temperature is the arithmetic mean of available daily temperatures; annual maximum/minimum are daily extrema; annual precipitation is the sum of daily precipitation totals.
6. Export records and metadata as local JSON files consumed by the browser.

## Statistical analysis

- Mean: `x̄ = Σx / n`; median: middle ordered value; standard deviation: sample SD.
- Pearson correlation: `r = cov(X,Y) / (sX sY)` for paired daily temperature and precipitation values. Association is not evidence of causation.
- Trend: ordinary least squares of annual mean temperature against calendar year; slope multiplied by 10 to report °C per decade. It is a descriptive fit over this finite interval, not an attribution result or forecast.
- Period change: mean 2015–2024 minus mean 1995–2004 for temperature; precipitation percent change uses `(recent / baseline − 1) × 100` where denominator is nonzero.
- Hot day: daily maximum >35 °C by default; the web chart lets a user change the threshold. Heavy precipitation day ≥20 mm/day; dry day <1 mm/day. These project indicators are not official event declarations.
- Seasons: winter Jan–Feb; pre-monsoon Mar–May; southwest monsoon Jun–Sep; post-monsoon Oct–Dec.

## Results

Computed results from this bundled source snapshot:

- NASA global anomaly is **1.19 °C for 2025** relative to 1951–1980. The city weather window ends in 2024.
- Bengaluru has the largest fitted city annual-mean temperature trend: **0.25 °C per decade**.
- Delhi averages **91.8 days/year** above the selected 35 °C daily maximum threshold.
- Mumbai has the largest annual precipitation standard deviation: **444 mm**.
- Bengaluru’s 2015–2024 annual mean temperature is **0.52 °C** above its 1995–2004 mean.
- Chennai annual precipitation mean is **45.4% higher** in 2015–2024 than in 1995–2004.
- Mumbai’s longest within-year run below 1 mm/day is **160 consecutive days**.

These values are calculated by `analysis/preprocess.py`, stored with the findings in `public/data/metadata.json` and rendered in the findings section. They are descriptive results, not causal claims, and will change if the upstream data is updated.

## Limitations

ERA5-Land is gridded reanalysis and does not equal a city weather station series. A single coordinate cannot represent urban heat-island variation or every part of a city. Six locations do not represent all Indian climates. Period selection changes trend estimates; year-to-year variability can obscure long-term changes. NASA global anomaly and local city series describe different spatial scales and should not be treated as directly equivalent measurements. No individual event is attributed to climate change.

## SDG 13

The project supports climate literacy relevant to UN Sustainable Development Goal 13, Climate Action, by presenting long-term evidence and communicating uncertainty and limitations clearly.

## Sources

- NASA GISS, GISTEMP v4 Data Downloads: https://data.giss.nasa.gov/gistemp/data_v4.html
- Open-Meteo Historical Weather API: https://open-meteo.com/en/docs/historical-weather-api
- United Nations SDG 13: https://sdgs.un.org/goals/goal13
- Earth texture: Three.js examples texture, locally bundled; see README attribution.
