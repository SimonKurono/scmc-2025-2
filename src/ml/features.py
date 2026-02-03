import pandas as pd
import numpy as np

# -----------------------
# Load
# -----------------------

df = pd.read_csv("data/processed/panel_monthly_clean.csv")

# Ensure ordering
df = df.sort_values(["brand", "date_month"]).reset_index(drop=True)

# -----------------------
# Date handling
# -----------------------

df["date_month"] = pd.to_datetime(df["date_month"])
df["month"] = df["date_month"].dt.month

# -----------------------
# Macro feature
# -----------------------

df["real_cons_growth"] = df["cons_disc_yoy"] - df["inflation_yoy"]

# -----------------------
# Brand-level search features
# -----------------------

# YoY growth in brand demand (TARGET)
df["search_yoy"] = (
    df.groupby("brand")["search_index"]
      .pct_change(12)
)

# Momentum
df["search_mom_1m"] = (
    df.groupby("brand")["search_index"]
      .diff(1)
)

df["search_mom_3m"] = (
    df.groupby("brand")["search_index"]
      .diff(3)
)

# Acceleration
df["search_accel"] = (
    df.groupby("brand")["search_mom_1m"]
      .diff(1)
)

# Volatility (attention instability)
df["search_vol_3m"] = (
    df.groupby("brand")["search_index"]
      .rolling(3)
      .std()
      .reset_index(level=0, drop=True)
)

df["search_vol_6m"] = (
    df.groupby("brand")["search_index"]
      .rolling(6)
      .std()
      .reset_index(level=0, drop=True)
)

# -----------------------
# Relative demand (critical for M&A logic)
# -----------------------

# Cross-brand total attention each month
df["total_search"] = (
    df.groupby("date_month")["search_index"]
      .transform("sum")
)

# Brand share of category attention
df["search_share"] = df["search_index"] / df["total_search"]

# Share dynamics
df["search_share_mom"] = (
    df.groupby("brand")["search_share"]
      .diff(1)
)

df["search_share_yoy"] = (
    df.groupby("brand")["search_share"]
      .diff(12)
)

# -----------------------
# Excess demand vs category
# -----------------------

# Brand demand minus category demand
df["excess_search_yoy"] = df["search_yoy"] - df["cons_disc_yoy"]

# -----------------------
# Cleanup
# -----------------------

df = df.drop(columns=["total_search"])

# Drop early rows with NaNs from lags
df_features = df.dropna().reset_index(drop=True)

# -----------------------
# Save
# -----------------------

df_features.to_csv("data/processed/panel_features_final.csv", index=False)

print("Feature engineering complete.")
print("Rows:", len(df_features))
print("Columns:", list(df_features.columns))
print("Brands:", df_features["brand"].unique())
