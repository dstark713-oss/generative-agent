# Research Governance

## Evidence hierarchy

1. Official exchange/regulator/issuer data and primary documents.
2. Official statistical agencies and central-bank releases.
3. Reputable market-data providers with documented methodology.
4. Academic and technical literature.
5. Secondary media and commentary, used as leads rather than ground truth.

Every research claim should be traceable to a source and an information timestamp.

## Experiment contract

Every experiment must state:
- question and intended decision;
- hypothesis and at least one competing explanation;
- universe and point-in-time inclusion rules;
- data sources, vintages and known limitations;
- target variable and forecast horizon;
- train/validation/test design;
- leakage controls;
- metrics and baselines;
- acceptance and falsification criteria;
- compute/runtime budget;
- reproducibility instructions.

## Validation

- Use chronological splits and walk-forward evaluation where appropriate.
- Preserve an untouched final test set when the experiment warrants one.
- Compare against simple baselines.
- Report uncertainty intervals and sample sizes.
- Correct for multiple testing when screening many hypotheses.
- Separate statistical significance, economic relevance and operational feasibility.
- Do not promote a model based on one favorable metric.
- Use fast synthetic smoke tests before long-running calculations. Check shapes, finite values, edge cases, reproducibility, tracebacks and memory estimates before touching a full local run.
- A successful synthetic test is not a validation result on the owner's local market dataset.

## Forecast calibration

- Forecast horizons: 5, 20, 60, 120 and 240 trading sessions on a single 240-session path.
- Review cadence: every five trading sessions.
- Candidate scores:
  - Brier score for binary events;
  - CRPS for univariate predictive distributions;
  - Energy and variogram scores for multivariate forecasts;
  - interval/quantile coverage and sharpness;
  - tail-event calibration and conditional severity;
  - calibration broken down by regime, horizon and instrument.
- Store forecasts immutably with creation timestamp, data cutoff, model/version, assumptions and target dates.

## Owner objectives

Portfolio objectives are evaluation dimensions, not forecast-training labels:
- maximize long-run return subject to an adaptive total-portfolio risk budget;
- use approximately 25% MDD as the default planning reference, not a hard-coded universal ceiling;
- a higher drawdown budget (for example, around 30%) may be justified when expected incremental return and risk-adjusted payoff are compelling and pathwise stress evidence supports it;
- reduce risk or prefer cash when expected reward is too small for the drawdown accepted (for example, a 25% drawdown profile for only 5% expected profit);
- track CAGR, Sharpe and MDD as outcome metrics, not fixed forecast labels or automatic pass/fail gates.

Risk decisions are situational and must state the expected-return/drawdown trade-off, scenario dependence, pathwise MDD evidence, uncertainty and reasons for increasing or reducing risk. Never silently turn the 25% reference into a hard cap, nor treat permission to exceed it as a default. No portfolio is certified without appropriate holdings, dependence, liquidity, gap and stress evidence.

## Artifact and path governance

- Human-readable reports required by the reasoning layer are stored under `docs/reports/` and committed to GitHub.
- Working Probability Input JSON vintages are stored under `workbench/probability_inputs/`.
- JSON Schemas and reusable examples live under `schemas/` and `examples/`.
- Raw market data, large generated path arrays, runtime databases, caches and temporary tables remain local-only under ignored runtime paths.
- Do not place an artifact needed for reasoning exclusively in a local output directory.

## Repository workflow and branch policy

- The default working branch is `main`. All repository work must be performed directly on `main` unless the owner explicitly specifies another branch or approves creating one.
- Do not create feature branches, worktrees, draft pull requests or other Git branch structures without the owner's prior explicit approval.
- Do not merge, rebase, cherry-pick or otherwise move work between branches unless the owner has approved that workflow.
- If the owner has not specified a branch, assume `main`; do not interpret silence as permission to branch.
- Before any repository write, follow the owner's approval protocol for the specific scope of code or documentation changes.

## CI policy

- GitHub Actions full test workflow is manual-dispatch only; it is not triggered on every push.
- The normal development gate is fast synthetic smoke tests, followed by targeted/full local tests before long-running real-data calculations.
- Run the full GitHub workflow at deliberate checkpoints or when an external reproducibility check is useful, not for every small documentation or code commit.
- CI tests repository fixtures and must never be represented as validation of the owner's local dataset.
