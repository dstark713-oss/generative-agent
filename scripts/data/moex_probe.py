"""Probe MOEX ISS identity, candle availability and first daily candle page."""
from __future__ import annotations

import json
import time
from pathlib import Path

import requests
import yaml

BASE = "https://iss.moex.com/iss"
ROOT = Path(__file__).resolve().parents[2]
TIMEOUT = 30
INTERVAL = 24


def get_json(url: str, params: dict | None = None) -> dict:
    response = requests.get(
        url, params=params, timeout=TIMEOUT,
        headers={"User-Agent": "generative-agent/0.1"},
    )
    response.raise_for_status()
    return response.json()


def route(instrument: dict, suffix: str = "") -> str:
    base = (
        f"{BASE}/engines/{instrument['engine']}/markets/"
        f"{instrument['market']}/"
    )
    if instrument.get("board"):
        base += f"boards/{instrument['board']}/"
    return (
        f"{base}securities/{instrument['secid']}/{suffix}.json"
        if suffix else f"{base}securities/{instrument['secid']}.json"
    )


def summarize_blocks(payload: dict) -> dict:
    result = {}
    for key, value in payload.items():
        if isinstance(value, dict) and "columns" in value and "data" in value:
            result[key] = {
                "columns": value.get("columns", []),
                "rows_returned": len(value.get("data", [])),
            }
    return result


def main() -> None:
    universe = yaml.safe_load(
        (ROOT / "config/instruments/universe.yaml").read_text(encoding="utf-8")
    )
    results = []
    for instrument in universe["research_series"]:
        if not instrument.get("enabled", True):
            continue
        item = {
            "id": instrument["id"],
            "secid": instrument["secid"],
            "engine": instrument["engine"],
            "market": instrument["market"],
            "board_configured": instrument.get("board"),
            "data_class": instrument["data_class"],
            "interval": INTERVAL,
        }
        probes = [
            ("security_metadata", f"{BASE}/securities/{instrument['secid']}.json", {}),
            ("market_security", route(instrument), {"iss.meta": "off"}),
            ("candleborders", route(instrument, "candleborders"), {"iss.meta": "off"}),
            ("candles_first_page", route(instrument, "candles"), {
                "interval": INTERVAL, "start": 0, "limit": 1, "iss.meta": "off",
            }),
        ]
        for label, url, params in probes:
            try:
                payload = get_json(url, params)
                item[label] = {"status": "ok", "blocks": summarize_blocks(payload)}
                if label == "candleborders":
                    item[label]["borders"] = payload.get("borders", {}).get("data", [])
                    item[label]["durations"] = payload.get("durations", {}).get("data", [])
                    item[label]["borders_columns"] = payload.get("borders", {}).get("columns", [])
                if label == "candles_first_page":
                    candles = payload.get("candles", {})
                    item[label]["columns"] = candles.get("columns", [])
                    item[label]["sample"] = candles.get("data", [])[:1]
            except requests.HTTPError as exc:
                item[label] = {
                    "status": "http_error",
                    "code": exc.response.status_code,
                    "body": exc.response.text[:500],
                }
            except requests.RequestException as exc:
                item[label] = {"status": "request_error", "error": str(exc)}
            time.sleep(0.5)

        results.append(item)

    out = ROOT / "data/interim/moex_probe.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(
        json.dumps({"source": "MOEX ISS", "method": "candles", "results": results},
                   ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(json.dumps(results, ensure_ascii=False, indent=2))
    print(f"\nSaved: {out}")


if __name__ == "__main__":
    main()
