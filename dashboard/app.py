"""
AI-Based Smart Agriculture and Drought Risk Monitoring System for Maharashtra
Streamlit dashboard  ->  run with:  streamlit run dashboard/app.py
"""
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent))   # make utils / charts importable on any OS
import charts as C
import utils as U

TITLE = "AI-Based Smart Agriculture and Drought Risk Monitoring System for Maharashtra"
ALL = "All Districts (Compare)"
PAGES = ["Home", "Rainfall Monitoring", "Drought Monitoring", "Data Visualization",
         "Agriculture Insights", "Dataset Explorer", "Methodology & Limitations"]

st.set_page_config(page_title="Smart Agriculture & Drought Monitoring", page_icon="🌾", layout="wide")

st.markdown("""
<style>
.block-container {padding-top: 1.4rem; padding-bottom: 2rem;}
.hero {background: linear-gradient(120deg,#1b5e20 0%,#388e3c 60%,#7cb342 100%); color:#fff;
       padding: 1.6rem 2rem; border-radius: 16px; margin-bottom: 1.2rem;}
.hero h1 {color:#fff; font-size:1.7rem; margin:0 0 .4rem 0; line-height:1.25;}
.hero p {margin:0; opacity:.95; font-size:1rem;}
.kpi {background:#f1f8e9; border-left: 6px solid #2e7d32; padding: .8rem 1rem; border-radius: 10px; margin-bottom:.6rem;}
.kpi .lab {font-size:.78rem; color:#4e6b4f; text-transform:uppercase; letter-spacing:.04em;}
.kpi .val {font-size:1.55rem; font-weight:700; color:#1b5e20; line-height:1.2;}
.kpi .sub {font-size:.78rem; color:#6d6d6d;}
.dcard {background:#fff; border:1px solid #c8e6c9; border-radius:12px; padding:.7rem .9rem; text-align:center;}
.dcard b {color:#1b5e20; font-size:1.05rem;}
.note {background:#fffde7; border-left:6px solid #f9a825; padding:.7rem 1rem; border-radius:8px; margin:.5rem 0;}
.measured {background:#e8f5e9; border-left:6px solid #2e7d32; padding:.7rem 1rem; border-radius:8px; margin:.5rem 0;}
.implication {background:#fff3e0; border-left:6px solid #ef6c00; padding:.7rem 1rem; border-radius:8px; margin:.5rem 0;}
h2, h3 {color:#1b5e20;}
section[data-testid="stSidebar"] {background:#f1f8e9;}
</style>
""", unsafe_allow_html=True)


# ------------------------------------------------------------------ cached data
@st.cache_data(show_spinner="Loading cleaned rainfall dataset ...")
def get_data():
    return U.load_clean()


@st.cache_data(show_spinner=False)
def get_tables(watch, severe):
    """All derived tables. Normals always use the FULL 2006-2016 record, independent of dashboard filters."""
    df = get_data()
    mt = U.monthly_table(df)
    return {
        "annual": U.annual_table(df),
        "monthly": mt,
        "mdep": U.monthly_departure(mt),
        "mon": U.monsoon_table(df, watch, severe),
        "profile": U.district_profile(df),
        "clim": mt[mt["Complete"]].groupby(["District", "Month"])["Rain_mm"].mean().unstack()
                  .reindex(U.DISTRICTS).rename(columns=lambda m: U.MONTH_NAMES[m - 1]),
    }


def kpi(col, label, value, sub=""):
    col.markdown(f'<div class="kpi"><div class="lab">{label}</div><div class="val">{value}</div>'
                 f'<div class="sub">{sub}</div></div>', unsafe_allow_html=True)


def show(fig):
    st.plotly_chart(fig, use_container_width=True)


def header(text, sub=None):
    st.markdown(f"## {text}")
    if sub:
        st.caption(sub)


# ------------------------------------------------------------------ sidebar
df_all = get_data()
st.sidebar.markdown("### 🌾 Smart Agriculture\n**Drought Risk Monitoring - Maharashtra**")
page = st.sidebar.radio("Navigation", PAGES)
st.sidebar.markdown("---")
choice = st.sidebar.selectbox("District", [ALL] + U.DISTRICTS)
y_min, y_max = int(df_all["Year"].min()), int(df_all["Year"].max())
years = st.sidebar.slider("Year range", y_min, y_max, (y_min, y_max))
st.sidebar.markdown("---")
st.sidebar.caption("Data: IMD gridded daily rainfall, grid cell nearest each district HQ, 2006-2016. "
                   "Normals are derived from this 11-year record, not the official IMD 30-year normal.")

districts = U.DISTRICTS if choice == ALL else [choice]
df = df_all[df_all["Year"].between(*years) & df_all["District"].isin(districts)]
if df.empty:
    st.warning("No data for the selected filters.")
    st.stop()


def focus_district(key):
    """One district is needed for some views: use the sidebar choice or ask locally in compare mode."""
    if choice != ALL:
        return choice
    return st.selectbox("Focus district for this view", U.DISTRICTS, key=key)


# ================================================================== HOME
if page == "Home":
    st.markdown(f'<div class="hero"><h1>🌾 {TITLE}</h1>'
                '<p>An interactive monitoring dashboard built on 11 years of IMD daily rainfall for five Maharashtra districts. '
                'It measures rainfall, compares it with a dataset-derived normal, and flags low-rainfall conditions with a transparent rule-based indicator.</p></div>',
                unsafe_allow_html=True)
    s = U.dataset_summary(df_all)
    c = st.columns(6)
    kpi(c[0], "Daily records", f"{s['records']:,}", "after cleaning")
    kpi(c[1], "Districts", s["districts"], "Pune, Nashik, Solapur, Nagpur, Satara")
    kpi(c[2], "Date range", f"{s['start']:%Y}-{s['end']:%Y}", f"{s['start']:%d %b %Y} to {s['end']:%d %b %Y}")
    kpi(c[3], "Days per district", f"{s['days']:,}", "no gaps")
    kpi(c[4], "Mean daily rain", f"{s['mean_daily']:.2f} mm", "all districts")
    kpi(c[5], "Peak daily rain", f"{s['max_daily']:.0f} mm", "single-day maximum")

    st.markdown("### Selected districts")
    first = df_all.groupby("District")[["Grid_Latitude", "Grid_Longitude"]].first()
    cols = st.columns(5)
    for col, d in zip(cols, U.DISTRICTS):
        col.markdown(f'<div class="dcard"><b>{d}</b><br>grid {first.loc[d, "Grid_Latitude"]:.2f}°N, '
                     f'{first.loc[d, "Grid_Longitude"]:.2f}°E</div>', unsafe_allow_html=True)

    left, right = st.columns([3, 2])
    with left:
        st.markdown("### About the project")
        st.markdown(
            "- **Monitor** daily, monthly, seasonal and annual rainfall for five districts.\n"
            "- **Compare** every season with the 2006-2016 average (rainfall departure %).\n"
            "- **Classify** monsoon seasons as *Excess, Normal, Below Normal* or *Deficient* using IMD departure bands.\n"
            "- **Indicate** risk with a transparent rule using rainfall departure and the longest dry spell.\n"
            "- **Explain** possible agricultural implications - kept clearly separate from measured data.")
        st.markdown('<div class="note"><b>No forecasting model is used.</b> Eleven monsoon seasons per district '
                    'and no drought labels are not enough for a reliable prediction model, so the system is a '
                    'rule-based <i>monitoring</i> tool. See <i>Methodology & Limitations</i>.</div>', unsafe_allow_html=True)
    with right:
        st.markdown("### Grid cells used")
        st.map(first.reset_index().rename(columns={"Grid_Latitude": "lat", "Grid_Longitude": "lon"}), size=8000)

# ================================================================== RAINFALL MONITORING
elif page == "Rainfall Monitoring":
    T = get_tables(U.DRY_SPELL_WATCH_DAYS, U.DRY_SPELL_SEVERE_DAYS)
    header("Rainfall Monitoring", f"Showing: {', '.join(districts)}  |  {years[0]}-{years[1]}")
    ann = T["annual"]
    ann_sel = ann[ann["Year"].between(*years) & ann["District"].isin(districts)]
    full = ann_sel[ann_sel["Complete_Year"]]
    c = st.columns(4)
    kpi(c[0], "Average annual rainfall", f"{full['Total_mm'].mean():,.0f} mm" if len(full) else "n/a", "complete years only")
    kpi(c[1], "Average rainy days / yr", f"{full['Rainy_Days'].mean():.0f}" if len(full) else "n/a", "days >= 2.5 mm")
    kpi(c[2], "Mean daily rainfall", f"{df[U.RAIN].mean():.2f} mm", "all days in selection")
    peak = df.loc[df[U.RAIN].idxmax()]
    kpi(c[3], "Heaviest day", f"{peak[U.RAIN]:.0f} mm", f"{peak['District']}, {peak['Date']:%d %b %Y}")

    t1, t2, t3, t4 = st.tabs(["Daily rainfall", "Trends", "Averages & comparison", "Actual vs normal"])
    with t1:
        mode = st.radio("Show", ["Daily (mm/day)", "7-day total", "30-day total"], horizontal=True)
        show(C.daily_rainfall(df, {"Daily (mm/day)": 1, "7-day total": 7, "30-day total": 30}[mode]))
        st.caption("Most days have no rain: the spikes are monsoon events. Use the legend to hide districts and drag to zoom.")
    with t2:
        show(C.annual_bar(ann_sel))
        mt = T["monthly"]
        show(C.monthly_series(mt[mt["Year"].between(*years) & mt["District"].isin(districts)]))
    with t3:
        a, b = st.columns(2)
        with a:
            show(C.seasonal_pattern(T["clim"].loc[districts]))
        with b:
            show(C.climatology_heatmap(T["clim"].loc[districts]))
        prof = T["profile"]
        show(C.comparison_bar(prof, "Mean_Annual_mm", "Mean annual rainfall by district (mm), complete years"))
        st.dataframe(prof.set_index("District"), use_container_width=True)
    with t4:
        d = focus_district("avn")
        mon_d = T["mon"][(T["mon"]["District"] == d) & T["mon"]["Year"].between(*years)]
        show(C.monsoon_actual_vs_normal(mon_d))
        yr = st.selectbox("Year for monthly comparison", list(range(years[1], years[0] - 1, -1)))
        show(C.monthly_actual_vs_normal(T["mdep"][T["mdep"]["District"] == d], yr))
        st.markdown('<div class="note"><b>"Normal"</b> here = the 2006-2016 average of this dataset for the same district. '
                    'It is <b>not</b> the official IMD long-period average (30+ years).</div>', unsafe_allow_html=True)

# ================================================================== DROUGHT MONITORING
elif page == "Drought Monitoring":
    header("Drought Monitoring", "Rainfall-status classification and rule-based risk indicator for the June-September monsoon")
    with st.expander("How is the classification calculated?  (click to read)", expanded=False):
        st.markdown("""
**Step 1 - Normal.** For each district, *normal monsoon rainfall* = average June-September rainfall over 2006-2016 in this dataset.
**Step 2 - Departure.** `Departure % = (Actual - Normal) / Normal x 100`.
**Step 3 - Status** (IMD departure bands, simplified labels):

| Departure | Status |
|---|---|
| +20 % or more | **Excess** |
| -19.99 % to +19.99 % | **Normal** |
| -20 % to -59.99 % | **Below Normal** *(IMD calls this band "Deficient")* |
| -60 % or less | **Deficient** *(IMD calls this band "Large Deficient")* |

**Step 4 - Risk indicator** (points): Below Normal = 1, Deficient = 2; longest dry spell (consecutive days < 2.5 mm) >= *watch* threshold = 1, >= *severe* threshold = 2.
Total 0 = **Low**, 1-2 = **Moderate**, 3 or more = **High**.

*This is an indicator of observed conditions, not a forecast and not an official drought declaration. The dry-spell thresholds are project choices and can be changed below.*
""")
    c1, c2 = st.columns(2)
    watch = c1.slider("Dry-spell WATCH threshold (days)", 7, 30, U.DRY_SPELL_WATCH_DAYS)
    severe = c2.slider("Dry-spell SEVERE threshold (days)", watch + 1, 45, max(U.DRY_SPELL_SEVERE_DAYS, watch + 1))
    T = get_tables(watch, severe)
    mon = T["mon"]
    mon_sel = mon[mon["Year"].between(*years) & mon["District"].isin(districts)]

    d = focus_district("drought")
    yr = st.selectbox("Monsoon season", list(range(years[1], years[0] - 1, -1)))
    row = mon[(mon["District"] == d) & (mon["Year"] == yr)].iloc[0]
    c = st.columns(5)
    kpi(c[0], f"{d} monsoon {yr}", f"{row['Monsoon_mm']:,.0f} mm", f"normal {row['Normal_mm']:,.0f} mm")
    kpi(c[1], "Departure", f"{row['Departure_pct']:+.0f} %", "vs 2006-2016 mean")
    kpi(c[2], "Rainfall status", row["Status"], "IMD-based bands")
    kpi(c[3], "Longest dry spell", f"{row['Longest_Dry_Spell_days']:.0f} days", "< 2.5 mm per day")
    kpi(c[4], "Risk indicator", row["Risk_Indicator"], f"{row['Risk_Points']:.0f} risk points")

    a, b = st.columns([3, 2])
    with a:
        show(C.departure_bars(mon[(mon["District"] == d) & mon["Year"].between(*years)]))
    with b:
        show(C.risk_gauge(row["Risk_Points"]))
        show(C.status_donut(mon_sel["Status"].value_counts()))
    show(C.departure_heatmap(mon[mon["Year"].between(*years)]))
    show(C.risk_heatmap(mon[mon["Year"].between(*years)]))
    show(C.dry_spell_bars(mon_sel, watch, severe))

    st.markdown("### Low-rainfall periods (monsoon months below normal)")
    md_ = T["mdep"]
    low = md_[md_["Month"].isin(U.MONSOON_MONTHS) & md_["Status"].isin(["Below Normal", "Deficient"])
              & md_["Year"].between(*years) & md_["District"].isin(districts)]
    low = low.sort_values("Departure_pct")[["District", "Year", "Month_Name", "Rain_mm", "Normal_mm", "Departure_pct", "Status"]].round(1)
    st.caption(f"{len(low)} district-months in the selection are Below Normal or Deficient (most severe first).")
    st.dataframe(low.reset_index(drop=True), use_container_width=True, height=320)

    st.markdown("### Season table")
    st.dataframe(mon_sel.round(1).sort_values(["District", "Year"]).reset_index(drop=True), use_container_width=True)

# ================================================================== DATA VISUALIZATION
elif page == "Data Visualization":
    T = get_tables(U.DRY_SPELL_WATCH_DAYS, U.DRY_SPELL_SEVERE_DAYS)
    header("Data Visualization", f"Showing: {', '.join(districts)}  |  {years[0]}-{years[1]}")
    st.markdown("#### Rainfall category distribution")
    pct = st.toggle("Show as percentage of days", value=True)
    show(C.category_distribution(df, pct))
    a, b = st.columns(2)
    with a:
        show(C.rainy_day_box(df))
    with b:
        show(C.monthly_box(df))
    st.markdown("#### District comparison")
    labels = {"Mean_Annual_mm": "Mean annual rainfall (mm)", "Mean_Monsoon_mm": "Mean monsoon rainfall (mm)",
              "Monsoon_CV_pct": "Monsoon variability (CV, %)", "Rainy_Day_pct": "Rainy days (% of days)",
              "Max_Daily_mm": "Highest daily rainfall (mm)"}
    metric = st.selectbox("Metric", list(labels), format_func=lambda k: labels[k])
    show(C.comparison_bar(T["profile"], metric, labels[metric]))
    st.caption("Coefficient of variation (CV) = standard deviation / mean of yearly monsoon rainfall. Higher CV = less reliable monsoon.")

# ================================================================== AGRICULTURE INSIGHTS
elif page == "Agriculture Insights":
    T = get_tables(U.DRY_SPELL_WATCH_DAYS, U.DRY_SPELL_SEVERE_DAYS)
    header("Agriculture Insights", "Measured rainfall facts are shown separately from general agronomic implications")
    d = focus_district("agri")
    prof = T["profile"].set_index("District").loc[d]
    mon_d = T["mon"][T["mon"]["District"] == d]
    n_low = int(mon_d["Status"].isin(["Below Normal", "Deficient"]).sum())
    worst = mon_d.loc[mon_d["Departure_pct"].idxmin()]

    st.markdown("### 1. Measured from the dataset")
    st.markdown(
        f'<div class="measured"><b>{d}</b><ul>'
        f'<li>Average annual rainfall: <b>{prof["Mean_Annual_mm"]:,.0f} mm</b>, of which <b>{prof["Monsoon_Share_pct"]:.0f} %</b> falls in June-September.</li>'
        f'<li>Rain falls (>= 2.5 mm) on only <b>{prof["Rainy_Day_pct"]:.0f} %</b> of days.</li>'
        f'<li>Monsoon variability (CV): <b>{prof["Monsoon_CV_pct"]:.0f} %</b> - the higher this is, the less dependable the seasonal rain.</li>'
        f'<li>Below Normal or Deficient monsoon in <b>{n_low} of {len(mon_d)}</b> seasons (relative to this dataset\'s own 2006-2016 mean).</li>'
        f'<li>Driest monsoon: <b>{int(worst["Year"])}</b> ({worst["Monsoon_mm"]:,.0f} mm, {worst["Departure_pct"]:+.0f} % vs normal), '
        f'longest dry spell in any monsoon: <b>{mon_d["Longest_Dry_Spell_days"].max():.0f} days</b>.</li></ul></div>', unsafe_allow_html=True)
    show(C.monsoon_actual_vs_normal(mon_d))

    st.markdown("### 2. Season check")
    yr = st.selectbox("Monsoon season", list(range(y_max, y_min - 1, -1)), key="agri_year")
    r = mon_d[mon_d["Year"] == yr].iloc[0]
    st.markdown(f'<div class="measured"><b>Measured:</b> {d} received {r["Monsoon_mm"]:,.0f} mm in the {yr} monsoon '
                f'({r["Departure_pct"]:+.0f} % vs normal -> <b>{r["Status"]}</b>); longest dry spell {r["Longest_Dry_Spell_days"]:.0f} days; '
                f'rule-based risk indicator: <b>{r["Risk_Indicator"]}</b>.</div>', unsafe_allow_html=True)
    if r["Risk_Indicator"] == "Low":
        text = "Rainfall conditions were not unusually unfavourable by these measures. Local water availability can still differ from this grid-cell value."
    elif r["Risk_Indicator"] == "Moderate":
        text = "Rainfall or dry-spell conditions were less favourable than average. Rain-fed crops are generally more exposed when the shortfall or a long dry spell coincides with sowing, flowering or grain filling."
    else:
        text = "Both a seasonal shortfall and a long dry spell were present. In such seasons, rain-fed farming areas generally face greater risk of yield loss and water/fodder stress."
    st.markdown(f'<div class="implication"><b>General implication (not a prediction):</b> {text}</div>', unsafe_allow_html=True)

    st.markdown("### 3. What low rainfall can mean for agriculture (general knowledge)")
    st.table(pd.DataFrame({
        "Rainfall condition": ["Late / weak early monsoon", "Long dry spell in the monsoon", "Seasonal deficit (Below Normal / Deficient)", "Repeated low-rainfall seasons"],
        "Possible agricultural implication": [
            "Delayed or failed sowing of kharif crops; re-sowing costs.",
            "Moisture stress at critical crop stages (flowering, grain filling); lower yield in rain-fed fields.",
            "Reduced soil moisture, lower reservoir and groundwater recharge, pressure on irrigation and drinking water.",
            "Cumulative groundwater decline, fodder shortage, income stress for rain-fed farmers."]}))
    st.markdown('<div class="note"><b>Important:</b> this dataset contains <u>rainfall only</u>. It has no crop, soil-moisture, irrigation, '
                'temperature or yield data. The table above is general agronomic reasoning, <b>not</b> a crop-loss prediction for any district or year.</div>',
                unsafe_allow_html=True)

# ================================================================== DATASET EXPLORER
elif page == "Dataset Explorer":
    header("Dataset Explorer", "Cleaned dataset - filter and download")
    c1, c2, c3 = st.columns([2, 2, 2])
    dsel = c1.multiselect("Districts", U.DISTRICTS, default=districts)
    dmin, dmax = df_all["Date"].min().date(), df_all["Date"].max().date()
    drange = c2.date_input("Date range", value=(dmin, dmax), min_value=dmin, max_value=dmax)
    min_rain = c3.number_input("Minimum rainfall (mm/day)", min_value=0.0, value=0.0, step=1.0)
    if isinstance(drange, (tuple, list)) and len(drange) == 2:
        start, end = drange
    else:
        start, end = dmin, dmax
    view = df_all[df_all["District"].isin(dsel) & (df_all["Date"].dt.date >= start) & (df_all["Date"].dt.date <= end)
                  & (df_all[U.RAIN] >= min_rain)]
    cols = ["Date", "District", U.RAIN, "Rain_Category", "Season", "Grid_Latitude", "Grid_Longitude"]
    c = st.columns(4)
    kpi(c[0], "Rows shown", f"{len(view):,}")
    kpi(c[1], "Districts", view["District"].nunique())
    kpi(c[2], "Mean rainfall", f"{view[U.RAIN].mean():.2f} mm" if len(view) else "n/a")
    kpi(c[3], "Total rainfall", f"{view[U.RAIN].sum():,.0f} mm" if len(view) else "n/a")
    st.dataframe(view[cols].assign(Date=view["Date"].dt.strftime("%Y-%m-%d")).reset_index(drop=True),
                 use_container_width=True, height=420)
    csv = view[cols].assign(Date=view["Date"].dt.strftime("%Y-%m-%d")).to_csv(index=False).encode("utf-8")
    st.download_button("Download filtered data as CSV", csv, file_name="filtered_maharashtra_rainfall.csv", mime="text/csv")
    with st.expander("Column descriptions"):
        st.markdown("- **Date, District, Rainfall_mm_per_day, Grid_Latitude, Grid_Longitude** - original IMD fields (values unchanged).\n"
                    "- **Rain_Category, Season** - derived labels (IMD daily intensity class; IMD season).")

# ================================================================== METHODOLOGY
else:
    header("Methodology & Limitations")
    st.markdown("""
### Data
IMD gridded daily rainfall (mm/day) for the 0.25-degree grid cell nearest to each district headquarters, covering **2006-01-31 to 2016-12-31** for five districts. Cleaning only standardised text, parsed dates and checked duplicates/missing values - **no rainfall value was changed, filled or invented** (none were missing).

### Method (rule-based, no ML)
1. Aggregate daily rainfall to months, seasons and years.
2. Derive a **dataset-based normal** (2006-2016 mean) and the **departure %**.
3. Classify departure using IMD bands -> Excess / Normal / Below Normal / Deficient.
4. Compute the **longest dry spell** (consecutive days < 2.5 mm) in the monsoon.
5. Combine both into a transparent **risk-point indicator** (Low / Moderate / High).

### Why there is no machine-learning forecast
- Only **11 monsoon seasons** per district (55 district-seasons) - far too few for a reliable model.
- **No drought labels**, crop-yield, soil-moisture, temperature or climate-index data.
- A model trained on this data could look accurate while being meaningless. **No accuracy figures are reported because no model is trained.**
- Reliable drought prediction would need decades of data, official drought/crop-loss labels and additional predictors.

### Limitations
- Values are **gridded estimates at one cell**, not station measurements or district averages; a cell can differ strongly from the district mean (Pune's cell is much wetter than a typical lowland location, likely due to its position near the Western Ghats).
- **The normal is not the official IMD normal.** In this record the early years (2006-2009) are wetter than the later ones for Pune and Nashik, which pushes later seasons below the 11-year mean; "Below Normal" therefore does not necessarily mean a drought year.
- 2006 begins on 31 January (1-30 Jan missing); annual 2006 totals are flagged incomplete.
- Risk thresholds are project choices, not validated against official records.
""")
