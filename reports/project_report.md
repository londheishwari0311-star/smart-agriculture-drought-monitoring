# AI-Based Smart Agriculture and Drought Risk Monitoring System for Maharashtra

**Minor Project Report - B.Sc. Data Science (Third Year, 2026-2027)**

*Student name: ______  Roll no.: ______  Guide: ______  College/University: ______*

---

## 1. Abstract
Rainfall is the main water source for agriculture in Maharashtra, and monsoon shortfalls strongly affect farming. This project analyses 11 years (2006-2016) of IMD gridded daily rainfall for five districts - Pune, Nashik, Solapur, Nagpur and Satara - and delivers an interactive Streamlit dashboard for rainfall monitoring and drought-risk indication. The data (19,940 daily records) was inspected, validated and cleaned without altering any rainfall value. Because the dataset has no normal-rainfall column, a dataset-derived normal was computed and rainfall departure (%) was used to label each monsoon as Excess, Normal, Below Normal or Deficient using IMD departure bands. A transparent rule-based risk indicator combines this status with the longest monsoon dry spell. Machine-learning forecasting was investigated and deliberately **not** implemented, because eleven seasons per district and no drought labels cannot support a reliable model. Results show large differences between districts: Pune's grid cell receives the most rain (about 1,534 mm/year) and Solapur the least (about 646 mm/year), while monsoon reliability is highest in Nagpur and lowest in Pune and Nashik.

## 2. Introduction
Agriculture in Maharashtra depends heavily on the southwest monsoon (June-September). Rain-fed areas are particularly exposed when the monsoon is weak or when long dry spells occur at critical crop stages. Monitoring rainfall against what is usual for a place is a first, practical step toward drought awareness. This project applies data-science techniques - data cleaning, exploratory analysis, classification rules and interactive visualisation - to build such a monitoring tool.

## 3. Problem Statement
Raw daily rainfall tables are difficult for non-specialists to interpret. There is a need for a simple, transparent system that shows how much rain fell, how this compares with the typical amount, and whether conditions were low enough to warrant attention - without overstating what the data can prove.

## 4. Objectives
1. Inspect, validate and clean the rainfall dataset for five Maharashtra districts.
2. Analyse daily, monthly, seasonal and annual rainfall patterns and compare districts.
3. Derive rainfall departure and classify monsoon seasons into transparent status categories.
4. Identify low-rainfall periods and long dry spells.
5. Provide a rule-based risk indicator and clearly separate measured conditions from agricultural interpretation.
6. Build an interactive Streamlit dashboard and document the project.
7. Assess honestly whether machine learning is justified for this dataset.

## 5. Scope
**In scope:** five districts (Pune, Nashik, Solapur, Nagpur, Satara); daily rainfall 2006-2016; monitoring and rule-based indication.
**Out of scope:** rainfall or crop-yield forecasting, other weather variables, soil or irrigation data, official drought declaration, other districts or states.

## 6. Background Overview
* **Rainfall departure:** the India Meteorological Department (IMD) describes rainfall relative to a long-period normal using percentage-departure categories (roughly Normal within +/-19 %, Deficient from -20 % to -59 %, Large Deficient at -60 % or below, Excess at +20 % or more). This project uses these thresholds with simplified labels. *(Please verify and cite the exact IMD document used by your institution.)*
* **Rainy day / intensity classes:** IMD conventions treat a day with 2.5 mm or more as a rainy day and define daily intensity classes from "very light" to "extremely heavy".
* **Dry spell:** a run of consecutive days without significant rain; long spells during the monsoon can stress crops even when the seasonal total looks acceptable.
* **Gridded rainfall:** IMD gridded products interpolate station observations on a regular grid (here 0.25 degree). A grid-cell value is an estimate for the cell, not a station measurement.

## 7. Dataset Description
| Item | Value |
|---|---|
| File | IMD_Historical_Rainfall_5_Districts_2006_2016.csv (stored as `datasets/original_dataset.csv`) |
| Records | 19,940 (5 districts x 3,988 days) |
| Period | 31 Jan 2006 - 31 Dec 2016 |
| Columns | Date, State, District, Rainfall_mm_per_day, Grid_Latitude, Grid_Longitude, Extraction_Method |
| Extraction | Nearest 0.25-degree IMD grid cell to the district headquarters |
| Not available | Normal rainfall, departure, category, any other weather/crop variable |

Basic statistics (cleaned data): mean daily rainfall 2.95 mm across all records; about 71 % of records have exactly zero rainfall; the highest single value is 250.4 mm (Nashik, 11 August 2008).

## 8. Methodology
Summarised here; details in `reports/methodology.md`. Steps: inspection -> quality checks -> cleaning -> feature derivation -> district analysis -> departure and classification -> dry-spell analysis -> rule-based risk indicator -> dashboard.

## 9. System Architecture
```
original_dataset.csv
        |
        v
 utils.clean_raw  -->  cleaned_maharashtra_rainfall.csv
        |
        v
 utils.add_features / monthly_table / monsoon_table / classify_departure / apply_risk_rules
        |                                   |
        v                                   v
 Notebook (Matplotlib, Seaborn)      Streamlit dashboard (app.py + charts.py, Plotly)
        |                                   |
 visualizations/*.png               interactive pages, CSV download
```
One shared module (`utils.py`) is used by both the notebook and the dashboard, so both always apply identical rules.

## 10. Data Preprocessing
The file was already limited to Maharashtra and the five districts, with correct spelling. The pipeline nevertheless standardises case/spaces, maps `NASIK` to `Nashik`, parses dates, checks numeric type, duplicates and missing values. Findings: **0** missing values, **0** duplicates, **0** invalid dates, **0** negative values, **0** missing calendar days. A programmatic check confirmed all rainfall values are identical before and after cleaning. The only data limitation found is that the series starts on 31 January 2006. Final cleaned dataset: **19,940 records, 2006-01-31 to 2016-12-31.**

## 11. Exploratory Data Analysis
Charts are in `visualizations/` (13 PNG files) and reproduced in the notebook.

| District | Mean annual rain (mm) | Mean monsoon rain (mm) | Monsoon CV (%) | Rainy days (% of days) |
|---|---|---|---|---|
| Pune | 1,534 | 1,499 | 70 | 21.5 |
| Nagpur | 1,042 | 957 | 18 | 16.7 |
| Nashik | 996 | 906 | 64 | 16.2 |
| Satara | 847 | 744 | 48 | 16.2 |
| Solapur | 646 | 509 | 30 | 14.4 |

*(Annual means use complete years 2007-2016; CV = std/mean of yearly monsoon totals.)*

* 78-98 % of annual rain falls in June-September (Pune 98 %, Solapur 79 %).
* Intensity classes: most days are "no rain"; moderate-or-heavier days are rare, and only one day in the entire dataset reaches the "extremely heavy" class.
* Yearly monsoon totals of Pune and Satara are correlated (r = 0.71); other district pairs show weak or no correlation (n = 11, indicative only).

## 12. Implementation
* **Python modules:** `utils.py` (cleaning, features, tables, classification, risk rules), `charts.py` (Plotly figures), `app.py` (Streamlit interface).
* **Notebook:** `rainfall_data_analysis.ipynb` runs the full analysis with outputs and writes the charts and the cleaned CSV.
* **Libraries:** pandas, NumPy, Matplotlib, Seaborn, Plotly, Streamlit.
* **Run:** `run_dashboard.bat` or `streamlit run dashboard/app.py`.

## 13. Dashboard Explanation
Sidebar navigation with a district selector (single district or compare all) and a year slider.
* **Home:** title, description, five districts and grid locations, KPI cards.
* **Rainfall Monitoring:** daily / 7-day / 30-day rainfall, annual and monthly trends, averages, actual vs normal.
* **Drought Monitoring:** step-by-step explanation of the classification, KPI cards for a chosen season, departure charts, dry-spell chart, risk gauge and heatmap, table of low-rainfall months, adjustable dry-spell thresholds.
* **Data Visualization:** rainfall-category distribution, rainy-day spread, monthly spread, district comparison by metric.
* **Agriculture Insights:** measured facts, a season check, and general implications shown in separate, labelled boxes.
* **Dataset Explorer:** filter by district, date and rainfall; download the filtered CSV.
* **Methodology & Limitations.**

## 14. Results and Discussion
**Monsoon status (55 district-seasons):** Excess 14, Normal 22, Below Normal 18, Deficient 1. Across 220 monsoon district-months: Excess 63, Normal 58, Below Normal 70, Deficient 29.

| District | Excess | Normal | Below Normal | Deficient |
|---|---|---|---|---|
| Nagpur | 1 | 9 | 1 | 0 |
| Nashik | 3 | 2 | 6 | 0 |
| Pune | 4 | 1 | 5 | 1 |
| Satara | 3 | 4 | 4 | 0 |
| Solapur | 3 | 6 | 2 | 0 |

**Risk indicator (default thresholds):** Low 19, Moderate 31, High 5 of 55 district-seasons. High-risk seasons: Pune 2013, 2014, 2015 and Satara 2014, 2015. The longest monsoon dry spell was 49 days (Satara, 2015).

**Discussion.**
1. Nagpur has the most dependable monsoon (CV 18 %) and Pune/Nashik the least (CV 70 % / 64 %).
2. Averaged over the five districts, monsoon departure was strongly positive in 2006 (+44 %) and 2009 (+46 %) and strongly negative in 2014 (-33 %) and 2015 (-43 %).
3. **Caution in interpretation:** early years are wet and later years drier for Pune and Nashik, which lowers the later seasons relative to an 11-year mean. "Below Normal" here describes departure from *this record's own average*, not necessarily a declared drought. Comparing with an official 30-year normal is recommended as future work.
4. Pune's grid-cell rainfall is high compared with what is typically expected for a lowland location; this probably reflects the cell's position near the Western Ghats and shows why a grid cell should not be treated as a district average.

## 15. Limitations
* Eleven years only; the normal is dataset-derived, not the official IMD normal.
* One grid cell per district (not a district mean or station value).
* Series starts on 31 January 2006 (1-30 January 2006 missing).
* Rainfall is the only variable: no soil moisture, temperature, irrigation, crop or yield data. Agricultural statements are general reasoning, not predictions.
* Risk thresholds are project choices and not validated against official drought records.
* No machine-learning model was trained: the data cannot support reliable forecasting or supervised drought classification.
* The Streamlit/Plotly dashboard code was tested for logic and page execution in an environment without a browser; please run it on your machine and report any display issue.

## 16. Future Scope
1. Use an official 30-year (or longer) IMD normal and more years of data.
2. Add all Maharashtra districts and district-average gridded rainfall.
3. Add temperature, soil moisture, NDVI and climate indices (ENSO, IOD).
4. Obtain official drought declarations and crop-yield records to validate the indicator.
5. With enough data and labels, evaluate time-series or machine-learning models using proper temporal validation.
6. Add standard indices such as SPI and a crop-calendar view.

## 17. Conclusion
The project delivers a complete, reproducible pipeline and dashboard for rainfall monitoring in five Maharashtra districts. The data was clean and complete apart from a late start in January 2006. By deriving a transparent normal and applying IMD-based departure bands plus a dry-spell rule, the system highlights low-rainfall conditions - most notably 2014-2015 in Pune and Satara - while stating clearly what it cannot do. Choosing not to train a model on 11 seasons is a scientifically honest decision, and the report explains what data would be required for reliable drought prediction.

## 18. References
*No bibliographic references have been invented. Add the exact citations you used, for example:*
1. India Meteorological Department (IMD), Pune - gridded rainfall data product and rainfall-category definitions. *(Cite the exact dataset/version and the page or document from which you obtained the data and the departure categories.)*
2. Official documentation of the software used (accessed on the date you consult them): pandas, NumPy, Matplotlib, Seaborn, Plotly and Streamlit.
3. Any textbook or paper on drought indices or monsoon agriculture recommended by your guide.
