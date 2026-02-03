from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd


VF_BRANDS = {
    "vans",
    "the_north_face",
    "dickies",
    "supreme",
    "timberland",
}


def main() -> None:
    input_path = Path("data/processed/panel_features_final.csv")
    output_path = Path("outputs/processed/panel_features.csv")

    df = pd.read_csv(input_path)

    # Basic validation and ordering
    df["date_month"] = pd.to_datetime(df["date_month"], format="%Y-%m")
    df["month"] = df["date_month"].dt.month
    df = df.sort_values(["brand", "date_month"]).reset_index(drop=True)

    # QC: uniqueness and brand set
    max_group_size = df.groupby(["date_month", "brand"]).size().max()
    if max_group_size != 1:
        raise ValueError("Expected unique (date_month, brand) rows in input data.")

    brands = set(df["brand"].unique().tolist())
    if brands != VF_BRANDS:
        raise ValueError(f"Brand set mismatch. Expected {sorted(VF_BRANDS)}; got {sorted(brands)}")

    # QC: macro constant within month
    if (df.groupby("date_month")["cons_disc_yoy"].nunique(dropna=False) != 1).any():
        raise ValueError("cons_disc_yoy varies within the same date_month.")
    if (df.groupby("date_month")["inflation_yoy"].nunique(dropna=False) != 1).any():
        raise ValueError("inflation_yoy varies within the same date_month.")

    # QC: search_index bounds
    if ((df["search_index"] < -1e-6) | (df["search_index"] > 100 + 1e-6)).any():
        raise ValueError("search_index outside expected [0, 100] bounds.")

    # Feature engineering
    df["real_cons_growth"] = df["cons_disc_yoy"] - df["inflation_yoy"]

    df["search_yoy"] = df.groupby("brand")["search_index"].pct_change(12)
    df["search_mom_1m"] = df.groupby("brand")["search_index"].diff(1)
    df["search_mom_3m"] = df.groupby("brand")["search_index"].diff(3)
    df["search_accel"] = df.groupby("brand")["search_mom_1m"].diff(1)

    df["search_vol_3m"] = (
        df.groupby("brand")["search_index"]
        .rolling(window=3, min_periods=3)
        .std()
        .reset_index(level=0, drop=True)
    )
    df["search_vol_6m"] = (
        df.groupby("brand")["search_index"]
        .rolling(window=6, min_periods=6)
        .std()
        .reset_index(level=0, drop=True)
    )

    total_search = df.groupby("date_month")["search_index"].transform("sum")
    df["search_share"] = df["search_index"] / total_search
    df["search_share_mom"] = df.groupby("brand")["search_share"].diff(1)
    df["search_share_yoy"] = df.groupby("brand")["search_share"].diff(12)

    df["excess_search_yoy"] = df["search_yoy"] - df["cons_disc_yoy"]

    # Drop rows with lag/rolling NaNs
    feature_cols = [
        "search_yoy",
        "search_mom_1m",
        "search_mom_3m",
        "search_accel",
        "search_vol_3m",
        "search_vol_6m",
        "search_share",
        "search_share_mom",
        "search_share_yoy",
        "excess_search_yoy",
    ]
    df = df.dropna(subset=feature_cols).reset_index(drop=True)

    # Stable output schema
    df["date_month"] = df["date_month"].dt.strftime("%Y-%m")
    ordered_cols = [
        "date_month",
        "month",
        "brand",
        "search_index",
        "cons_disc_yoy",
        "inflation_yoy",
        "real_cons_growth",
        "search_yoy",
        "search_mom_1m",
        "search_mom_3m",
        "search_accel",
        "search_vol_3m",
        "search_vol_6m",
        "search_share",
        "search_share_mom",
        "search_share_yoy",
        "excess_search_yoy",
    ]
    df = df[ordered_cols]

    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)


if __name__ == "__main__":
    main()
