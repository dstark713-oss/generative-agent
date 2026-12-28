"""Generate the read-only EDA State Tool market report."""
from __future__ import annotations

import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from generative_agent.research.eda_state import run  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--config", type=Path, default=ROOT / "config/research/eda_state.yaml"
    )
    parser.add_argument(
        "--report", type=Path,
        default=ROOT / "docs/reports/EDA_STATE_REPORT.md",
    )
    args = parser.parse_args()
    for name, path in run(ROOT, args.config, args.report).items():
        print(f"{name}: {path.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
