# Methodology

## 1. Data source and structure
* File: `datasets/original_dataset.csv` - IMD gridded daily rainfall, value at the 0.25-degree grid cell nearest to each district headquarters.
* Columns: Date, State, District, Rainfall_mm_per_day, Grid_Latitude, Grid_Longitude, Extraction_Method.
* 19,940 rows = 5 districts x 3,988 days (2006-01-31 to 2016-12-31). One grid cell per district.

| District | Grid latitude (N) | Grid longitude (E) |
|---|---|---|
| Pune | 18.50 | 73.75 |
| Nashik | 20.00 | 73.75 |
| Nagpur | 21.25 | 79.00 |
| Satara | 17.75 | 74.00 |
| Solapur | 17.75 | 76.00 |

## 2. Quality checks (results on the uploaded file)
| Check | Result |
|---|---|
| Missing values (any column) | 0 |
| Exact duplicate rows / duplicate (Date, District) | 0 / 0 |
| Unparseable dates | 0 |
| Negative rainfall | 0 |
| Missing calendar days between first and last date | 0 |
| States / districts present | Maharashtra only / the five required districts only |
| Rows removed by filtering | 0 |

Observation: the record begins on 31 January 2006, so 1-30 January 2006 is absent. 2006 is therefore flagged as an incomplete year and January 2006 as an incomplete month; monsoon seasons are unaffected.

## 3. Cleaning rules (implemented in `clean_raw` in `dashboard/utils.py`)
1. Trim spaces and normalise case of State and District; map `NASIK` -> `Nashik`.
2. Keep Maharashtra and the five districts only.
3. Parse dates (ISO first, then day-first fallback).
4. Convert rainfall to numeric. Negative values would be set to missing and reported (none occurred). Missing values are never filled.
5. Drop exact duplicates; for repeated (Date, District) keys keep the first and report.
6. Sort and save to `datasets/cleaned_maharashtra_rainfall.csv`.

The notebook proves that every cleaned rainfall value equals the original. Result: 19,940 records, 2006-01-31 to 2016-12-31.

## 4. Derived variables
* **Season (IMD):** Winter Jan-Feb, Pre-monsoon Mar-May, Monsoon Jun-Sep, Post-monsoon Oct-Dec.
* **Rainy day:** rainfall >= 2.5 mm.
* **Daily intensity class (IMD):** No rain < 0.1; Very light 0.1-2.4; Light 2.5-15.5; Moderate 15.6-64.4; Heavy 64.5-115.5; Very heavy 115.6-204.4; Extremely heavy >= 204.5 mm.

## 5. Rainfall departure
The dataset has no normal or departure column, so:

* **Normal** = mean of the same period over 2006-2016 for the same district (calendar-month mean from complete months; monsoon mean from the 11 seasons).
* **Departure (%)** = (Actual - Normal) / Normal x 100, computed for months and for the monsoon, not for single days.

This is **not** the official IMD normal (based on a much longer record). With 11 years it is strongly influenced by a few very wet years (e.g. Pune 2006 and 2009).

## 6. Status classification
Departure bands follow IMD's published thresholds (verify against the IMD document you cite); labels are simplified for this project.

| Departure | Project label | IMD wording for the band |
|---|---|---|
| >= +20 % | Excess | Excess |
| -19.99 to +19.99 % | Normal | Normal |
| -20 to -59.99 % | Below Normal | Deficient |
| <= -60 % | Deficient | Large Deficient |

## 7. Low-rainfall identification
* Monsoon months with status Below Normal or Deficient are listed (most severe first).
* **Dry spell** = consecutive days with < 2.5 mm; the longest spell inside Jun-Sep is recorded per district-year.

## 8. Rule-based risk indicator
Points = rainfall points (Below Normal 1, Deficient 2) + dry-spell points (>= 15 days 1, >= 25 days 2). Total 0 -> Low, 1-2 -> Moderate, >= 3 -> High. The dry-spell thresholds can be changed in the dashboard.

It describes **observed** conditions. It is **not** a forecast and **not** an official drought declaration; the thresholds are project choices and have not been validated.

## 9. Machine-learning feasibility
| Task | Verdict | Reason |
|---|---|---|
| Rainfall forecasting | Not reliable | 11 seasons per district, rainfall-only predictors, no stationarity check possible |
| Drought classification (supervised) | Not possible | No drought/crop-loss labels in the data |
| Rainfall classification | Done as rules | IMD intensity classes and departure bands are deterministic definitions, not learned |

No model was trained; no accuracy is reported. Reliable drought prediction would need decades of data, official labels and additional predictors (soil moisture, temperature, climate indices, yields).

## 10. Tools
Python, pandas, NumPy, Matplotlib, Seaborn (notebook charts), Plotly (dashboard charts), Streamlit (dashboard).
