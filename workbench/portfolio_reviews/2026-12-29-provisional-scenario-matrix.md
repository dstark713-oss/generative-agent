# Provisional Scenario Probability Review — 2026-12-29

**Status:** PROVISIONAL / NOT OWNER-APPROVED / QWEN AUDIT PENDING  
**Decision gate:** Daily Protocol Stage 4 completed as a reasoning draft; Stage 5 (Qwen audit) and owner approval remain open.  
**Repository state reviewed:** `main` at `84a51e27ba4fae60d4f1ff603c8de21fb2fc0a87`.  
**Market-data report:** `docs/reports/EDA_STATE_REPORT.md`, pushed 2026-12-29.  
**Previous probability vintage:** `workbench/probability_inputs/forecast_2026-12-28T085221Z_v1.json`, as_of 2026-12-26T23:59:00Z, weights 50/30/20.

## 1. Provisional probability matrix

| Scenario | Probability | Change vs prior | Working definition |
|---|---:|---:|---|
| sticky_inflation | **55%** | +5 pp | Inflation persistence, restrictive monetary conditions for longer, weak risk-asset repricing and gradual RUB depreciation risk. |
| disinflation | **25%** | -5 pp | Sustained easing in inflation, gradual policy-rate cuts, bond recovery and some erosion of RUB rate support. |
| external_shock | **20%** | 0 pp | External/geopolitical or export-revenue shock, higher volatility, pressure on RUB and Russian risk assets. |
| **Total** | **100%** | | |

These are subjective scenario weights for a proposed forecast vintage. They are not statistically calibrated frequencies, market-implied probabilities or model estimates. The five-percentage-point reweighting is a judgmental update, not a measured Bayesian posterior.

## 2. Evidence considered

### Quantitative market state

The refreshed EDA report indicates:
- IMOEX cumulative observed returns: approximately -3.43% over 20 observations, -15.47% over 60, and -25.37% over 240.
- MCFTR: approximately -5.65%, -2.18%, and -14.42% over the same horizons.
- CNY/RUB: approximately +0.57% over 5 observations, -0.82% over 20, -3.71% over 60, and +11.50% over 240.
- RGBITR: positive short-window observations (+0.72% over 5 and +0.95% over 20), but approximately -0.19% over 60 and -0.29% over 240.
- RGBI price index remains weak over the long window (approximately -8.81% over 240 observations).
- Gold/RUB remains weak over 20/60/240 observations (approximately -2.19% / -18.63% / -23.10%).

Interpretation: weak Russian risk-asset conditions persist; short-window bond recovery is not yet a confirmed long-horizon regime reversal. Recent CNY/RUB stability/decline does not erase the positive 240-observation currency return. The recent CNY/RUB realized volatility is below its longer window; the data do not show accelerating near-term FX volatility.

These are observed historical returns in the EDA report, not forward forecasts.

### Macro and policy evidence

- Bank of Russia on 18 Dec 2026 held the key rate at 14% and described current price pressure as elevated, with pro-inflationary risks dominating medium-term risks.
- Household inflation expectations increased in December (reported 13.8%, versus 13.5% in November).
- The December analyst macro survey points to a materially more benign 2027 path (including lower inflation and a lower average policy rate), but this is a forecast, not an observed outcome.
- The Bank of Russia's announced adjustment to FX operations for H1 2027 partially offsets planned FX purchases. It moderates one source of near-term RUB pressure; it does not eliminate the dependence on export receipts, fiscal flows and FX liquidity.
- Reuters reporting indicated lower 2026 oil-and-gas budget revenue versus the original budget plan, despite a better December revenue outlook.
- EU's 22nd sanctions package adds to structural trade, finance and settlement friction. This is a persistent risk factor, not proof of an imminent shock.

## 3. Rationale for the weights

**Sticky inflation: 55%.** Increased from 50%. The combination of elevated observed price pressure, rising household expectations and the Central Bank's risk assessment makes prolonged restrictive policy more plausible than the prior 50% weight implied. The weak long-window equity and bond-price evidence is consistent with a restrictive domestic financial regime. This does not imply a guaranteed RUB collapse: recent FX data and the H1 2027 FX-operation adjustment are counterevidence to a near-term disorderly depreciation thesis.

**Disinflation: 25%.** Reduced from 30%, but retained as a substantial alternative. The analyst survey and the possibility of demand cooling support eventual disinflation and gradual easing. However, the latest observed inflation expectations and Central Bank assessment do not yet confirm that transition. The short-term RGBITR recovery is supportive but insufficient to establish a durable bond bull regime.

**External shock: 20%.** Unchanged. Sanctions, export-revenue vulnerability and geopolitical uncertainty justify a material tail scenario. No sufficiently strong evidence was identified to raise its central probability solely from the current news flow. The 20% weight is a subjective central scenario allocation and does not adequately describe the full range of catastrophic tail events by itself.

## 4. Counterarguments and falsification conditions

Evidence that should raise the disinflation weight:
- sustained moderation in seasonally adjusted monthly inflation;
- falling household and business inflation expectations;
- Central Bank communication shifting toward a durable easing cycle;
- broad, persistent improvement in RGBI/RGBITR rather than a short-window bounce.

Evidence that should raise sticky-inflation weight:
- further increase in inflation expectations or renewed acceleration in underlying inflation;
- persistent domestic demand pressure and supply constraints;
- policy-rate expectations repricing higher;
- worsening fiscal/FX dynamics despite seasonal export-revenue support.

Evidence that should raise external-shock weight:
- material deterioration in physical export volumes or realized export receipts;
- new restrictions materially impairing settlement/export infrastructure;
- sharp RUB weakness coinciding with deterioration in bonds and domestic risk assets;
- a joint bond/FX stress regime rather than an isolated currency move.

## 5. Material limitations

1. Scenario probabilities and conditional quantile targets are expert judgments, not calibrated forecasts.
2. The current generator audit records that the quantile-bridge defects were patched, but regression tests were added and **not executed**, and no post-fix generator run was performed. No pre-fix tail/MDD result is decision-grade.
3. The bounded quantile bridge uses winsorization at target q05/q95. This creates point mass at the boundaries; it is not a validated extreme-tail model.
4. The generator retains a common historical rank copula across scenarios. Regime-specific dependence remains unresolved.
5. The block-length sensitivity concern (5 versus 20/60) remains untested; pathwise MDD robustness is not established.
6. No multi-seed Monte Carlo uncertainty intervals are available.
7. The joint bond+FX stress scenario remains under-specified. The 20% external-shock weight must not be interpreted as a complete tail-risk model.
8. The scenario forecast universe (MCFTR, RGBITR, CNY/RUB, Gold/RUB) does not directly model SBMM, SBCN or SBCB fund-level returns. This matrix cannot directly quantify the owner's actual portfolio risk.
9. EDA observations are historical market context and do not establish causal mechanisms or future return distributions.

## 6. Gate status and permitted use

- This document records the assistant's independent provisional view only.
- It is **not** an owner-approved probability matrix.
- Do not create or treat a Probability Input JSON as approved from this document.
- Do not run the generator from this document.
- Do not produce a final portfolio recommendation from this matrix.
- Qwen must independently challenge the probabilities, scenario definitions, missing scenarios, evidence quality, counterarguments and confidence. Owner approval is required after the audit.
- If Qwen disagrees, preserve the disagreement and resolve it explicitly; do not silently average probabilities.

## 7. Source pointers

- Refreshed EDA report: [EDA_STATE_REPORT.md](../EDA_STATE_REPORT.md)
- Previous Probability Input: [forecast_2026-12-28T085221Z_v1.json](../../workbench/probability_inputs/forecast_2026-12-28T085221Z_v1.json)
- Generator audit disposition: [GENERATOR_AUDIT_REVIEW_2026-12-29.md](../audits/GENERATOR_AUDIT_REVIEW_2026-12-29.md)
- Daily protocol: [DAILY_PROTOCOL.md](../../llm_memory/portfolio/DAILY_PROTOCOL.md)
