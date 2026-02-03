from __future__ import annotations

import os
from pathlib import Path

import pandas as pd


def _normalize_brand(series: pd.Series) -> pd.Series:
    return (
        series.astype(str)
        .str.strip()
        .str.lower()
        .str.replace(r"[ -]+", "_", regex=True)
    )


def main() -> None:
    input_path = Path("context/final/panel_monthly.csv")
    output_dir = Path("data/processed")
    output_path = output_dir / "panel_monthly_clean.csv"

    df = pd.read_csv(input_path)

    df = df.rename(
        columns={
            "date": "date_month",
            "bsmcsclotmyoy index": "cons_disc_yoy",
            "cpi yoy index": "inflation_yoy",
        }
    )

    df["brand"] = _normalize_brand(df["brand"])

    grouped = (
        df.groupby(["date_month", "brand"], as_index=False)
        .agg(
            search_index=("search_index", "mean"),
            cons_disc_yoy=("cons_disc_yoy", "first"),
            inflation_yoy=("inflation_yoy", "first"),
        )
        .sort_values(["date_month", "brand"])
        .reset_index(drop=True)
    )

    # QC checks
    max_group_size = grouped.groupby(["date_month", "brand"]).size().max()
    if max_group_size != 1:
        raise ValueError("Expected unique (date_month, brand) after aggregation.")

    if grouped[["date_month", "brand", "search_index"]].isna().any().any():
        raise ValueError("Missing values found in date_month, brand, or search_index.")

    if (grouped.groupby("date_month")["cons_disc_yoy"].nunique(dropna=False) != 1).any():
        raise ValueError("cons_disc_yoy varies within the same date_month.")

    if (grouped.groupby("date_month")["inflation_yoy"].nunique(dropna=False) != 1).any():
        raise ValueError("inflation_yoy varies within the same date_month.")

    output_dir.mkdir(parents=True, exist_ok=True)
    grouped.to_csv(output_path, index=False)

    # Summary
    months = grouped["date_month"].nunique()
    brands = sorted(grouped["brand"].unique().tolist())
    total_rows = len(grouped)
    min_date = grouped["date_month"].min()
    max_date = grouped["date_month"].max()

    print(f"Months: {months}")
    print(f"Brands: {brands}")
    print(f"Total rows: {total_rows}")
    print(f"Min date_month: {min_date}")
    print(f"Max date_month: {max_date}")


if __name__ == "__main__":
    main()
