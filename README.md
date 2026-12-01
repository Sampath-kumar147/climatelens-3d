# 🌍 ClimateLens 3D

*One Planet. Changing Climate. Decades of Data.*

[![React](https://img.shields.io/badge/React-UI-149ECA?logo=react&logoColor=white)](https://react.dev/)
[![Three.js](https://img.shields.io/badge/Three.js-3D%20Earth-black?logo=threedotjs)](https://threejs.org/)
[![Plotly](https://img.shields.io/badge/Plotly-Interactive%20charts-3F4F75?logo=plotly)](https://plotly.com/javascript/)
[![Python](https://img.shields.io/badge/Python-Data%20preparation-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Pandas](https://img.shields.io/badge/Pandas-Aggregation-150458?logo=pandas&logoColor=white)](https://pandas.pydata.org/)
[![Vite](https://img.shields.io/badge/Vite-Build-646CFF?logo=vite&logoColor=white)](https://vite.dev/)

ClimateLens 3D is an interactive climate analysis and visualisation platform created as an undergraduate Data Analysis and Visualisation project. It explores 30 years of historical weather across six Indian cities with local climate records, statistical summaries, interactive charts and a rotating 3D Earth.

## Problem statement

Climate records can be difficult to explore across places, variables and time. ClimateLens brings historical temperature, rainfall and heat indicators into a single interface so that patterns can be inspected by city and year alongside the global temperature record.

## Objectives

- Explore annual, monthly and seasonal climate patterns from 1995 through 2024.
- Compare six Indian city grid points using consistent climate indicators.
- Present NASA GISTEMP global temperature anomalies as wider context.
- Make source data, methods, limitations and chart exports accessible in the interface.
- Support phone, tablet, laptop and desktop layouts without removing analysis controls.

## Main features

- **Home:** project overview, data summary and interactive Earth.
- **Climate Explorer:** select a city, year and climate variable; drag the Earth horizontally; use timeline playback and inspect city statistics.
- **Analysis:** Overview, Temperature, Rainfall, Seasons, Extreme Weather and Statistics categories, filters, chart views and descriptive summaries.
- **City Comparison:** compare city climate series and summary statistics over a selected period.
- **Climate Time Machine:** compare two selected years with temperature, precipitation, hot-day and seasonal views plus data-derived findings.
- **Findings:** research observations, methodology, sources and limitations.
- Interactive Plotly charts support responsive resizing, tap/hover inspection, fullscreen, PNG export, CSV export and reset.
- Climate JSON and the Earth texture are bundled locally for offline app use after the project is installed.
- Mobile layouts use a stacked home hero, compact icon navigation, touch sized controls, responsive chart columns and a single-column chart flow on phones.
- Reduced motion is respected, Earth rendering pauses while offscreen, and a text fallback is shown when WebGL is unavailable.

## Screenshots

Screenshots were captured from the running local application with Google Chrome (Chromium). Desktop captures use a 1440 × 900 viewport; the mobile homepage is a 390 px wide full-page capture.

| Home | Climate Explorer |
| --- | --- |
| ![ClimateLens home page](screenshots/home-desktop.jpg) | ![Climate Explorer page](screenshots/explorer-desktop.jpg) |

| Analysis | City Comparison |
| --- | --- |
| ![Analysis page](screenshots/analysis-desktop.jpg) | ![City Comparison page](screenshots/compare-desktop.jpg) |

| Climate Time Machine | Findings |
| --- | --- |
| ![Climate Time Machine page](screenshots/time-machine-desktop.jpg) | ![Findings page](screenshots/findings-desktop.jpg) |

| Mobile homepage |
| --- |
| ![ClimateLens mobile home page](screenshots/home-mobile.jpg) |

## Technology stack

- React and React Router for page components and independent routes.
- Vite for local development and production builds.
- Three.js for the interactive Earth, climate markers and city focus.
- Plotly.js for interactive scientific charts and exports.
- Python and Pandas for data retrieval, cleaning and aggregation.
- JSON for the bundled runtime climate records.

## System architecture

```text
Raw source CSV files ──> analysis/preprocess.py (Python/Pandas)
                                      │
                                      ▼
                           public/data/*.json
                                      │
                                      ▼
React routes and shared state ──> Three.js Earth + Plotly charts
                                      │
                                      ▼
                            Vite production build
```

The browser reads the preprocessed JSON from `public/data/`; it does not need an API key or a live weather API request. The raw source downloads, analysis script, notebook and academic notes are retained in the repository.

## Project structure

```text
src/                         React application, routes, styles and visualisations
  visualizations/Earth.jsx    Three.js Earth and city marker interactions
  visualizations/Chart.jsx    Shared Plotly chart component and export controls
  visualizations/ChartUI.jsx  Shared chart and analysis controls
public/data/                  Bundled annual, monthly, seasonal, daily and global JSON
public/assets/                Local Earth texture
data/raw/                     Source CSV files retained for traceability
analysis/preprocess.py        Data retrieval, cleaning and aggregation
analysis/ClimateLens_Exploration.ipynb
docs/                         Methodology, abstract, demo notes and viva questions
screenshots/                  Captured desktop and mobile application screenshots
```

## Data analysis methodology

City daily weather values were downloaded for six coordinate grid points and aggregated to annual, monthly and seasonal series. The UI calculates selected-period summaries and comparison values from those same bundled records. Global annual anomalies are sourced from NASA GISTEMP LOTI and shown relative to the 1951–1980 baseline.

Reported indicators include mean and maximum temperature, annual precipitation, days above the selected heat threshold, heavy-rain days, dry spells, standard deviation, linear trend, median and Pearson correlation. Regression and correlation are descriptive summaries of the selected data; correlation does not establish causation. See [docs/Methodology.md](docs/Methodology.md) for definitions and processing details.

### Selected descriptive observation

Across the six bundled city series, the pooled mean of city annual temperatures is about **0.18 °C higher** in 2015–2024 than in 1995–2004. This is a simple comparison of two ten-year averages, not a formal attribution or significance test. City-level differences vary; the interface keeps the city series available for individual inspection.

## Dataset sources and attribution

- **City weather:** Open-Meteo Historical Weather API, ERA5-Land reanalysis at grid points nearest the six city centres, 1995-01-01 through 2024-12-31. These are reanalysis estimates, not station observations. Open-Meteo's API data is offered under [CC BY 4.0](https://open-meteo.com/en/license); attribution is provided in this project and changes are described as preprocessing and aggregation. Underlying reanalysis credit is due to Copernicus Climate Change Service (C3S/ECMWF). See [Open-Meteo terms](https://open-meteo.com/en/terms).
- **Global temperature:** NASA Goddard Institute for Space Studies, GISTEMP v4 Land-Ocean Temperature Index (LOTI). Cite the [GISTEMP data page](https://data.giss.nasa.gov/gistemp/) and its current publications when reusing the dataset.
- **Earth map texture:** the bundled equirectangular map is derived from NASA's [Blue Marble: Next Generation January base map](https://science.nasa.gov/earth/earth-observatory/blue-marble-next-generation/base-map/) (NASA source image, 5400 × 2700; resized to 2048 × 1024 for the application). NASA's [media usage guidelines](https://www.nasa.gov/nasa-brand-center/images-and-media/) state that NASA texture maps are generally not subject to U.S. copyright and may be used for educational or informational purposes; NASA should be acknowledged and third-party marked material is excluded. This project is an educational project and does not imply NASA endorsement.

## Statistical techniques

- Grouped means and period comparisons.
- Sample standard deviation and median.
- Ordinary least-squares linear trend and coefficient of determination.
- Pearson correlation coefficient.
- Threshold counts and seasonal aggregation.

## Installation and local execution

Requirements: Node.js 20+ and Python 3.10+.

```bash
git clone <repository-url>
cd ClimateLens-3D
npm install
npm run dev
```

To create and preview production files:

```bash
npm run build
npm run preview
```

The website uses checked-in local JSON and the Earth texture. It works offline once dependencies are installed. To recreate the dataset downloads and derived JSON files (this preparation step requires internet access and is subject to source service availability and rate limits):

```bash
python -m venv .venv
source .venv/bin/activate       # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python analysis/preprocess.py
```

Run the academic notebook with:

```bash
jupyter notebook analysis/ClimateLens_Exploration.ipynb
```

## Project limitations

- Six city-centre grid points are not a representative sample of all Indian locations.
- ERA5-Land values are reanalysis estimates, not local weather station readings.
- A 30-year record and descriptive statistics do not establish event attribution or causality.
- The application depends on browser WebGL for the interactive globe; chart and data views remain available without it.
- NASA's general image guidance is U.S.-specific; users should review the [NASA media usage guidelines](https://www.nasa.gov/nasa-brand-center/images-and-media/) for their jurisdiction and use case.

## Future enhancements

- Add more verified weather stations and regional datasets with consistent provenance.
- Add uncertainty intervals and sensitivity checks for selected trend estimates.
- Add automated data-integrity and responsive-browser regression checks.
- Add a higher-resolution globe texture option for devices that can render it efficiently.

## Contributors

Contributor names were not included in the supplied project files. Add the confirmed student/team names and any third-party contributions before public release.

## References

- NASA Goddard Institute for Space Studies. [GISTEMP v4 data](https://data.giss.nasa.gov/gistemp/).
- Open-Meteo. [Historical Weather API](https://open-meteo.com/en/docs/historical-weather-api), [license](https://open-meteo.com/en/license) and [terms](https://open-meteo.com/en/terms).
- Copernicus Climate Change Service / ECMWF. ERA5-Land reanalysis, accessed through Open-Meteo.
- NASA Earth Observatory. [Blue Marble: Next Generation base map](https://science.nasa.gov/earth/earth-observatory/blue-marble-next-generation/base-map/).
- NASA. [Images and media usage guidelines](https://www.nasa.gov/nasa-brand-center/images-and-media/).
- United Nations. [Sustainable Development Goal 13: Climate Action](https://sdgs.un.org/goals/goal13).
