"""Read-only first-pass audit for normalized MOEX index parquet files."""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data/interim"
REPORT = ROOT / "docs/data_audit/initial_index_audit.json"


def audit_file(path: Path) -> dict:
    df = pd.read_parquet(path)
    result = {
        "file": path.name, "rows": int(len(df)), "columns": list(df.columns),
        "nulls_by_column": {k: int(v) for k, v in df.isna().sum().items()},
        "duplicate_full_rows": int(df.duplicated().sum()),
    }
    date_col = "TRADEDATE" if "TRADEDATE" in df else None
    if date_col:
        dates = pd.to_datetime(df[date_col], errors="coerce")
        result["invalid_dates"] = int(dates.isna().sum())
        result["duplicate_dates"] = int(dates.duplicated().sum())
        result["date_min"] = None if dates.dropna().empty else dates.min().date().isoformat()
        result["date_max"] = None if dates.dropna().empty else dates.max().date().isoformat()
        result["non_monotonic_dates"] = bool(not dates.dropna().is_monotonic_increasing)
    price_cols = [c for c in ("OPEN", "LOW", "HIGH", "CLOSE") if c in df]
    for col in price_cols:
        numeric = pd.to_numeric(df[col], errors="coerce")
        result.setdefault("invalid_numeric", {})[col] = int(numeric.isna().sum())
        result.setdefault("non_positive", {})[col] = int((numeric.dropna() <= 0).sum())
    required_ohlc = {"OPEN", "LOW", "HIGH", "CLOSE"}
    if required_ohlc.issubset(df.columns):
        o = pd.to_numeric(df["OPEN"], errors="coerce")
        h = pd.to_numeric(df["HIGH"], errors="coerce")
        l = pd.to_numeric(df["LOW"], errors="coerce")
        c = pd.to_numeric(df["CLOSE"], errors="coerce")
        result["ohlc_invariant_violations"] = int(((h < pd.concat([o, c], axis=1).max(axis=1)) |
                                                     (l > pd.concat([o, c], axis=1).min(axis=1)) |
                                                     (h < l)).fillna(False).sum())
    else:
        result["ohlc_invariant_violations"] = None
        result["ohlc_note"] = "One or more OHLC fields absent; inspect index data semantics."
    return result


def main() -> None:
    files = sorted(DATA.glob("*_raw.parquet"))
    results = [audit_file(path) for path in files]
    payload = {
        "audit_type": "initial_structural_audit",
        "read_only": True,
        "files_found": len(files),
        "results": results,
        "limitations": [
            "This is not yet a trading-calendar gap audit.",
            "No missing sessions can be inferred until an authoritative calendar is joined.",
            "Corporate-action and index-methodology checks are not included.",
            "A clean structural audit does not establish economic comparability or source completeness.",
        ],
    }
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    print(f"Saved: {REPORT}")


if __name__ == "__main__":
    main()
