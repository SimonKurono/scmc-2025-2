"""
Build model-ready panel from raw Google Trends + macro CSVs.
No execution in global scope; call build_panel() from CLI or notebook later.
"""


def build_panel(google_trends_path, macro_path, output_path):
    """
    Merge Google Trends and macro on date_month; engineer features; write panel.

    Outline:
    1. Load Google Trends via io.load_google_trends(google_trends_path).
    2. Load macro via io.load_macro(macro_path).
    3. Normalize date to date_month (YYYY-MM) for both.
    4. If Trends is weekly, aggregate to monthly using features.to_monthly (mean).
    5. Merge Trends and macro on date_month.
    6. Compute derived features using features.py:
       - search_yoy (target): yoy_growth(search_index, 12)
       - search_mom_1m, search_mom_3m: momentum
       - search_accel: acceleration
       - search_vol_3m, search_vol_6m: rolling_vol
       - search_share, search_share_yoy, search_share_mom: compute_search_share + growth
       - real_cons_growth = cons_disc_yoy - inflation_yoy
    7. add_seasonality(df, date_col).
    8. Write panel to output_path (e.g. parquet). Ensure backward-looking only; no leakage.

    Parameters
    ----------
    google_trends_path : str
        Path to data/raw/google_trends.csv
    macro_path : str
        Path to data/raw/macro.csv
    output_path : str
        Path to data/processed/panel_monthly.parquet
    """
    pass  # TODO: implement steps above
