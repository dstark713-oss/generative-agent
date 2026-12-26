# Regimes and Conditional Tails: Statistical Interpretation

**Status:** interpretation of the committed local empirical run in `REGIMES_TAILS_REPORT.md`. Descriptive evidence only. Not a forecast, calibrated probability table, strategy or path model.

**Scope:** six configured research series; 20-observation annualized rolling volatility; retrospective full-sample P50/P80/P95 state boundaries; forward cumulative log returns at 5/20/60/240 sessions. IMOEX/MCFTR and RGBI/RGBITR remain methodology-related pairs, not independent factors.

## 1. Executive conclusion

The most repeatable result is short-horizon and specific:

**At 5 sessions, the empirical frequency of crossing either unconditional q05 or q95 return thresholds rises monotonically from low to extreme starting-volatility state in all six series.** This is strong within-sample consistency. It is not yet a calibrated estimate of future tail probability because observations overlap, state labels are retrospective and uncertainty intervals do not account for serial dependence.

Beyond 5 sessions, the pattern becomes series- and direction-dependent. The 60- and 240-session results should not be compressed into a universal “higher volatility means higher future risk” rule.

State transitions and spell durations show persistence, but the 20-day rolling volatility measure creates mechanical persistence because adjacent observations share 19 of 20 daily returns. Lag-1 and lag-5 transition probabilities therefore overstate the evidence for latent state persistence.

Joint-tail estimates are mostly sparse. They are not ready to parameterize a multivariate tail model.

## 2. Strongest repeatable finding: 5-session tails

The table shows the observed probability of crossing the series- and horizon-specific unconditional q05/q95 threshold, conditional on the starting volatility state. Values are percentages.

| Series | Left tail: low → extreme | Right tail: low → extreme |
|---|---:|---:|
| IMOEX | 1.1% → 26.0% | 0.9% → 24.9% |
| MCFTR | 1.4% → 21.4% | 1.4% → 26.2% |
| GLDRUB | 1.7% → 31.0% | 2.1% → 16.8% |
| CNYRUB | 1.1% → 39.5% | 3.0% → 14.0% |
| RGBI | 1.6% → 15.0% | 0.6% → 31.3% |
| RGBITR | 1.9% → 15.0% | 0.8% → 31.7% |

The full state sequence is monotonic on both sides for all six series at this horizon. The effect is economically large, but its magnitude differs by series and tail direction. In particular, the bond-index series show a larger right-tail than left-tail increase in the extreme state; CNYRUB and GLDRUB show the opposite balance.

Interpretation:
- Starting volatility state contains useful information about the **scale and tail exposure** of the next 5-session return.
- It does not determine the sign of the return. Both left and right tails become more frequent in high/extreme states.
- These are threshold-crossing frequencies relative to unconditional q05/q95 cutoffs, not conditional quantiles and not direct estimates of scenario probabilities.

## 3. Longer horizons: conditional, not universal

At 20 sessions, extreme-state left-tail frequencies remain elevated for IMOEX (20.8%), MCFTR (20.6%), GLDRUB (49.7%) and CNYRUB (41.3%), but are much lower for RGBI (8.0%) and RGBITR (7.3%). Right-tail frequencies are elevated for IMOEX (24.0%), MCFTR (22.2%), RGBI (30.0%) and RGBITR (29.3%), but not for GLDRUB (7.1%) or CNYRUB (4.7%).

At 60 and 240 sessions, conditional tail probabilities are more heterogeneous. Some extreme-state distributions show very large right-tail frequencies, while others show predominantly left-tail exposure or sparse tail counts. These outcomes can reflect long-horizon drift, recovery paths, instrument-specific drivers and sample composition, not only volatility.

**Generator treatment:** use 5-session results as the clearest empirical evidence of state-conditioned tail scaling. Treat 20-session results as secondary, series-specific evidence. Treat 60/240-session conditional tails as weak or exploratory unless corroborated by subperiod and threshold-sensitivity analysis. Do not extrapolate the 5-session gradient mechanically to longer horizons.

## 4. State transitions and duration: persistence with a measurement caveat

One-session self-transition probabilities range roughly from 0.90 to 0.98 across series and states. This is not clean evidence of a latent persistent regime: rolling 20-session RV observations share 19 daily returns at adjacent dates. Five-session observations still have substantial window overlap.

At a 20-session lag, self-transition probabilities are more informative about persistence beyond the immediate overlap:
- Low-state self-transition: approximately 0.48–0.80 across series.
- Normal-state: approximately 0.36–0.54.
- High-state: approximately 0.29–0.44.
- Extreme-state: approximately 0.35–0.58.

The clearest common pattern is greater persistence of the low-volatility state than normal/high states. Extreme-state persistence is not consistently ordered and has smaller support. These are direct lag-20 conditional frequencies, not one-step Markov probabilities iterated over 20 days.

Duration estimates are uneven:
- Extreme-state spell counts range from 7 to 22 across the six series.
- Extreme-state completed-spell medians range approximately from 8 to 37 sessions.
- Means can be much larger than medians because a small number of long spells create a heavy right tail.

Do not turn these estimates into fixed duration parameters. The 20-day RV overlap smooths state boundaries and lengthens apparent spells; extreme-state samples are small; and spell distributions differ by series. Kaplan–Meier censoring treatment is useful, but it does not remove these limitations.

**Generator treatment:** volatility persistence is supported by the wider EDA, but this transition/duration table is not yet a clean latent-state kernel. Do not feed lag-1 transition probabilities or raw spell means directly into a path simulator as if they were unbiased state dynamics.

## 5. Joint tails: insufficient support for calibration

The report contains approximately 181–185 pair × joint-state cells per horizon. Only 13–18 cells per horizon contain at least 10 joint left-tail events, and only 13–17 contain at least 10 joint right-tail events.

Many cells have a usable total observation count but too few actual joint-tail events. A large cell count alone does not make its tail estimate reliable.

**Generator treatment:** retain joint-tail results as qualitative evidence and research diagnostics. Do not use the current cell-level estimates to calibrate a copula, joint crash probability or multivariate tail parameter. Ordinary correlations and these empirical joint-event tables answer different questions.

## 6. What is robust, suggestive and currently noisy

| Evidence | Assessment | Permitted interpretation |
|---|---|---|
| 5-session left and right tail frequencies rise from low to extreme state in all six series | Strong within-sample consistency | Starting volatility state is relevant to near-term tail scale |
| 20-session extreme-state tails | Mixed but often elevated | Series- and direction-specific evidence only |
| 60/240-session conditional tails | Heterogeneous | Exploratory; no universal horizon rule |
| Lag-20 state persistence | Moderate descriptive evidence | State persistence exists, especially for low state; magnitude needs robustness checks |
| Lag-1/lag-5 transitions | Contaminated by rolling-window overlap | Do not interpret as clean latent-state persistence |
| State duration distributions | Weak to moderate, series-specific | Descriptive ranges only; avoid fixed duration parameters |
| Pairwise joint-tail cells | Mostly sparse | Not suitable for quantitative multivariate tail calibration |
| Threshold robustness | Not yet tested for outcomes | Alternative cutoffs alone do not establish robustness |

## 7. Uncertainty and methodological limits

1. **Overlapping forward returns.** A horizon-h return uses many of the same daily observations as adjacent starting dates. Nominal n substantially exceeds the effective number of independent episodes, especially at 60/240 sessions.
2. **Wilson intervals are optimistic here.** They quantify binomial uncertainty under assumptions that do not hold for serially dependent, overlapping observations. Treat them as descriptive reference intervals, not final confidence bounds.
3. **Retrospective states.** P50/P80/P95 boundaries use the full sample. They are not point-in-time classifications and cannot be used as live state thresholds without recalibration.
4. **Series-specific boundaries.** “Extreme” means the upper 5% of that series’ own RV distribution. It does not mean the same absolute volatility across IMOEX, FX, gold and bonds.
5. **Threshold sensitivity is incomplete.** The report lists alternative RV cutoffs, but does not recompute transitions, durations and conditional tails under those alternatives. Robustness to state definition is therefore unknown.
6. **No subperiod stability test in this pass.** The estimates may be dominated by a few historical episodes. Their stability across eras remains open.
7. **Tail severity is a point estimate.** The reported expected-shortfall field repeats the mean return among observations beyond the threshold; it is not an independent estimator and has no uncertainty interval in this report.

## 8. Probability-generator handoff

Use this empirical layer as evidence metadata, not as forecast probabilities.

**Can inform the reasoning layer now**
- Current volatility context, once computed point-in-time using only available history.
- Qualitative scaling of near-term left and right tails by volatility state.
- Series-specific differences in tail asymmetry.
- A warning that volatility states and cross-market dependence are not independent.
- Explicit sample-support and uncertainty warnings.

**Must not be copied directly into forecast parameters**
- Full-sample state labels or thresholds as live state probabilities.
- Lag-1/lag-5 transition probabilities as latent-state transition kernels.
- Raw spell means/medians as duration hazards.
- Sparse joint-tail cell frequencies as copula or joint-crash parameters.
- 60/240-session conditional tail frequencies as universal horizon scaling.

**Required before quantitative integration**
1. Recompute conditional outcomes under alternative state thresholds, not just alternative cutpoints.
2. Compare rolling-RV states with less-overlapping or non-overlapping volatility measurements.
3. Test transition, duration and tail stability across historical subperiods.
4. Use dependence-aware uncertainty estimates, such as block bootstrap or episode-level resampling, with care around sparse tails.
5. Build point-in-time state classification and distinguish state uncertainty from return-path (aleatory) uncertainty.
6. Estimate joint dependence with adequate support before using a multivariate tail model.

The present result supports a conditional, dependent path-process architecture. It does not yet specify or calibrate that process. Forecast probabilities remain the responsibility of the reasoning/scenario layer and must be kept separate from historical empirical frequencies.
