# scripts/pull_google_trends.py
from __future__ import annotations

import argparse
import json
import os
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Tuple

import requests


SERPAPI_ENDPOINT = "https://serpapi.com/search.json"
_DOTENV_LOADED = False

DEFAULT_QUERIES: Dict[str, str] = {
    # Replace values with Google Trends Topic IDs (e.g., "/m/....") when you have them.
    "dickies": "Dickies",
    "vans": "Vans",
    "the_north_face": "The North Face",
    "supreme": "Supreme",
    "timberland": "Timberland",
}


@dataclass(frozen=True)
class TrendsParams:
    """Parameters for SerpApi Google Trends interest-over-time requests."""
    geo: str = "US"
    date: str = "today 5-y"
    tz: int = -480  # Canada/Pacific per SerpApi docs (minutes offset)
    hl: str = "en"
    data_type: str = "TIMESERIES"
    engine: str = "google_trends"
    no_cache: bool = False


def _require_api_key() -> str:
    _load_dotenv()
    api_key = os.getenv("SERPAPI_API_KEY")
    if not api_key:
        raise RuntimeError("Missing SERPAPI_API_KEY environment variable.")
    return api_key


def _load_dotenv() -> None:
    global _DOTENV_LOADED
    if _DOTENV_LOADED:
        return
    _DOTENV_LOADED = True

    candidates = [
        Path.cwd() / ".env",
        Path(__file__).resolve().parents[2] / ".env",
    ]
    for path in candidates:
        if not path.is_file():
            continue
        for raw_line in path.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            key = key.strip()
            value = value.strip().strip("'").strip('"')
            if key:
                os.environ.setdefault(key, value)


def _build_request_params(queries: List[str], p: TrendsParams) -> Dict[str, Any]:
    if not (1 <= len(queries) <= 5):
        raise ValueError("SerpApi google_trends TIMESERIES supports 1–5 queries.")
    return {
        "engine": p.engine,
        "data_type": p.data_type,
        "q": ",".join(queries),
        "geo": p.geo,
        "date": p.date,
        "tz": str(p.tz),
        "hl": p.hl,
        "no_cache": str(p.no_cache).lower(),
        "api_key": _require_api_key(),
        "output": "json",
    }


def fetch_interest_over_time(queries: List[str], p: TrendsParams) -> Dict[str, Any]:
    """Fetch raw SerpApi JSON response for interest over time."""
    params = _build_request_params(queries, p)
    resp = requests.get(SERPAPI_ENDPOINT, params=params, timeout=30)
    resp.raise_for_status()
    data = resp.json()

    status = (data.get("search_metadata") or {}).get("status")
    if status != "Success":
        raise RuntimeError(f"SerpApi request failed. status={status} error={data.get('error')}")

    if "interest_over_time" not in data or "timeline_data" not in data["interest_over_time"]:
        raise RuntimeError("Missing interest_over_time.timeline_data in SerpApi response.")

    return data


def _timestamp_to_datestr(ts: str | int) -> str:
    """Convert unix timestamp (seconds) to YYYY-MM-DD (UTC)."""
    ts_int = int(ts)
    dt = datetime.fromtimestamp(ts_int, tz=timezone.utc)
    return dt.strftime("%Y-%m-%d")


def parse_timeline_to_rows(
    timeline_data: List[Dict[str, Any]],
    brand_by_query: Dict[str, str],
) -> List[Dict[str, Any]]:
    """
    Convert SerpApi timeline_data to tidy long rows.

    Each timeline entry contains:
      - date (range string)
      - timestamp (week start, unix seconds)
      - partial_data (optional)
      - values: list[{query, extracted_value, ...}] for each query
    """
    rows: List[Dict[str, Any]] = []
    for point in timeline_data:
        date_range_str = point.get("date", "")
        timestamp = point.get("timestamp")
        if timestamp is None:
            continue

        is_partial = bool(point.get("partial_data", False))
        week_start = _timestamp_to_datestr(timestamp)

        values = point.get("values") or []
        for v in values:
            q = v.get("query")
            if q is None:
                continue
            brand = brand_by_query.get(q, q)  # fallback to query itself
            val = v.get("extracted_value")
            if val is None:
                # Sometimes SerpApi provides "value" as string; fallback if needed
                try:
                    val = int(v.get("value"))
                except Exception:
                    continue

            rows.append(
                {
                    "date_range_str": date_range_str,
                    "timestamp": int(timestamp),
                    "date_week_start": week_start,
                    "brand": brand,
                    "query_raw": q,
                    "search_index": int(val),
                    "is_partial": is_partial,
                }
            )
    return rows


def write_csv(rows: List[Dict[str, Any]], out_path: Path) -> None:
    """Write rows to CSV with stable column order."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    cols = ["date_range_str", "timestamp", "date_week_start", "brand", "query_raw", "search_index", "is_partial"]

    # Minimal CSV writer (stdlib only)
    import csv
    with out_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k) for k in cols})


def write_run_metadata(queries: Dict[str, str], p: TrendsParams, out_path: Path) -> None:
    """Write a small JSON manifest describing the pull configuration."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "created_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "params": {
            "geo": p.geo,
            "date": p.date,
            "tz": p.tz,
            "hl": p.hl,
            "data_type": p.data_type,
            "engine": p.engine,
        },
        "queries": queries,
    }
    out_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def main() -> None:
    ap = argparse.ArgumentParser(description="Pull Google Trends interest over time via SerpApi.")
    ap.add_argument("--geo", default="US")
    ap.add_argument("--date", default="today 5-y")
    ap.add_argument("--tz", type=int, default=-480)
    ap.add_argument("--out", default="outputs/raw/google_trends_weekly.csv")
    ap.add_argument("--manifest", default="outputs/raw/google_trends_query_map.json")
    args = ap.parse_args()

    p = TrendsParams(geo=args.geo, date=args.date, tz=args.tz)

    # Use a single panel: order matters only for display; keep stable.
    brand_to_query = DEFAULT_QUERIES.copy()
    queries = list(brand_to_query.values())

    # Reverse map based on returned query strings.
    query_to_brand = {q: b for b, q in brand_to_query.items()}

    data = fetch_interest_over_time(queries=queries, p=p)
    timeline = data["interest_over_time"]["timeline_data"]
    rows = parse_timeline_to_rows(timeline_data=timeline, brand_by_query=query_to_brand)

    write_csv(rows, Path(args.out))
    write_run_metadata(queries=brand_to_query, p=p, out_path=Path(args.manifest))


if __name__ == "__main__":
    main()
