"""Download daily OHLCV candles for the configured MOEX research universe."""
from __future__ import annotations

import argparse
import json
import time
from datetime import date
from pathlib import Path

import pandas as pd
import requests
import yaml

BASE = "https://iss.moex.com/iss"
ROOT = Path(__file__).resolve().parents[2]
TIMEOUT = 30
PAGE_SIZE = 500
RETRIES = 5


def request_json(url: str, params: dict) -> dict:
    last_error = None
    for attempt in range(RETRIES):
        try:
            response = requests.get(
                url, params=params, timeout=TIMEOUT,
                headers={"User-Agent": "generative-agent/0.1"},
            )
            response.raise_for_status()
            return response.json()
        except requests.RequestException as exc:
            last_error = exc
            if attempt == RETRIES - 1:
                raise
            time.sleep(2 ** attempt)
    raise RuntimeError(f"Request failed: {last_error}")


def instrument_url(instrument: dict, method: str) -> str:
    path = (
        f"{BASE}/engines/{instrument['engine']}/markets/"
        f"{instrument['market']}/"
    )
    if instrument.get("board"):
        path += f"boards/{instrument['board']}/"
    return f"{path}securities/{instrument['secid']}/{method}.json"


def fetch_borders(instrument: dict) -> dict:
    return request_json(
        instrument_url(instrument, "candleborders"),
        {"iss.meta": "off"},
    )


def fetch_candle_page(
    instrument: dict, start_date: str, till_date: str,
    interval: int, offset: int,
) -> dict:
    return request_json(
        instrument_url(instrument, "candles"),
        {
            "from": start_date,
            "till": till_date,
            "interval": interval,
            "start": offset,
            "limit": PAGE_SIZE,
            "iss.meta": "off",
            "iss.only": "candles",
        },
    )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Download MOEX ISS candles (not /history rows)."
    )
    parser.add_argument("--start", default="2010-01-01")
    parser.add_argument("--till", default=date.today().isoformat())
    parser.add_argument("--interval", type=int, default=24,
                        choices=(1, 10, 60, 24, 7, 31, 4))
    parser.add_argument("--page-size", type=int, default=PAGE_SIZE)
    args = parser.parse_args()
    date.fromisoformat(args.start)
    date.fromisoformat(args.till)
    if args.start > args.till:
        parser.error("--start must not be later than --till")
    if not 1 <= args.page_size <= 500:
        parser.error("--page-size must be between 1 and 500")

    global PAGE_SIZE
    PAGE_SIZE = args.page_size

    universe = yaml.safe_load(
        (ROOT / "config/instruments/universe.yaml").read_text(encoding="utf-8")
    )
    targets = [x for x in universe["research_series"] if x.get("enabled", True)]
    for instrument in targets:
        secid = instrument["secid"]
        interval = args.interval
        raw_dir = ROOT / "data/raw/moex_iss" / secid / f"candles_{interval}"
        raw_dir.mkdir(parents=True, exist_ok=True)

        try:
            borders_payload = fetch_borders(instrument)
        except requests.RequestException as exc:
            print(f"{secid}: candleborders request failed: {exc}")
            continue

        borders = borders_payload.get("borders", {})
        border_rows = [
            dict(zip(borders.get("columns", []), row))
            for row in borders.get("data", [])
        ]
        durations = borders_payload.get("durations", {})
        duration_rows = [
            dict(zip(durations.get("columns", []), row))
            for row in durations.get("data", [])
        ]
        (raw_dir / "candleborders.json").write_text(
            json.dumps(borders_payload, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        print(f"{secid}: available candle borders={len(border_rows)}")

        rows: list[dict] = []
        offset = 0
        page_no = 0
        while True:
            try:
                payload = fetch_candle_page(
                    instrument, args.start, args.till, interval, offset
                )
            except requests.RequestException as exc:
                print(f"{secid}: candle page {page_no} failed: {exc}")
                break

            candles = payload.get("candles", {})
            columns = candles.get("columns", [])
            batch = candles.get("data", [])
            (raw_dir / f"page_{page_no:05d}.json").write_text(
                json.dumps(payload, ensure_ascii=False),
                encoding="utf-8",
            )
            if not batch:
                print(f"{secid}: no more candles at offset={offset}")
                break

            rows.extend(dict(zip(columns, row)) for row in batch)
            print(
                f"{secid}: interval={interval} page={page_no} "
                f"offset={offset} rows={len(batch)} total_downloaded={len(rows)}"
            )
            offset += len(batch)
            page_no += 1
            if len(batch) < PAGE_SIZE:
                break
            time.sleep(0.5)

        if not rows:
            print(
                f"{secid}: no candles downloaded. This is an access/availability "
                "result to investigate, not evidence of zero market activity."
            )
            continue

        frame = pd.DataFrame(rows)
        for column in ("begin", "end"):
            if column in frame:
                frame[column] = pd.to_datetime(frame[column], errors="coerce")

        out = ROOT / "data/interim"
        out.mkdir(parents=True, exist_ok=True)
        parquet_path = out / f"{instrument['id']}_candles.parquet"
        frame.to_parquet(parquet_path, index=False)

        manifest = {
            "series_id": instrument["id"],
            "secid": secid,
            "engine": instrument["engine"],
            "market": instrument["market"],
            "board": instrument.get("board"),
            "data_class": instrument["data_class"],
            "source": "MOEX ISS",
            "endpoint": "candles",
            "interval": interval,
            "requested_from": args.start,
            "requested_till": args.till,
            "retrieved_rows": len(frame),
            "columns": list(frame.columns),
            "retrieved_at_utc": pd.Timestamp.now(tz="UTC").isoformat(),
            "raw_pages": page_no,
            "candle_borders": border_rows,
            "supported_durations": duration_rows,
            "date_min": (
                None if frame.empty or "begin" not in frame
                else frame["begin"].min().isoformat()
            ),
            "date_max": (
                None if frame.empty or "begin" not in frame
                else frame["begin"].max().isoformat()
            ),
        }
        (out / f"{instrument['id']}_candles_manifest.json").write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        print(f"Saved {len(frame)} candles: {parquet_path}")


if __name__ == "__main__":
    main()
