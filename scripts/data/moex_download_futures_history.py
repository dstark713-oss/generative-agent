"""Download daily MOEX futures candles and align them with delayed historical OI."""
from __future__ import annotations

import argparse
import json
from datetime import date
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

try:
    from moex_http import request_json
except ImportError:
    from scripts.data.moex_http import request_json

CANDLES_BASE = "https://iss.moex.com/iss/engines/futures/markets/forts/securities"
HISTORY_BASE = "https://iss.moex.com/iss/history/engines/futures/markets/forts/securities"
ROOT = Path(__file__).resolve().parents[2]
SECIDS = ("IMOEXF", "CNYRUBF", "GLDRUBF", "RGBIF")
OUTPUT_COLUMNS = ("TRADEDATE", "SECID", "OPEN", "HIGH", "LOW", "CLOSE", "VOLUME", "OPENPOSITION")


def _table_rows(payload: dict[str, Any], block_name: str) -> list[dict[str, Any]]:
    block = payload.get(block_name)
    if not isinstance(block, dict):
        raise ValueError(f"MOEX response has no {block_name} block")
    columns, data = block.get("columns"), block.get("data")
    if not isinstance(columns, list) or not isinstance(data, list):
        raise ValueError(f"Invalid {block_name} columns/data")
    rows = []
    for values in data:
        if not isinstance(values, list) or len(values) != len(columns):
            raise ValueError(f"{block_name} row length does not match columns")
        rows.append(dict(zip(columns, values)))
    return rows


def _paginate(
    url: str, params: dict[str, Any], block_name: str, page_size: int, delay: float
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    rows: list[dict[str, Any]] = []
    pages: list[dict[str, Any]] = []
    offset = 0
    while True:
        request_params = {**params, "start": offset, "limit": page_size, "iss.meta": "off"}
        payload = request_json(url, request_params, delay=delay)
        batch = _table_rows(payload, block_name)
        pages.append({"offset": offset, "rows": len(batch)})
        rows.extend(batch)
        if not batch or len(batch) < page_size:
            break
        offset += len(batch)
    return rows, pages


def fetch_candles(
    secid: str, start: str, till: str, page_size: int, delay: float
) -> tuple[pd.DataFrame, list[dict[str, Any]]]:
    """Fetch daily OHLCV from the public candles endpoint."""
    url = f"{CANDLES_BASE}/{secid}/candles.json"
    rows, pages = _paginate(
        url,
        {"from": start, "till": till, "interval": 24, "iss.only": "candles"},
        "candles",
        page_size,
        delay,
    )
    frame = pd.DataFrame(rows)
    required = ("begin", "open", "high", "low", "close", "volume")
    missing = [column for column in required if column not in frame.columns]
    if missing:
        raise ValueError(f"{secid}: candles endpoint missing {missing}; available={list(frame.columns)}")
    if frame.empty:
        raise RuntimeError(f"{secid}: empty candles response")
    frame["TRADEDATE"] = pd.to_datetime(frame["begin"], errors="raise").dt.normalize()
    frame["SECID"] = secid
    rename = {"open": "OPEN", "high": "HIGH", "low": "LOW", "close": "CLOSE", "volume": "VOLUME"}
    frame = frame.rename(columns=rename)
    for column in ("OPEN", "HIGH", "LOW", "CLOSE", "VOLUME"):
        frame[column] = pd.to_numeric(frame[column], errors="coerce")
    if frame["TRADEDATE"].duplicated().any():
        raise ValueError(f"{secid}: duplicate candle dates; refusing silent deduplication")
    valid = (
        frame["TRADEDATE"].notna()
        & frame[["OPEN", "HIGH", "LOW", "CLOSE"]].notna().all(axis=1)
        & np.isfinite(frame[["OPEN", "HIGH", "LOW", "CLOSE"]]).all(axis=1)
        & (frame[["OPEN", "HIGH", "LOW", "CLOSE"]] > 0).all(axis=1)
        & (frame["HIGH"] >= frame[["OPEN", "CLOSE"]].max(axis=1))
        & (frame["LOW"] <= frame[["OPEN", "CLOSE"]].min(axis=1))
        & (frame["HIGH"] >= frame["LOW"])
        & frame["VOLUME"].notna() & np.isfinite(frame["VOLUME"]) & (frame["VOLUME"] >= 0)
    )
    if not valid.all():
        bad = frame.loc[~valid, "TRADEDATE"].astype(str).tolist()[:20]
        raise ValueError(f"{secid}: invalid candle observations on {bad}")
    return frame.sort_values("TRADEDATE").reset_index(drop=True), pages


def fetch_open_interest(
    secid: str, start: str, till: str, page_size: int, delay: float
) -> tuple[pd.DataFrame, list[dict[str, Any]]]:
    """Fetch daily OPENPOSITION only; MOEX candles do not publish OI."""
    url = f"{HISTORY_BASE}/{secid}.json"
    rows, pages = _paginate(
        url,
        {
            "from": start, "till": till,
            "iss.only": "history,history.cursor",
            "history.columns": "TRADEDATE,SECID,OPENPOSITION",
        },
        "history",
        page_size,
        delay,
    )
    frame = pd.DataFrame(rows)
    required = ("TRADEDATE", "SECID", "OPENPOSITION")
    missing = [column for column in required if column not in frame.columns]
    if missing:
        raise ValueError(f"{secid}: history endpoint missing OI fields {missing}")
    if frame.empty:
        raise RuntimeError(f"{secid}: empty OI history response")
    frame["TRADEDATE"] = pd.to_datetime(frame["TRADEDATE"], errors="raise").dt.normalize()
    if frame["TRADEDATE"].duplicated().any():
        raise ValueError(f"{secid}: duplicate OI dates; refusing silent deduplication")
    if set(frame["SECID"].dropna().astype(str)) != {secid}:
        raise ValueError(f"{secid}: OI response contains unexpected SECID values")
    frame["OPENPOSITION"] = pd.to_numeric(frame["OPENPOSITION"], errors="coerce")
    valid = frame["OPENPOSITION"].notna() & np.isfinite(frame["OPENPOSITION"]) & (frame["OPENPOSITION"] >= 0)
    if not valid.all():
        bad = frame.loc[~valid, "TRADEDATE"].astype(str).tolist()[:20]
        raise ValueError(f"{secid}: invalid OI observations on {bad}")
    return frame[["TRADEDATE", "SECID", "OPENPOSITION"]].sort_values("TRADEDATE").reset_index(drop=True), pages


def fetch_security(
    secid: str, start: str, till: str, page_size: int, delay: float
) -> tuple[pd.DataFrame, dict[str, Any]]:
    candles, candle_pages = fetch_candles(secid, start, till, page_size, delay)
    oi, oi_pages = fetch_open_interest(secid, start, till, page_size, delay)
    candle_end = candles["TRADEDATE"].max()
    oi_end = oi["TRADEDATE"].max()
    merged = candles.merge(oi, on=["TRADEDATE", "SECID"], how="inner", validate="one_to_one")
    if merged.empty:
        raise RuntimeError(f"{secid}: no overlapping candle/OI dates")
    merged = merged[list(OUTPUT_COLUMNS)].sort_values("TRADEDATE").reset_index(drop=True)
    metadata = {
        "secid": secid,
        "price_volume_source": "MOEX ISS candles",
        "price_volume_endpoint": f"{CANDLES_BASE}/{secid}/candles.json",
        "price_volume_date_end": str(candle_end.date()),
        "open_interest_source": "MOEX ISS history",
        "open_interest_endpoint": f"{HISTORY_BASE}/{secid}.json",
        "open_interest_date_end": str(oi_end.date()),
        "aligned_date_end": str(merged["TRADEDATE"].max().date()),
        "rows": len(merged),
        "candle_pages": candle_pages,
        "open_interest_pages": oi_pages,
    }
    return merged, metadata


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--from", dest="start", required=True, help="YYYY-MM-DD")
    parser.add_argument("--till", default=date.today().isoformat(), help="YYYY-MM-DD")
    parser.add_argument("--page-size", type=int, default=100)
    parser.add_argument("--delay", type=float, default=0.35)
    parser.add_argument("--secids", nargs="+", choices=SECIDS, default=list(SECIDS))
    args = parser.parse_args()
    date.fromisoformat(args.start)
    date.fromisoformat(args.till)
    if args.start > args.till or not 1 <= args.page_size <= 1000 or args.delay < 0:
        parser.error("Invalid date range, page size or delay")

    raw_root = ROOT / "data/raw/moex_iss/futures_history"
    out_root = ROOT / "data/interim/futures"
    raw_root.mkdir(parents=True, exist_ok=True)
    out_root.mkdir(parents=True, exist_ok=True)
    results, failures = [], []
    for secid in args.secids:
        try:
            frame, metadata = fetch_security(secid, args.start, args.till, args.page_size, args.delay)
            path = out_root / f"{secid.lower()}_daily.parquet"
            temp = path.with_name(path.stem + ".tmp.parquet")
            frame.to_parquet(temp, index=False)
            temp.replace(path)
            manifest = {
                **metadata,
                "requested_from": args.start,
                "requested_till": args.till,
                "date_start": str(frame["TRADEDATE"].min().date()),
                "date_end": str(frame["TRADEDATE"].max().date()),
                "columns": list(frame.columns),
                "retrieved_at_utc": pd.Timestamp.now(tz="UTC").isoformat(),
            }
            manifest_path = raw_root / f"{secid.lower()}_manifest.json"
            manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
            results.append(manifest)
            print(
                f"{secid}: {len(frame)} aligned rows; "
                f"candles through {manifest['price_volume_date_end']}; "
                f"OI through {manifest['open_interest_date_end']}; "
                f"common through {manifest['date_end']}"
            )
        except Exception as exc:
            failures.append({"secid": secid, "error": f"{type(exc).__name__}: {exc}"})
            print(f"{secid}: FAILED: {type(exc).__name__}: {exc}")

    summary = {
        "source": "MOEX ISS candles (OHLCV) + history (OPENPOSITION only)",
        "results": results,
        "failures": failures,
    }
    (out_root / "download_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
