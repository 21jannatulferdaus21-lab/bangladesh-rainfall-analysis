"""Bangladesh Rainfall Dashboard (1950-2022) - Streamlit app."""
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st
from scipy import stats

st.set_page_config(page_title="Bangladesh Rainfall Dashboard", page_icon="🌧️", layout="wide")

MONTH_ORDER = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
SEASON_ORDER = ["Winter", "Pre-monsoon", "Monsoon", "Post-monsoon"]


@st.cache_data
def load_data() -> pd.DataFrame:
    # Works whether the CSV is in the repo root or in a data/ folder
    for path in ("cleaned_rainfall.csv", "data/cleaned_rainfall.csv"):
        if Path(path).exists():
            return pd.read_csv(path, parse_dates=["date"])
    st.error("cleaned_rainfall.csv not found in the repository.")
    st.stop()


df = load_data()

# ---------------------------------------------------------------- sidebar
st.sidebar.header("Filters")
y_min, y_max = int(df.year.min()), int(df.year.max())
years = st.sidebar.slider("Years", y_min, y_max, (1980, y_max))
all_stations = sorted(df.station.unique())
stations = st.sidebar.multiselect("Stations", all_stations, default=all_stations)
seasons = st.sidebar.multiselect("Seasons", SEASON_ORDER, default=SEASON_ORDER)
st.sidebar.caption("Rows with no valid rainfall record (stations not yet reporting) are excluded from rainfall statistics.")

f = df[df.year.between(*years) & df.station.isin(stations) & df.season.isin(seasons)]
valid = f.dropna(subset=["rainfall_mm"])

# ---------------------------------------------------------------- header
st.title("🌧️ Bangladesh Rainfall Dashboard, 1950-2022")
st.markdown(
    "Monthly rainfall at **35 weather stations**. Use the filters on the left. "
    "Source: *Final-Rainfall_Report.csv* (see README for the dataset link and cleaning steps)."
)

if valid.empty:
    st.warning("No valid rainfall records for this selection. Widen the filters.")
    st.stop()

# annual totals only for complete station-years (all selected seasons not required for KPIs)
ann_all = (df[df.year.between(*years) & df.station.isin(stations)]
           .groupby(["station", "year"]).rainfall_mm.sum(min_count=1).dropna().reset_index())
wettest_month = valid.groupby("month_name").rainfall_mm.mean().idxmax()

c1, c2, c3, c4 = st.columns(4)
c1.metric("Avg annual rainfall", f"{ann_all.rainfall_mm.mean():,.0f} mm" if not ann_all.empty else "n/a")
c2.metric("Wettest month (avg)", wettest_month)
c3.metric("Months ≥ 500 mm", f"{int((valid.rainfall_mm >= 500).sum()):,}")
c4.metric("Stations selected", len(stations))

tab1, tab2, tab3, tab4, tab5 = st.tabs(
    ["📈 Trend", "🗓️ Seasonality", "📍 Stations", "⚠️ Extremes", "🧹 Data quality"]
)

# ---------------------------------------------------------------- trend
with tab1:
    st.subheader("Is rainfall changing over time?")
    fixed = st.toggle("Use only long-record stations (complete data 1980-2022)", value=True,
                      help="Keeps the set of stations constant so the trend is not distorted by stations joining the network.")
    ann = (df[df.station.isin(stations)].groupby(["station", "year"])
           .rainfall_mm.sum(min_count=1).dropna().reset_index())
    if fixed:
        chk = ann[ann.year.between(1980, 2022)].groupby("station").year.nunique()
        keep = chk[chk == 43].index
        ann = ann[ann.station.isin(keep)]
    ann = ann[ann.year.between(*years)]
    nat = ann.groupby("year").rainfall_mm.agg(["mean", "count"]).reset_index()
    if len(nat) >= 3:
        fig = px.line(nat, x="year", y="mean", markers=True,
                      labels={"mean": "Mean annual rainfall (mm)", "year": "Year"},
                      hover_data={"count": True})
        lr = stats.linregress(nat.year, nat["mean"])
        fig.add_scatter(x=nat.year, y=lr.intercept + lr.slope * nat.year, mode="lines",
                        name=f"Trend {lr.slope:+.1f} mm/yr (p={lr.pvalue:.2f})",
                        line=dict(dash="dash", color="red"))
        st.plotly_chart(fig, width="stretch")
        sig = "statistically significant" if lr.pvalue < 0.05 else "not statistically significant"
        st.info(f"Trend over the selected years: **{lr.slope:+.1f} mm per year**, {sig} (p = {lr.pvalue:.2f}). "
                f"Based on {ann.station.nunique()} station(s).")
    else:
        st.warning("Select a wider year range or more stations to draw a trend.")
    st.caption("Without removing the hidden missing years, a naive average would show a fake increase of about 23 mm/yr since 1950. "
               "See the notebook for details.")

# ---------------------------------------------------------------- seasonality
with tab2:
    st.subheader("When does it rain?")
    a, b = st.columns(2)
    monthly = valid.groupby("month_name").rainfall_mm.mean().reindex(MONTH_ORDER).reset_index()
    a.plotly_chart(px.bar(monthly, x="month_name", y="rainfall_mm",
                          labels={"month_name": "", "rainfall_mm": "Average rainfall (mm)"},
                          title="Average monthly rainfall"), width="stretch")
    share = valid.groupby("season").rainfall_mm.sum().reindex(SEASON_ORDER).reset_index()
    b.plotly_chart(px.pie(share, names="season", values="rainfall_mm", hole=0.45,
                          title="Share of rainfall by season"), width="stretch")
    heat = valid.pivot_table(index="decade", columns="month_name", values="rainfall_mm",
                             aggfunc="mean").reindex(columns=MONTH_ORDER)
    st.plotly_chart(px.imshow(heat, aspect="auto", color_continuous_scale="Blues",
                              labels=dict(color="mm", x="", y="Decade"),
                              title="Average rainfall by decade and month"), width="stretch")

# ---------------------------------------------------------------- stations
with tab3:
    st.subheader("Which stations are wettest and driest?")
    sm = (ann_all[ann_all.station.isin(stations)].groupby("station").rainfall_mm.mean()
          .sort_values().reset_index())
    n = st.slider("Stations to show on each side", 3, 15, 8) if len(sm) > 6 else len(sm)
    show = pd.concat([sm.head(n), sm.tail(n)]).drop_duplicates()
    st.plotly_chart(px.bar(show, x="rainfall_mm", y="station", orientation="h",
                           color="rainfall_mm", color_continuous_scale="Blues",
                           labels={"rainfall_mm": "Average annual rainfall (mm)", "station": ""}),
                    width="stretch")
    st.markdown("**Insight:** rainfall in the north-east/south-east (Sylhet, Teknaf, Cox's Bazar) is roughly "
                "2.5-3x higher than in the north-west (Chuadanga, Rajshahi, Ishurdi).")

# ---------------------------------------------------------------- extremes
with tab4:
    st.subheader("Extreme rainfall months")
    heavy = (valid.groupby("station").is_heavy_rain.mean().mul(100)
             .sort_values(ascending=False).head(10).reset_index())
    a, b = st.columns(2)
    a.plotly_chart(px.bar(heavy, x="is_heavy_rain", y="station", orientation="h",
                          labels={"is_heavy_rain": "% of months ≥ 500 mm", "station": ""},
                          title="Share of months with ≥ 500 mm").update_yaxes(autorange="reversed"),
                   width="stretch")
    top = valid.nlargest(10, "rainfall_mm")[["station", "year", "month_name", "rainfall_mm"]]
    b.markdown("**10 wettest station-months**")
    b.dataframe(top.rename(columns={"rainfall_mm": "rainfall (mm)", "month_name": "month"}),
                hide_index=True, width="stretch")

# ---------------------------------------------------------------- data quality
with tab5:
    st.subheader("What was wrong with the raw data?")
    q1, q2, q3 = st.columns(3)
    q1.metric("Blank rows removed", "114,800", help="Of 145,460 rows in the raw file")
    q2.metric("Hidden-missing station-years", "546", help="All 12 months exactly 0 mm, treated as 'not reporting'")
    q3.metric("Wind-speed outliers flagged", "183")
    rep = df.dropna(subset=["rainfall_mm"]).groupby("year").station.nunique().reset_index(name="stations")
    st.plotly_chart(px.area(rep, x="year", y="stations",
                            title="Stations with valid rainfall data per year (network grew over time)"),
                    width="stretch")
    st.warning("Humidity, temperature, sunshine and cloud cover show almost no seasonal cycle and ~0 correlation with "
               "rainfall, which is not realistic for Bangladesh. They were not used for conclusions.")
    with st.expander("Browse / download the filtered data"):
        st.dataframe(f.drop(columns=["sl", "date"]).head(1000), width="stretch")
        st.download_button("Download filtered CSV", f.to_csv(index=False).encode(), "filtered_rainfall.csv", "text/csv")
