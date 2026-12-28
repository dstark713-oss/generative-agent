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
- Stage 2 — Point-in-Time Panel Construction: implementation committed on 2026-12-28; synthetic tests authored but not yet executed; local panel not yet generated.
- Implementation: `src/generative_agent/research/pit_panel.py`, CLI `scripts/research/run_pit_panel.py`, config `config/research/pit_panel.yaml`, method `docs/research/PIT_PANEL_METHOD.md`, tests `tests/test_pit_panel.py`.
- Predictor rows preserve each series' native observation timestamps. Predictors use returns through t only; future targets are separate and use exactly t+1 through t+h. No global inner join, interpolation or calendar resampling.
- Candidate measurements: trailing RMS RV5/RV20/RV60/RV240; fixed non-overlapping RMS diagnostics 5/20; fixed EWMA variance half-lives 5/20/60/120 with five-half-life warm-up. These are candidates, not validated predictors.
- Forward horizons: 1/5/20/60/120/240 subsequent source observations. Targets include cumulative log return, forward RMS volatility, target-end timestamp and actual elapsed calendar days. Observation horizons are not calendar-day horizons.
- Runtime outputs are local-only under `data/processed/pit_panel/`: predictors.csv, targets.csv and audit.csv. The committed human-readable report is `docs/research/PIT_PANEL_REPORT.md`, to be generated after local tests and data run.
- Next gate: run `python -m pytest tests/test_pit_panel.py -q`; only after it passes, run `python scripts/research/run_pit_panel.py` against the frozen local dataset. Commit the Markdown report only; keep CSVs local.
- Stage 3 — Scale-versus-shape identification (H0/H1): not started; requires successful synthetic validation and owner-data panel inspection.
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
