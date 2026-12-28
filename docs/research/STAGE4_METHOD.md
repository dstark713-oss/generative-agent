# Stage 4: Robustness and Effective Support

**Design status:** owner-approved 2026-12-28. This is a fixed falsification/continuation gate for the bond-domain candidate retained after Stage 3A. It is not independent external confirmation: the candidate was noticed after inspecting the same frozen six-series sample.

## Objective and decisions

Determine whether the preliminary Russian government-bond conditional-shape observation is robust enough to justify the daily-process and path-closure work in Stages 5 and 6, or whether the candidate is dead / not identifiable.

The result must be one of:

- **DEAD:** practical equivalence is affirmatively established within the predeclared Stage 3A margins, the result is not rescued by alternate volatility specifications or threshold schemes, and the prequential comparison gives no meaningful proper-score or tail-calibration advantage. Failure to reject a difference is not equivalence.
- **GO TO PASS B / STAGES 5–6 BASIS:** the effect has coherent direction across threshold schemes, is not solely an artifact of one volatility measurement, continuous-rank diagnostics are directionally consistent, chronological proper-score evidence is not materially worse, and effective support is at least grade B. This is a basis for deeper testing, not model acceptance.
- **UNRESOLVED:** uncertainty is too wide, the result is specification-dependent, support is grade C/D, or evidence is descriptive without a reliable utility signal. Do not call this DEAD.

No cross-asset universality requirement applies. The hypothesis may be bond-domain-specific.

## Scope and evidence hierarchy

- **RGBI is the primary target series.**
- **RGBITR is a related representation/consistency check**, not an independent replication. Never pool its observations, episodes, blocks or p-values with RGBI to increase support.
- Other four Stage 3A series are not part of the Stage 4 primary decision family. No requirement is imposed that their distributions resemble bonds.
- The frozen dataset is read-only. No refresh, rewrite, repair, new data or broad audit.
- Preserve each series' native observation clock.

## Point-in-time state construction

For each series and scale specification, classify the scale at origin t against expanding quantiles computed strictly from prior scale observations. Require at least **252 prior valid scale observations**. The target innovation is the next available one-step return divided by the scale known at origin t; no future/current leakage is permitted.

Four states are used:

| Scheme | Low | Normal | High | Extreme |
|---|---|---|---|---|
| Primary | <= P50 | P50–P80 | P80–P95 | > P95 |
| Alternative 1 | <= P40 | P40–P75 | P75–P90 | > P90 |
| Alternative 2 | <= P60 | P60–P85 | P85–P97 | > P97 |

Quantile ties are assigned deterministically using the stated inclusive lower boundary and strict upper boundary. Store the causal percentile rank of current scale relative to prior observations as a continuous diagnostic; do not replace the discrete state analysis with a fitted model.

## Scale specifications

Pass A uses a deliberately small fast screen:

1. EWMA variance proxy, half-life 20 (Stage 3A primary comparator).
2. EWMA variance proxy, half-life 60.
3. Trailing RMS realized volatility, window 240.

All are fixed/non-trained and past-only. No parameter optimization, GARCH, HMM, boosting, fitted splines or model search. Additional approved candidates (EWMA HL5/HL120, RV5/RV20/RV60 and non-overlapping RV5/RV20) are deferred to Pass B only if Pass A survives.

## Distributional and rank diagnostics

For each series / scale / threshold scheme / state report:

- valid standardized innovations;
- q05, q50, q95, skewness and excess kurtosis;
- P(z < -2), P(z > 2), P(z < -3), P(z > 3);
- left/right tail-event counts and 20-observation declustered tail clusters;
- unique non-overlapping 20-observation blocks represented by the state.

Continuous-rank diagnostics use ten fixed percentile-rank bins and report the same shape/tail summaries. Also report rank association with z^3 and left/right tail indicators as descriptive monotonic diagnostics. No fitted functional form and no inference from terminal multi-day quantiles.

Primary contrasts are high-vs-normal and extreme-vs-normal. Low-vs-normal is secondary. RGBITR is reported separately as representation consistency.

## Stress episodes and effective support

A stress episode begins when the causal volatility percentile rank crosses above P80. It ends only after **20 consecutive observations below P80**. A new crossing before that cooldown completes belongs to the same episode. Tail-event clusters are declustered separately by direction: events less than 20 source observations apart belong to one cluster.

Report per series/specification:

- valid observations and non-overlapping 20-observation blocks;
- number of stress episodes;
- left/right tail events and declustered clusters at |z| > 2 and |z| > 3;
- share of high-rank observations belonging to the largest episode;
- effective-support grade.

Support grade is a diagnostic based on independent support units: A >=100, B 40–99, C 20–39, D <20. For low/normal states, support units are distinct non-overlapping 20-observation source blocks containing that state. For high/extreme states, report both such blocks and stress-episode count; the more conservative relevant count governs the grade. These bands are operational screening labels, not universal power guarantees. Tail claims additionally require actual tail-event/cluster counts. Resampling cannot manufacture tail support.

A/B support permits consideration of 5/20-observation Stage 5/6 work; C is diagnostic only; D means not identifiable on this sample. 60-observation estimates remain exploratory where support is weak; 240-observation claims are not made unless independent episode support justifies them.

## Prequential utility screen

Repeat pooled scale-only versus state-conditional empirical-innovation forecasts chronologically on common origins for the primary and alternative threshold schemes and the three Pass A scale specifications. At each origin both archives contain only innovations observed strictly before that origin. Conditional forecasts require at least 250 prior innovations in the corresponding state; pooled baseline requires 756 prior innovations.

Report paired improvements (positive = conditional shape has lower loss) for:

- raw-return CRPS and q05/q50/q95 quantile loss, obtained by scaling standardized scores by the origin's scale;
- standardized-innovation CRPS and quantile loss, unscaled, as a diagnostic to separate shape contribution from high-volatility risk weighting;
- empirical q05/q50/q95 coverage.

Use identical forecast origins for pooled and conditional models. Missing conditional forecasts are not silently imputed. Stage 4 Pass A is a screening pass; its uncertainty intervals are not an independent confirmatory test and do not erase Stage 3A post-selection/multiplicity limitations. Report paired block-bootstrap intervals at blocks 10/20/40 with a reduced, fixed 1,000 replicates for fast screening. Pass B, if justified, performs the full predeclared uncertainty work.

## Pass A execution and stopping

Pass A runs only RGBI and RGBITR, with RGBI primary and RGBITR separately reported as consistency. It evaluates the three scale specifications × three threshold schemes, continuous rank, support/episodes/tails and prequential scores. No other series can rescue a failed bond result.

Stop early only for an affirmative DEAD result with adequate support and equivalence evidence. If confidence intervals are wide or support is weak, return UNRESOLVED rather than DEAD. Otherwise return GO TO PASS B only when the robustness and support criteria above are met. Pass A does not authorize Stage 5/6 implementation automatically; it supplies the evidence and verdict for the next owner gate.

## Deliverables and boundaries

- Method: `docs/research/STAGE4_METHOD.md`.
- Pass A report: `docs/research/STAGE4_PASS_A_REPORT.md`.
- Runner/config/module/tests are separate implementation artifacts.
- No raw data, runtime CSVs, arrays, caches or local Parquet files are committed.
- No Probability Input field, generator interface, Portfolio Agent policy or production release is changed.
