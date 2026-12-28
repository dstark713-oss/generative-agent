# Generator Validation & Model Selection

**Status:** research design approved; documentation only. No new generator implementation, Probability Input change, production promotion or data mutation is authorized by this document.  
**Owner decision:** 2026-12-29.  
**Current code baseline:** `main` at `25c64720ec5c0f0429908857304073d0431b2228`.  
**Primary implementation boundary:** one validated Probability Input JSON remains the generator's only external run input.

## 1. Research question

The current Joint Future Generator was assembled quickly and has not yet passed a complete point-in-time walk-forward validation. A Qwen audit also identified two material implementation defects, already patched on `main`, while several structural limitations remain open.

The question is not whether the current generator can be made to produce plausible-looking charts. It is:

> Does the complete chain — point-in-time evidence builder, Probability Input JSON, current generator and generated joint paths — produce distributions and temporal/joint path properties that are acceptably calibrated against future realized data, and does it add value over an unconditional Monte Carlo baseline?

The research must be capable of rejecting the current generator. A statistically respectable alternative is allowed to replace it; classical statistical/ML models are not excluded by architecture preference.

## 2. Scope and hypotheses

### H1 — Current conditional construction adds value

The current generator, supplied with a causal EDA-derived proxy Probability Input, improves out-of-sample probabilistic scores over an unconditional multivariate Monte Carlo baseline without introducing material calibration, temporal-dependence or cross-asset-dependence failures.

### H2 — The input-building tool is point-in-time valid

Every proxy input at origin (t) can be reconstructed using only observations and model state available by (t). No full-sample thresholds, future target windows, retrospectively assigned regimes or later revisions may affect the JSON.

### H3 — Current path engine preserves material path properties

The generated ensemble does not materially distort the marginal distributions, volatility clustering, temporal dependence, cross-asset dependence, tail behavior or pathwise drawdown properties required by its intended use.

### Competing explanations

- The conditional bridge adds no useful information over unconditional resampling.
- The apparent conditional benefit is caused by leakage, overlapping targets, unstable support or an overfit proxy mapping.
- Marginal quantiles look correct because the bridge forces them, while the rest of the distribution or path structure remains wrong.
- The main limitation is not the path engine but the proxy input builder.
- A simpler statistical process or a more explicit conditional-volatility/dependence model is better suited to the task.

## 3. System under test

The experiment evaluates two distinct layers and must report them separately.

1. **Input builder / EDA proxy:** turns information available at (t) into one valid Probability Input JSON. It is tested for causal correctness, reproducibility, support and sensible fallback behavior.
2. **Generator:** turns that JSON into a joint path ensemble. It is tested for numerical invariants, calibration, path fidelity and predictive utility.

The only external generator input remains the Probability Input JSON. The EDA tool is upstream reasoning infrastructure; it is not passed to the generator as a second input.

### 3.1 Universe

Primary generator universe for the first validation is the four-series universe used by the current Probability Input / joint path runner:

- MCFTR — equity total-return representation;
- RGBITR — bond total-return representation;
- CNY/RUB;
- gold/RUB.

Report every series separately. For joint scores, use only origins where all four future observations exist on the generator's actual common-date clock. For marginal scores, preserve each series' native observation clock where the forecast implementation permits it.

IMOEX/MCFTR and RGBI/RGBITR are related representations. They must not be counted as independent replications. The six-series EDA universe can provide descriptive context, but no forecast score may be invented for a series absent from a given generator vintage.

### 3.2 Forecast horizons and priority

All existing generator checkpoints remain visible: 5, 20, 60, 120 and 240 source observations.

- **Primary decision horizons:** 5 and 20.
- **Secondary:** 60.
- **Exploratory / support-limited:** 120 and 240.

Long horizons are not dropped, but cannot dominate the verdict when effective sample support is weak. One source observation is not assumed to equal one calendar day.

## 4. Stage 0 — verify the known bug fixes

The Qwen audit identified two confirmed defects, both already patched in the current `main` baseline:

1. Quantile-bridge source knots were estimated separately within path chunks. This produced a mixture of chunk-specific transformations and could fail to reproduce the requested scenario quantiles. The current implementation estimates knots on the complete scenario ensemble and applies one common mapping.
2. Linear extrapolation beyond empirical q05/q95 could manufacture unbounded tail values. The current implementation clips mapped values to the target outer knots and records the affected path fraction. This is winsorization, not a validated tail model.

The audit also identified open structural/reporting limitations, including fixed historical dependence across scenarios, bridge-induced dependence distortion, block-length sensitivity, stale common-panel dates, absence of Monte Carlo uncertainty and missing scenario-specific daily dynamics. These are not silently reclassified as bugs already fixed.

### Stage 0 exit conditions

- Run focused regression tests for the two fixes and the related runner/report invariants.
- Add a minimal synthetic recovery check if an identified invariant is not currently covered.
- Run a short synthetic smoke generation with deterministic seed and inspect finite values, shape, path counts, quantile constraints, bridge diagnostics and reproducibility.
- Inspect the final diff and record exact commit, test command and result.
- Do not refactor unrelated code, tune model parameters or refresh/repair the frozen market dataset.

**Current status:** code patches are present; tests and a post-fix generator run have not been verified in the owner's local environment. Stage 0 is therefore open until evidence is recorded.

## 5. Stage 1 — first walk-forward audit

### 5.1 Walk-forward protocol

- Use expanding-window estimation. At every forecast origin (t), all inputs, thresholds, empirical archives and model parameters must be computed from observations available no later than (t).
- Require 756 prior valid observations for the primary EWMA HL20 proxy warm-up. If a series/horizon lacks sufficient matured history, skip that origin and report the reason; never backfill from future data.
- Generate forecasts on a fixed five-observation cadence. The five-step target is then non-overlapping; longer-horizon targets overlap and their uncertainty calculations must account for that dependence.
- Score realized outcomes only after the relevant horizon has fully matured.
- Preserve the native observation clock and actual target-end timestamp for each series.
- Freeze code, configuration, input-builder version, random-seed policy, path count and scoring definitions before the first run.
- Store immutable forecast vintages, input JSON hashes, generator/config hashes, data cutoffs and run metadata. Large arrays and raw/runtime data remain local-only.

### 5.2 Development and sealed evaluation periods

A second evaluation after tuning is meaningful only if it is not a replay of the same observations used to choose the fixes.

Therefore split each series chronologically into:
- **Development WF:** the earlier eligible origins, used for the initial audit and to identify one failure mechanism.
- **Sealed final WF:** the latest 20% of eligible origins, reserved for the single post-tuning confirmation.

Purge at least 240 source observations between the final development origin and the first sealed evaluation origin so that no development target overlaps the sealed period at the longest horizon. The sealed period is not inspected during diagnosis or tuning.

If the final segment has inadequate effective support, do not shrink the purge or move the boundary after seeing results. The relevant horizon remains UNRESOLVED. Report the exact origin counts and effective support before interpreting scores.

### 5.3 Unconditional Monte Carlo baseline

The baseline is a multivariate moving-block bootstrap of the historical aligned joint-return panel, with:
- the same as-of cutoff and eligible series;
- the same path count, horizons and block length as the current generator;
- joint return vectors sampled together;
- no scenario-specific quantile bridge and no conditional Probability Input quantile constraints.

This is a genuine unconditional baseline, not a deliberately weak independent-Gaussian straw man. Its limitations must be disclosed: a fixed historical block bootstrap cannot create unseen structural breaks and may not preserve dependence beyond the sampled block structure.

### 5.4 Current conditional generator

At every origin, the proxy builder creates one valid Probability Input JSON and the current generator produces the joint ensemble. The conditional and unconditional runs use the same origin dates, horizons, path count and evaluation targets. Use common random numbers / matched resampling seeds where technically feasible to reduce noise in paired comparisons; record when exact pairing is impossible.

### 5.5 Minimal PIT proxy input v0

The first proxy is deliberately simple. Its purpose is to test the complete input-to-generator chain without introducing a large feature-selection exercise.

Primary state variable:
- causal EWMA volatility with half-life 20 observations (HL20).

Reference level:
- median of the previous 756 valid HL20 estimates, using only observations available by (t).

Scale ratio:
[
r_t = \frac{\sigma_{HL20,t}}{\operatorname{median}(\sigma_{HL20,t-756:t-1})}.
]

For each instrument and horizon (h), form the historical cumulative-return archive from windows that are fully matured by origin (t). Compute its empirical q05/q25/q50/q75/q95. The proxy forecast quantiles are centered on the historical median and scale the deviations from that median by (r_t):
[
q_{p,t,h}=m_{t,h}+r_t(q^{hist}_{p,t,h}-m_{t,h}).
]

This is a transparent scale-only proxy, not a claim that volatility rank predicts future returns or that the empirical quantiles are a validated forecast. It uses one neutral scenario with probability 1.0; scenario narratives/probabilities are deliberately excluded from v0 so that scenario-probability quality is not confounded with the first generator audit.

The builder must:
- use only matured historical windows and past-only volatility estimates;
- enforce quantile ordering and finite values;
- record archive size, scale estimate, reference window, scale ratio and exact as-of cutoff;
- fail closed or omit an unsupported horizon when its archive is inadequate;
- never use full-sample EDA tables, retrospective regime labels or future observations;
- emit the existing Probability Input schema without adding fields.

HL60, RV20/RV60, continuous volatility rank, recent returns and cross-asset dependence may be emitted as diagnostics, but are not additional proxy inputs in v0. They can be considered only after the first audit identifies a specific need.

## 6. Audit metrics — what each test answers

No single test validates a generator. Metrics are grouped by the question they answer.

### 6.1 Numerical and contract invariants — hard gates

- Input JSON validates against its pinned schema; scenario probabilities sum to one; quantiles are finite and ordered.
- Generated paths have the declared shape, finite values, valid labels and exact path counts.
- Repeated runs with the same input/config/seed are reproducible within declared numerical tolerance.
- Quantile bridge output matches the declared marginal checkpoint constraints within a predeclared Monte Carlo tolerance.
- No look-ahead: perturbing observations strictly after (t) must not change the proxy JSON or forecast generated at (t).
- Memory preflight and configured runtime budgets are respected.

A hard invariant failure blocks scoring and produces DEAD for that implementation version until corrected. It does not imply that the entire modelling family is impossible.

### 6.2 Marginal predictive distributions

**CRPS — Continuous Ranked Probability Score.** Compares the entire forecast distribution with the realized value. Lower is better. It rewards both calibration and useful concentration; it is not just a check that q05/q95 match.

**Quantile loss.** Scores q05/q50/q95 separately. It tells us whether the lower tail, center and upper tail are being estimated well. Lower is better.

**PIT — Probability Integral Transform.** For a continuous calibrated forecast, evaluate the forecast CDF at the realized outcome. Across many forecasts, PIT values should be approximately uniform. A U-shaped histogram suggests forecasts are too narrow; a hump suggests forecasts are too wide; skew suggests bias. For finite Monte Carlo ensembles, use randomized ranks / randomized PIT to handle ties.

### 6.3 PIT dependence and calibration tests

**Berkowitz test.** Transform PIT values through the inverse normal CDF. Under correct calibration, the transformed values should have mean zero, variance one and no serial dependence under the test specification. The likelihood-ratio test checks these restrictions jointly. It is a diagnostic, not a magic certificate: overlapping multi-step forecasts and small samples can distort its assumptions.

**Ljung–Box.** Tests whether a sequence has autocorrelation up to selected lags. Apply it to transformed PIT values and tail-exception indicators, not as a generic test that raw returns are normal. Use predeclared lags 5, 10 and 20. For overlapping horizons, use non-overlapping diagnostic origins or dependence-aware bootstrap inference.

**Kupiec POF.** Tests whether the observed frequency of VaR exceptions matches the nominal rate. Apply separately to lower- and upper-tail 5% exceptions. It checks frequency, not whether exceptions cluster. A non-rejection is not proof of calibration, especially with few exceptions.

A tail test is not decision-grade unless there are at least 30 effective exception clusters in the evaluated sample. Below that, show counts and intervals but mark the test support-limited. Never interpret a large p-value from three tail events as evidence of safety.

### 6.4 Joint distribution and cross-asset dependence

**Energy Score.** Multivariate analogue of CRPS. It compares the joint forecast distribution of the four-dimensional return vector with the realized vector. Lower is better. It can be relatively insensitive to some dependence errors, so it is not used alone.

**Variogram Score.** Checks pairwise structure by comparing forecast and realized pairwise distances across instruments. It is more directly sensitive to dependence misspecification. Use a predeclared power (p=0.5) as primary and (p=1) as sensitivity. Lower is better.

Report Pearson and Spearman dependence diagnostics, but do not use sample correlation alone as proof of correct joint tails.

### 6.5 Tail-event probability

**Brier Score.** For a defined event (for example, cumulative return below a past-only q05 threshold), compare the forecast event probability with whether the event occurred. The score is ((p-y)^2), where (p) is the forecast probability and (y) is 0 or 1. Lower is better. Thresholds must be calculated using only matured history at the forecast origin.

### 6.6 Temporal and path diagnostics

**Stylized Facts** are not one statistical test. They are a predeclared checklist of empirical properties that generated paths should reproduce within uncertainty:
- ACF of absolute and squared returns;
- non-overlapping block-RMS persistence;
- volatility clustering and duration;
- skewness, kurtosis and tail quantiles;
- left/right tail-event clustering;
- cross-asset dependence;
- pathwise maximum drawdown and cumulative-return distributions.

Report the empirical value, generated distribution/interval and discrepancy. Use them to locate structural failures and to reject materially implausible path behavior. Do not tune the model to match every full-sample statistic exactly.

### 6.7 Moment and horizon consistency

Check that 5/20/60/120/240 checkpoint distributions come from the same generated paths and are coherent under temporal aggregation. Compare simulated multi-horizon moments and quantiles with realized outcomes; do not fit each horizon independently and then call the result one coherent process.

Mean, variance, skewness and kurtosis are diagnostics, not sufficient validation. Heavy tails and small effective samples make higher moments noisy.

## 7. Statistical inference and comparison rules

- Primary score family: marginal CRPS at horizons 5 and 20 for the four eligible series. Report every series/horizon cell and an equal-weight summary across the four economic domains; related representations are not double-counted.
- Joint Energy and Variogram Scores are co-primary structural checks at horizons 5 and 20. Horizon 60 is secondary; 120/240 are exploratory unless support demonstrates otherwise.
- Quantile loss, Brier, PIT/Berkowitz, Ljung–Box, Kupiec and stylized facts are calibration/diagnostic gates. No metric is allowed to rescue a material failure in another essential layer.
- Define skill relative to the unconditional baseline as:
[
\text{Skill}=1-\frac{\text{Score}_{conditional}}{\text{Score}_{unconditional}}.
]
Positive skill means the conditional generator has a lower (better) score.
- Use paired moving-block bootstrap intervals over forecast origins, preserving temporal dependence and the pairing between baseline and candidate. Primary block length is at least the forecast horizon; run shorter/longer block sensitivity where effective support permits. Use at least 1,000 replicates and record the seed.
- Apply Holm correction within the predeclared primary marginal-score family. Do not screen extra features/models/horizons and then report unadjusted winners.
- Report raw score differences, relative skill, 95% intervals, origin count, effective support and event/cluster counts. Statistical significance and practical size are separate.

A provisional minimum practically useful gain is **2% relative improvement** in the equal-weight primary CRPS summary. This is an operational decision margin, not a universal statistical constant. It prevents a tiny but statistically detectable score change from being called a meaningful improvement. The owner may revise it only before the first WF run, never after seeing results.

## 8. GO / DEAD / UNRESOLVED

Verdicts apply to a specific frozen implementation and declared use. They do not prove that every model in a family is good or bad.

### GO — eligible to proceed as a validated candidate

All must hold:
1. Stage 0 hard invariants pass; no unresolved look-ahead or contract defect.
2. On the sealed evaluation, primary equal-weight CRPS skill is at least +2%, with the paired 95% block-bootstrap interval entirely above zero after the predeclared multiplicity correction.
3. No primary instrument/domain has a statistically reliable material deterioration; joint Energy and Variogram Scores do not show a material degradation.
4. PIT/coverage/tail diagnostics show no repeated, material calibration failure in adequately supported primary horizons.
5. Stylized-fact diagnostics show no material structural contradiction in temporal dependence, cross-asset dependence or pathwise risk.
6. Results are not driven by one short episode, one series or one arbitrary bootstrap block length.

GO means "validated research candidate for further controlled use", not automatic production integration or permission to change Portfolio Agent behavior.

### DEAD — close this implementation path

Any one of the following, with adequate support and reproducible evidence:
- a critical numerical, contract or look-ahead defect remains after the permitted correction;
- the conditional generator is materially worse than the unconditional baseline on primary proper scores, with the 95% interval supporting deterioration;
- the conditional generator's primary skill is practically equivalent to the baseline within the predeclared ±2% margin, with adequate support, while adding material complexity and no compensating calibration/path benefit;
- repeated material miscalibration or path-structure failure persists across primary horizons/domains and is not explained by a documented support limitation.

Non-significance alone is never DEAD. A wide interval crossing both meaningful improvement and meaningful deterioration is UNRESOLVED.

### UNRESOLVED — evidence cannot distinguish the alternatives

Use when:
- confidence intervals cross zero and the ±2% practical margin;
- effective support or tail-event counts are inadequate;
- conclusions change materially with reasonable block lengths or origin choices;
- marginal scores improve but joint/path diagnostics materially conflict, or vice versa;
- results depend on one episode, one related representation or one unsupported horizon.

UNRESOLVED is a real result. It blocks promotion and does not authorize another tuning cycle.

## 9. Fine-tuning budget and second WF

The existing generator gets **exactly one consolidated fine-tuning iteration** after the first audit.

1. Close the first WF audit and identify the single most important failure mechanism (or a tightly coupled set of defects).
2. Write a short remediation specification with the exact code/config changes and predicted metric effect.
3. Implement that one approved remediation batch. No opportunistic feature additions, repeated parameter search or serial "one more tweak".
4. Freeze code, configuration and scoring before opening the sealed final WF.
5. Run the second WF once on the sealed period.
6. Issue GO / DEAD / UNRESOLVED. No further tuning of this implementation after seeing the second WF.

If the current-generator path is DEAD or remains UNRESOLVED after its one allowed iteration, close that path. Do not quietly spend another tuning round. The alternative statistical-model path is a separate model-development program with its own frozen candidate set and walk-forward validation; it is not covered by the old generator's one-iteration budget.

## 10. Alternative model path if the current generator is rejected

Classical statistical/ML methods are valid candidates. Build a small comparison ladder rather than implementing every named technique at once:

1. **ARMA-GARCH with Student-t innovations** — interpretable conditional mean/scale baseline.
2. **Filtered Historical Simulation (FHS)** — GARCH-filtered innovations resampled empirically; compare innovation distributions such as Student-t / skew-t only when supported.
3. **KDE marginals + Student-t copula** — flexible marginal shape with explicit joint tail dependence.
4. **GARCH + EVT + Vine Copula** — advanced candidate only if threshold stability, tail support and pair-copula estimation are defensible.
5. **Scenario trees with copulas and moment matching** — later multi-stage representation, after daily process and aggregation consistency are established.

Vine copulas can use different pair-copula families, including Student-t; Vine and Student-t are not mutually exclusive at the same abstraction level. KDE does not solve tail estimation by itself. EVT is not accepted merely because the data are heavy-tailed: threshold stability and effective exceedance support are mandatory. Moment matching is a constraint/diagnostic, not proof of realistic paths.

The first new-model comparison should keep the candidate count small and compare every frozen candidate against the same unconditional baseline and sealed walk-forward protocol. HMM and the zero-coupon yield curve remain backlog items; they are not part of this sprint.

## 11. Deliverables and checkpoints

| Checkpoint | Deliverable | Exit condition |
|---|---|---|
| C0 — Bug verification | Regression results, synthetic smoke report, exact code/version hashes | All hard invariants pass |
| C1 — WF specification freeze | Origin map, development/sealed split, proxy-builder version, frozen config and score plan | No unresolved leakage or scoring ambiguity |
| C2 — First WF audit | Baseline-vs-current report with all metrics, uncertainty and failure attribution | Audit reviewed; one remediation decision recorded |
| C3 — One fine-tuning iteration | Approved remediation note, code/config diff and focused tests | One frozen candidate; no further tuning budget |
| C4 — Second WF | Sealed-period post-tuning report | GO / DEAD / UNRESOLVED issued |
| C5 — Architecture decision | Close current path or open separate statistical-model program | Owner-approved next scope |

Required human-readable reports live under `docs/reports/` or `docs/research/`. Methods, code, tests and configs are committed before owner-side local runs. Raw data, generated path arrays and runtime CSV/DB files remain local-only.

## 12. Explicit non-goals

- No changes to the Probability Input schema or the one-JSON generator boundary.
- No automatic use of EDA reports as additional generator inputs.
- No data refresh, repair, rewrite or broad re-audit.
- No HMM, yield-curve features, LSTM or Transformer in this sprint.
- No portfolio optimization, allocation recommendation or production release.
- No assumption that passing a synthetic test validates the local market dataset.
- No repeated fine-tuning after the single permitted iteration.

## References supplied for the candidate-model branch

- He & Zhang (2024), vine-copula scenario-tree generation: https://onlinelibrary.wiley.com/doi/10.1002/for.3112
- Altun et al. (2018), filtered historical simulation and innovation distributions: https://www.mdpi.com/1911-8074/11/1/7
- Berkowitz (2001), testing density forecasts.
- Kupiec (1995), techniques for verifying VaR forecasts.
- Christoffersen (1998), evaluating interval forecasts.
- Gneiting & Raftery (2007), proper scoring rules.
- Diebold & Mariano (1995), comparing predictive accuracy with dependent forecast errors.
- Politis & Romano (1994), stationary bootstrap.
