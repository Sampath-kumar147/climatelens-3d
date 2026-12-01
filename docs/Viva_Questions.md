# 25 viva questions with concise answers

1. **What is the aim of ClimateLens 3D?** To analyse 1995–2024 city weather series and the global temperature anomaly record, then communicate the patterns interactively.
2. **What does DAV mean here?** Collecting, cleaning, aggregating, analysing and visually communicating data.
3. **Which local weather source is used?** Open-Meteo Historical Weather API, using ERA5-Land daily reanalysis.
4. **Is this station data?** No. These are model-based reanalysis estimates for grid points nearest the selected city coordinates.
5. **Which cities are included?** Bengaluru, Mumbai, Delhi, Chennai, Hyderabad and Kolkata.
6. **Which variables are analysed?** Daily mean, maximum and minimum 2 m temperature and precipitation sum.
7. **What is NASA GISTEMP LOTI?** NASA's global land-ocean temperature index, reported as an anomaly relative to 1951–1980.
8. **Why use an anomaly?** It expresses departure from a defined baseline, making changes over time easier to compare.
9. **How are duplicates handled?** The pipeline drops repeated city-date keys, retaining the first record.
10. **How are missing values handled?** They remain missing; calculations use available values and do not fabricate replacements.
11. **Were outliers removed?** No. Real extreme weather values are retained.
12. **How is annual temperature calculated?** As the mean of available daily temperatures for the city and year.
13. **How is annual rainfall calculated?** As the sum of daily precipitation totals, in millimetres.
14. **What is a Pearson correlation?** A measure from −1 to +1 of linear co-variation for paired numeric variables.
15. **Does correlation prove causation?** No. Other variables and mechanisms may explain a relationship.
16. **How is the warming trend estimated?** Ordinary least squares fits annual mean temperature against year; the slope is multiplied by ten for °C per decade.
17. **What is a hot day in this project?** A daily maximum above a default 35 °C threshold. The chart threshold is adjustable.
18. **What do heavy and dry day mean here?** At least 20 mm precipitation for heavy; less than 1 mm for dry. These are selected analytical thresholds.
19. **Which seasons are used?** Winter Jan–Feb; pre-monsoon Mar–May; southwest monsoon Jun–Sep; post-monsoon Oct–Dec.
20. **What does a heatmap show?** Values across two dimensions through colour; the hover/readout provides exact values and units.
21. **Why use an interactive globe?** It provides a geographic entry point to select and compare the six city records.
22. **What drives the globe markers?** The selected year's annual city summary; marker colour represents temperature or precipitation mode.
23. **How are web datasets created?** A Python script uses Requests, Pandas and NumPy to download, clean, aggregate and export local JSON.
24. **What are key limitations?** Reanalysis is not station observation; six city grid points are not nationally representative; period choice and variability affect trend estimates.
25. **What is the main conclusion?** The included records can show measured changes in these series, but conclusions must be limited to the data, locations and chosen period; they do not establish event attribution.
