"""Rebuild a Generator Decision Report from an existing run without reading market data."""
from __future__ import annotations

import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from generative_agent.generation.runner import rebuild_decision_report  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--forecast", type=Path, required=True, help="exact Probability Input JSON used by the run")
    parser.add_argument("--run-log", type=Path, required=True, help="local outputs/generator/<run_id>/run_log.json")
    args = parser.parse_args()
    result = rebuild_decision_report(args.forecast, args.run_log, ROOT)
    print(f"run_id: {result['run_id']}")
    print(f"status: {result['status']}")
    print(f"report: {result['report_file']}")
    print("mode: report-only; no market data read and no paths regenerated")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
