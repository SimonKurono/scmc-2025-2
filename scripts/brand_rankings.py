from __future__ import annotations

from pathlib import Path

import pandas as pd


def main() -> None:
    input_path = Path("outputs/processed/panel_features.csv")
    output_path = Path("outputs/processed/brand_rankings.csv")
    snapshot_path = Path("data/processed/latest_month_snapshot.csv")

    df = pd.read_csv(input_path)
    df["date_month"] = pd.to_datetime(df["date_month"], format="%Y-%m")

    unique_months = sorted(df["date_month"].unique().tolist())
    if len(unique_months) < 12:
        raise ValueError("Need at least 12 months of data for rankings.")

    last_12_months = unique_months[-12:]
    last_month = last_12_months[-1]
    first_month = last_12_months[0]

    recent = df[df["date_month"].isin(last_12_months)].copy()

    # Latest snapshot
    latest_snapshot = (
        recent[recent["date_month"] == last_month]
        .loc[
            :,
            [
                "date_month",
                "brand",
                "search_index",
                "search_yoy",
                "search_share",
                "search_share_yoy",
                "excess_search_yoy",
                "search_vol_6m",
            ],
        ]
        .sort_values(["brand"])
        .reset_index(drop=True)
    )
    latest_snapshot["date_month"] = latest_snapshot["date_month"].dt.strftime("%Y-%m")

    # Brand-level metrics over last 12 months
    base = recent.groupby("brand", as_index=False).agg(
        mean_search_yoy_12m=("search_yoy", "mean"),
        mean_search_share=("search_share", "mean"),
        mean_excess_search_yoy_12m=("excess_search_yoy", "mean"),
        mean_search_vol_6m_12m=("search_vol_6m", "mean"),
        momentum_score=("search_mom_3m", "mean"),
    )

    # Delta in search share from first to last month in the 12m window
    share_first = (
        recent[recent["date_month"] == first_month][["brand", "search_share"]]
        .rename(columns={"search_share": "share_first"})
        .reset_index(drop=True)
    )
    share_last = (
        recent[recent["date_month"] == last_month][["brand", "search_share"]]
        .rename(columns={"search_share": "share_last"})
        .reset_index(drop=True)
    )

    share_delta = share_first.merge(share_last, on="brand", how="inner")
    share_delta["delta_search_share_12m"] = share_delta["share_last"] - share_delta["share_first"]
    share_delta = share_delta[["brand", "delta_search_share_12m"]]

    rankings = base.merge(share_delta, on="brand", how="inner")

    # Composite score (documented for transparency)
    rankings["score"] = (
        0.35 * rankings["mean_search_yoy_12m"]
        + 0.25 * rankings["delta_search_share_12m"]
        + 0.20 * rankings["mean_excess_search_yoy_12m"]
        - 0.20 * rankings["mean_search_vol_6m_12m"]
    )

    rankings = rankings.sort_values("score", ascending=False).reset_index(drop=True)
    rankings["rank"] = rankings.index + 1

    ordered_cols = [
        "rank",
        "brand",
        "score",
        "mean_search_yoy_12m",
        "mean_search_share",
        "delta_search_share_12m",
        "mean_excess_search_yoy_12m",
        "mean_search_vol_6m_12m",
        "momentum_score",
    ]
    rankings = rankings[ordered_cols]

    output_path.parent.mkdir(parents=True, exist_ok=True)
    rankings.to_csv(output_path, index=False)
    latest_snapshot.to_csv(snapshot_path, index=False)


if __name__ == "__main__":
    main()
