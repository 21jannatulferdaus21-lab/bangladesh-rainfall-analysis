"""Clean the raw Bangladesh rainfall report and save data/cleaned_rainfall.csv."""
import numpy as np
import pandas as pd

RAW = "data/raw_rainfall_report.csv"
OUT = "data/cleaned_rainfall.csv"

SEASONS = {12: "Winter", 1: "Winter", 2: "Winter",
           3: "Pre-monsoon", 4: "Pre-monsoon", 5: "Pre-monsoon",
           6: "Monsoon", 7: "Monsoon", 8: "Monsoon", 9: "Monsoon",
           10: "Post-monsoon", 11: "Post-monsoon"}
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
          "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def clean(path: str = RAW) -> pd.DataFrame:
    df = pd.read_csv(path, low_memory=False)
    print(f"Raw shape: {df.shape}")

    # 1. Drop fully blank rows (the file has ~115k empty trailing rows)
    df = df.dropna(how="all").copy()
    print(f"After dropping blank rows: {df.shape}")

    # 2. Tidy column names
    df = df.rename(columns={
        "SL.": "sl", "Station": "station_raw", "Year": "year", "Month": "month",
        "Total_Rainfall_(mm)": "rainfall_mm", "Cloud Coverage (Octs)": "cloud_octas",
        "Humidity": "humidity", "Maximum_Temperature": "max_temp",
        "Minimum_Temperature": "min_temp", "Sunshine": "sunshine",
        "Windspeed": "windspeed", "Eto": "eto", "PET": "pet",
        "Rainfall": "rain_flag", "Pressure": "pressure", "WindDir": "wind_dir",
        "WindGustSpeed": "wind_gust_speed", "WindGustDir": "wind_gust_dir",
        "Rainfall_In_Future": "rain_in_future",
    })

    # 3. Fix types
    for c in ["sl", "year", "month", "rainfall_mm", "wind_gust_speed"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    df["year"] = df["year"].astype(int)
    df["month"] = df["month"].astype(int)

    # 4. Split "Dhaka (11111)" into name + station code
    parts = df["station_raw"].str.extract(r"^(.*?)\s*\((\d+)\)\s*$")
    df["station"] = parts[0].str.strip()
    df["station_code"] = parts[1]
    df["station"] = df["station"].replace({"Chittagong(Air-port)": "Chittagong (Airport)",
                                           "M. Court": "M. Court"})
    df = df.drop(columns="station_raw")

    # 5. Standardise categorical flags
    df["rain_flag"] = df["rain_flag"].str.upper().str.strip()
    df["rain_in_future"] = df["rain_in_future"].str.upper().str.strip()

    # 6. Duplicates (station-year-month must be unique)
    dups = df.duplicated(subset=["station", "year", "month"]).sum()
    print(f"Duplicate station-year-month rows: {dups}")
    df = df.drop_duplicates(subset=["station", "year", "month"])

    # 6b. Hidden missing data: a station-year whose 12 months are ALL zero is
    #     physically impossible in Bangladesh -> the station was not reporting yet.
    df["rainfall_raw_mm"] = df["rainfall_mm"]
    annual = df.groupby(["station", "year"])["rainfall_mm"].transform("sum")
    df["no_record_year"] = annual == 0
    df.loc[df["no_record_year"], "rainfall_mm"] = np.nan
    print(f"Station-years treated as missing (all-zero): "
          f"{df.loc[df.no_record_year, ['station', 'year']].drop_duplicates().shape[0]}")

    # 7. Outliers: flag impossible wind speeds rather than silently deleting them
    df["windspeed_outlier"] = df["windspeed"] > 20
    df["windspeed_clean"] = df["windspeed"].where(~df["windspeed_outlier"])

    # 8. Missing values: keep as NaN (never invent pressure / gust readings)
    df["pressure_missing"] = df["pressure"].isna()

    # 9. Feature engineering
    df["month_name"] = df["month"].map(lambda m: MONTHS[m - 1])
    df["season"] = df["month"].map(SEASONS)
    df["decade"] = (df["year"] // 10) * 10
    df["date"] = pd.to_datetime(dict(year=df.year, month=df.month, day=1))
    df["is_dry_month"] = (df["rainfall_mm"] == 0).where(df["rainfall_mm"].notna())
    df["is_heavy_rain"] = df["rainfall_mm"] >= 500  # very wet month (>= 500 mm)

    df = df.sort_values(["station", "date"]).reset_index(drop=True)
    print(f"Clean shape: {df.shape}")
    return df


if __name__ == "__main__":
    out = clean()
    out.to_csv(OUT, index=False)
    print(f"Saved {OUT}")
    print(out.isna().sum()[out.isna().sum() > 0])
