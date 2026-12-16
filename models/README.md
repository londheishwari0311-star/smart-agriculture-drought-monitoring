# Models folder

**No machine-learning model is stored here - deliberately.**

The uploaded dataset contains daily rainfall for 5 districts over 2006-2016. That gives only
**11 independent monsoon seasons per district (55 district-seasons)**, no drought or crop-loss labels
and no other predictors (temperature, soil moisture, climate indices, yields). A rainfall-prediction or
drought-classification model trained on this would not be scientifically reliable, and any accuracy figure
it produced would be misleading. So none was trained and **no accuracy is reported**.

Instead the project uses a transparent rule-based indicator, configured in `risk_rules.json` and
implemented in `dashboard/utils.py`.

What would be needed for a real model: 30+ years of data, official drought/crop-loss labels
(e.g. state drought declarations, yield statistics), and extra predictors such as soil moisture,
temperature/evapotranspiration, ENSO/IOD indices and vegetation indices.
