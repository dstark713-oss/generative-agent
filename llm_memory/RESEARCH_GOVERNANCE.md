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

## Forecast calibration

Forecast horizons: 5, 20, 60, 120 and 240 trading sessions on a single 240-session path.

Review cadence: every five trading sessions.

Candidate scores:
- Brier score for binary events;
- CRPS for univariate predictive distributions;
- Energy and variogram scores for multivariate forecasts;
- interval/quantile coverage and sharpness;
- tail-event calibration and conditional severity;
- calibration broken down by regime, horizon and instrument.

Store forecasts immutably with creation timestamp, data cutoff, model/version, assumptions and target dates.

## Owner objectives

Portfolio objectives are selection criteria, not forecast-training labels:
- CAGR >= 30%;
- ordinary working-regime MDD < 25%;
- classified left-tail MDD < 35%;
- Sharpe > 1 using daily returns, rf=0, annualized by sqrt(252);
- dynamic MDD tolerance from approximately -15% in extremely adverse regimes to -30% in extremely favorable regimes.

Risk constraints take priority. If objectives are mutually infeasible, report infeasibility rather than manufacture a solution. No portfolio is certified against MDD constraints without appropriate holdings, dependence, liquidity, gap and stress evidence.

## Repository workflow and branch policy

- The default working branch is `main`. All repository work must be performed directly on `main` unless the owner explicitly specifies another branch or approves creating one.
- Do not create feature branches, worktrees, draft pull requests or other Git branch structures without the owner's prior explicit approval.
- Do not merge, rebase, cherry-pick or otherwise move work between branches unless the owner has approved that workflow.
- If the owner has not specified a branch, assume `main`; do not interpret silence as permission to branch.
- Before any repository write, follow the owner's approval protocol for the specific scope of code or documentation changes.
