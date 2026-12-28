# Learning System

Memory preserves context. Learning measures whether forecasts, research and portfolio decisions improve. The system has two separate loops and a shared attribution layer.

## Research Agent: statistical accuracy and economic usefulness

Every research run starts with an immutable pre-result record: run ID, hypothesis, intended use, source commit, method/config version, universe, data vintage/cutoff, target, horizon, baseline, evaluation design, primary metrics and rejection criteria.

When the evaluation window matures, record statistical results, uncertainty, out-of-sample/prequential score versus baseline, calibration/stability by horizon and regime, negative results, and economic utility where measurable (incremental return, Sharpe, MDD, costs/turnover and benchmark-relative value).

Pseudo-RL is a priority signal, not "positive result = reward". Research priorities respond to reproducibility, predictive improvement over baseline, stability, economic value after frictions, research cost and the value of reliably killing weak hypotheses. Never rewrite a hypothesis or method after seeing outcomes. Method changes are versioned and retested.

## Portfolio Agent: prediction accuracy

At every GO, preserve the agent's independent market view before generator output, approved scenario matrix, rationale, predicted distributions for 5/20/60/120/240 sessions, forecast JSON, forecast ID, as-of/data cutoff, repository commit, Qwen audit and owner approval.

Review every five trading sessions. Score matured five-session forecasts against realized returns; score longer horizons only when they mature. Record CRPS/quantile loss, median error, directional accuracy, interval coverage, baseline comparison and attribution to information gap, scenario probability, conditional distribution, timing, generator mechanics or data/contract issue. Forecast vintages are immutable.

## Portfolio Agent: economic allocation performance

Record each owner-accepted allocation as an immutable dated event. Reconstruct NAV from prices and record cash flows separately. Track CAGR, Sharpe (rf=0, sqrt(252)), MDD, total return, volatility and relative performance against the owner's reference basket: 25% MCFTR, 25% RGBITR, 25% CNY/RUB, 25% RUB gold. Compare on the common observation window and disclose sample length, stale prices and missing legs.

Use RGBITR as the specified bond-index leg of this reference basket. The basket is a reference baseline, not a claim that the series are directly tradable. Preserve benchmark versions if the owner later changes its definition.

## Attribution and Qwen

Keep market-view/probability error, generator/path-model error, allocation/timing error and implementation/fees/proxy error separate. A good forecast can lead to a bad allocation; a lucky portfolio result does not prove forecast skill.

Qwen audits two gates: probability matrix before JSON creation, and final allocation before owner decision. Record objections and resolution with forecast/decision IDs. Qwen is a reviewer, not the owner or the realized-outcome scorer.

## Paths and implementation gaps

- Research records: `learning/research/`
- Forecast and allocation reviews: `learning/portfolio/`
- Cross-layer attribution: `learning/shared/`
- Assistant-specific collaboration calibration: `llm_memory/assistant/WORKING_MODEL.md` (role-local; not shared agent governance)
- Immutable forecast inputs: `workbench/probability_inputs/`
- Forward-score DB/CSV: `data/daily/forward_test.sqlite`, `data/daily/score_summary.csv`
- Portfolio ledger/NAV: `data/daily/portfolio.sqlite`, `data/daily/portfolio/portfolio_nav.csv`
- Portfolio reports: `data/daily/portfolio_report/`

Runtime DBs and raw data stay local-only. Commit compact scorecards and review notes with source IDs, commit hashes, cutoffs and method versions.

Open blockers found in code:
1. `scripts/daily/forward_test.py` / `forward_tester.py` accept Probability Input v0 only, while current generator input is v1. Implement and test v1 scoring before claiming current forecasts are scored.
2. `The four-leg reference must use RGBITR (not RGBI); this correction is now reflected in the analyzer and focused test.
3. No verified scheduled five-session orchestration or complete immutable agent-decision log was found. Existing scripts are a foundation, not a finished learning loop.
