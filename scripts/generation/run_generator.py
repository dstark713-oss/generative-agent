"""Run the Joint Future Generator from one Probability Input JSON."""
from __future__ import annotations

import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from generative_agent.generation.runner import run_generator  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--forecast", type=Path, required=True, help="single Probability Input JSON")
    parser.add_argument("--paths", type=int, default=20_000)
    parser.add_argument("--block-length", type=int, default=5)
    parser.add_argument("--seed", type=int, default=20261228)
    parser.add_argument("--chunk-size", type=int, default=128)
    parser.add_argument("--memory-budget-mb", type=int, default=2048)
    args = parser.parse_args()
    result = run_generator(
        args.forecast, ROOT, n_paths=args.paths, block_length=args.block_length,
        seed=args.seed, chunk_size=args.chunk_size,
        memory_budget_mb=args.memory_budget_mb,
    )
    print(f"run_id: {result['run_id']}")
    print(f"status: {result['status']}")
    print(f"report: {result['report_file']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
