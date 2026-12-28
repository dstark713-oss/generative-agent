"""Read-only structural audit for MOEX OHLCV candle parquet files."""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data/interim"
REPORT = ROOT / "docs/data_audit/initial_candle_audit.json"


def audit_file(path: Path) -> dict:
    df = pd.read_parquet(path)
    result = {
        "file": path.name,
        "rows": int(len(df)),
        "columns": list(df.columns),
        "nulls_by_column": {k: int(v) for k, v in df.isna().sum().items()},
        "duplicate_full_rows": int(df.duplicated().sum()),
    }

    time_col = "begin" if "begin" in df else None
    if time_col:
        timestamps = pd.to_datetime(df[time_col], errors="coerce")
        valid = timestamps.dropna()
        result["invalid_begin_timestamps"] = int(timestamps.isna().sum())
        result["duplicate_candle_starts"] = int(timestamps.duplicated().sum())
        result["date_min"] = None if valid.empty else valid.min().isoformat()
        result["date_max"] = None if valid.empty else valid.max().isoformat()
        result["non_monotonic_timestamps"] = bool(
            not valid.is_monotonic_increasing
        )
    else:
        result["timestamp_note"] = "No begin field found."

    price_cols = [c for c in ("open", "high", "low", "close") if c in df]
    for col in price_cols:
        numeric = pd.to_numeric(df[col], errors="coerce")
        result.setdefault("invalid_numeric", {})[col] = int(numeric.isna().sum())
        result.setdefault("non_positive", {})[col] = int(
            (numeric.dropna() <= 0).sum()
        )

    required = {"open", "high", "low", "close"}
    if required.issubset(df.columns):
        o = pd.to_numeric(df["open"], errors="coerce")
        h = pd.to_numeric(df["high"], errors="coerce")
        l = pd.to_numeric(df["low"], errors="coerce")
        c = pd.to_numeric(df["close"], errors="coerce")
        valid_rows = o.notna() & h.notna() & l.notna() & c.notna()
        violations = (
            (h < pd.concat([o, c], axis=1).max(axis=1))
            | (l > pd.concat([o, c], axis=1).min(axis=1))
            | (h < l)
        )
        result["ohlc_invariant_violations"] = int(
            (violations & valid_rows).sum()
        )
    else:
        result["ohlc_invariant_violations"] = None
        result["ohlc_note"] = "One or more OHLC fields absent."

    for col in ("volume", "value"):
        if col in df:
            numeric = pd.to_numeric(df[col], errors="coerce")
            result.setdefault("invalid_numeric", {})[col] = int(
                numeric.isna().sum()
            )
            result.setdefault("negative_values", {})[col] = int(
                (numeric.dropna() < 0).sum()
            )
    return result


def main() -> None:
    files = sorted(DATA.glob("*_candles.parquet"))
    results = [audit_file(path) for path in files]
    payload = {
        "audit_type": "initial_candle_structural_audit",
        "read_only": True,
        "files_found": len(files),
        "results": results,
        "limitations": [
            "This is not yet a trading-calendar gap audit.",
            "No missing sessions can be inferred until authoritative calendars are joined.",
            "Candle session/board semantics and timezone alignment are not certified.",
            "Corporate-action and index-methodology checks are not included.",
            "A clean structural audit does not establish economic comparability or source completeness.",
        ],
    }
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    print(f"Saved: {REPORT}")


if __name__ == "__main__":
    main()
