# Current State

Updated: 2026-12-28

## Project role

Generative Agent's primary function is to learn to calibrate joint future-path generation and use those generated futures to make defensible portfolio-allocation decisions. Research and model experiments support that objective; they are not the product or end goal.

## Generator boundary and status

- Joint Future Generator Design v0.1 is approved for implementation.
- Its only external run input is one validated Probability Input JSON authored by the reasoning layer.
- EDA reports, research outputs, state snapshots and feature panels are not generator inputs and do not create new generator contracts.
- Operational resources (local instrument histories/calendars, portfolio state, objectives, constraints and compute settings) are resolved internally from versioned configuration and local runtime stores.
- EDA State Tool v0.1 is implemented as a read-only Markdown report generator. It reads the frozen local series and writes only the reasoning report under `docs/reports/`.
- Joint Future Generator has a first executable path-generation runner: it validates one Probability Input JSON, applies an `as_of` cutoff, builds actual-date aligned joint returns, generates scenario-conditioned moving-block bootstrap paths with a quantile bridge, and writes immutable local run artifacts with preflight memory checks.
- Generator Decision Report now includes aggregate portfolio terminal-return and pathwise-MDD quantiles, plus scenario-conditioned portfolio distributions calculated from the saved scenario labels. A report-only rebuild path uses the exact forecast JSON and saved path artifacts without reading market data.
- Portfolio Search/optimizer is not implemented. Probability Input v1 can supply explicit candidate portfolios; the generator evaluates those static candidates and the fixed baseline on common paths and emits decision evidence with status PENDING_AGENT_DECISION. The reasoning agent, not the runner, must make the allocation decision. Dynamic timing policies and risk-targeted pathwise policy evaluation are not implemented. Do not describe the generator as an autonomous portfolio optimizer.

## Implemented foundation

- Repository bootstrap, MOEX data-ingestion foundation and six initial independent daily series.
- Independent source histories are retained; ingestion does not synchronize series to a common start.
- Immutable Probability Input Contract v0 and forecast forward tester.
- Daily portfolio allocation-event ledger: owner supplies dated target weights; local code reconstructs holdings and NAV from prices.
- Portfolio benchmark analysis preserves native history per instrument and uses pairwise portfolio/benchmark overlap.
- Incremental MOEX refresh exists as an explicit command. It is not coupled to daily ledger or calibration workflows.
- Joint Future Generator design v0.1 defines conditional joint path generation, portfolio search, mandatory Decision Report, calibration/error attribution and compute/memory constraints.

## Research track status

- Stage 0 — Research design and operational definitions: approved on 2026-12-28.
- Stage 1 — EDA_1D one-step return EDA: executed against the owner's existing local series; report committed at docs/research/EDA_1D_REPORT.md (commit 575f5eaf842331b178637ad95c3f3c07dd8e2d67). GitHub Actions run 52182457402 for that commit passed. The report shows positive absolute-return autocorrelation across all six series and weak signed-return autocorrelation; it does not identify conditional innovation shape or test H0/H1.
- Stage 2 — Point-in-Time Panel Construction: implementation, synthetic validation and owner-data run completed; `docs/research/PIT_PANEL_REPORT.md` is committed. Runtime CSVs remain local-only.
- Implementation: `src/generative_agent/research/pit_panel.py`, CLI `scripts/research/run_pit_panel.py`, config `config/research/pit_panel.yaml`, method `docs/research/PIT_PANEL_METHOD.md`, tests `tests/test_pit_panel.py`.
- Predictor rows preserve each series' native observation timestamps. Predictors use returns through t only; future targets are separate and use exactly t+1 through t+h. No global inner join, interpolation or calendar resampling.
- Candidate measurements: trailing RMS RV5/RV20/RV60/RV240; fixed non-overlapping RMS diagnostics 5/20; fixed EWMA variance half-lives 5/20/60/120 with five-half-life warm-up. These are candidates, not validated predictors.
- Forward horizons: 1/5/20/60/120/240 subsequent source observations. Targets include cumulative log return, forward RMS volatility, target-end timestamp and actual elapsed calendar days. Observation horizons are not calendar-day horizons.
- Runtime outputs are local-only under `data/processed/pit_panel/`: predictors.csv, targets.csv and audit.csv. The committed human-readable report is `docs/research/PIT_PANEL_REPORT.md`, to be generated after local tests and data run.
- Stage 2 gate closed: the owner ran the synthetic tests and the local panel workflow, then pushed the generated Markdown report. Under the agreed working convention, absence of a reported test error means the synthetic tests passed. The report covers all six configured series through 2026-12-25/26. CSVs remain local-only.
- Stage 3A — Scale-versus-shape identification: design approved and recorded below; implementation not started.
- The frozen dataset was not refreshed or modified for EDA_1D. Keep each series' native observation timestamps; do not force a global common-date intersection for the marginal PIT panel.
- The committed EDA_1D Markdown report does not expose yearly summaries, extreme-observation rows or tail-event counts; corresponding local CSV outputs described in the method were not verified in this repository review.

## Research tools and report paths

- Research tools are optional reasoning instruments. Each research result is assessed separately for whether it justifies a reusable tool.
- Human-readable reports required by the reasoning layer live under `docs/reports/` and are committed to GitHub.
- Working Probability Input JSON vintages live under `workbench/probability_inputs/`.
- Schemas and reusable examples live under `schemas/` and `examples/`.
- Large path arrays, raw data, caches, temporary tables and runtime databases stay local-only under ignored runtime paths.

## Daily portfolio workflow

The phrase "делаем дэйли по аллокации" activates llm_memory/DAILY_ALLOCATION_DECISION.md. The reasoning agent restores the latest repository, market, instrument, scenario, portfolio and owner-constraint context, then independently decides whether to hold, add, reduce, rotate, stage, wait or abstain. It must not mechanically copy the best generator candidate. It distinguishes strategic attractiveness from entry timing, constructs observable scenario triggers, applies portfolio-level risk targeting and compares management policies. Cash and SBMM remain meta-level when the owner specifies that boundary. The current generator evaluates static candidates only; dynamic entry and risk-targeted policies are not claimed as quantitatively tested until a dedicated pathwise evaluator exists. The owner approves proposals; no orders are executed.

The allocation ledger remains separate recordkeeping. First allocation event requires initial capital and currency. Later events require only date and target weights summing to one. The ledger database, NAV and reports are local-only under data/daily/. Cash flows are recorded separately. Stale price marks are explicitly exposed with age; missing initial prices fail closed.

## Data boundary

The research dataset is frozen. Do not download, refresh, rewrite, clean, rebuild or re-audit it merely because a new hypothesis or daily operation is introduced. A genuinely new source/instrument or confirmed material defect requires a narrowly scoped impact assessment and explicit owner authorization before any data mutation.

## Testing and execution boundary

- Fast synthetic smoke tests are the first gate before any long local-data run.
- The full GitHub Actions test workflow is manual-dispatch only; it is not triggered on every push.
- CI tests synthetic fixtures and is not evidence that the owner's local Parquet dataset was tested.
- The assistant cannot inspect or mutate the owner's local Parquet dataset or run local Windows commands. No claim is made that the local dataset was read, refreshed or validated by this update.


## Stage 3A — Scale versus standardized shape: approved method

**Status:** design approved on 2026-12-28. No Stage 3A code or result exists yet. This is a conditional-statistics experiment, not a trained ML model.

### Research question and hypotheses

For each series, determine whether changes in the one-step return distribution are explained by conditional scale alone or whether the standardized innovation shape also changes across scale states.

- H0 (scale-only): after causal location/scale normalization, the standardized innovation distribution is invariant across low, normal and high scale states.
- H1 (shape dependence): standardized innovation distributions differ across scale states after normalization.
- A failure to reject a difference test is not evidence for H0. H0 receives support only where equivalence intervals fall inside the predeclared practical margins. Otherwise the result is H1 evidence or inconclusive.

Use the complete available history for primary descriptive and inferential analysis. Do not split it into train/validation/test, and do not call the daily evaluation a conventional walk-forward training scheme.

### Universe and observation clock

Use the six existing series: IMOEX, MCFTR, GOLD/RUB, CNY/RUB, RGBI and RGBITR. Preserve each native observation clock. A one-step observation is the close-to-close return between consecutive available source observations; it is not guaranteed to be one calendar day. No global date intersection, interpolation, resampling or dataset refresh.

Primary target is the next available one-step return. At origin t, every predictor, scale estimate and state assignment must use information available through t only; the outcome is r[t+1]. The current return r[t+1] must never enter its own denominator or state assignment.

### Location and scale normalization

Primary scale estimator: zero-mean EWMA variance proxy with half-life 20 source observations, calculated through t:
- lambda = exp(log(0.5) / 20)
- v_t = lambda * v_(t-1) + (1-lambda) * r_t^2
- sigma_t = sqrt(v_t)
- z_(t+1) = r_(t+1) / sigma_t

This is explicitly a zero-mean EWMA variance proxy, not a claim that conditional mean is known to be zero or that the estimator is a fully centered variance model.

Robustness estimators:
- EWMA half-life 60, same zero-mean recursion.
- trailing RV240, calculated through t.

Location sensitivity: repeat the primary analysis with a causal trailing 240-observation mean mu_t; use z_(t+1) = (r_(t+1)-mu_t)/sigma_t. The mean is estimated only from returns available through t. The zero-mean result remains primary.

### Scale states

Assign low/normal/high states from the scale estimate available at t. For each series independently, calculate expanding 1/3 and 2/3 quantile cutoffs using only prior scale observations. Require at least 756 prior scale observations before assigning a state. The observation at t may be classified against thresholds calculated from observations strictly before t; it must not enter its own thresholds. Record state counts and actual cutoffs. Do not pool instruments.

### Shape statistics and primary test family

Compare standardized z distributions across low, normal and high states on the full eligible sample.

Primary shape family, per series and primary HL20 scale:
- skewness;
- excess kurtosis;
- q05 and q95 standardized quantiles.

Report state-wise sample count, mean, median, q01/q05/q50/q95/q99, skewness, excess kurtosis and tail probabilities P(z < -2), P(z > 2), P(z < -3), P(z > 3). Also report Wasserstein-1 distances between state distributions as effect-size diagnostics, not as a substitute for inferential tests.

Practical equivalence margins for primary pairwise low-vs-normal and high-vs-normal contrasts:
- skewness difference: ±0.20;
- excess-kurtosis difference: ±0.50;
- q05 and q95 differences: ±0.10 standardized-return units.

These are operational research tolerances, not universal constants. Report raw differences and confidence intervals alongside equivalence outcomes. Low-vs-high is reported as a secondary contrast to avoid counting the same state comparisons as independent discoveries.

### Dependence-aware uncertainty and multiplicity

Use moving-block bootstrap over the chronological sequence of (z, state) pairs, preserving local serial dependence and state clustering. Primary block length is 20 source observations; repeat at 10 and 40 as sensitivity. Use 5,000 replicates and a fixed, documented random seed. Resample chronological blocks, then recompute state-conditional statistics and contrasts. Do not independently shuffle observations or bootstrap each state as if observations were iid.

Apply Holm step-down correction at family-wise alpha 0.05 to the predeclared primary family of 6 series × 4 metrics × 2 contrasts (low-normal and high-normal), separately for each scale specification. Report raw and adjusted p-values. HL60, RV240, location sensitivity, additional tail metrics and low-high contrasts are robustness/diagnostic families and must be clearly separated; do not silently merge them into the primary family or promote an exploratory result to primary after seeing it.

For H0 support, use bootstrap confidence intervals / two one-sided equivalence logic and require the relevant interval to lie fully within the stated practical margin. A non-significant difference test alone does not establish equivalence. If bootstrap uncertainty is too wide, label the result inconclusive.

### Mandatory point-in-time daily backtest

The daily backtest is a prequential evaluation of a fixed conditional-statistics procedure, not model training and not a train/validation/test split.

For each series, proceed chronologically. At each origin t:
1. Compute sigma_t and scale state from data available through t only.
2. Build the reference distribution from standardized innovations that had already become observable strictly before t. Keep each historical innovation attached to the scale state assigned at its own origin using only information then available.
3. Produce two one-step predictive distributions for r[t+1]: (a) scale-only baseline using the pooled historical standardized innovations; (b) conditional-shape version using the historical standardized innovations from the current scale state. Transform standardized distributions by the current sigma_t (and causal mu_t in the location sensitivity).
4. Freeze both predictive distributions before observing r[t+1]. After the next source observation arrives, score both forecasts and append the newly observed standardized innovation to the historical archive for subsequent origins.

Use an initial archive of at least 756 prior eligible standardized innovations before scoring. If a state-specific archive has fewer than 250 observations, do not fabricate a conditional distribution: mark that state forecast unavailable and score only the pooled baseline for that origin. Report coverage and the number of scored observations separately for each model and state.

Primary daily scoring:
- CRPS for the full one-step predictive distribution, using empirical-distribution CRPS (no density smoothing required).
- Quantile loss at 5%, 50% and 95%.
- Calibration / exceedance diagnostics for predicted q05/q50/q95 and tail probabilities.
- Paired per-origin score differences between conditional-shape and scale-only forecasts, with moving-block bootstrap confidence intervals (block lengths 20 primary; 10/40 sensitivity).
- Report score differences overall and by scale state, plus per-series results. Positive improvement must mean lower loss for the conditional-shape procedure.

The daily backtest uses the complete chronology after the initial archive. It is not a hyperparameter-selection exercise. No retrospective state labels, full-sample thresholds or future observations may enter a forecast. This prequential evaluation is distinct from the full-sample primary descriptive/inferential analysis.

### PBO and strategy-selection boundary

Probability of Backtest Overfitting (PBO) is not a correction for statistical multiple testing and is not applied to H0/H1 distribution tests. It becomes relevant only if a later economic backtest compares multiple candidate strategies/configurations and selects a winner. In that case, define the candidate universe before evaluation and use a dependence-aware combinatorially symmetric cross-validation design with purging/embargo where overlapping labels or holding periods require it. Report PBO as selection-risk evidence, not as a replacement for chronological evaluation or Holm correction. Do not calculate PBO for a single fixed conditional-statistics procedure.

### Interpretation and Stage 3B gate

- Differences disappear and equivalence is demonstrated: evidence supports scale-only H0 within the stated margins and available sample.
- Differences remain after normalization, survive Holm correction and are consistent under scale/location sensitivities: evidence supports conditional shape dependence (H1) for the affected series/states.
- Differences are unstable, underpowered or dependent on one specification: inconclusive.
- Effects in one series are instrument-specific; similar effects across multiple series may indicate a broader shared pattern, but do not assume commonality.
- Report era/period breakdowns as diagnostics of stability and degradation, not as a reason to discard older observations or to redefine the primary sample.

Stage 3B (lagged tail events, asymmetry, cross-market states and macro/event conditioning) is considered only after Stage 3A results justify additional conditional structure. No Stage 3B implementation is authorized by this design.

### Deliverables and implementation boundary

Stage 3A implementation must produce a reproducible report with full-sample state/shape statistics, bootstrap uncertainty, Holm-adjusted results, daily prequential backtest scores, coverage, diagnostics and limitations. Use the existing research report structure and paths where practical; do not create redundant status files or commit raw data/CSV runtime artifacts. Synthetic tests must cover causal alignment, expanding-threshold leakage, bootstrap block preservation, empirical CRPS/quantile scoring, archive warm-up and deterministic output. The frozen dataset remains read-only.

No Stage 3A implementation, code or documentation beyond this approved project-state record is authorized unless the owner explicitly asks to implement it.
