"""Immutable forecast-vintage ingestion and walk-forward scoring."""
from __future__ import annotations
import json, math, sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Any
import numpy as np
import pandas as pd
from jsonschema import Draft202012Validator, FormatChecker

QUANTILE_LEVELS = (0.05, 0.25, 0.50, 0.75, 0.95)

@contextmanager
def _connect(path: Path):
    """Open a SQLite connection and always close it after the transaction."""
    con = sqlite3.connect(path)
    try:
        with con:
            yield con
    finally:
        con.close()

def _canonical_json(payload: dict[str, Any]) -> str:
    return json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)

def _load_prices(data_dir: Path, series_id: str) -> pd.DataFrame:
    path = data_dir / f"{series_id}_candles.parquet"
    if not path.exists(): raise FileNotFoundError(f"Missing local price series: {path}")
    frame = pd.read_parquet(path)
    date_col = "begin" if "begin" in frame.columns else "date"
    if date_col not in frame.columns or "close" not in frame.columns: raise ValueError(f"{path}: expected begin/date and close columns")
    frame = frame[[date_col, "close"]].copy()
    frame[date_col] = pd.to_datetime(frame[date_col], errors="coerce", utc=True).dt.tz_convert(None).dt.normalize()
    frame["close"] = pd.to_numeric(frame["close"], errors="coerce")
    frame = frame.dropna().sort_values(date_col).drop_duplicates(date_col, keep="last")
    if (frame["close"] <= 0).any(): raise ValueError(f"{path}: close prices must be positive")
    return frame.set_index(date_col)

def _crps_ensemble(samples: list[float], weights: list[float], observation: float) -> float:
    values = np.asarray(samples, dtype=float); wts = np.asarray(weights, dtype=float)
    if not len(values) or not np.isfinite(values).all() or len(values) != len(wts): raise ValueError("Forecast mixture has no finite samples or valid weights")
    wts = wts / wts.sum()
    first = np.sum(wts * np.abs(values - observation))
    pairwise = np.sum(wts[:, None] * wts[None, :] * np.abs(values[:, None] - values[None, :]))
    return float(first - 0.5 * pairwise)

def _weighted_quantile(values: np.ndarray, weights: np.ndarray, q: float) -> float:
    order = np.argsort(values); vals, wts = values[order], weights[order]
    cumulative = np.cumsum(wts) / np.sum(wts)
    return float(vals[min(int(np.searchsorted(cumulative, q, side="left")), len(vals)-1)])

def _forecast_distribution(payload: dict[str, Any], series_id: str, horizon: int) -> tuple[list[float], list[float]]:
    samples, weights = [], []
    for scenario in payload["scenarios"]:
        probability = float(scenario["probability"])
        matching = [
            path for path in scenario["paths"]
            if path["series_id"] == series_id and int(path["horizon_sessions"]) == horizon
        ]
        if not matching:
            raise ValueError(
                f"Scenario {scenario['scenario_id']} has no distribution for "
                f"{series_id}, horizon={horizon}"
            )
        path_weight = probability / len(matching)
        for path in matching:
            quantiles = path["return_quantiles"]
            values = [float(quantiles[f"q{int(level*100):02d}"]) for level in QUANTILE_LEVELS]
            if values != sorted(values):
                raise ValueError(f"{series_id}/{horizon}: quantiles are not ordered")
            samples.extend(values)
            weights.extend([path_weight / len(QUANTILE_LEVELS)] * len(values))
    if not samples:
        raise ValueError(f"Forecast has no distribution for {series_id}, horizon={horizon}")
    return samples, weights
def initialize_store(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with _connect(path) as con:
        con.execute("""CREATE TABLE IF NOT EXISTS forecasts (forecast_id TEXT PRIMARY KEY, created_at TEXT NOT NULL, as_of TEXT NOT NULL, payload_json TEXT NOT NULL, ingested_at_utc TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)""")
        con.execute("""CREATE TABLE IF NOT EXISTS scores (forecast_id TEXT NOT NULL, series_id TEXT NOT NULL, horizon_sessions INTEGER NOT NULL, origin_date TEXT NOT NULL, target_date TEXT NOT NULL, actual_log_return REAL NOT NULL, crps REAL NOT NULL, median_error REAL NOT NULL, p05 REAL NOT NULL, p95 REAL NOT NULL, interval_90_covered INTEGER NOT NULL, scored_at_utc TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP, PRIMARY KEY (forecast_id,series_id,horizon_sessions), FOREIGN KEY (forecast_id) REFERENCES forecasts(forecast_id))""")

def ingest_forecast(forecast_path: Path, store_path: Path) -> str:
    payload = json.loads(forecast_path.read_text(encoding="utf-8"))
    required = {"contract_version","forecast_id","created_at","as_of","horizons_sessions","universe","scenarios"}
    missing = required - payload.keys()
    if missing: raise ValueError(f"Forecast missing required fields: {sorted(missing)}")
    contract_version = payload["contract_version"]
    if contract_version not in {"v0", "v1"}:
        raise ValueError(f"Unsupported probability_input contract version: {contract_version}")
    schema_path = Path(__file__).resolve().parents[3] / f"schemas/probability_input/{contract_version}.schema.json"
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    errors = sorted(Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(payload), key=lambda e: list(e.path))
    if errors: raise ValueError(f"Forecast does not satisfy probability-input {contract_version} schema: {errors[0].message}")
    probability_sum = sum(float(s["probability"]) for s in payload["scenarios"])
    if not math.isclose(probability_sum, 1.0, abs_tol=1e-6): raise ValueError(f"Scenario probabilities sum to {probability_sum}, not 1")
    if any(float(s["probability"]) < 0 for s in payload["scenarios"]): raise ValueError("Scenario probabilities cannot be negative")
    known_series = {item["series_id"] for item in payload["universe"]}
    known_horizons = {int(value) for value in payload["horizons_sessions"]}
    for scenario in payload["scenarios"]:
        for path in scenario["paths"]:
            if path["series_id"] not in known_series: raise ValueError(f"Path references series outside universe: {path['series_id']}")
            if int(path["horizon_sessions"]) not in known_horizons: raise ValueError(f"Path uses undeclared horizon: {path['horizon_sessions']}")
            q = path["return_quantiles"]
            values = [float(q[key]) for key in ("q05","q25","q50","q75","q95")]
            if values != sorted(values): raise ValueError(f"Unordered quantiles for {path['series_id']}/{path['horizon_sessions']}")
    initialize_store(store_path); serialized = _canonical_json(payload)
    with _connect(store_path) as con:
        prior = con.execute("SELECT payload_json FROM forecasts WHERE forecast_id=?", (payload["forecast_id"],)).fetchone()
        if prior and prior[0] != serialized: raise ValueError("forecast_id already exists with different content; vintages are immutable")
        con.execute("INSERT OR IGNORE INTO forecasts(forecast_id,created_at,as_of,payload_json) VALUES(?,?,?,?)", (payload["forecast_id"],payload["created_at"],payload["as_of"],serialized))
    return str(payload["forecast_id"])

def score_due_forecasts(store_path: Path, data_dir: Path) -> list[dict[str, Any]]:
    initialize_store(store_path)
    with _connect(store_path) as con: rows = con.execute("SELECT forecast_id,as_of,payload_json FROM forecasts ORDER BY created_at").fetchall()
    results, cache = [], {}
    for forecast_id, as_of, raw in rows:
        payload = json.loads(raw); cutoff = pd.Timestamp(as_of)
        if cutoff.tzinfo is not None: cutoff = cutoff.tz_convert("UTC").tz_localize(None)
        data_cutoff = payload.get("empirical_context", {}).get("data_cutoff")
        if data_cutoff:
            declared_cutoff = pd.Timestamp(data_cutoff)
            if declared_cutoff.tzinfo is not None: declared_cutoff = declared_cutoff.tz_convert("UTC").tz_localize(None)
            cutoff = min(cutoff, declared_cutoff)
        # A daily close is not available at the start of its date. Conservatively
        # mark it available only at 23:59:59 UTC to avoid intraday look-ahead.
        for instrument in payload["universe"]:
            series_id = instrument["series_id"]
            if series_id not in cache: cache[series_id] = _load_prices(data_dir, series_id)
            prices = cache[series_id]
            available_at = prices.index + pd.Timedelta(days=1) - pd.Timedelta(seconds=1)
            eligible = np.flatnonzero(available_at <= cutoff)
            if not len(eligible): continue
            origin_idx = int(eligible[-1]); origin_date = prices.index[origin_idx]; origin_close = float(prices.iloc[origin_idx]["close"])
            for horizon in payload["horizons_sessions"]:
                horizon = int(horizon); target_idx = origin_idx + horizon
                if target_idx >= len(prices): continue
                target_date = prices.index[target_idx]; actual = float(np.log(float(prices.iloc[target_idx]["close"])/origin_close))
                samples, weights = _forecast_distribution(payload, series_id, horizon)
                vals, wts = np.asarray(samples), np.asarray(weights); wts = wts/wts.sum()
                p05, p50, p95 = (_weighted_quantile(vals,wts,q) for q in (0.05,0.50,0.95))
                score = _crps_ensemble(samples, weights, actual)
                record = (forecast_id,series_id,horizon,origin_date.date().isoformat(),target_date.date().isoformat(),actual,score,p50-actual,p05,p95,int(p05<=actual<=p95))
                with _connect(store_path) as con:
                    cur = con.execute("""INSERT OR IGNORE INTO scores(forecast_id,series_id,horizon_sessions,origin_date,target_date,actual_log_return,crps,median_error,p05,p95,interval_90_covered) VALUES(?,?,?,?,?,?,?,?,?,?,?)""", record)
                if cur.rowcount: results.append({"forecast_id":forecast_id,"series_id":series_id,"horizon_sessions":horizon,"origin_date":record[3],"target_date":record[4],"actual_log_return":actual,"crps":score,"median_error":p50-actual,"interval_90_covered":bool(record[10])})
    return results

def export_score_summary(store_path: Path, output_path: Path) -> None:
    with _connect(store_path) as con:
        frame = pd.read_sql_query("""SELECT series_id,horizon_sessions,COUNT(*) n,AVG(crps) mean_crps,AVG(median_error) mean_median_error,AVG(interval_90_covered) coverage_90 FROM scores GROUP BY series_id,horizon_sessions ORDER BY series_id,horizon_sessions""", con)
    output_path.parent.mkdir(parents=True, exist_ok=True); frame.to_csv(output_path,index=False)
