"""Probe MOEX ISS metadata and access for the initial research universe."""
from __future__ import annotations

import json
import time
from pathlib import Path

import requests
import yaml

BASE = "https://iss.moex.com/iss"
ROOT = Path(__file__).resolve().parents[2]
TIMEOUT = 30


def get_json(url: str, params: dict | None = None) -> dict:
    response = requests.get(url, params=params, timeout=TIMEOUT, headers={"User-Agent": "generative-agent/0.1"})
    response.raise_for_status()
    return response.json()


def main() -> None:
    universe = yaml.safe_load((ROOT / "config/instruments/universe.yaml").read_text(encoding="utf-8"))
    results = []
    for instrument in universe["research_series"]:
        secid = instrument["secid"]
        item = {"id": instrument["id"], "secid": secid, "engine": instrument["engine"],
                "market": instrument["market"], "public_history_expected": instrument["public_history_expected"]}
        probes = [
            ("security_metadata", f"{BASE}/securities/{secid}.json"),
            ("market_security", f"{BASE}/engines/{instrument['engine']}/markets/{instrument['market']}/securities/{secid}.json"),
            ("history_first_page", f"{BASE}/history/engines/{instrument['engine']}/markets/{instrument['market']}/securities/{secid}.json"),
        ]
        for label, url in probes:
            try:
                payload = get_json(url, {"iss.meta": "off", "limit": 1})
                block_names = [k for k, v in payload.items() if isinstance(v, dict) and "columns" in v and "data" in v]
                item[label] = {"status": "ok", "blocks": block_names}
                if label == "history_first_page" and "history" in payload:
                    item[label]["columns"] = payload["history"].get("columns", [])
                    item[label]["rows_returned"] = len(payload["history"].get("data", []))
                    item[label]["cursor"] = payload.get("history.cursor", {})
            except requests.HTTPError as exc:
                item[label] = {"status": "http_error", "code": exc.response.status_code,
                               "body": exc.response.text[:500]}
            except requests.RequestException as exc:
                item[label] = {"status": "request_error", "error": str(exc)}
            time.sleep(0.5)
        results.append(item)

    out = ROOT / "data/interim/moex_probe.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"source": "MOEX ISS", "results": results}, ensure_ascii=False, indent=2),
                   encoding="utf-8")
    print(json.dumps(results, ensure_ascii=False, indent=2))
    print(f"\nSaved: {out}")


if __name__ == "__main__":
    main()
