"""Run the Stage 4 Pass A fast robustness/effective-support screen."""
from __future__ import annotations

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from generative_agent.research.stage4 import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main())
