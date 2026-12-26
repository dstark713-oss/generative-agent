"""Empirical volatility-state transitions, durations and conditional tails.

Independent of research.eda: transparent conditional statistics only; no ML.
"""
from __future__ import annotations

import argparse
import math
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import yaml

STATES = ("low", "normal", "high", "extreme")


def read_yaml(path: Path) -> dict[str, Any]:
    with path.open(encoding="utf-8") as handle:
        value = yaml.safe_load(handle)
    if not isinstance(value, dict):
        raise ValueError(f"Invalid YAML: {path}")
    return value


def load_prices(root: Path, config: dict[str, Any]) -> dict[str, pd.Series]:
    universe = read_yaml(root / config["universe_path"])
    prices: dict[str, pd.Series] = {}
    failures: list[str] = []
    for spec in universe["research_series"]:
        if not spec.get("enabled", True):
            continue
        sid = spec["id"]
        path = root / config["data_dir"] / f"{sid}_candles.parquet"
        try:
            frame = pd.read_parquet(path)
            if not {"begin", "close"}.issubset(frame.columns):
                raise ValueError("required columns begin/close are missing")
            dates = pd.to_datetime(frame["begin"], errors="coerce")
            close = pd.to_numeric(frame["close"], errors="coerce")
            series = pd.Series(close.to_numpy(), index=dates, name=sid)
            series = series[~series.index.isna()].sort_index()
            if series.index.has_duplicates:
                raise ValueError("duplicate timestamps")
            series = series.replace([np.inf, -np.inf], np.nan).dropna()
            series = series[series > 0]
            if series.empty:
                raise ValueError("no positive close observations")
            prices[sid] = series
        except Exception as exc:
            failures.append(f"{sid}: {type(exc).__name__}: {exc}")
    if failures:
        raise RuntimeError("Incomplete configured universe:\n" + "\n".join(failures))
    return prices


def wilson_interval(successes: int, n: int, confidence: float = 0.95) -> tuple[float, float]:
    if n <= 0:
        return float("nan"), float("nan")
    z_values = {0.90: 1.6448536269514722, 0.95: 1.959963984540054, 0.99: 2.5758293035489004}
    z = z_values.get(round(confidence, 2), 1.959963984540054)
    p = successes / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return max(0.0, centre - half), min(1.0, centre + half)


def volatility_states(
    prices: dict[str, pd.Series], window: int, quantiles: list[float], annualization: int = 252,
) -> tuple[dict[str, pd.Series], pd.DataFrame, pd.DataFrame]:
    """Build retrospective volatility buckets using full-sample empirical RV quantiles."""
    if len(quantiles) != 3 or sorted(quantiles) != quantiles:
        raise ValueError("state_quantiles must contain three increasing quantiles")
    state_map: dict[str, pd.Series] = {}
    boundaries: list[dict[str, Any]] = []
    latest: list[dict[str, Any]] = []
    for sid, price in prices.items():
        ret = np.log(price).diff()
        rv = ret.rolling(window, min_periods=window).std(ddof=1) * math.sqrt(annualization)
        valid = rv.dropna()
        if valid.empty:
            raise ValueError(f"{sid}: insufficient data for volatility window {window}")
        cuts = [float(valid.quantile(q)) for q in quantiles]
        labels = np.select(
            [valid <= cuts[0], valid <= cuts[1], valid <= cuts[2]],
            ["low", "normal", "high"], default="extreme",
        )
        states = pd.Series(labels, index=valid.index, name=sid)
        state_map[sid] = states
        boundaries.append({
            "series": sid, "window": window, "q50_rv": cuts[0],
            "q80_rv": cuts[1], "q95_rv": cuts[2], "rv_min": float(valid.min()),
            "rv_max": float(valid.max()), "n_valid": len(valid),
            "state_method": "full_sample_empirical_quantiles",
        })
        counts = states.value_counts()
        latest.append({
            "series": sid, "date": str(states.index[-1].date()),
            "latest_rv_annualized": float(valid.iloc[-1]), "latest_state": str(states.iloc[-1]),
            **{f"share_{state}": float(counts.get(state, 0) / len(states)) for state in STATES},
        })
    return state_map, pd.DataFrame(boundaries), pd.DataFrame(latest)


def transition_tables(
    states: dict[str, pd.Series], lags: list[int], confidence: float,
    minimum_support: int = 30,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    count_rows: list[dict[str, Any]] = []
    probability_rows: list[dict[str, Any]] = []
    for sid, sequence in states.items():
        values = sequence.to_numpy()
        for lag in lags:
            if lag <= 0:
                raise ValueError("transition lags must be positive")
            if len(values) <= lag:
                continue
            origin, destination = values[:-lag], values[lag:]
            for source in STATES:
                mask = origin == source
                n_source = int(mask.sum())
                for target in STATES:
                    count = int(np.sum(mask & (destination == target)))
                    p = count / n_source if n_source else float("nan")
                    lo, hi = wilson_interval(count, n_source, confidence)
                    base = {
                        "series": sid, "lag_sessions": lag, "from_state": source,
                        "to_state": target,
                    }
                    count_rows.append({**base, "transition_count": count, "origin_count": n_source})
                    probability_rows.append({
                        **base, "probability": p, "ci_lower": lo, "ci_upper": hi,
                        "origin_count": n_source,
                        "support_status": "sparse" if n_source < minimum_support else "usable",
                    })
    return pd.DataFrame(count_rows), pd.DataFrame(probability_rows)


def spell_records(sequence: pd.Series) -> list[dict[str, Any]]:
    values = sequence.to_numpy()
    if not len(values):
        return []
    records: list[dict[str, Any]] = []
    start = 0
    for i in range(1, len(values) + 1):
        if i == len(values) or values[i] != values[start]:
            records.append({
                "state": str(values[start]), "duration": i - start,
                "left_censored": start == 0, "right_censored": i == len(values),
            })
            start = i
    return records


def kaplan_meier(records: list[dict[str, Any]], state: str) -> list[dict[str, Any]]:
    """KM survival for spell duration, excluding the left-censored initial spell."""
    spells = [r for r in records if r["state"] == state and not r["left_censored"]]
    if not spells:
        return []
    survival = 1.0
    at_risk = len(spells)
    output: list[dict[str, Any]] = []
    for duration in sorted({int(r["duration"]) for r in spells}):
        events = sum(r["duration"] == duration and not r["right_censored"] for r in spells)
        censored = sum(r["duration"] == duration and r["right_censored"] for r in spells)
        if at_risk and events:
            survival *= 1 - events / at_risk
        output.append({
            "state": state, "duration_sessions": duration, "at_risk": at_risk,
            "completed_exits": events, "right_censored": censored,
            "survival_probability": survival,
        })
        at_risk -= events + censored
    return output


def duration_tables(states: dict[str, pd.Series]) -> tuple[pd.DataFrame, pd.DataFrame]:
    summary: list[dict[str, Any]] = []
    survival_rows: list[dict[str, Any]] = []
    for sid, sequence in states.items():
        records = spell_records(sequence)
        for state in STATES:
            spells = [r for r in records if r["state"] == state]
            completed = [
                r["duration"] for r in spells
                if not r["left_censored"] and not r["right_censored"]
            ]
            km = kaplan_meier(records, state)
            survival_rows.extend({"series": sid, **row} for row in km)
            summary.append({
                "series": sid, "state": state, "spell_count": len(spells),
                "completed_spell_count": len(completed),
                "left_censored_count": sum(r["left_censored"] for r in spells),
                "right_censored_count": sum(r["right_censored"] for r in spells),
                "completed_duration_mean": float(np.mean(completed)) if completed else float("nan"),
                "completed_duration_median": float(np.median(completed)) if completed else float("nan"),
                "completed_duration_p90": float(np.quantile(completed, .90)) if completed else float("nan"),
                "km_median_duration": next(
                    (r["duration_sessions"] for r in km if r["survival_probability"] <= .5), None
                ),
            })
    return pd.DataFrame(summary), pd.DataFrame(survival_rows)


def forward_returns(prices: pd.Series, horizon: int) -> pd.Series:
    return (np.log(prices.shift(-horizon)) - np.log(prices)).rename(prices.name)


def conditional_return_tails(
    prices: dict[str, pd.Series], states: dict[str, pd.Series], horizons: list[int],
    quantiles: list[float], tail_probability: float, confidence: float, minimum_support: int,
    minimum_tail_events: int = 10,
) -> pd.DataFrame:
    rows: list[dict[str, Any]] = []
    for sid, price in prices.items():
        for horizon in horizons:
            forward = forward_returns(price, horizon)
            aligned = pd.concat(
                [states[sid].rename("state"), forward.rename("forward")], axis=1
            ).dropna()
            if aligned.empty:
                continue
            lower = float(forward.quantile(tail_probability))
            upper = float(forward.quantile(1 - tail_probability))
            for state in STATES:
                sample = aligned.loc[aligned.state == state, "forward"]
                n = len(sample)
                if not n:
                    continue
                q_values = sample.quantile(quantiles)
                left_count = int((sample <= lower).sum())
                right_count = int((sample >= upper).sum())
                left_ci = wilson_interval(left_count, n, confidence)
                right_ci = wilson_interval(right_count, n, confidence)
                left = sample[sample <= lower]
                right = sample[sample >= upper]
                rows.append({
                    "series": sid, "state": state, "horizon": horizon, "n": n,
                    "support_status": "sparse" if n < minimum_support else "usable",
                    "left_tail_support_status": "sparse" if left_count < minimum_tail_events else "usable",
                    "right_tail_support_status": "sparse" if right_count < minimum_tail_events else "usable",
                    "unconditional_q05_threshold": lower, "unconditional_q95_threshold": upper,
                    **{f"q{int(qv * 100):02d}": float(q_values.loc[qv]) for qv in quantiles},
                    "left_tail_count": left_count, "left_tail_probability": left_count / n,
                    "left_tail_ci_lower": left_ci[0], "left_tail_ci_upper": left_ci[1],
                    "left_tail_mean_severity": float(left.mean()) if len(left) else float("nan"),
                    "left_tail_expected_shortfall": float(left.mean()) if len(left) else float("nan"),
                    "right_tail_count": right_count, "right_tail_probability": right_count / n,
                    "right_tail_ci_lower": right_ci[0], "right_tail_ci_upper": right_ci[1],
                    "right_tail_mean_severity": float(right.mean()) if len(right) else float("nan"),
                    "right_tail_expected_shortfall": float(right.mean()) if len(right) else float("nan"),
                    "negative_probability": float((sample < 0).mean()),
                })
    return pd.DataFrame(rows)


def joint_tail_tables(
    prices: dict[str, pd.Series], states: dict[str, pd.Series], horizons: list[int],
    excluded_pairs: set[frozenset[str]], tail_probability: float, confidence: float,
    minimum_support: int, minimum_tail_events: int = 10,
) -> pd.DataFrame:
    rows: list[dict[str, Any]] = []
    ids = list(prices)
    for i, a in enumerate(ids):
        for b in ids[i + 1:]:
            if frozenset((a, b)) in excluded_pairs:
                continue
            common = prices[a].index.intersection(prices[b].index)
            pa, pb = prices[a].reindex(common), prices[b].reindex(common)
            sa, sb = states[a].reindex(common), states[b].reindex(common)
            for horizon in horizons:
                fa, fb = forward_returns(pa, horizon), forward_returns(pb, horizon)
                sample = pd.concat([
                    sa.rename("state_a"), sb.rename("state_b"),
                    fa.rename("forward_a"), fb.rename("forward_b"),
                ], axis=1).dropna()
                if sample.empty:
                    continue
                # Thresholds are estimated on the same exact-date sample used below.
                qa = float(sample.forward_a.quantile(tail_probability))
                qb = float(sample.forward_b.quantile(tail_probability))
                qah = float(sample.forward_a.quantile(1 - tail_probability))
                qbh = float(sample.forward_b.quantile(1 - tail_probability))
                sample = sample.assign(
                    joint_state=sample.state_a.astype(str) + "__" + sample.state_b.astype(str),
                    left_a=sample.forward_a <= qa, left_b=sample.forward_b <= qb,
                    right_a=sample.forward_a >= qah, right_b=sample.forward_b >= qbh,
                )
                for combo, group in sample.groupby("joint_state", sort=True):
                    n = len(group)
                    both_left = int((group.left_a & group.left_b).sum())
                    both_right = int((group.right_a & group.right_b).sum())
                    left_a_n, left_b_n = int(group.left_a.sum()), int(group.left_b.sum())
                    left_ci = wilson_interval(both_left, n, confidence)
                    right_ci = wilson_interval(both_right, n, confidence)
                    rows.append({
                        "series_a": a, "series_b": b, "horizon": horizon,
                        "state_pair": combo, "n": n,
                        "support_status": "sparse" if n < minimum_support else "usable",
                        "joint_left_tail_support_status": "sparse" if both_left < minimum_tail_events else "usable",
                        "joint_right_tail_support_status": "sparse" if both_right < minimum_tail_events else "usable",
                        "joint_left_tail_count": both_left,
                        "joint_left_tail_probability": both_left / n,
                        "joint_left_tail_ci_lower": left_ci[0], "joint_left_tail_ci_upper": left_ci[1],
                        "p_b_left_given_a_left": both_left / left_a_n if left_a_n else float("nan"),
                        "p_a_left_given_b_left": both_left / left_b_n if left_b_n else float("nan"),
                        "joint_right_tail_count": both_right,
                        "joint_right_tail_probability": both_right / n,
                        "joint_right_tail_probability_ci_lower": right_ci[0],
                        "joint_right_tail_probability_ci_upper": right_ci[1],
                    })
    return pd.DataFrame(rows)


def sensitivity_summary(
    prices: dict[str, pd.Series], window: int, schemes: list[list[float]], annualization: int,
) -> pd.DataFrame:
    rows: list[dict[str, Any]] = []
    for scheme_id, quantiles in enumerate(schemes, start=1):
        _, boundaries, _ = volatility_states(prices, window, quantiles, annualization)
        for _, row in boundaries.iterrows():
            rows.append({
                "scheme": f"alternative_{scheme_id}", "series": row.series,
                "q50_rv": row.q50_rv, "q80_rv": row.q80_rv, "q95_rv": row.q95_rv,
                "n_valid": row.n_valid,
            })
    return pd.DataFrame(rows)


def run(root: Path, config_path: Path | None = None, report_path: Path | None = None) -> dict[str, Path]:
    config = read_yaml(config_path or root / "config/research/regimes_tails.yaml")
    prices = load_prices(root, config)
    window = int(config["volatility_window"])
    annualization = int(config.get("annualization_factor", 252))
    states, boundaries, latest = volatility_states(
        prices, window, list(config["state_quantiles"]), annualization
    )
    counts, transitions = transition_tables(
        states, list(config["transition_lags"]), float(config["confidence_level"]),
        int(config["minimum_support"]),
    )
    durations, survival = duration_tables(states)
    conditional = conditional_return_tails(
        prices, states, list(config["horizons"]), list(config["return_quantiles"]),
        float(config["tail_probability"]), float(config["confidence_level"]),
        int(config["minimum_support"]), int(config.get("minimum_tail_events", 10)),
    )
    excluded = {frozenset(pair) for pair in config.get("excluded_pairs", [])}
    joint = joint_tail_tables(
        prices, states, list(config["horizons"]), excluded,
        float(config["tail_probability"]), float(config["confidence_level"]),
        int(config["minimum_support"]), int(config.get("minimum_tail_events", 10)),
    )
    sensitivity = sensitivity_summary(
        prices, window, list(config.get("sensitivity_state_quantiles", [])), annualization
    )
    output = root / config["output_dir"]
    output.mkdir(parents=True, exist_ok=True)
    tables = {
        "state_boundaries": boundaries, "latest_states": latest,
        "transition_counts": counts, "transition_probabilities": transitions,
        "duration_summary": durations, "duration_survival": survival,
        "conditional_return_tails": conditional, "joint_tail_probabilities": joint,
        "state_threshold_sensitivity": sensitivity,
    }
    paths: dict[str, Path] = {}
    for name, frame in tables.items():
        path = output / f"{name}.csv"
        frame.to_csv(path, index=False)
        paths[name] = path
    state_path = output / "state_sequences.parquet"
    pd.concat(states, axis=1).to_parquet(state_path)
    paths["state_sequences"] = state_path
    report_path = report_path or root / config["report_path"]
    report_path.parent.mkdir(parents=True, exist_ok=True)
    sections = [
        "# Regimes and Conditional Tails", "",
        "**Method:** empirical conditional statistics. No ML, regime classifier or forecast fitting.",
        "**State meaning:** retrospective volatility buckets, not economic regimes.",
        f"**RV:** {window}-observation rolling annualized standard deviation of daily log returns.",
        "**Base boundaries:** full-sample P50 / P80 / P95; alternative boundaries are reported separately.",
        "**Tail events:** conditional outcomes are compared with unconditional horizon-specific q05/q95 thresholds.",
        "**Uncertainty:** Wilson intervals for event probabilities; quantiles and severity are descriptive point estimates.",
        "**Censoring:** initial spell is left-censored; final spell is right-censored. KM duration survival excludes left-censored spells.", "",
    ]
    for name, frame in tables.items():
        sections.extend([
            f"## {name.replace('_', ' ').title()}", "",
            frame.to_markdown(index=False) if not frame.empty else "_No rows._", "",
        ])
    sections.extend([
        "## Interpretation limits", "",
        "- Forward returns overlap; nominal sample sizes are not independent sample sizes.",
        "- Wilson intervals quantify binomial uncertainty only; they do not correct serial dependence or overlapping horizons.",
        "- Conditional tail probabilities may be weakly estimated, especially at 60/240 sessions and in the extreme state.",
        "- State thresholds are series-specific full-sample quantiles; labels are not comparable as absolute volatility levels across series.",
        "- Pairwise joint-tail estimates use exact common dates and exclude methodology-duplicate pairs.",
        "- Historical conditional statistics are not future scenario probabilities.", "",
        "## Reproduction", "", "    python scripts/research/run_regimes_tails.py", "",
    ])
    report_path.write_text("\n".join(sections), encoding="utf-8")
    paths["report"] = report_path
    return paths


def main() -> int:
    root = Path(__file__).resolve().parents[2]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=root / "config/research/regimes_tails.yaml")
    parser.add_argument("--report", type=Path, default=None)
    args = parser.parse_args()
    for name, path in run(root, args.config, args.report).items():
        print(f"{name}: {path.relative_to(root)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
