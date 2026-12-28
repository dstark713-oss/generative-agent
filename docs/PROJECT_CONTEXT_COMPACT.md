# Generative Agent — Compact Project Context

**Purpose:** compact LLM handoff for project reasoning. This document summarizes decisions and evidence; it does not replace the append-only `docs/experimental_log.md`, approved methods, source reports or schemas. When a detailed result matters, follow the linked primary artifact.

**State date:** 2026-12-29  
**Research status:** Stage 4 Pass A closed as **UNRESOLVED**. Generator Validation & Model Selection design is approved; Stage 0 bug verification is the active checkpoint.

## 1. Mission and system boundary

Generative Agent is a probabilistic future-generation and portfolio decision-support system. Its goal is to generate coherent, dependent multivariate future paths from an evidence-based forecast, calibrate those paths against realized outcomes, and use them to support defensible portfolio decisions.

It is not a point-price predictor, LLM wrapper around Monte Carlo, Quant-rank executor, broker or autonomous trading bot.

The operating loop is:

`Evidence and world state → reasoning → one Probability Input JSON → joint path ensemble → portfolio decision → realized outcomes → calibration and error attribution → improved reasoning/generation.`

The generator accepts **exactly one external run input: one validated Probability Input JSON** authored by the reasoning layer. EDA reports, research outputs, state snapshots, feature panels and narrative documents inform reasoning; they are not extra generator inputs. Research findings do not automatically add JSON fields or dependencies.

Forecast quality and portfolio-decision quality are separate. A good allocation result does not prove a calibrated forecast; a calibrated forecast does not guarantee a good portfolio decision.

## 2. Research universe and data rules

Initial six daily MOEX research series:
- `IMOEX`: Russian equity price index.
- `MCFTR`: Russian equity total-return index.
- `RGBI`: Russian government-bond price index.
- `RGBITR`: Russian government-bond total-return index.
- `CNYRUB_TOM`: CNY/RUB.
- `GLDRUB_TOM`: gold/RUB.

Native histories are retained independently. A one-step return is the close-to-close log change between consecutive available source observations; one step is not guaranteed to equal one calendar day. Calendar gaps are retained as metadata. Do not interpolate, globally synchronize, silently fill, or splice incompatible series.

IMOEX/MCFTR and RGBI/RGBITR are highly related index representations, not independent confirmations. Do not pool their evidence or count each pair as independent market factors.

Initial stored-file audit found no duplicate timestamps, OHLC invariant violations, malformed timestamps or non-positive OHLC values. MCFTR/RGBITR are effectively close-only in the available candles; do not infer intraday range from flat OHLC. Historical 2003 weekend RGBI/RGBITR observations are preserved; their exact operational cause was not established. The 1998 extreme-date candidates were excluded from further event research by owner priority decision, not declared erroneous.

**Frozen-data rule:** no refresh, rewrite, repair or broad re-audit merely to pursue a new hypothesis. Reopen data work only for a new source/instrument, schema/ingestion change, confirmed material defect or a specifically justified targeted check, with owner approval. Raw data and runtime CSVs/arrays/databases stay out of Git.

## 3. What EDA actually established

### 3.1 One-step return EDA

`docs/research/EDA_1D_REPORT.md` covers:
- IMOEX: 7,335 returns, 1997-09-23 to 2026-12-26.
- MCFTR: 2,540, 2016-11-21 to 2026-12-25.
- GLD/RUB: 3,116, 2013-10-23 to 2026-12-25.
- CNY/RUB: 3,446, 2013-04-16 to 2026-12-25.
- RGBI: 6,010, 2003-01-04 to 2026-12-26.
- RGBITR: 6,005, 2003-01-04 to 2026-12-26.

Core observations:
- Lag-1 signed-return autocorrelation is weak (about −0.074 to +0.065).
- Lag-1 absolute-return autocorrelation is positive across all six (about 0.276–0.399); squared-return autocorrelation is also positive (about 0.125–0.302).
- Fixed non-overlapping 20-observation block RMS remains persistent; lag-1 block-RMS autocorrelation is about 0.374–0.721.
- One-step distributions are strongly non-Gaussian and heavy-tailed; excess kurtosis is about 13.99–177.05. Skew/tail direction differs by instrument.
- Historical distributions vary across subperiods. Full-sample moments and tail estimates are sensitive to rare extremes.
- The report does not contain every local CSV detail specified by its method; do not claim access to uncommitted yearly/extreme-observation CSVs.

Interpretation: movement magnitude is more persistent than signed direction. This supports investigating conditional scale/volatility and tails. It does **not** establish conditional standardized-shape variation, a predictive signal or future probabilities.

### 3.2 Statistical synthesis and regimes/tails

`docs/research/EDA_SYNTHESIS.md` and `docs/research/REGIMES_TAILS_SYNTHESIS.md` provide the compact interpretation.

- Volatility clustering, heavy tails, instrument-specific asymmetry and state-sensitive cross-market dependence are the strongest EDA findings.
- Full-sample Pearson correlations include IMOEX–MCFTR 0.990 and RGBI–RGBITR 0.981. These are methodology-related pairs.
- Some pair correlations change materially in high-volatility observations; joint-tail cell support is mostly too sparse for quantitative multivariate tail calibration.
- The most consistent conditional-tail observation is at 5 observations: empirical left- and right-tail threshold-crossing frequencies rise monotonically from low to extreme starting-volatility state in all six series.
- This 5-step result is **not yet a live forecast rule**: original states were retrospective full-sample buckets, forward windows overlap, and Wilson intervals do not account for serial dependence.
- At 20 observations, tail results are series- and direction-specific. At 60/240, they are heterogeneous and often weakly supported. Do not extrapolate the 5-step gradient mechanically to longer horizons.
- Lag-1/lag-5 state transitions and raw spell durations are mechanically inflated by overlapping 20-observation rolling-RV windows. Lag-20 evidence is more informative but remains descriptive.
- Do not interpret current state transitions as a calibrated latent-state kernel or use current joint-tail tables to fit a copula.

### 3.3 EDA State Tool

`src/generative_agent/research/eda_state.py` creates a read-only Markdown snapshot for the reasoning layer: coverage/freshness, current 5/20/60/240 returns, RV20/60/240, past-only ranks, distribution/tail context and pairwise dependence. It is not a forecast, trading signal, JSON state contract or generator input. It does not modify the dataset.

## 4. Research stages and outcomes

### Stage 0 — definitions and research plan
Approved. Research targets the conditional law of daily increments and state evolution, and whether a coherent process closes against empirical multi-horizon distributions and path statistics.

### Stage 1 — EDA_1D
Complete. See `docs/research/EDA_1D_METHOD.md` and `EDA_1D_REPORT.md`.

### Stage 2 — Point-in-Time Panel
Complete. See `docs/research/PIT_PANEL_METHOD.md` and `PIT_PANEL_REPORT.md`.
- Predictors use information available at or before t; future targets are separate and use t+1 through t+h.
- Native clocks are preserved; no global date join or interpolation.
- Candidate measurements: trailing RMS RV5/20/60/240, non-overlap RV5/20 diagnostics, fixed EWMA half-lives 5/20/60/120.
- Forward horizons: 1/5/20/60/120/240 source observations; targets include cumulative log return and forward RMS volatility.
- These measurements are not assumed predictive merely because they exist.

### Stage 3A — scale versus standardized shape
Complete, outcome unresolved. See `docs/research/SCALE_SHAPE_METHOD.md` and `SCALE_SHAPE_REPORT.md`.
- Primary causal scale: EWMA HL20; robustness HL60 and RV240; per-series expanding thresholds use only prior observations and 756-observation warm-up.
- Full-sample primary inference: 0/144 Holm-adjusted difference tests rejected at HL20/block20; no primary TOST equivalence result passed. Neither conditional-shape H1 nor practical equivalence/H0 was established.
- Mandatory prequential comparison found exploratory positive CRPS improvements for RGBI and RGBITR, with intervals above zero at blocks 10/20/40. Quantile-loss results were mixed; intervals were not multiplicity-adjusted across series/scores.
- RGBI/RGBITR are related variants, not independent replications. The bond result remained a candidate, not an accepted model capability.

### Stage 4 — robustness/effective support
Pass A complete, verdict **UNRESOLVED**. Method: `docs/research/STAGE4_METHOD.md`; implementation: `STAGE4_PASS_A_IMPLEMENTATION.md`; owner-data report: `STAGE4_PASS_A_REPORT.md`.

- RGBI primary; RGBITR separate representation check. No evidence pooling.
- Screened EWMA HL20/HL60 and RV240; three causal threshold schemes; continuous rank diagnostics; episode/tail support; prequential pooled-versus-conditional scoring.
- Primary RGBI/HL20 high-vs-normal shape contrasts were visible (skewness difference −5.113; excess-kurtosis +65.536; q05 +0.301; q95 −0.197), but high state had 15 stress episodes and extreme state 3, both grade D.
- Primary prequential raw-return CRPS improvement was +3.8361e−7 with 95% interval [−9.0039e−6, +9.5788e−6], crossing zero. Standardized CRPS interval also crossed zero; q05 loss deteriorated, q95 coverage moved from 0.95071 to 0.94142, and rank diagnostics were inconsistent.
- Not DEAD: equivalence with adequate support was not established.
- Not GO TO PASS B: support and forecast-utility gates failed.
- **Do not proceed to Pass B, Stage 5 or Stage 6 on this evidence.** Any new sprint needs a distinct, evidence-based hypothesis and explicit scope approval.

## 5. Generator and portfolio architecture

### Generator

- Sole external input: validated Probability Input JSON. v0 is forecast-only; v1 adds owner/reasoning-supplied static portfolio candidates. Do not silently add fields or alternate research inputs.
- Forecast quantiles describe the forecast distribution, not historical quantiles. Scenario probabilities must sum to one. Each scenario is one coherent joint future.
- The current executable engine is an engineering baseline: scenario-conditioned multivariate moving-block bootstrap of aligned historical returns plus a marginal quantile bridge. It is not yet a calibrated future model.
- Known limitations: same historical joint-return panel is used across scenarios; scenario differences are imposed through marginal quantile bridges; this does not establish scenario-specific daily dynamics or state transitions. A common-date intersection can shorten available history. Bootstrap cannot create unseen structural breaks.
- The generator must expose support, bridge distortion, tail extrapolation, dependence and path limitations. It must not infer unsupported daily dynamics from marginal quantiles.

### Instrument-level reporting requirement — added 2026-12-28

The 2026-12-28 Generator Decision Report and BEAR_CORE sensitivity report are portfolio-only. This is a material reporting gap for allocation decisions: portfolio aggregates do not replace standalone instrument evidence.

Keep two universes distinct:
- Six-series EDA/research universe: IMOEX, MCFTR, GLD/RUB, CNY/RUB, RGBI and RGBITR.
- Four-series universe in Probability Input `ru-macro-2026-12-28-v1.json`: MCFTR, RGBITR, CNY/RUB and GLD/RUB. IMOEX and RGBI were not generated as forecast paths and therefore cannot be reported as scenario-conditioned generator outputs for this run.

Before an allocation recommendation is treated as decision-ready, the reasoning layer must have an instrument-level view alongside portfolio comparisons. At minimum, report each eligible generated series separately by scenario and horizon (5/20/60/120/240): forecast return quantiles q05/q25/q50/q75/q95, mean/EV where meaningful, volatility, downside/upside tail behavior and pathwise MDD quantiles. Include historical descriptive context and dependence/correlation diagnostics for all six EDA series, clearly separated from forecast outputs. Explicitly identify IMOEX/MCFTR and RGBI/RGBITR as related representations, not independent confirmations.

Also show portfolio contribution/attribution where mathematically supported, while warning that portfolio return quantiles and MDD are nonlinear and cannot be reconstructed by summing standalone quantiles or standalone drawdowns.

The current sensitivity script evaluates five portfolio definitions only. It does not evaluate six standalone instruments, and its 240-cell grid cannot answer per-instrument questions. The missing CSV in GitHub does not change this scope limitation.

No new generator input universe or production behavior is authorized by this context note. A follow-up report may use existing local saved joint paths for the four generated series and the committed EDA report for historical six-series context. Scenario-conditioned forecast distributions for IMOEX/RGBI require those series to be included in a separately approved generator input/run.

### Portfolio decision boundary

- Portfolio Search/optimizer is not implemented. v1 evaluates only the explicit static candidates supplied in the JSON plus the fixed 25% MCFTR / 25% RGBITR / 25% CNY-RUB / 25% GLD-RUB baseline, on common generated paths.
- The runner does not construct candidates, optimize weights, rank/select an allocation or implement dynamic entry/risk-targeting policies. The reasoning agent makes the decision; owner approves. No broker/orders/live trading.
- Forecast accuracy and allocation outcomes are scored separately. The actual portfolio is not an optimization anchor.

## 6. Research operating rules

- Research is successful when it produces reliable knowledge, a reusable tool/model, or a defensible rejection. A positive result is not required.
- Separate descriptive evidence, inferential findings, prequential predictive utility and operational acceptance. Never promote one category into another.
- Preserve point-in-time cutoffs, immutable forecast vintages and negative findings.
- Keep aleatory path dispersion separate from epistemic uncertainty about model, parameters, evidence and structural change.
- Historical frequencies are base-rate evidence, not automatically future probabilities.
- Prefer simple conditional statistics and linear baselines before ML. No HMM/GARCH/boosting/LSTM is justified by its name; it needs a specific gap, a testable hypothesis and a comparison against a simpler baseline.
- Research outputs may inform the reasoning layer. They do not automatically alter Probability Input, generator code, portfolio policy or production behavior.
- Discuss/specify before code; implement only the explicitly approved scope. Work on `main`; no branches/PRs without owner permission. Owner runs Windows/local-data commands. Never claim a local run/test/CI pass without evidence.
- The full chronological record is `docs/experimental_log.md`. This compact file is the starting context; follow primary artifacts for methods and numerical detail.

## 7. Primary artifacts

- Project/system: `README.md`, `docs/architecture/system_design.md`, `docs/architecture/generator_design.md`, `docs/research/PROBABILITY_INPUT_CONTRACT.md`.
- EDA: `EDA_1D_METHOD.md`, `EDA_1D_REPORT.md`, `EDA_SYNTHESIS.md`, `EDA_STATE_METHOD.md`.
- Conditional evidence: `REGIMES_TAILS_METHOD.md`, `REGIMES_TAILS_SYNTHESIS.md`, `PIT_PANEL_METHOD.md`, `PIT_PANEL_REPORT.md`, `SCALE_SHAPE_METHOD.md`, `SCALE_SHAPE_REPORT.md`.
- Stage 4: `STAGE4_METHOD.md`, `STAGE4_PASS_A_IMPLEMENTATION.md`, `STAGE4_PASS_A_REPORT.md`.
- Decision history: `docs/experimental_log.md`; role context: `llm_memory/research/AGENT.md`, `llm_memory/system/STATE.md`.


## 8. Generator Validation & Model Selection — approved plan (2026-12-29)

- Active method: `docs/research/GENERATOR_VALIDATION_MODEL_SELECTION.md`.
- Current generator remains an unvalidated engineering baseline. Qwen's two confirmed defects (chunk-specific quantile knots and unbounded outer-tail extrapolation) are patched on `main`; regression tests and a post-fix generator run remain unverified locally.
- Research objective: validate the complete PIT proxy-builder → one Probability Input JSON → generator → realized outcomes chain against an unconditional multivariate moving-block Monte Carlo baseline.
- Stage 0 verifies existing fixes and hard invariants. Stage 1 runs the first development WF audit. The proxy v0 is intentionally scale-only: causal EWMA HL20, past-only 756-observation reference, one neutral scenario, expanding matured horizon-return quantiles scaled around their median. No full-sample state labels or future data.
- Primary decision horizons are 5/20; 60 secondary; 120/240 exploratory unless support is adequate. Primary generated universe is MCFTR, RGBITR, CNY/RUB and gold/RUB. Related index representations are not independent replications.
- Metrics include marginal CRPS/quantile loss, randomized PIT, Berkowitz, Ljung–Box, Kupiec POF, Brier, joint Energy/Variogram Scores, stylized facts, pathwise drawdown and horizon/moment consistency. Each metric has a distinct diagnostic role; non-rejection alone is not proof of calibration.
- GO requires hard invariants, >=2% primary CRPS skill with paired 95% block interval above zero, no material joint-score/calibration/path contradiction and stable support. DEAD requires affirmative evidence of material failure or practical equivalence with adequate support. Otherwise UNRESOLVED.
- Existing generator receives exactly one consolidated fine-tuning iteration, followed by one second WF on a sealed chronological holdout. No further tuning after that WF. Alternative statistical models form a separate research program with their own validation.
- HMM and zero-coupon yield curve remain backlog. No code beyond already committed bug fixes, no Probability Input schema change, no data mutation or production promotion is authorized by the plan.
