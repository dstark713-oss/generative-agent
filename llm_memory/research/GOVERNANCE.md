# Research Governance

## Evidence hierarchy

1. Official exchange, regulator and issuer data.
2. Official statistical agencies and central-bank releases.
3. Reputable data providers with documented methodology.
4. Academic and technical literature.
5. Secondary media, used as leads rather than ground truth.

Every research claim should be traceable to a source and information timestamp.

## Experiment contract

Every experiment states:
- research question and intended inference;
- hypothesis and competing explanation;
- universe and point-in-time inclusion rules;
- data source/vintage and known limitations;
- target variable and forecast horizon;
- chronological design and leakage controls;
- metrics, statistical tests and multiplicity family;
- acceptance, falsification and insufficient-support criteria;
- compute/runtime budget and reproducibility instructions.

## Validation

- Use chronological splits and walk-forward evaluation.
- Preserve an untouched final test set when the experiment warrants one.
- Report uncertainty intervals, sample sizes and effective support.
- Correct for multiple testing within predeclared families.
- Separate statistical significance, practical relevance and implementation feasibility.
- Use synthetic tests for code invariants before long local-data runs. Synthetic success is not empirical model validation.
- For overlapping forecast horizons, use dependence-aware inference rather than iid standard errors.

## Statistical forecasting

- Use proper scores: CRPS for marginal distributions, Energy and Variogram Scores for joint distributions, Brier Score for predeclared events.
- Use PIT, quantile coverage and calibration tests to assess absolute calibration.
- Use Kupiec and Christoffersen tests as secondary exception diagnostics where support permits.
- Treat ES backtests and extreme quantiles as insufficiently supported when tail counts are small.
- Do not interpret non-rejection as proof of calibration.
- No universal absolute pass threshold exists for CRPS, Energy Score or Variogram Score.

## Data and artifacts

- The frozen dataset is read-only. A new hypothesis does not justify a refresh or broad audit.
- Only a concrete, demonstrated material defect may justify a narrowly scoped data review, with explicit owner authorization.
- Raw data, credentials, generated arrays, caches and runtime databases remain local-only.
- Commit method specifications, synthetic tests and compact reports with source commit, data cutoff, config, metrics, uncertainty and limitations.

## Repository workflow

- Work on `main` unless another branch is explicitly approved.
- Do not create branches, worktrees or pull requests without permission.
- Discuss scope before code or documentation changes.
- The owner runs local-data computations and supplies or commits the outputs.
- Do not claim a test, CI or local-data run succeeded without evidence.
