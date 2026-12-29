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


def _oi_event_rows(secid: str, frame: pd.DataFrame, lookback: int = 60, top_n: int = 5) -> list[dict[str, Any]]:
    """Return the largest observed daily OI percentage changes, without assigning intent."""
    sample = frame.tail(lookback).dropna(subset=["price_change", "oi_change", "oi_change_pct"])
    if sample.empty:
        return []
    ranked = sample.assign(abs_oi_change_pct=sample["oi_change_pct"].abs()).nlargest(
        top_n, "abs_oi_change_pct"
    )
    return [
        {
            "secid": secid,
            "trade_date": row["TRADEDATE"].date().isoformat(),
            "close": float(row["CLOSE"]),
            "price_change_pct": float(row["price_change"]),
            "volume_contracts": float(row["VOLUME"]),
            "oi_level_contracts": float(row["OPENPOSITION"]),
            "oi_change_contracts": float(row["oi_change"]),
            "oi_change_pct": float(row["oi_change_pct"]),
        }
        for _, row in ranked.sort_values("TRADEDATE").iterrows()
    ]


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



def _md(frame: pd.DataFrame) -> str:
    if frame.empty:
        return "_No supported observations._"
    view = frame.copy()
    for col in view.select_dtypes(include=["float", "float64", "float32"]).columns:
        view[col] = view[col].map(lambda value: "" if pd.isna(value) else f"{value:.5f}")
    headers = [str(column) for column in view.columns]
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(["---"] * len(headers)) + " |",
    ]
    for row in view.itertuples(index=False, name=None):
        values = [str(value).replace("|", "\\|").replace("\n", " ") for value in row]
        lines.append("| " + " | ".join(values) + " |")
    return "\n".join(lines)


def build_report(
    audit: pd.DataFrame,
    windows: pd.DataFrame,
    relationships: pd.DataFrame,
    oi_events: pd.DataFrame,
    run_timestamp: str,
) -> str:
    return "\n".join([
        "# MOEX Futures Behaviour — Descriptive Report",
        "",
        f"**Run timestamp (UTC):** {run_timestamp}  ",
        "**Scope:** observed daily price, traded volume and open interest for IMOEXF, CNYRUBF, GLDRUBF and RGBIF.  ",
        "**Boundary:** descriptive analysis only. No forecasts, probabilities, target prices, trading signals, regime labels or position recommendations are produced.",
        "",
        "## Data coverage",
        "",
        _md(audit),
        "",
        "Volume and open interest are reported in contracts, as supplied by MOEX ISS. Native trade dates are retained in the local Parquet files. Missing or duplicate observations fail closed; this tool does not interpolate, deduplicate or synthesize rows.",
        "",
        "## Latest 5/20/60-session summaries",
        "",
        _md(windows),
        "",
        "Price change is close-to-close over the selected source-observation window. Volume is summed/averaged over the same rows. OI change is the difference between the first and last OI values spanning the same number of session intervals. Correlations are descriptive sample statistics, not stable parameters or causal effects. A row marked insufficient is not interpreted.",
        "",
        "## Largest daily OI changes in the latest 60 observations",
        "",
        _md(oi_events),
        "",
        "These rows isolate the largest absolute daily percentage changes in open interest within each instrument's latest 60 source observations. They are event diagnostics, not evidence of participant identity, intent or direction. Inspect the dates against contract specifications and any series/roll methodology before interpreting a discontinuity.",
        "",
        "## Price / OI / volume co-movement",
        "",
        _md(relationships),
        "",
        "The nine sign-combination counts describe whether price change and OI change were positive, negative or exactly zero on the same observation. They do not identify who opened or closed positions, whether the change was speculative or hedging, or which side initiated it. Every futures position has both a long and a short counterparty; aggregate OI alone cannot reveal directional net positioning.",
        "",
        "## Interpretation constraints",
        "",
        "- Rising OI is not, by itself, evidence of bullish or bearish positioning.",
        "- Falling OI is not, by itself, evidence of position liquidation by a particular participant group.",
        "- Price/volume/OI combinations are reported as observations, not translated into trader-folklore labels.",
        "- Correlation does not establish causality or participant intent.",
        "- The report contains no model fit, forecast, probability, threshold-based signal or trading recommendation.",
        "- The tool reads local downloaded files only. Downloading is a separate explicit command.",
        "",
    ])


def run(root: Path, report_path: Path) -> dict[str, Path]:
    """Load all four local futures series and write a descriptive Markdown report."""
    data, audit = load_futures(root)
    window_rows: list[dict[str, Any]] = []
    relationship_rows: list[dict[str, Any]] = []
    event_rows: list[dict[str, Any]] = []
    for secid, raw in data.items():
        frame = enrich(raw)
        window_rows.extend(_window_rows(secid, frame))
        relationship_rows.append(_daily_relationships(secid, frame))
        event_rows.extend(_oi_event_rows(secid, frame))

    windows = pd.DataFrame(window_rows)
    relationships = pd.DataFrame(relationship_rows)
    oi_events = pd.DataFrame(event_rows)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(
        build_report(
            audit,
            windows,
            relationships,
            oi_events,
            pd.Timestamp.now(tz="UTC").isoformat(),
        ),
        encoding="utf-8",
    )
    return {"report": report_path}


__all__ = [
    "load_futures",
    "enrich",
    "build_report",
    "run",
]
