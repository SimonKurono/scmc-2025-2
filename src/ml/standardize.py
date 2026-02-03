"""
Standardize SerpApi Google Trends weekly output into a model-ready MONTHLY panel.

Input (weekly, tidy):
- data/raw/google_trends_weekly.csv
  columns expected:
    date_week_start (YYYY-MM-DD)
    brand
    search_index (int)
    is_partial (bool) [optional]

Output (monthly, tidy):
- data/raw/google_trends.csv
  columns:
    date_month (YYYY-MM)
    brand (snake_case)
    search_index (float; monthly mean of weekly index)

Also writes:
- data/raw/google_trends_qc_report.json (basic QC + coverage)

Rules:
- Keep only VF-relevant brands: vans, the_north_face, dickies, supreme, timberland
- Weekly -> monthly aggregation: MEAN
- Drop partial weeks (default: True)
- Create a balanced panel (all months × all brands). Missing values remain NaN.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import pandas as pd


# ----------------------------
# Config
# ----------------------------

TARGET_BRANDS = [
    "vans",
    "the_north_face",
    "dickies",
    "supreme",
    "timberland",
]

# Optional: map any variants in the raw file to canonical brand keys
BRAND_ALIASES: Dict[str, str] = {
    "the north face": "the_north_face",
    "the_north_face": "the_north_face",
    "north face": "the_north_face",
    "tnf": "the_north_face",
    # add any variants you see in your pulls:
    # "timberland®": "timberland",
}

DEFAULT_IN_PATH = Path("outputs/raw/google_trends_weekly.csv")
DEFAULT_OUT_PATH = Path("outputs/raw/google_trends.csv")
DEFAULT_QC_PATH = Path("outputs/raw/google_trends_qc_report.json")


@dataclass(frozen=True)
class StandardizeOptions:
    drop_partial_weeks: bool = True
    start_month: Optional[str] = None  # "YYYY-MM" (optional clip)
    end_month: Optional[str] = None    # "YYYY-MM" (optional clip)


# ----------------------------
# Helpers
# ----------------------------

def _canon_brand(x: str) -> str:
    s = (x or "").strip().lower()
    s = s.replace("-", " ").replace("_", " ")
    s = " ".join(s.split())
    if s in BRAND_ALIASES:
        return BRAND_ALIASES[s]
    return s.replace(" ", "_")


def _ensure_expected_cols(df: pd.DataFrame) -> None:
    required = {"date_week_start", "brand", "search_index"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")


def _to_month_label(dt: pd.Series) -> pd.Series:
    # dt must be datetime64
    return dt.dt.to_period("M").astype(str)


def _balanced_panel(months: List[str], brands: List[str]) -> pd.DataFrame:
    idx = pd.MultiIndex.from_product([months, brands], names=["date_month", "brand"])
    return idx.to_frame(index=False)


# ----------------------------
# Core
# ----------------------------

def standardize_google_trends_weekly_to_monthly(
    in_path: Path = DEFAULT_IN_PATH,
    out_path: Path = DEFAULT_OUT_PATH,
    qc_path: Path = DEFAULT_QC_PATH,
    opts: StandardizeOptions = StandardizeOptions(),
) -> pd.DataFrame:
    df = pd.read_csv(in_path)
    _ensure_expected_cols(df)

    # Parse / clean
    df["date_week_start"] = pd.to_datetime(df["date_week_start"], utc=True, errors="coerce")
    df = df.dropna(subset=["date_week_start", "brand", "search_index"]).copy()

    df["brand"] = df["brand"].astype(str).map(_canon_brand)
    df["search_index"] = pd.to_numeric(df["search_index"], errors="coerce")
    df = df.dropna(subset=["search_index"]).copy()

    # Drop partial weeks if present + requested
    if opts.drop_partial_weeks and "is_partial" in df.columns:
        df["is_partial"] = df["is_partial"].astype(bool)
        df = df[~df["is_partial"]].copy()

    # Filter to VF brands
    target_set = set(TARGET_BRANDS)
    df = df[df["brand"].isin(target_set)].copy()

    # Month label
    df["date_month"] = _to_month_label(df["date_week_start"])

    # Optional clipping
    if opts.start_month is not None:
        df = df[df["date_month"] >= opts.start_month].copy()
    if opts.end_month is not None:
        df = df[df["date_month"] <= opts.end_month].copy()

    # Aggregate weekly -> monthly (mean)
    monthly = (
        df.groupby(["date_month", "brand"], as_index=False)["search_index"]
        .mean()
        .sort_values(["date_month", "brand"])
    )

    # Build balanced panel (all months x all brands)
    months = sorted(monthly["date_month"].unique().tolist())
    brands = TARGET_BRANDS[:]  # keep stable order
    panel = _balanced_panel(months, brands)

    final = panel.merge(monthly, on=["date_month", "brand"], how="left")

    # Write outputs
    out_path.parent.mkdir(parents=True, exist_ok=True)
    final.to_csv(out_path, index=False)

    # QC report
    coverage = (
        final.assign(has_value=final["search_index"].notna())
        .groupby("brand")["has_value"]
        .agg(total_months="count", months_with_data="sum")
        .reset_index()
    )
    qc = {
        "input_path": str(in_path),
        "output_path": str(out_path),
        "drop_partial_weeks": opts.drop_partial_weeks,
        "n_rows_input_after_filtering": int(len(df)),
        "months_in_output": len(months),
        "brands_in_output": brands,
        "missing_brands_in_output": sorted(list(target_set - set(final["brand"].unique()))),
        "coverage_by_brand": coverage.to_dict(orient="records"),
        "date_month_min": months[0] if months else None,
        "date_month_max": months[-1] if months else None,
        "note": (
            "Google Trends index is normalized within the query panel. "
            "Ensure the weekly pull used all 5 brands together in the same request."
        ),
    }
    qc_path.parent.mkdir(parents=True, exist_ok=True)
    qc_path.write_text(json.dumps(qc, indent=2), encoding="utf-8")

    return final


if __name__ == "__main__":
    # Default run: reads data/raw/google_trends_weekly.csv and writes data/raw/google_trends.csv
    standardize_google_trends_weekly_to_monthly()
