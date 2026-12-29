"""Descriptive analysis of MOEX futures price, volume and open interest."""
from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

SECIDS = ("IMOEXF", "CNYRUBF", "GLDRUBF", "RGBIF")
WINDOWS = (5, 20, 60)
REQUIRED = ("TRADEDATE", "SECID", "OPEN", "HIGH", "LOW", "CLOSE", "VOLUME", "OPENPOSITION")


def load_futures(root: Path, secids: tuple[str, ...] = SECIDS) -> tuple[dict[str, pd.DataFrame], pd.DataFrame]:
    data: dict[str, pd.DataFrame] = {}
    audit: list[dict[str, Any]] = []
    failures: list[str] = []
    for secid in secids:
        path = root / "data/interim/futures" / f"{secid.lower()}_daily.parquet"
        try:
            if not path.exists():
                raise FileNotFoundError(path)
            frame = pd.read_parquet(path)
            missing = [column for column in REQUIRED if column not in frame.columns]
            if missing:
                raise ValueError(f"missing columns: {missing}")
            frame = frame.copy()
            frame["TRADEDATE"] = pd.to_datetime(frame["TRADEDATE"], errors="raise")
            if frame["TRADEDATE"].duplicated().any():
                raise ValueError("duplicate TRADEDATE; refusing silent deduplication")
            if set(frame["SECID"].dropna().astype(str)) != {secid}:
                raise ValueError("unexpected SECID values")
            for column in ("OPEN", "HIGH", "LOW", "CLOSE", "VOLUME", "OPENPOSITION"):
                frame[column] = pd.to_numeric(frame[column], errors="coerce")
            if frame[list(REQUIRED[2:])].isna().any().any():
                raise ValueError("missing numeric observations in required fields")
            if (frame["CLOSE"] <= 0).any() or (frame["VOLUME"] < 0).any() or (frame["OPENPOSITION"] < 0).any():
                raise ValueError("non-positive close or negative volume/OI")
            frame = frame.sort_values("TRADEDATE").reset_index(drop=True)
            data[secid] = frame
            audit.append({
                "secid": secid, "n": len(frame),
                "date_start": str(frame["TRADEDATE"].min().date()),
                "date_end": str(frame["TRADEDATE"].max().date()),
                "volume_unit": "contracts", "open_interest_unit": "contracts",
            })
        except Exception as exc:
            failures.append(f"{secid}: {type(exc).__name__}: {exc}")
    if failures:
        raise RuntimeError("Incomplete futures dataset:\n" + "\n".join(failures))
    return data, pd.DataFrame(audit)


def enrich(frame: pd.DataFrame) -> pd.DataFrame:
    out = frame.copy().sort_values("TRADEDATE").reset_index(drop=True)
    out["price_change"] = out["CLOSE"].pct_change()
    out["oi_change"] = out["OPENPOSITION"].diff()
    out["oi_change_pct"] = out["OPENPOSITION"].pct_change()
    out["volume_change_pct"] = out["VOLUME"].pct_change()
    out["abs_price_change"] = out["price_change"].abs()
    out["volume_to_oi"] = out["VOLUME"] / out["OPENPOSITION"].replace(0, np.nan)
    return out


def _corr(left: pd.Series, right: pd.Series) -> float | None:
    pair = pd.concat([left, right], axis=1).dropna()
    if len(pair) < 3 or pair.iloc[:, 0].nunique() < 2 or pair.iloc[:, 1].nunique() < 2:
        return None
    value = pair.iloc[:, 0].corr(pair.iloc[:, 1])
    return float(value) if np.isfinite(value) else None


def _window_rows(secid: str, frame: pd.DataFrame) -> list[dict[str, Any]]:
    rows = []
    for window in WINDOWS:
        interval_rows = frame.tail(window)
        price_oi_rows = frame.tail(window + 1)
        if len(interval_rows) < window or len(price_oi_rows) < window + 1:
            rows.append({
                "secid": secid, "window_sessions": window,
                "support_n": len(interval_rows), "support": "insufficient",
            })
            continue
        first_close = float(price_oi_rows["CLOSE"].iloc[0])
        last_close = float(price_oi_rows["CLOSE"].iloc[-1])
        first_oi = float(price_oi_rows["OPENPOSITION"].iloc[0])
        last_oi = float(price_oi_rows["OPENPOSITION"].iloc[-1])
        rows.append({
            "secid": secid, "window_sessions": window,
            "support_n": len(interval_rows), "price_oi_level_observations": len(price_oi_rows),
            "support": "reported",
            "price_change_pct": last_close / first_close - 1.0,
            "volume_sum_contracts": float(interval_rows["VOLUME"].sum()),
            "volume_mean_contracts": float(interval_rows["VOLUME"].mean()),
            "oi_change_contracts": last_oi - first_oi,
            "oi_change_pct": (last_oi / first_oi - 1.0) if first_oi else None,
            "corr_price_change_oi_change": _corr(interval_rows["price_change"], interval_rows["oi_change"]),
            "corr_abs_price_change_volume": _corr(interval_rows["abs_price_change"], interval_rows["VOLUME"]),
            "corr_price_change_volume": _corr(interval_rows["price_change"], interval_rows["VOLUME"]),
            "median_volume_to_oi": float(interval_rows["volume_to_oi"].median()),
        })
    return rows


def _daily_relationships(secid: str, frame: pd.DataFrame) -> dict[str, Any]:
    x = frame.dropna(subset=["price_change", "oi_change"])
    if x.empty:
        return {"secid": secid, "n": 0}
    # Descriptive sign combinations only. These are not labels of trader intent.
    price_direction = np.sign(x["price_change"])
    oi_direction = np.sign(x["oi_change"])
    row: dict[str, Any] = {"secid": secid, "n": len(x)}
    for price_sign, price_label in ((1, "up"), (0, "flat"), (-1, "down")):
        for oi_sign, oi_label in ((1, "up"), (0, "flat"), (-1, "down")):
            row[f"price_{price_label}_oi_{oi_label}_n"] = int(
                ((price_direction == price_sign) & (oi_direction == oi_sign)).sum()
            )
    row.update({
        "corr_price_change_oi_change_full": _corr(x["price_change"], x["oi_change"]),
        "corr_abs_price_change_volume_full": _corr(x["abs_price_change"], x["VOLUME"]),
        "corr_price_change_volume_full": _corr(x["price_change"], x["VOLUME"]),
    })
    return row
