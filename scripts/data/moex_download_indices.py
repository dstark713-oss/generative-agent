"""Download public MOEX index history, preserving every raw ISS page."""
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
PAGE_SIZE = 100


def fetch_page(secid: str, start: str, till: str, offset: int) -> dict:
    url = f"{BASE}/history/engines/stock/markets/index/securities/{secid}.json"
    response = requests.get(
        url,
        params={"from": start, "till": till, "start": offset, "limit": PAGE_SIZE,
                "iss.meta": "off", "iss.only": "history,history.cursor"},
        timeout=TIMEOUT,
        headers={"User-Agent": "generative-agent/0.1"},
    )
    response.raise_for_status()
    return response.json()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--start", default="2010-01-01")
    parser.add_argument("--till", default=date.today().isoformat())
    args = parser.parse_args()
    date.fromisoformat(args.start)
    date.fromisoformat(args.till)
    if args.start > args.till:
        parser.error("--start must not be later than --till")

    universe = yaml.safe_load((ROOT / "config/instruments/universe.yaml").read_text(encoding="utf-8"))
    targets = [x for x in universe["research_series"] if x["market"] == "index"]
    for instrument in targets:
        secid = instrument["secid"]
        raw_dir = ROOT / "data/raw/moex_iss" / secid
        raw_dir.mkdir(parents=True, exist_ok=True)
        rows: list[dict] = []
        offset = 0
        page_no = 0
        while True:
            payload = fetch_page(secid, args.start, args.till, offset)
            history = payload.get("history", {})
            columns = history.get("columns", [])
            batch = history.get("data", [])
            (raw_dir / f"page_{page_no:05d}.json").write_text(
                json.dumps(payload, ensure_ascii=False), encoding="utf-8"
            )
            rows.extend(dict(zip(columns, row)) for row in batch)
            cursor = payload.get("history.cursor", {})
            total = cursor.get("TOTAL")
            page_size = cursor.get("PAGESIZE", len(batch))
            print(f"{secid}: page={page_no} offset={offset} rows={len(batch)} total={total}")
            if not batch or (total is not None and offset + len(batch) >= total) or len(batch) < page_size:
                break
            offset += len(batch)
            page_no += 1
            time.sleep(0.5)

        if not rows:
            print(f"{secid}: no rows returned; inspect raw responses and access status")
            continue
        frame = pd.DataFrame(rows)
        if "TRADEDATE" in frame:
            frame["TRADEDATE"] = pd.to_datetime(frame["TRADEDATE"], errors="coerce")
        out = ROOT / "data/interim"
        out.mkdir(parents=True, exist_ok=True)
        frame.to_parquet(out / f"{instrument['id']}_raw.parquet", index=False)
        manifest = {
            "series_id": instrument["id"], "secid": secid, "source": "MOEX ISS",
            "requested_from": args.start, "requested_till": args.till,
            "retrieved_rows": len(frame), "columns": list(frame.columns),
            "retrieved_at_utc": pd.Timestamp.now(tz="UTC").isoformat(),
            "raw_pages": page_no + 1,
        }
        (out / f"{instrument['id']}_manifest.json").write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        output_path = out / f"{instrument['id']}_raw.parquet"
        print(f"Saved {len(frame)} rows: {output_path}")


if __name__ == "__main__":
    main()
