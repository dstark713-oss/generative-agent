"""Download, incrementally refresh and repair MOEX daily OHLCV candles."""
from __future__ import annotations

import argparse
import json
import math
import time
from datetime import date, timedelta
from pathlib import Path
from typing import Any

import pandas as pd
import yaml

try:
    from moex_http import request_json
except ImportError:
    from scripts.data.moex_http import request_json

BASE = "https://iss.moex.com/iss"
ROOT = Path(__file__).resolve().parents[2]
PAGE_SIZE = 500
INTERVAL = 24
OHLC = ("open", "high", "low", "close")


def instrument_url(instrument: dict, method: str) -> str:
    path = f"{BASE}/engines/{instrument['engine']}/markets/{instrument['market']}/"
    if instrument.get("board"):
        path += f"boards/{instrument['board']}/"
    return f"{path}securities/{instrument['secid']}/{method}.json"


def rows_from_block(payload: dict, block_name: str) -> list[dict[str, Any]]:
    block = payload.get(block_name)
    if not isinstance(block, dict):
        raise ValueError(f"MOEX response has no {block_name!r} block")
    columns, data = block.get("columns"), block.get("data")
    if not isinstance(columns, list) or not isinstance(data, list):
        raise ValueError(f"Invalid {block_name} columns/data")
    rows = []
    for values in data:
        if not isinstance(values, list) or len(values) != len(columns):
            raise ValueError(f"{block_name} row length does not match columns")
        rows.append(dict(zip(columns, values)))
    return rows


def valid_ohlc(row: dict[str, Any]) -> bool:
    try:
        values = {key: float(row[key]) for key in OHLC}
    except (KeyError, TypeError, ValueError):
        return False
    if not all(math.isfinite(value) and value > 0 for value in values.values()):
        return False
    o, h, l, c = (values[key] for key in OHLC)
    return h >= max(o, c) and l <= min(o, c) and h >= l


def earliest_available_start(borders: list[dict[str, Any]], interval: int) -> date:
    """Resolve the earliest candle start for an interval from MOEX candleborders.

    MOEX's market-level candleborders schema uses begin/end/interval and
    board_group_id. Some endpoints or fixtures may expose FROM/TILL aliases.
    Board groups are not board IDs and are intentionally not filtered here.
    """
    starts: list[date] = []
    for row in borders:
        lower = {str(key).lower(): value for key, value in row.items()}
        raw_interval = lower.get("interval")
        if raw_interval is None:
            continue
        try:
            if int(raw_interval) != interval:
                continue
        except (TypeError, ValueError):
            continue

        raw_start = lower.get("begin", lower.get("from"))
        if raw_start in (None, ""):
            continue
        try:
            starts.append(pd.Timestamp(raw_start).date())
        except (TypeError, ValueError):
            continue

    if not starts:
        raise ValueError(
            f"No usable candleborders start found for interval={interval}; "
            "refusing to silently truncate the historical download"
        )
    return min(starts)


def fetch_range(
    instrument: dict, start_date: str, till_date: str,
    interval: int, page_size: int, delay: float, raw_dir: Path,
    label: str,
) -> list[dict[str, Any]]:
    url = instrument_url(instrument, "candles")
    rows: list[dict[str, Any]] = []
    offset = 0
    page_no = 0
    while True:
        payload = request_json(url, {
            "from": start_date, "till": till_date, "interval": interval,
            "start": offset, "limit": page_size, "iss.meta": "off",
            "iss.only": "candles",
        }, delay=delay)
        batch = rows_from_block(payload, "candles")
        (raw_dir / f"{label}_page_{page_no:05d}.json").write_text(
            json.dumps(payload, ensure_ascii=False), encoding="utf-8"
        )
        if not batch:
            break
        rows.extend(batch)
        print(f"{instrument['secid']}: {label} page={page_no} rows={len(batch)} total={len(rows)}")
        offset += len(batch)
        page_no += 1
        if len(batch) < page_size:
            break
    return rows


def normalize_rows(rows: list[dict[str, Any]]) -> tuple[pd.DataFrame, int]:
    normalized = []
    invalid = 0
    for row in rows:
        begin = row.get("begin")
        if not begin:
            invalid += 1
            continue
        try:
            pd.Timestamp(begin)
        except (TypeError, ValueError):
            invalid += 1
            continue
        clean = dict(row)
        for key in (*OHLC, "volume", "value"):
            if key in clean and clean[key] is not None:
                try:
                    clean[key] = float(clean[key])
                except (TypeError, ValueError):
                    clean[key] = None
        if not valid_ohlc(clean):
            invalid += 1
            continue
        normalized.append(clean)
    frame = pd.DataFrame(normalized)
    if not frame.empty:
        frame["begin"] = pd.to_datetime(frame["begin"], errors="raise")
        if "end" in frame:
            frame["end"] = pd.to_datetime(frame["end"], errors="coerce")
        frame = frame.sort_values("begin").drop_duplicates("begin", keep="last")
    return frame, invalid


def invalid_dates(frame: pd.DataFrame) -> list[str]:
    if frame.empty or "begin" not in frame:
        return []
    bad = []
    for _, row in frame.iterrows():
        if not valid_ohlc(row.to_dict()):
            bad.append(pd.Timestamp(row["begin"]).date().isoformat())
    return sorted(set(bad))


def atomic_write_json(path: Path, payload: dict) -> None:
    temp = path.with_name(path.name + ".tmp")
    temp.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    temp.replace(path)


def process_instrument(instrument: dict, args: argparse.Namespace) -> dict:
    secid = instrument["secid"]
    raw_dir = ROOT / "data/raw/moex_iss" / secid / f"candles_{args.interval}"
    raw_dir.mkdir(parents=True, exist_ok=True)
    out_dir = ROOT / "data/interim"
    out_dir.mkdir(parents=True, exist_ok=True)
    parquet_path = out_dir / f"{instrument['id']}_candles.parquet"
    manifest_path = out_dir / f"{instrument['id']}_candles_manifest.json"

    existing = pd.read_parquet(parquet_path) if args.mode == "update" and parquet_path.exists() else pd.DataFrame()
    till = args.till

    # Resolve each series' own earliest available date from candleborders.
    # No common-start truncation or cross-series calendar synchronization occurs.
    borders_payload = request_json(
        instrument_url(instrument, "candleborders"),
        {"iss.meta": "off"}, delay=args.delay,
    )
    (raw_dir / "candleborders.json").write_text(
        json.dumps(borders_payload, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    borders = rows_from_block(borders_payload, "borders") if "borders" in borders_payload else []
    durations = rows_from_block(borders_payload, "durations") if "durations" in borders_payload else []
    available_start = earliest_available_start(borders, args.interval)
    requested_floor = date.fromisoformat(args.start) if args.start else available_start

    if args.mode == "update" and not existing.empty and "begin" in existing:
        latest = pd.to_datetime(existing["begin"], errors="coerce").max()
        if pd.isna(latest):
            raise ValueError(f"{secid}: existing parquet has no valid candle timestamps")
        start = max(requested_floor, latest.date() - timedelta(days=args.overlap_days))
    else:
        start = requested_floor
    if start > date.fromisoformat(till):
        raise ValueError(f"{secid}: resolved start {start} is later than till={till}")
    start_text = start.isoformat()

    downloaded = fetch_range(
        instrument, start_text, till, args.interval, args.page_size,
        args.delay, raw_dir, "refresh" if args.mode == "update" else "full",
    )
    fresh, invalid_downloaded = normalize_rows(downloaded)

    repaired_dates: list[str] = []
    repair_rows: list[dict[str, Any]] = []
    if args.mode == "update" and not existing.empty:
        bad_dates = [d for d in invalid_dates(existing) if d < start_text]
        for index, bad_date in enumerate(bad_dates):
            one_day = fetch_range(
                instrument, bad_date, bad_date, args.interval, args.page_size,
                args.delay, raw_dir, f"repair_{bad_date.replace('-', '')}",
            )
            repair_rows.extend(one_day)
            repaired_dates.append(bad_date)

    repairs, invalid_repairs = normalize_rows(repair_rows)
    pieces = [frame for frame in (existing, fresh, repairs) if not frame.empty]
    if not pieces:
        raise RuntimeError(f"{secid}: no valid candles returned; existing data preserved")
    combined = pd.concat(pieces, ignore_index=True, sort=False)
    combined["begin"] = pd.to_datetime(combined["begin"], errors="coerce")
    combined = combined.dropna(subset=["begin"]).sort_values("begin")
    # New valid source rows replace older rows for the same candle timestamp.
    combined = combined.drop_duplicates("begin", keep="last").reset_index(drop=True)
    unresolved = invalid_dates(combined)

    # Fail closed: unresolved invalid candles must not replace the last known-good file.
    if unresolved:
        raise RuntimeError(f"{secid}: unresolved invalid candle dates; preserving existing parquet: {unresolved[:20]}")
    temp_parquet = parquet_path.with_name(parquet_path.stem + ".tmp.parquet")
    combined.to_parquet(temp_parquet, index=False)
    temp_parquet.replace(parquet_path)

    manifest = {
        "series_id": instrument["id"], "secid": secid,
        "engine": instrument["engine"], "market": instrument["market"],
        "board": instrument.get("board"), "data_class": instrument["data_class"],
        "source": "MOEX ISS", "endpoint": "candles", "interval": args.interval,
        "mode": args.mode, "requested_from": start_text, "requested_till": till,
        "earliest_candleborder_start": available_start.isoformat(),
        "start_resolution": "explicit_override" if args.start else "earliest_candleborder_for_interval",
        "retrieved_rows_this_run": len(fresh),
        "repair_dates_requested": repaired_dates,
        "repair_rows_retrieved": len(repairs),
        "invalid_source_rows_skipped": invalid_downloaded + invalid_repairs,
        "unresolved_invalid_candle_dates": unresolved,
        "retrieved_rows_total": len(combined),
        "columns": list(combined.columns),
        "retrieved_at_utc": pd.Timestamp.now(tz="UTC").isoformat(),
        "candle_borders": borders, "supported_durations": durations,
        "date_min": pd.Timestamp(combined["begin"].min()).isoformat(),
        "date_max": pd.Timestamp(combined["begin"].max()).isoformat(),
        "calendar_gap_audit": "not_performed; authoritative trading calendar required",
    }
    atomic_write_json(manifest_path, manifest)
    print(f"{secid}: saved {len(combined)} valid candles to {parquet_path}")
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser(description="MOEX ISS daily candles: full download or rolling daily update.")
    parser.add_argument("--mode", choices=("full", "update"), default="full")
    parser.add_argument("--start", default=None, help="Optional explicit lower date; default is each series' earliest candleborders date")
    parser.add_argument("--till", default=date.today().isoformat())
    parser.add_argument("--interval", type=int, default=INTERVAL, choices=(24,))
    parser.add_argument("--page-size", type=int, default=PAGE_SIZE)
    parser.add_argument("--overlap-days", type=int, default=14)
    parser.add_argument("--delay", type=float, default=0.5)
    args = parser.parse_args()
    if args.start is not None:
        date.fromisoformat(args.start)
        if args.start > args.till:
            parser.error("--start must not be later than --till")
    date.fromisoformat(args.till)
    if not 1 <= args.page_size <= 500:
        parser.error("--page-size must be between 1 and 500")
    if args.overlap_days < 1:
        parser.error("--overlap-days must be positive")
    if args.delay < 0:
        parser.error("--delay cannot be negative")

    universe = yaml.safe_load(
        (ROOT / "config/instruments/universe.yaml").read_text(encoding="utf-8")
    )
    failures = []
    summaries = []
    for instrument in universe["research_series"]:
        if not instrument.get("enabled", True):
            continue
        try:
            summaries.append(process_instrument(instrument, args))
        except Exception as exc:
            failures.append({"secid": instrument["secid"], "error": f"{type(exc).__name__}: {exc}"})
            print(f"{instrument['secid']}: FAILED: {type(exc).__name__}: {exc}")
    report = {
        "source": "MOEX ISS", "transport": "urllib",
        "mode": args.mode, "successes": len(summaries),
        "failures": failures, "series": summaries,
    }
    report_path = ROOT / "data/interim/moex_candle_run.json"
    atomic_write_json(report_path, report)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
