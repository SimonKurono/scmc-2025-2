import pandas as pd

# -----------------------
# Load data
# -----------------------

trends = pd.read_csv("context/final/google_trends.csv")
cons = pd.read_csv("context/final/consumer_spending.csv")
cpi = pd.read_csv("context/final/cpi.csv")

# -----------------------
# Standardize columns
# -----------------------

# Ensure consistent column names
trends.columns = trends.columns.str.lower()
cons.columns = cons.columns.str.lower()
cpi.columns = cpi.columns.str.lower()

# Ensure date is string YYYY-MM everywhere
for df in [trends, cons, cpi]:
    df["date"] = df["date"].astype(str)

# -----------------------
# Merge macro controls
# -----------------------

macro = (
    cons.merge(
        cpi,
        on="date",
        how="inner",   # inner is correct: only keep months where both exist
    )
)

# -----------------------
# Merge with brand panel
# -----------------------

panel = (
    trends.merge(
        macro,
        on="date",
        how="inner",   # keep months where macro + trends both exist
    )
    .sort_values(["date", "brand"])
    .reset_index(drop=True)
)

# -----------------------
# Optional: sanity checks
# -----------------------

print(panel.head(10))
print(panel.tail(10))

print("\nRows:", len(panel))
print("Brands:", panel["brand"].unique())
print("Months:", panel["date"].nunique())

# -----------------------
# Save final dataset
# -----------------------

panel.to_csv("context/final/panel_monthly.csv", index=False)
