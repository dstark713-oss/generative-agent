"""Run the real-data Generator WF Test 1."""
from __future__ import annotations

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from generative_agent.research.generator_wf import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main())
