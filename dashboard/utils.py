"""
utils.py - shared data-processing helpers (pure pandas / NumPy, no Streamlit or Plotly).

Used by BOTH the Jupyter notebook and the Streamlit dashboard so that the analysis
and the dashboard always apply exactly the same cleaning and classification rules.
"""
from pathlib import Path

import numpy as np
import pandas as pd

# ----------------------------------------------------------------------------- paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATASET_DIR = BASE_DIR / "datasets"
ORIGINAL_CSV = DATASET_DIR / "original_dataset.csv"
CLEAN_CSV = DATASET_DIR / "cleaned_maharashtra_rainfall.csv"
VIS_DIR = BASE_DIR / "visualizations"

# ----------------------------------------------------------------------------- constants
DISTRICTS = ["Pune", "Nashik", "Solapur", "Nagpur", "Satara"]
RAIN = "Rainfall_mm_per_day"
# Upper-case spelling -> standard spelling (the source may spell Nashik as NASIK)
DISTRICT_MAP = {"PUNE": "Pune", "NASHIK": "Nashik", "NASIK": "Nashik",
                "SOLAPUR": "Solapur", "NAGPUR": "Nagpur", "SATARA": "Satara"}
MONTH_NAMES = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
               "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
MONSOON_MONTHS = [6, 7, 8, 9]           # IMD southwest-monsoon season (June-September)
RAINY_DAY_MM = 2.5                      # IMD convention: a "rainy day" has >= 2.5 mm

# IMD daily-rainfall intensity classes (mm in 24 h)
CATEGORY_ORDER = ["No Rain (<0.1)", "Very Light (0.1-2.4)", "Light (2.5-15.5)",
                  "Moderate (15.6-64.4)", "Heavy (64.5-115.5)",
                  "Very Heavy (115.6-204.4)", "Extremely Heavy (>=204.5)"]

# Rainfall-status labels (see classify_departure) and their colours
STATUS_ORDER = ["Excess", "Normal", "Below Normal", "Deficient"]
STATUS_COLORS = {"Excess": "#2e86c1", "Normal": "#2e7d32",
                 "Below Normal": "#f9a825", "Deficient": "#c62828",
                 "Not Assessed": "#9e9e9e"}
RISK_ORDER = ["Low", "Moderate", "High"]
RISK_COLORS = {"Low": "#2e7d32", "Moderate": "#f9a825", "High": "#c62828"}

# Default (adjustable) thresholds of the rule-based risk indicator
DRY_SPELL_WATCH_DAYS = 15
DRY_SPELL_SEVERE_DAYS = 25


# ----------------------------------------------------------------------------- cleaning
def clean_raw(raw):
    """
    Clean the raw IMD CSV. Returns (cleaned_dataframe, report_dict).

    Rainfall values are NEVER altered, imputed or invented. The only operations are:
    trimming/standardising text, parsing dates, filtering to the 5 districts of
    Maharashtra and dropping exact duplicate records.
    """
    rep = {"rows_original": int(len(raw))}
    df = raw.copy()
    df.columns = [str(c).strip() for c in df.columns]

    for col in ("State", "District"):
        df[col] = df[col].astype(str).str.strip().str.replace(r"\s+", " ", regex=True)

    is_mh = df["State"].str.upper() == "MAHARASHTRA"
    rep["non_maharashtra_rows_removed"] = int((~is_mh).sum())
    df = df[is_mh].copy()
    df["State"] = "Maharashtra"

    std = df["District"].str.upper().map(DISTRICT_MAP)
    rep["other_district_rows_removed"] = int(std.isna().sum())
    rep["district_names_standardised"] = int(((std.notna()) & (df["District"] != std)).sum())
    df = df[std.notna()].copy()
    df["District"] = std[std.notna()]

    # --- dates (ISO first, then day-first fallback); unparseable rows are reported
    parsed = pd.to_datetime(df["Date"], errors="coerce", format="%Y-%m-%d")
    bad = parsed.isna()
    if bad.any():
        parsed[bad] = pd.to_datetime(df.loc[bad, "Date"], errors="coerce", dayfirst=True)
    rep["invalid_dates_removed"] = int(parsed.isna().sum())
    df["Date"] = parsed
    df = df[df["Date"].notna()].copy()

    # --- rainfall: numeric conversion only; negatives are physically impossible -> NaN (flagged)
    before_na = int(df[RAIN].isna().sum())
    df[RAIN] = pd.to_numeric(df[RAIN], errors="coerce")
    rep["non_numeric_rainfall_flagged"] = int(df[RAIN].isna().sum()) - before_na
    neg = df[RAIN] < 0
    rep["negative_rainfall_flagged"] = int(neg.sum())
    df.loc[neg, RAIN] = np.nan
    rep["missing_rainfall_remaining"] = int(df[RAIN].isna().sum())   # kept as missing, not filled

    # --- duplicates
    rep["exact_duplicates_removed"] = int(df.duplicated().sum())
    df = df.drop_duplicates()
    rep["conflicting_key_duplicates_removed"] = int(df.duplicated(["Date", "District"]).sum())
    df = df.drop_duplicates(["Date", "District"], keep="first")

    df = df.sort_values(["Date", "District"]).reset_index(drop=True)
    rep["rows_cleaned"] = int(len(df))
    return df, rep


def add_features(df):
    """Add derived (non-destructive) columns used for analysis."""
    d = df.copy()
    d["Year"] = d["Date"].dt.year
    d["Month"] = d["Date"].dt.month
    d["Month_Name"] = d["Month"].map(lambda m: MONTH_NAMES[m - 1])
    d["Season"] = np.select(
        [d["Month"].isin([1, 2]), d["Month"].isin([3, 4, 5]), d["Month"].isin([6, 7, 8, 9])],
        ["Winter (Jan-Feb)", "Pre-monsoon (Mar-May)", "Monsoon (Jun-Sep)"],
        default="Post-monsoon (Oct-Dec)")
    d["Rainy_Day"] = d[RAIN] >= RAINY_DAY_MM
    r = d[RAIN]
    d["Rain_Category"] = np.select(
        [r < 0.1, r < 2.5, r < 15.6, r < 64.5, r < 115.6, r < 204.5],
        CATEGORY_ORDER[:6], default=CATEGORY_ORDER[6])
    d.loc[r.isna(), "Rain_Category"] = np.nan
    return d


def load_clean():
    """Load the cleaned dataset (building it from the original CSV if it is missing)."""
    if CLEAN_CSV.exists():
        df = pd.read_csv(CLEAN_CSV, parse_dates=["Date"])
    else:
        df, _ = clean_raw(pd.read_csv(ORIGINAL_CSV))
    df = df[df["District"].isin(DISTRICTS)]
    return add_features(df)


# ----------------------------------------------------------------------------- summaries
def dataset_summary(df):
    return {
        "records": int(len(df)),
        "districts": int(df["District"].nunique()),
        "start": df["Date"].min(), "end": df["Date"].max(),
        "days": int(df["Date"].nunique()),
        "years": int(df["Year"].nunique()),
        "missing": int(df[RAIN].isna().sum()),
        "mean_daily": float(df[RAIN].mean()),
        "max_daily": float(df[RAIN].max()),
    }


def longest_run(mask):
    """Length of the longest run of True in a boolean sequence."""
    best = cur = 0
    for v in np.asarray(mask, dtype=bool):
        cur = cur + 1 if v else 0
        best = max(best, cur)
    return best


# ----------------------------------------------------------------------------- tables
def annual_table(df):
    g = df.groupby(["District", "Year"]).agg(
        Total_mm=(RAIN, "sum"), Days=(RAIN, "size"),
        Rainy_Days=("Rainy_Day", "sum"), Max_Daily_mm=(RAIN, "max")).reset_index()
    g["Days_In_Year"] = np.where(pd.to_datetime(g["Year"].astype(str) + "-12-31").dt.is_leap_year, 366, 365)
    g["Complete_Year"] = g["Days"] == g["Days_In_Year"]
    return g


def monthly_table(df):
    g = df.groupby(["District", "Year", "Month"]).agg(
        Rain_mm=(RAIN, "sum"), Days=(RAIN, "size")).reset_index()
    g["Days_In_Month"] = pd.to_datetime(dict(year=g["Year"], month=g["Month"], day=1)).dt.days_in_month
    g["Complete"] = g["Days"] == g["Days_In_Month"]
    g["Month_Name"] = g["Month"].map(lambda m: MONTH_NAMES[m - 1])
    g["Period"] = pd.to_datetime(dict(year=g["Year"], month=g["Month"], day=1))
    return g


def classify_departure(pct):
    """
    Rainfall status from departure (%) of actual from the dataset-derived normal.
    Thresholds follow the departure bands published by IMD (+/-19 %, -20 to -59 %, <= -60 %);
    labels are simplified for this project:
        >= +20 %            Excess
        -19.99 to +19.99 %  Normal
        -20  to -59.99 %    Below Normal   (IMD wording: 'Deficient')
        <= -60 %            Deficient      (IMD wording: 'Large Deficient')
    """
    p = pd.Series(pct, dtype="float64")
    out = np.select([p >= 20, p > -20, p > -60, p <= -60],
                    ["Excess", "Normal", "Below Normal", "Deficient"], default="Not Assessed")
    return pd.Series(out, index=p.index)


def monthly_departure(monthly):
    """Departure of each month from the all-years mean of that calendar month (complete months only)."""
    comp = monthly[monthly["Complete"]]
    normal = comp.groupby(["District", "Month"])["Rain_mm"].mean().rename("Normal_mm").reset_index()
    m = monthly.merge(normal, on=["District", "Month"], how="left")
    m["Departure_pct"] = np.where((m["Normal_mm"] > 0) & m["Complete"],
                                  (m["Rain_mm"] - m["Normal_mm"]) / m["Normal_mm"] * 100, np.nan)
    m["Status"] = classify_departure(m["Departure_pct"]).values
    return m


def monsoon_table(df, watch=DRY_SPELL_WATCH_DAYS, severe=DRY_SPELL_SEVERE_DAYS):
    """Per district-year monsoon (Jun-Sep) summary, departure, status and rule-based risk indicator."""
    mon = df[df["Month"].isin(MONSOON_MONTHS)]
    rows = []
    for (dist, yr), g in mon.groupby(["District", "Year"]):
        g = g.sort_values("Date")
        rows.append({"District": dist, "Year": yr, "Monsoon_mm": g[RAIN].sum(),
                     "Rainy_Days": int(g["Rainy_Day"].sum()),
                     "Longest_Dry_Spell_days": longest_run(~g["Rainy_Day"]),
                     "Max_Daily_mm": g[RAIN].max()})
    t = pd.DataFrame(rows)
    t["Normal_mm"] = t.groupby("District")["Monsoon_mm"].transform("mean")
    t["Departure_pct"] = (t["Monsoon_mm"] - t["Normal_mm"]) / t["Normal_mm"] * 100
    t["Status"] = classify_departure(t["Departure_pct"]).values
    return apply_risk_rules(t, watch, severe)


def apply_risk_rules(t, watch=DRY_SPELL_WATCH_DAYS, severe=DRY_SPELL_SEVERE_DAYS):
    """
    Transparent rule-based risk INDICATOR (not a forecast, not an official drought declaration).
        Rainfall points : Excess/Normal 0, Below Normal 1, Deficient 2
        Dry-spell points: longest dry spell >= watch days 1, >= severe days 2
        Total 0 -> Low, 1-2 -> Moderate, >= 3 -> High
    """
    t = t.copy()
    rp = t["Status"].map({"Excess": 0, "Normal": 0, "Below Normal": 1, "Deficient": 2}).fillna(0)
    dp = np.select([t["Longest_Dry_Spell_days"] >= severe, t["Longest_Dry_Spell_days"] >= watch], [2, 1], default=0)
    t["Risk_Points"] = rp.values + dp
    t["Risk_Indicator"] = np.select([t["Risk_Points"] >= 3, t["Risk_Points"] >= 1], ["High", "Moderate"], default="Low")
    return t


def district_profile(df):
    """One-row-per-district summary used for comparison."""
    ann = annual_table(df)
    ann = ann[ann["Complete_Year"]]
    mon = monsoon_table(df)
    p = df.groupby("District").agg(Mean_Daily_mm=(RAIN, "mean"), Max_Daily_mm=(RAIN, "max"),
                                   Rainy_Day_pct=("Rainy_Day", "mean")).reset_index()
    p["Rainy_Day_pct"] *= 100
    p = p.merge(ann.groupby("District")["Total_mm"].mean().rename("Mean_Annual_mm").reset_index(), on="District")
    p = p.merge(mon.groupby("District").agg(Mean_Monsoon_mm=("Monsoon_mm", "mean"),
                                            Monsoon_CV_pct=("Monsoon_mm", lambda s: s.std() / s.mean() * 100)).reset_index(), on="District")
    p["Monsoon_Share_pct"] = p["Mean_Monsoon_mm"] / p["Mean_Annual_mm"] * 100
    return p.round(2)


def rolling_total(df, district, window=30):
    d = df[df["District"] == district].sort_values("Date")
    return d.assign(Rolling_mm=d[RAIN].rolling(window, min_periods=window).sum())


def sel(df, districts):
    """Filter a dataframe to a list of districts."""
    return df[df["District"].isin(districts)]
