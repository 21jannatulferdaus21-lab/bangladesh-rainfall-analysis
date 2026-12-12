# 🌧️ Bangladesh Rainfall Analysis (1950–2022)

**Python Portfolio Project · Data Analytics Career Bootcamp**

| | |
|---|---|
| 🔗 **Live dashboard** | [Open the Streamlit dashboard](https://bangladesh-rainfall-analysis-ddzsqek3yhjgwkz4n6tswm.streamlit.app) |
| 📊 **Dataset** | [Bangladesh Historical Rainfall and Meteorological Dataset (Mendeley Data)](https://data.mendeley.com/datasets/2yhkdcw64t/2) (file used: `Final-Rainfall_Report.csv`) |
| 📓 **Analysis notebook** | [analysis.ipynb](analysis.ipynb) |

## Problem statement
Bangladesh is among the most flood-prone countries in the world, and rainfall is the main driver. This project analyses monthly station-level rainfall and weather data (**35 stations, 1950–2022**) to answer:

1. How seasonal is rainfall, and how much falls in the monsoon?
2. Which stations are the wettest and driest?
3. Is rainfall changing over time, using a fair like-for-like comparison?
4. Which stations have the most extreme months?
5. Do the other weather columns help explain rainfall?

## Business problems solved
1. **When should flood preparedness and drainage resources be concentrated?**
   Solved by the seasonality analysis: the monsoon (June to September) delivers about 72% of annual rainfall, with a peak in July.
2. **Which regions face the highest rainfall and extreme-rainfall risk?**
   Solved by the station analysis: Sylhet, Teknaf and Cox's Bazar have the highest rainfall and the most months above 500 mm, about 2.5 to 3 times more than north-western stations.

## Key findings
- **The monsoon (Jun–Sep) delivers about 72% of all rain**; July is the wettest month. Winter (Dec–Feb) gives only about 1.5%.
- **Big regional gap:** Teknaf, Sylhet and Cox's Bazar average ~3,600–4,050 mm/year, while Chuadanga, Rajshahi and Ishurdi average ~1,400–1,550 mm (roughly 2.5–3× less).
- **No significant national trend since 1980** (28 long-record stations, −1.8 mm/yr, p = 0.61). Seven stations show individual trends (2 wetter, 5 drier), to be treated cautiously because many tests were run.
- **Extremes:** Sylhet (32% of months), Teknaf (28%) and Cox's Bazar (24%) most often exceed 500 mm in a month. The wettest month on record is Teknaf, July 2008 (2,072 mm).
- **Data-quality discovery:** a naive analysis shows rainfall rising ~23 mm/year since 1950. This is **fake**: stations joined the network over time and their not-yet-reporting years were stored as zeros.

| Seasonality | Stations | Why cleaning matters |
|---|---|---|
| ![](seasonality.png) | ![](stations.png) | ![](cleaning_matters.png) |

## Data cleaning (summary)
| Problem | Action |
|---|---|
| 114,800 of 145,460 rows completely blank | Dropped, leaving 30,660 rows (35 stations × 73 years × 12 months) |
| 546 station-years with all 12 months = 0 mm (impossible) | Set to missing, original kept in `rainfall_raw_mm` |
| Station name and code merged in one field | Split into `station` and `station_code` |
| Wind speed up to 835 (183 values > 20) | Flagged, cleaned copy in `windspeed_clean` |
| Pressure missing in 6,664 rows | Left as missing, not imputed |
| Humidity, temperature, sunshine, cloud show no seasonal cycle and ~0 correlation with rainfall | Reported as unreliable, not used for conclusions |

## Dashboard features
Filters for years, stations and seasons · KPI cards · long-record-station trend with significance test · seasonality charts and decade heatmap · wettest/driest stations · extreme months · data-quality tab · filtered data download.

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Project structure
```
├── app.py                   Streamlit dashboard
├── clean_data.py            Cleaning pipeline
├── analysis.ipynb           Full analysis with charts and insights
├── raw_rainfall_report.csv  Original data file
├── cleaned_rainfall.csv     Cleaned data
├── *.png                    Charts used in this README
└── requirements.txt
```

## Limitations
- Station coverage is uneven before 1980 (12 stations in 1950, 35 by 2020).
- Monthly totals hide short, intense events that cause flash floods.
- The `Rainfall_In_Future` column is undocumented, so it was not used as a prediction target.
- No station coordinates in the data, so no true map.

## Data source and citation
Diptho, R. A., Ghosh, P., & Basak, S. (2026). *Bangladesh Historical Rainfall and Meteorological Dataset for Future Rainfall Prediction* (Version 2). Mendeley Data. https://doi.org/10.17632/2yhkdcw64t.2

Licensed under CC BY 4.0. The file I used contained about 115,000 blank rows, which were removed during cleaning (see the cleaning table above).

## Tools
Python · pandas · NumPy · SciPy · Matplotlib · Seaborn · Plotly · Streamlit
