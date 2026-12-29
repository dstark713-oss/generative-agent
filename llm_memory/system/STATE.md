# Current State

Updated: 2026-12-29

## Project and agent architecture

The project uses two persistent reasoning roles with separate operational memories: Research Agent and Portfolio Agent. They share one repository, common system rules and versioned evidence, but have different responsibilities and success criteria. This is a logical separation of agent configurations and memory, not yet two independently deployed runtimes or autonomous processes.

- Architecture index: `llm_memory/system/ARCHITECTURE.md`.
- Research role: `llm_memory/research/AGENT.md`.
- Portfolio role: `llm_memory/portfolio/AGENT.md`.
- Handoff contract: `llm_memory/interfaces/RESEARCH_TO_PORTFOLIO.md`.
- Shared system charter: `llm_memory/system/CHARTER.md`.

The Research Agent produces and validates evidence and model releases. The Portfolio Agent consumes only explicitly accepted evidence and makes owner-facing allocation proposals under `llm_memory/portfolio/DAILY_PROTOCOL.md`. Neither role can execute trades or change owner constraints.

## Project role

Generative Agent's system-level objective is to calibrate coherent joint future-path generation and use those generated futures to support defensible portfolio-allocation decisions. Research produces evidence; portfolio reasoning applies accepted evidence. Neither role may silently assume the other's responsibilities.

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
- Stage 3A — Scale-versus-shape identification: v0.2 method, implementation and owner-data report reviewed; complete. Owner reported 6 focused synthetic tests passed with 10 warnings; the warnings were reviewed as empty/all-NaN synthetic bootstrap slices.
- Stage 3A evidence: 0/144 Holm-adjusted primary difference tests rejected at HL20/block20; no primary TOST equivalence result passed. Mandatory prequential evaluation found exploratory positive CRPS improvements for RGBI and RGBITR with intervals above zero at blocks 10/20/40, but quantile-loss evidence is mixed and intervals were not multiplicity-adjusted across series/scores. RGBI/RGBITR are related bond-index variants, not independent replications.
- The bond-domain observation remains a research candidate, not a confirmed model release. No Probability Input, generator or Portfolio Agent policy change is authorized.
- The frozen dataset was not refreshed or modified for EDA_1D. Keep each series' native observation timestamps; do not force a global common-date intersection for the marginal PIT panel.
- The committed EDA_1D Markdown report does not expose yearly summaries, extreme-observation rows or tail-event counts; corresponding local CSV outputs described in the method were not verified in this repository review.

## Research tools and report paths

- Research tools are optional reasoning instruments. Each research result is assessed separately for whether it justifies a reusable tool.
- Human-readable reports required by the reasoning layer live under `docs/reports/` and are committed to GitHub.
- Working Probability Input JSON vintages live under `workbench/probability_inputs/`.
- Schemas and reusable examples live under `schemas/` and `examples/`.
- Large path arrays, raw data, caches, temporary tables and runtime databases stay local-only under ignored runtime paths.

## Daily portfolio workflow

This workflow belongs to the Portfolio Agent and is governed by the fixed 23-stage owner-approved sequence in `llm_memory/portfolio/DAILY_PROTOCOL.md`. The order is mandatory: actual portfolio capture; refresh/tool command batch; owner data push; sourced narrative; quantitative and qualitative analysis; scenario matrix; scenario model portfolios using ONLY tickers verified in the actual research dataset; intermediate commit; first Qwen audit; independent audit analysis; final probabilities and dataset-only model portfolios; owner approval; Probability Input JSON; generator command; owner generation-result push; generation analysis; executable ETF/futures recommendation with no HOLD or cosmetic changes; intermediate commit; second Qwen audit; receipt of Qwen response; reconciliation; owner final decision; final commit; repeat. The actual live ETF/fund portfolio in `CURRENT_STATE.md` is execution context, not the model universe. No mapping from dataset series to ETFs/futures is allowed before stage 16. The owner approves all portfolio decisions; no orders are executed.

The allocation ledger remains separate recordkeeping. First allocation event requires initial capital and currency. Later events require only date and target weights summing to one. The ledger database, NAV and reports are local-only under data/daily/. Cash flows are recorded separately. Stale price marks are explicitly exposed with age; missing initial prices fail closed.

## Data boundary

The research dataset is frozen outside an explicitly authorized cycle. At stage 2 of the owner-approved 23-stage portfolio workflow, the owner may authorize the defined incremental refresh and downstream tools. Do not download, rewrite, clean, rebuild or re-audit it outside that gate. Historical rebuilds, destructive edits, source/method changes and new research checkpoints require separate task-specific authorization.

## Testing and execution boundary

- Fast synthetic smoke tests are the first gate before any long local-data run.
- The full GitHub Actions test workflow is manual-dispatch only; it is not triggered on every push.
- CI tests synthetic fixtures and is not evidence that the owner's local Parquet dataset was tested.
- The assistant cannot inspect or mutate the owner's local Parquet dataset or run local Windows commands. No claim is made that the local dataset was read, refreshed or validated by this update.


## Stage 3A — Scale versus standardized shape

**Status:** v0.2 method, implementation and owner-data report reviewed; Stage 3A is complete.

- Method: docs/research/SCALE_SHAPE_METHOD.md.
- Engine: src/generative_agent/research/scale_shape.py.
- Runner/config/tests: scripts/research/run_scale_shape.py, config/research/scale_shape.yaml, tests/test_scale_shape.py.
- The full eligible sample is used for descriptive and inferential shape analysis. No train/validation/test split. A separate mandatory chronological prequential pass is required before claiming predictive value.
- Universe: IMOEX, MCFTR, GOLD/RUB, CNY/RUB, RGBI, RGBITR on native source-observation clocks.
- Primary scale: zero-mean EWMA HL20. Robustness: EWMA HL60 and trailing RV240. Location sensitivity: causal trailing mean 240 with HL20.
- State labels use expanding per-series 1/3 and 2/3 scale quantiles computed strictly from prior observations; 756 prior scale estimates are required.
- Full-sample statistics include state-wise distribution summaries, primary low-normal/high-normal contrasts, secondary low-high contrasts, Wasserstein-1 distances, moving-block bootstrap (5,000; block 20, sensitivities 10/40), difference-test Holm and a separate TOST Holm family. Equivalence margins: skewness ±0.20, excess kurtosis ±0.50, q05/q95 ±0.10.
- Prequential HL20 uses the 756 prior pooled standardized innovations for its baseline. Innovations before causal state labels exist may enter the pooled archive, but are never retrospectively assigned to a state. Conditional forecasts require at least 250 prior innovations in the current state's archive. CRPS, q05/q50/q95 quantile loss, calibration coverage and paired block-bootstrap improvements are reported.
- Computation uses NumPy vectors/arrays; Numba is not used. Independent (series, scale_spec) tasks are threaded with a hard maximum of four workers. Each task has isolated inputs and deterministic RNG; aggregation and report writing happen in the main thread in stable task order.
- Output: docs/research/SCALE_SHAPE_REPORT.md. Raw data and runtime arrays/CSVs remain local-only. The frozen dataset is read-only.
- Six focused synthetic tests cover causal thresholds, target alignment, block preservation, CRPS/quantile scoring, deterministic Holm/bootstrap and sequential-versus-parallel equality. The owner reported 6 passed with 10 warnings. Warning review concluded that the warnings are consistent with empty/all-NaN bootstrap slices in small synthetic fixtures; they were not patched. No CI pass is claimed; the repository workflow is manual-dispatch only.
- Owner-side frozen-data execution and report review are complete. Full-sample H0/H1 inference is unresolved; the bond-domain prequential CRPS observation is exploratory, not production evidence.
- Stage 3A is not the terminal research stage. The approved next sequence is Stage 4 robustness/effective support, Stage 5 daily-process baseline and Stage 6 aggregation closure/path validation. Stage 6 tests direct generator relevance by comparing generated and empirical multi-horizon distributions/path statistics.
- Stage 3A is not a strategy backtest; PBO is not calculated.


## Learning system status — 2026-12-28

Existing components found:
- Forecast scorer: `scripts/daily/forward_test.py`, `src/generative_agent/daily/forward_tester.py`; local DB `data/daily/forward_test.sqlite`; score CSV `data/daily/score_summary.csv`.
- Portfolio ledger: `scripts/daily/record_allocation.py`, `src/generative_agent/daily/portfolio_ledger.py`; local DB `data/daily/portfolio.sqlite`; NAV `data/daily/portfolio/portfolio_nav.csv`.
- Portfolio analyzer: `scripts/daily/analyze_portfolio.py`, `src/generative_agent/daily/portfolio_analyzer.py`; reports `data/daily/portfolio_report/`.

Open blockers:
1. v1 forward-scoring support was committed in `af246300`; a v1 ingestion test was added. Tests have not yet been executed in the owner's local environment.
2. The four-leg benchmark is MCFTR / RGBITR / CNY-RUB / RUB gold, 25% each. The accidental RGBI substitution was corrected in the follow-up benchmark fix; focused test execution remains pending locally.
3. No verified scheduled five-session orchestration or complete immutable agent-decision log exists yet. The scoring and ledger components still need operational integration.
4. The local SQLite stores, NAV and current Parquet dataset have not been inspected. Their presence and state must be checked locally.

Research pseudo-RL prioritizes future research using statistical predictive quality and economic usefulness. Portfolio learning separately measures forecast accuracy and allocation results versus the four-leg reference. Stage 3A is complete. The next research checkpoint is Stage 4 robustness/effective-support design under the already approved research sequence; its detailed method and implementation scope must be agreed before execution. Stages 5 and 6 remain subsequent gates, with Stage 6 providing direct generator/path-closure evidence.


## Current research checkpoint — 2026-12-28

Read `docs/PROJECT_CONTEXT_COMPACT.md` first for the compact, reconciled project and research context. The append-only chronology remains in `docs/experimental_log.md`.

- Stage 1 EDA_1D: complete.
- Stage 2 PIT Panel: complete.
- Stage 3A scale-versus-standardized-shape: complete, unresolved. Neither H1 nor practical equivalence was established; bond CRPS findings remain exploratory.
- Stage 4 Pass A: complete, **UNRESOLVED**. Owner-data report: `docs/research/STAGE4_PASS_A_REPORT.md`. The high/extreme RGBI states have grade D support; primary CRPS interval crosses zero; q05 loss/calibration and continuous-rank diagnostics do not establish utility.
- Stage 4 Pass A does not authorize Pass B, Stage 5 or Stage 6. No approved next research sprint exists yet.
- The approved next research sprint is Generator Validation & Model Selection; method and decision gates are in `docs/research/GENERATOR_VALIDATION_MODEL_SELECTION.md`.
- Active checkpoint: Stage 0 verification of the two Qwen-audit generator fixes already present on `main`. Tests and a post-fix local generator run remain unverified.
- Next: development WF audit comparing unconditional multivariate moving-block Monte Carlo with the current generator driven by a causal, scale-only PIT proxy Probability Input. The proxy builder and generator are evaluated as separate layers.
- The current generator has one consolidated fine-tuning iteration, then one second WF on a sealed chronological holdout. GO/DEAD/UNRESOLVED is decided from predeclared proper scores, calibration, joint dependence and path diagnostics. No further tuning after that second WF.
- If the current path is rejected, statistical model development is a separate program with its own validation. HMM and yield-curve inputs remain deferred.
- Preserve the frozen dataset. No Probability Input schema, portfolio-policy or production changes are authorized by this plan.
- Current generator remains an engineering baseline using scenario-conditioned multivariate moving-block bootstrap plus a marginal quantile bridge. It is not yet a calibrated future model. The generator's only external run input remains one validated Probability Input JSON.
- Portfolio Search/optimizer and dynamic pathwise policy evaluation remain unimplemented; current v1 evaluates owner/reasoning-supplied static candidates only.


## Generator Validation & Model Selection — active checkpoint (2026-12-29)

- Approved method: `docs/research/GENERATOR_VALIDATION_MODEL_SELECTION.md`.
- Current main baseline at approval: `25c64720ec5c0f0429908857304073d0431b2228`.
- Qwen audit fixes are present in code: scenario-wide quantile knots and bounded outer-tail mapping. Regression tests and a post-fix generator run are not yet verified.
- First checkpoint is Stage 0 verification. No unrelated refactor or data refresh.
- Stage 1 compares unconditional joint moving-block Monte Carlo with current conditional generator using a causal scale-only PIT proxy, on expanding development WF origins.
- Reserve a chronological sealed final period for the one post-tuning WF; purge 240 source observations at the boundary. If support is insufficient, report UNRESOLVED rather than changing the split after seeing results.
- One consolidated fine-tuning iteration is permitted for the current generator. The second WF closes that path with GO/DEAD/UNRESOLVED; no further tuning.
- The one-JSON generator interface and frozen dataset remain unchanged.


## Owner override — 2026-12-29 (authoritative)

This section supersedes any older research-checkpoint or execution instructions above when they conflict.

- Stage 4 Pass A is closed **UNRESOLVED**.
- There is no active research sprint and no next sprint has been approved.
- Do not proceed to Stage 4 Pass B, Stage 5, Stage 6 or Generator Validation & Model Selection unless the owner explicitly approves a new checkpoint.
- Do not run the old `run_scale_shape.py` command from an earlier daily-operations block as an active research task.
- No background monitoring or autonomous work is authorized. Work proceeds only when the owner starts the relevant task.
- The frozen research dataset remains unchanged. Do not refresh it without explicit, task-specific owner authorization.
- Portfolio current state is maintained separately in `llm_memory/portfolio/CURRENT_STATE.md`. Read that file for the owner-approved live allocation; do not infer holdings from historical generator candidates.


## Owner override — portfolio workflow and dataset-only model portfolios (2026-12-29)

This later owner instruction supersedes older portfolio workflow text and any conflicting legacy notes.

- The canonical process is the exact 23-stage sequence in `llm_memory/portfolio/DAILY_PROTOCOL.md`; do not reorder, merge or skip stages.
- At stages 7 and 11, scenario model portfolios may contain only tickers/series IDs verified in the actual refreshed research dataset. Live ETF/fund holdings are not valid substitutes.
- ETF/futures execution mapping is deferred until stage 16, after the generator result has been analyzed.
- The first Qwen audit occurs after the intermediate scenario commit; the second Qwen audit occurs after the intermediate executable-decision commit. They are separate mandatory gates.
- Probability Input JSON is forbidden before owner approval of both final scenario probabilities and dataset-only model portfolios.
- HOLD/no-action and immaterial/cosmetic changes are prohibited as stage-16 recommendations. If no defensible material action is supported, report INCOMPLETE / BLOCKED rather than fabricating a trade.
- This owner instruction explicitly authorizes correction of agent rules and validation safeguards for this workflow. It does not authorize preparing a Probability Input JSON or running the generator before stage 12/13.


## Owner override — Generator Validation revision (2026-12-30; authoritative)

This owner-approved checkpoint supersedes conflicting 2026-12-29 instructions that stated no active research sprint was authorized.

- Canonical method and reasoning history: `docs/research/GENERATOR_VALIDATION_MODEL_SELECTION.md`.
- Research order is fixed: (1) current MBB + quantile bridge versus plain unconditional MBB; (2) feature-conditioned statistical generator versus the best unconditional candidate from Test 1; (3) one audited remediation and one sealed confirmation of the conditional candidate.
- The 2026-12-29 scale-only proxy Probability Input experiment is superseded as the first experiment. It remains historical context, not an active task.
- Current engine is MBB + quantile bridge, not FHS. FHS is reserved for separate Path 2 model selection.
- Plain unconditional MBB control is implemented as `generate_unconditional_mbb` and exported from the generation package. Owner confirmed 17 focused synthetic tests green on 2026-12-30; this closes C0b only and is not forecast evidence.
- The Test 1 bridge comparison uses identical raw MBB paths and past-only unconditional empirical quantile archives. Research experiments call mathematical functions directly; no fake JSON or scenario wrapper is created.
- The production generator's one-Probability-Input-JSON boundary is unchanged.
- Statistical feature construction, selection and conditional generation belong to mathematical/statistical code. ChatGPT's reasoning role contributes fundamental analysis and news.
- C0a existing regression/reproducibility tests and C0b unconditional MBB tests are owner-confirmed green (17 focused tests in the latest run).
- Test 1 real-data WF runner is implemented in `src/generative_agent/research/generator_wf.py` and `scripts/research/run_generator_wf_test1.py`. It compares MBB+bridge with plain MBB on identical raw paths and writes the local-data report to `docs/research/GENERATOR_WF_TEST1_REPORT.md`.
- Real-data WF has not yet been run; CI has not been run. Owner must run the CLI and push the generated Markdown report for review. Per-origin score files remain local-only.
- No dataset refresh, schema change, portfolio-policy change or production promotion has occurred or is authorized by this checkpoint.
- Work remains on `main`; no background monitoring.