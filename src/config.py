"""
Single source of brands, column names, and file paths for the brand-demand pipeline.
No financials; Google Trends + Bloomberg macro only.
"""

import os

# Brands (context.md)
BRANDS = [
    "Timberland",
    "Vans",
    "The North Face",
    "Supreme",
    "Dickies",
]

# Raw column names
DATE_MONTH = "date_month"
BRAND = "brand"
SEARCH_INDEX = "search_index"
CONS_DISC_YOY = "cons_disc_yoy"
INFLATION_YOY = "inflation_yoy"

# Derived / feature column names
SEARCH_YOY = "search_yoy"
SEARCH_MOM_1M = "search_mom_1m"
SEARCH_MOM_3M = "search_mom_3m"
SEARCH_ACCEL = "search_accel"
SEARCH_VOL_3M = "search_vol_3m"
SEARCH_VOL_6M = "search_vol_6m"
SEARCH_SHARE = "search_share"
SEARCH_SHARE_YOY = "search_share_yoy"
SEARCH_SHARE_MOM = "search_share_mom"
REAL_CONS_GROWTH = "real_cons_growth"
MONTH = "month"
SIN_12 = "sin_12"
COS_12 = "cos_12"

# File path constants (relative to repo root)
REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DIR = os.path.join(REPO_ROOT, "data", "raw")
PROCESSED_DIR = os.path.join(REPO_ROOT, "data", "processed")

GOOGLE_TRENDS_PATH = os.path.join(RAW_DIR, "google_trends.csv")
MACRO_PATH = os.path.join(RAW_DIR, "macro.csv")
PANEL_MONTHLY_PATH = os.path.join(PROCESSED_DIR, "panel_monthly.parquet")
