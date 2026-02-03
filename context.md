# Context: Brand Demand ML Template

--------------------------------
Purpose
--------------------------------
- Model brand demand dynamics using Google Trends.
- Focus on relative demand, momentum, volatility, and inflection.
- Explicitly exclude financial performance modeling.

--------------------------------
Brands
--------------------------------
- Timberland
- Vans
- The North Face
- Supreme
- Dickies

--------------------------------
Data Sources
--------------------------------
- Google Trends (Topics, single comparison panel)
- Bloomberg macro data (consumer discretionary, CPI)

--------------------------------
Targets (y)
--------------------------------
- search_yoy: YoY % change in monthly Google Trends search index

--------------------------------
Features (X)
--------------------------------
Brand search dynamics:
- search_index
- search_mom_1m
- search_mom_3m
- search_accel
- search_vol_3m
- search_vol_6m

Relative demand:
- search_share
- search_share_yoy
- search_share_mom

Macro controls:
- cons_disc_yoy
- inflation_yoy
- real_cons_growth = cons_disc_yoy - inflation_yoy

Seasonality:
- month integer OR Fourier terms (sin_12, cos_12)

--------------------------------
Dataset Schema
--------------------------------
- Panel structure: one row per (date_month, brand)
- date_month: YYYY-MM
- brand ∈ {nike, vans, the_north_face}
- Required raw columns:
  - date_month
  - brand
  - search_index
  - cons_disc_yoy
  - inflation_yoy
- Derived columns:
  - search_yoy
  - momentum, volatility, share features
- Notes:
  - Google Trends data must come from a single query panel
  - Weekly data aggregated to monthly using mean

--------------------------------
File / Folder Contract
--------------------------------
/data/raw/
- google_trends.csv        (date, brand, search_index)
- macro.csv                (date, cons_disc_yoy, inflation_yoy)

/data/processed/
- panel_monthly.parquet    (model-ready panel)

/src/
- config.py
- io.py
- features.py
- build_panel.py
- train.py

--------------------------------
Modeling Plan
--------------------------------
- Merge Google Trends + macro data on date_month
- Engineer all features using backward-looking windows only
- Create YoY target using 12-month lag
- Baseline model:
  - Panel Ridge / Lasso
- Non-linear model:
  - Gradient Boosting (if already available)
- No model training executed yet

--------------------------------
Validation Plan
--------------------------------
- Time-series split only
- Metrics:
  - MAE
  - RMSE
  - Directional accuracy (YoY sign)
- Explicit leakage checks on all rolling features

--------------------------------
Open Items
--------------------------------
- Confirm Google Trends topic names and geography
- Confirm Bloomberg macro series identifiers
- Decide on seasonality encoding (month vs Fourier)
