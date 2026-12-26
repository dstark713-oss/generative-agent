"""Probe MOEX ISS identity, candle availability and first daily candle page."""
from __future__ import annotations

import json
import time
from pathlib import Path

import yaml

try:
    from moex_http import request_json
except ImportError:  # supports package-style imports in tests/tools
    from scripts.data.moex_http import request_json

BASE = "https://iss.moex.com/iss"
ROOT = Path(__file__).resolve().parents[2]
INTERVAL = 24


def route(instrument: dict, suffix: str = "") -> str:
    base = f"{BASE}/engines/{instrument['engine']}/markets/{instrument['market']}/"
    if instrument.get("board"):
        base += f"boards/{instrument['board']}/"
    tail = f"/{suffix}" if suffix else ""
    return f"{base}securities/{instrument['secid']}{tail}.json"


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
            "id": instrument["id"], "secid": instrument["secid"],
            "engine": instrument["engine"], "market": instrument["market"],
            "board_configured": instrument.get("board"),
            "data_class": instrument["data_class"], "interval": INTERVAL,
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
                payload = request_json(url, params, delay=0.25)
                item[label] = {"status": "ok", "blocks": summarize_blocks(payload)}
                if label == "security_metadata":
                    item[label]["security"] = payload.get("securities", {}).get("data", [])[:1]
                    item[label]["columns"] = payload.get("securities", {}).get("columns", [])
                if label == "market_security":
                    item[label]["security"] = payload.get("securities", {}).get("data", [])[:1]
                    item[label]["columns"] = payload.get("securities", {}).get("columns", [])
                if label == "candleborders":
                    item[label]["borders"] = payload.get("borders", {}).get("data", [])
                    item[label]["durations"] = payload.get("durations", {}).get("data", [])
                    item[label]["durations_columns"] = payload.get("durations", {}).get("columns", [])
                    item[label]["borders_columns"] = payload.get("borders", {}).get("columns", [])
                if label == "candles_first_page":
                    candles = payload.get("candles", {})
                    item[label]["columns"] = candles.get("columns", [])
                    item[label]["sample"] = candles.get("data", [])[:1]
            except Exception as exc:
                item[label] = {"status": "request_error", "error": f"{type(exc).__name__}: {exc}"}
                item["status"] = "probe_error"
                break
        results.append(item)
        time.sleep(0.25)

    out = ROOT / "data/interim/moex_probe.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({
        "source": "MOEX ISS", "method": "candles",
        "transport": "urllib", "results": results,
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(results, ensure_ascii=False, indent=2))
    print(f"\nSaved: {out}")


if __name__ == "__main__":
    main()
