"""Download daily history for MOEX perpetual futures with price, volume and OI."""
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

BASE = "https://iss.moex.com/iss/history/engines/futures/markets/forts/securities"
ROOT = Path(__file__).resolve().parents[2]
SECIDS = ("IMOEXF", "CNYRUBF", "GLDRUBF", "RGBIF")
REQUIRED = ("TRADEDATE", "SECID", "OPEN", "HIGH", "LOW", "CLOSE", "VOLUME", "OPENPOSITION")


def _rows(payload: dict[str, Any]) -> list[dict[str, Any]]:
    block = payload.get("history")
    if not isinstance(block, dict):
        raise ValueError("MOEX response has no history block")
    columns, data = block.get("columns"), block.get("data")
    if not isinstance(columns, list) or not isinstance(data, list):
        raise ValueError("Invalid history columns/data")
    result = []
    for values in data:
        if not isinstance(values, list) or len(values) != len(columns):
            raise ValueError("History row length does not match columns")
        result.append(dict(zip(columns, values)))
    return result


def fetch_security(secid: str, start: str, till: str, page_size: int, delay: float) -> tuple[pd.DataFrame, list[dict]]:
    url = f"{BASE}/{secid}.json"
    rows: list[dict] = []
    pages: list[dict] = []
    offset = 0
    while True:
        payload = request_json(url, {
            "from": start, "till": till, "start": offset, "limit": page_size,
            "iss.meta": "off", "iss.only": "history,history.cursor",
        }, delay=delay)
        batch = _rows(payload)
        cursor = payload.get("history.cursor", {})
        cursor_rows = cursor.get("data", []) if isinstance(cursor, dict) else []
        pages.append({
            "offset": offset, "rows": len(batch),
            "cursor": cursor_rows[0] if cursor_rows else None,
        })
        rows.extend(batch)
        if not batch or len(batch) < page_size:
            break
        offset += len(batch)

    frame = pd.DataFrame(rows)
    missing = [column for column in REQUIRED if column not in frame.columns]
    if missing:
        raise ValueError(
            f"{secid}: endpoint did not return required fields {missing}; "
            f"available={list(frame.columns)}"
        )
    if not frame.empty:
        frame["TRADEDATE"] = pd.to_datetime(frame["TRADEDATE"], errors="raise")
        if frame["TRADEDATE"].duplicated().any():
            raise ValueError(f"{secid}: duplicate TRADEDATE rows; refusing silent deduplication")
        if set(frame["SECID"].dropna().astype(str)) != {secid}:
            raise ValueError(f"{secid}: response contains unexpected SECID values")
        for column in ("OPEN", "HIGH", "LOW", "CLOSE", "VOLUME", "OPENPOSITION"):
            frame[column] = pd.to_numeric(frame[column], errors="coerce")
        valid = (
            frame["TRADEDATE"].notna()
            & frame[["OPEN", "HIGH", "LOW", "CLOSE"]].notna().all(axis=1)
            & np.isfinite(frame[["OPEN", "HIGH", "LOW", "CLOSE"]]).all(axis=1)
            & (frame[["OPEN", "HIGH", "LOW", "CLOSE"]] > 0).all(axis=1)
            & (frame["HIGH"] >= frame[["OPEN", "CLOSE"]].max(axis=1))
            & (frame["LOW"] <= frame[["OPEN", "CLOSE"]].min(axis=1))
            & (frame["HIGH"] >= frame["LOW"])
            & frame["VOLUME"].notna() & np.isfinite(frame["VOLUME"]) & (frame["VOLUME"] >= 0)
            & frame["OPENPOSITION"].notna() & np.isfinite(frame["OPENPOSITION"])
            & (frame["OPENPOSITION"] >= 0)
        )
        if not valid.all():
            bad = frame.loc[~valid, "TRADEDATE"].astype(str).tolist()[:20]
            raise ValueError(f"{secid}: invalid required observations on {bad}")
        frame = frame.sort_values("TRADEDATE").reset_index(drop=True)
    return frame, pages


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
            frame, pages = fetch_security(secid, args.start, args.till, args.page_size, args.delay)
            if frame.empty:
                raise RuntimeError(f"{secid}: empty history response")
            path = out_root / f"{secid.lower()}_daily.parquet"
            temp = path.with_name(path.stem + ".tmp.parquet")
            frame.to_parquet(temp, index=False)
            temp.replace(path)
            raw_manifest = {
                "source": "MOEX ISS history",
                "endpoint": f"{BASE}/{secid}.json",
                "secid": secid, "requested_from": args.start, "requested_till": args.till,
                "rows": len(frame), "date_start": str(frame["TRADEDATE"].min().date()),
                "date_end": str(frame["TRADEDATE"].max().date()),
                "columns": list(frame.columns), "pages": pages,
                "retrieved_at_utc": pd.Timestamp.now(tz="UTC").isoformat(),
            }
            manifest_path = raw_root / f"{secid.lower()}_manifest.json"
            manifest_path.write_text(json.dumps(raw_manifest, ensure_ascii=False, indent=2), encoding="utf-8")
            results.append(raw_manifest)
            print(f"{secid}: {len(frame)} rows, {raw_manifest['date_start']} .. {raw_manifest['date_end']}")
        except Exception as exc:
            failures.append({"secid": secid, "error": f"{type(exc).__name__}: {exc}"})
            print(f"{secid}: FAILED: {type(exc).__name__}: {exc}")

    summary = {"source": "MOEX ISS history", "results": results, "failures": failures}
    (out_root / "download_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
