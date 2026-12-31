# Experimental Journal

Append-only record of experiments, data work, observations, decisions and open issues.
This is the project evidence log, not agent memory or a narrative status summary.

## 2026-12-26 — Initial MOEX daily OHLC ingestion and structural audit

**Work**
- Downloaded full available daily candles (`interval=24`) for six initial research series: IMOEX, MCFTR, GLDRUB_TOM, CNYRUB_TOM, RGBI and RGBITR.
- Ran the initial local Parquet structural audit and a compact follow-up inspection of seed values, flat candles, calendar gaps and first/last rows.

**Result**
- Six Parquet files present.
- No duplicate candle start timestamps in stored files.
- No OHLC invariant violations, malformed timestamps or non-positive OHLC values detected.
- Gold/RUB and CNY/RUB have no `volume` or `value` observations. This is acceptable for the current price-series research scope; these fields are not required inputs.
- Index series are not expected to provide traded volume in the same sense as securities. Do not treat zero index volume as evidence of missing market activity.
- MCFTR and RGBITR are close-only index series in practice: OHLC values are flat within each observation. Preserve them as close-only inputs; do not infer intraday range or volatility from the repeated OHLC fields.
- Weekend observations exist for IMOEX, RGBI and RGBITR. MOEX has introduced weekend index calculation sessions in 2026, so a weekend date is not automatically a bad timestamp. Older weekend observations (including early January 2003 in RGBI/RGBITR) remain unexplained and should not be silently reclassified as ordinary trading sessions.
- Gold/RUB and CNY/RUB end on 2026-12-25, consistent with no weekend trading in these series. Other series have later observations, including 2026-12-26; freshness must therefore be evaluated against each instrument's own expected publication/session calendar, not a universal `today - 1 day` rule.
- The observed calendar gaps are not, by themselves, proof of missing data. Calendar validation requires instrument-specific session semantics.

**Decision**
- Initial ingestion and basic stored-file integrity: provisionally accepted.
- Do not load IMOEXF, RGBIF, CNYRUBF or GLDRUBF futures proxies yet. Their available history is short (roughly a few years) and volume-based research hypotheses have not been established. Revisit only when a concrete hypothesis requires futures volume, basis, roll or liquidity information.
- No attempt to splice futures history into the underlying/index series.
- No broad repeat of this audit before every hypothesis or experiment. Reuse this audit and its decisions as the baseline. Run a new audit only when the underlying data/version changes, a new source or instrument is introduced, the schema/ingestion logic changes, or a specific hypothesis requires a targeted data-quality check.

**Open items**
- Clarify the semantics of historical weekend RGBI/RGBITR observations, especially the 2003 dates.
- Define instrument-specific freshness/session expectations for live-decision use.
- This is not a full certification for live decisions: point-in-time availability, authoritative calendars, source revisions and all session semantics have not been fully validated.

**Interpretation**
- The data is sufficiently clean to proceed with exploratory research that respects the limitations above.
- The unresolved calendar questions are recorded, not a reason to restart the entire audit for every subsequent experiment.

## 2026-12-26 — Historical RGBI/RGBITR weekend observations (2003) checked

**Question**
- Why do RGBI and RGBITR contain observations dated Saturday 2003-01-04 and Sunday 2003-01-05?

**Evidence found**
- A 2004 MICEX announcement states that RGBI had been calculated since 2003-01-01, that the index family included the total-return index, and that index calculations were performed continuously during bond trading as constituent-bond transactions occurred. Initial index values were set as of 2002-12-31. Source: [MICEX announcement, 2004-11-29](https://mondovisione.com/media-and-resources/news/micex-begins-to-calculate-indices-of-russian-government-bonds/).
- A historical daily RGBI series attributed to Moscow Exchange independently lists 2003-01-04 = 100.16 and 2003-01-05 = 100.88, followed by 2003-01-08 = 101.03. It also contains another Saturday observation, 2003-06-21. Source: [Forecast Economy, RGBI 2003](https://forecasteconomy.com/russia/indicator/rgbi/2003).
- MOEX's current index descriptions confirm the 2002-12-31 base date/value convention. Current weekend calculation sessions introduced in 2026 explain modern weekend records, but do not by themselves explain the 2003 records.

**Conclusion**
- The 2003 weekend dates are not isolated malformed timestamps introduced by our downloader: they appear in an independently published historical RGBI series attributed to MOEX, and the index itself was calculated from the start of 2003.
- The exact operational reason for those specific 2003 weekend observations was not established from the available public documentation. Do not claim that normal weekend bond trading occurred, and do not delete or shift the observations.
- For research, preserve the source dates and values as published. Calendar/session interpretation remains metadata, not a reason to mutate the price history.

**Decision**
- Close the 2003 weekend-date anomaly as non-blocking for the current research phase.
- No data repair, date shifting, weekend-row deletion or broad re-audit required.
- Keep instrument-specific calendar semantics and live freshness checks as a later Data Foundation task.

## 2026-12-26 — Initial research scope and context

**Research starting point**
- Begin with a limited representation of the market: dated news, external sources, accumulated knowledge and observed quantitative signals.
- Do not require a complete macroeconomic ontology, latent-state model, causal graph or prebuilt world model before research can begin.
- Form and investigate falsifiable hypotheses as explanatory gaps emerge. Expand the data foundation only when a research question requires it.
- Freedom to research and hypothesize does not authorize unreviewed changes to code, data or methodology.

**Initial research universe**
- Equity-market references: IMOEX and MCFTR.
- Government-bond references: RGBI and RGBITR.
- FX and gold references: CNYRUB_TOM and GLDRUB_TOM.
- Related index representations are not assumed to be independent replications.
- The universe is an initial research scope, not a permanent whitelist restricting later questions.

**Research boundary**
- The LLM role is evidence synthesis, hypothesis formation, source review and interpretation of research outputs.
- Statistical estimation, numerical probability calculation, simulation and model scoring belong to reproducible quantitative code.
- The research role does not make capital or allocation decisions.

**Open research work**
- Develop point-in-time data and feature panels with explicit source timestamps.
- Build calibration and evaluation methods against matured observations.
- Preserve source limitations and uncertainty rather than silently repairing or smoothing them.

## 2026-12-26 — Forecast distribution: quantiles, tails and path characteristics

**Clarifications**
- Forecast horizons are 5, 20, 60 and 240 trading days. These are evaluation horizons within the same 240-day forecast path, not four unrelated path simulations.
- Quantiles refer to the **forecast return distribution**, not historical instrument quantiles. Historical observations remain useful for baselines, model fitting, calibration and evaluation, but must not replace the agent's estimate of the future distribution.
- Quantiles are preferred to a manually enumerated set of arbitrary fixed return thresholds (for example, +5%, +10%, +25%) as the primary representation of the return distribution. The generator should receive enough distributional information to reconstruct/sample from the forecast distribution. Exact quantile levels, interpolation and tail extrapolation methods remain engineering/design questions.
- Extreme positive and negative outcomes are not treated as additional ordinary return-direction metrics. They belong in a separate **Tails** block.
- The Tails block should distinguish tail-event probability from conditional severity: how likely a tail event is, and how large the outcome is conditional on that event. Left and right tails are both relevant.
- Tail thresholds/event definitions must be explicit and consistent with the forecast distribution. Exact thresholds and parameterization remain open.

**Conceptual separation**
- Terminal-return distribution characteristics (direction probabilities, quantiles, distribution asymmetry and tail probabilities/severity) are distinct from path-dependent characteristics (drawdown depth/duration, stress timing/persistence and recovery).
- Two paths can have the same terminal return but materially different drawdowns and stress histories. The generator must preserve path information rather than reducing a forecast to terminal return alone.
- Epistemic uncertainty is not a market tail metric. Tails describe extreme outcomes under the forecast distribution; epistemic uncertainty describes uncertainty about the model/forecast itself. Keep epistemic assessment as separate forecast-quality metadata rather than merging it into the Tails block.
- Aleatory variability and epistemic uncertainty must remain conceptually distinguishable.

**Working metric groups (not a frozen schema)**
- Return direction.
- Forecast-distribution quantiles.
- Volatility behaviour.
- Distribution/trajectory asymmetry (precise definition still to be resolved).
- Left and right tails.
- Drawdowns and stress behaviour.
- Path dynamics.

**Open design questions**
- Select quantile levels and specify a numerically sound method for constructing a usable distribution between quantiles and beyond the outer quantiles.
- Define left/right tail events, thresholds, probabilities and conditional severity without duplicating the quantile representation.
- Define volatility-change baselines and mutually exclusive volatility states, if categorical probabilities are used.
- Clarify whether asymmetry refers to skewness of the terminal-return distribution, asymmetry of path shapes, or both.
- Specify path-dependent stress, drawdown, persistence and recovery measures.
- Keep this as conceptual design progress: no JSON schema, final field list or generator implementation is approved by this entry.

## 2026-12-27 — EDA priorities: historical statistical interpretation and bounded extreme-event validation

**Owner decisions**
- For 1998 extreme-event candidates, record the exact owner disposition: **"владелец посчитал дату не целесообразной для исследования"**. Do not spend further research effort validating those dates. This is an owner-set research-priority exclusion, not a claim that the observations are erroneous.
- **Statistical interpretation is a mandatory EDA completion stage.** It must investigate historical behaviour, not merely describe the latest snapshot. Historical RS and momentum structure are explicit priorities.
- **Extreme-event validation remains in scope**, but is deliberately bounded: use a proportionate check against the real-world news/event context and readily available sources. Do not pursue deep archival or candle-by-candle bureaucracy where the result will not materially improve the generator's JSON input.

**Required statistical interpretation focus**
- Historical RS and momentum distributions across 5/20/60/240-observation horizons.
- Persistence and duration of relative leadership; leadership rotation and reversal.
- Conditional outcomes following strong/weak momentum and positive/negative RS.
- Differences across high-volatility and normal-volatility observations, with sample-size and selection limitations stated.
- Stability across historical subperiods and rolling windows; distinguish robust recurring behaviour from crisis-specific effects.
- Report effect sizes, empirical frequencies/distributions and uncertainty/limitations. Historical frequencies are evidence for reasoning and calibration, not future probabilities or forecasts.

**Completion principle**
- Separate EDA implementation status, statistical-interpretation status and extreme-event-validation status. An unfinished bounded validation task must not automatically mark the entire EDA implementation incomplete.
- Prioritize work by whether it improves historical market understanding or the quality/reliability of the future generator input. Avoid work performed solely for procedural completeness.

## 2026-12-27 — Bounded news-context review of EDA extreme-return dates

**Scope**
- This is a lightweight historical-event context check, not a source-candle audit. Exact OHLC/source-feed reconciliation was not performed.
- 1998 candidates are excluded from further review by the owner decision recorded above.

**News/event context checked**
- **2008-09-16 to 2008-10-24 (IMOEX):** Russian trading suspensions and emergency measures occurred amid the global financial crisis, falling oil prices and the conflict with Georgia. The sharp September/October market moves have a clear real-world event backdrop. Sources: [RFE/RL, 2008-09-17](https://www.rferl.org/a/Russia_Suspends_Trading/1200785.html); [Bloomberg/Trading Economics archive, 2008-09-17](https://tradingeconomics.com/articles/09172008053437.htm).
- **2014-12-15 to 2015-02-03 (FX, gold/RUB and RGBI):** the ruble crisis, falling oil, sanctions pressure and the Bank of Russia's emergency 17% key-rate decision on 2014-12-16 explain the broad stress context and sharp repricing. Sources: [Bank of Russia, 2014-12-16](https://www.cbr.ru/eng/press/pr/?file=16122014_010920eng_dkp2014-12-16t01_04_09.htm); [Bank of Russia Financial Stability Review, 2014 Q4–2015 Q1](https://www.cbr.ru/Collection/Collection/File/8376/fin-stab-2014-15_4-1_e.pdf); [Reuters/RFE-RL, 2015-01-12](https://www.themoscowtimes.com/archive/russian-ruble-weighed-down-by-dropping-oil-price-and-fitch-downgrade).
- **2016-01-11 (FX/gold-related context):** oil fell to multi-year lows and the ruble weakened sharply after the New Year trading break. Source: [Associated Press, 2016-01-11](https://www.cbsnews.com/news/russian-ruble-starts-2016-trading-with-a-tumble/).
- **2018-04-09 (MCFTR):** new US sanctions triggered a sharp selloff in Russian equities and the ruble; the Bank of Russia later described the episode as a sanctions-driven volatility shock. Sources: [Reuters, 2018-04-09](https://www.investing.com/news/stock-market-news/rusal-shares-fall-31-percent-on-us-sanctions-1384040); [Bank of Russia Financial Stability Review](https://www.cbr.ru/collection/collection/file/8370/ofs_17-03_e.pdf).
- **2020-03-10 to 2020-03-24 (MCFTR, FX and bonds):** COVID risk aversion coincided with the breakdown of the OPEC+ production agreement and oil-price collapse. Russian equities, the ruble and OFZ yields repriced sharply; official Bank of Russia material documents the episode. Sources: [Bank of Russia Financial Stability Review, March 2020](https://cbr.ru/Collection/Collection/File/27859/LB_2020-49_e.pdf); [Bank of Russia Financial Stability Review, Q4 2019–Q1 2020](https://cbr.ru/collection/collection/file/27912/ofs_20-01_e.pdf); [Reuters, 2020-03-09](https://www.investing.com/news/commodities-news/update-15oil-plunges-25-hit-by-erupting-saudi-russia-oil-price-war-2084665).
- **2022-02-24 to 2022-05-12 (all affected series):** invasion-related repricing, sanctions, restrictions and staged reopening of Russian markets. The Bank of Russia documents the equity-market suspension from 2022-02-28 to 2022-03-21 and gradual reopening. FX and precious-metals markets had different trading arrangements from the equity market, so their observations must not be interpreted as if all venues were continuously open. Sources: [Bank of Russia Annual Report 2022](https://www.cbr.ru/collection/collection/file/46299/ar_2022_e.pdf); [Reuters/Bloomberg, 2022-03-24](https://news.bloomberglaw.com/capital-markets/russia-puts-floor-under-stock-market-selloff-as-trading-resumes).
- **2025-10-17 (MCFTR positive extreme):** Russian equities rallied on geopolitical optimism following a Putin–Trump phone call and a rebound in oil. Source: [Finmarket, 2025-10-17](https://www.finmarket.ru/analytics/6494652).
- **2026-02-02 and 2026-03-23 (gold/RUB):** global gold prices experienced sharp selloffs amid changing US rate expectations, dollar strength and Middle East-related inflation/rate concerns. Because GLDRUB_TOM combines gold and RUB effects, global gold news is context only, not a full explanation of the local RUB-denominated series. Sources: [Reuters, 2026-02-02](https://www.investing.com/news/commodities-news/slump-in-commodities-rattles-global-markets-4477829); [Reuters, 2026-03-23](https://www.marketscreener.com/news/gold-at-its-weakest-level-this-year-drops-5-on-rate-hike-bets-ce7e5edcdd8af727/).

**Disposition**
- The non-1998 extreme-date clusters have plausible, independently documented real-world event context.
- This review does **not** certify the exact source candle, close-to-close calculation, timestamp alignment or vendor methodology. No such claim should be made.
- For the current EDA/forecast-input objective, this lightweight event-context pass is sufficient to move on. Reopen a specific date only if it materially distorts a statistic or a later hypothesis depends on its exact validity.



## 2026-12-27 — Subperiod and volatility-conditional MOM/RS interpretation implemented

**Approved scope**
- Compare historical momentum and relative-strength distributions across fixed calendar subperiods: 2003–2007, 2008–2013, 2014–2019, 2020–2021 and 2022–2026.
- Compare subsequent same-horizon outcomes after trailing MOM/RS quintiles separately in normal-volatility and high-volatility observations.
- Produce a compact Q5-minus-Q1 forward-mean spread table and interpret the evidence in the generated report.
- Keep the analysis descriptive. Overlapping forward windows are dependent; quintile associations are not causal effects or point-in-time strategy results.

**Implementation**
- Added subperiod_distributions for each research series and eligible RS pair at configured 5/20/60/240-observation horizons.
- Added conditional_forward_by_volatility: per-series high-volatility flags use expanding past-only realized-volatility thresholds (default 20 observations, 90th percentile); pairwise RS is classified high-volatility if either member is flagged. Quintiles are formed separately inside each volatility regime.
- Added conditional_volatility_spreads to compare Q5 and Q1 forward mean outcomes within each regime.
- Added statistical_synthesis, which joins subperiod median/sign stability with volatility-conditioned Q5–Q1 contrasts for each series/pair and horizon. This is an evidence map, not a model score.
- The report now includes the new tables and interpretation constraints. Extreme-event language now reflects the bounded news-context review: plausible event context was checked, but exact source candles and vendor methodology were not certified.
- Local Parquet data remains outside Git. The checked-in report is regenerated by the user's local EDA run, not by CI.

**Validation**
- Added synthetic tests for subperiod coverage, both MOM and RS signal types, volatility-regime classification, quintile output and Q5–Q1 spread generation.
- CI status is to be checked after the implementation commits complete.


## 2026-12-27 — Conditional distribution dynamics: research-direction checkpoint

**Checkpoint status**
- The EDA and first `regimes_tails` empirical run have been reviewed together as evidence for the probability/path generator.
- CI for the current documentation interpretation is complete: workflow run `52007685843` succeeded.
- This entry records a research hypothesis and candidate next stage, not an approved implementation specification. No model features, targets, parameters, training procedure or JSON fields are frozen here.
- The next-stage choice is intentionally subject to independent review by the owner, this assistant, Qwen and Claude. Final selection is pending comparison of those four views.

**Empirical evidence re-read**

- Absolute-return lag-1 autocorrelation is positive across all six series (approximately 0.28–0.40), while signed-return autocorrelation is weak. Non-overlapping realized-volatility blocks also show persistence in several series/windows. The clearest dependence is in movement magnitude, not direction.
- Daily return distributions are strongly non-Gaussian and asymmetric. Skewness differs by series and can be dominated by a small number of extreme observations; tail estimates therefore require support and stability diagnostics.
- In the first `regimes_tails` run, 5-session left- and right-tail threshold-crossing frequencies rise monotonically from low to extreme starting-volatility state in all six series. This is the strongest common conditional-tail pattern found so far. It concerns tail scale/exposure, not return direction, and is not a calibrated forecast probability.
- At 20 sessions the conditional tail pattern is mixed by series and tail direction; at 60/240 sessions it is heterogeneous. No universal horizon-scaling rule is supported.
- Transition/duration estimates are not yet clean regime dynamics: adjacent 20-session rolling-RV observations overlap mechanically; the state thresholds in the first run are retrospective full-sample quantiles; lag-1/lag-5 transitions are especially contaminated. Lag-20 evidence is more informative but remains descriptive.
- Joint-tail state cells are mostly too sparse for multivariate tail calibration. Cross-market dependence is visibly state-sensitive in EDA, but the current joint-tail estimates are not ready to become generator parameters.
- Existing EDA also shows material differences in tail shape and volatility scale across instruments. IMOEX/MCFTR and RGBI/RGBITR are methodology-related pairs, not independent factors; GLDRUB_TOM combines gold and RUB effects.

**Owner's working hypothesis (not a specification)**

The owner proposes intensifying research on volatility, tails, asymmetry and volatility-defined states. Candidate future forecast quantities mentioned for exploration include VaR, binary volatility increase/decrease, volatility quantile/state probabilities and probability of crossing a lower-tail quantile. EWMA, GARCH, logistic regression and Ridge were named as possible simple baselines. These are ideas only: targets, features, model families, parameters and their relationships remain undefined. The intended sequence is conditional EDA and target design first, then simple quantitative models, walk-forward statistical evaluation, and Monte Carlo comparison of conditional versus unconditional path generation.

**Independent assistant hypothesis**

The most useful next object for the generator is not a collection of separate volatility labels or risk indicators. It is a **point-in-time conditional return-distribution process** whose scale, asymmetry and tail exposure evolve through time.

Working decomposition:
- conditional location/drift (likely secondary until evidence supports it);
- conditional scale/volatility dynamics;
- conditional innovation shape (left/right asymmetry and tail thickness);
- dependence of these components on recent volatility level, volatility change/acceleration, recent shock direction/magnitude and possibly the age of the current volatility episode;
- cross-market dependence as a later extension, not assumed independent or solved by pairwise correlations alone.

The key open hypothesis is that current volatility level explains a meaningful part of near-term distribution scale, but may not fully explain conditional shape. Volatility change, recent shock sign/magnitude and state age may contain incremental information about left/right tail imbalance and the persistence of stress. This must be tested against simpler baselines; it is not assumed to be true.

**Candidate next stage for independent review**

A bounded **Point-in-Time Conditional Distribution EDA and Target Design** stage:
1. Reconstruct volatility measurements and state features using only information available at each timestamp; compare overlapping rolling RV with less-overlapping/non-overlapping alternatives.
2. Test continuous volatility level/percentile, volatility change and acceleration, recent signed/absolute shocks, and volatility-episode age as separate conditional dimensions.
3. Estimate conditional distributions of future returns at 1/5/20 sessions first, with 60/240 as lower-support exploratory horizons. Separate left/right tail event frequency from tail severity; inspect conditional quantile curves and asymmetry.
4. Recompute the main effects across alternative state thresholds and historical subperiods; use block/episode-aware uncertainty rather than treating overlapping observations as independent.
5. Decide which forecast targets are genuinely distinct and useful to path generation. In particular, test whether VaR/tail probabilities can be derived from a forecast conditional distribution instead of becoming redundant parallel outputs.
6. Only after the empirical target/feature design is agreed, compare simple baselines (for example EWMA/GARCH for scale and regularized/GLM/quantile-regression baselines for distributional quantities). Model selection and walk-forward evaluation are a later stage, not part of this EDA checkpoint.

**Current research judgment**
- Prioritize conditional scale-and-shape dynamics over directional prediction or generic momentum signals.
- Do not assume discrete hidden states are necessary. Start with observable continuous conditional variables and empirical state buckets as diagnostics; hidden-state models remain a later competing hypothesis.
- Do not start cross-market joint-tail calibration until marginal conditional distributions and dependence-aware support are better understood.
- The generator's objective is coherent future paths. A collection of individually accurate horizon metrics is insufficient unless it can be translated into a temporally coherent path process.

**Next-stage decision**
- Candidate above is submitted for four-way review (owner / assistant / Qwen / Claude).
- Final next-stage selection is pending the two external model reviews. No code or model specification is authorized by this entry.
- **Episode checkpoint:** empirical interpretation and candidate research direction recorded; CI verified. This research episode is closed at the review checkpoint. Reopen for the four-opinion comparison and final next-stage selection; do not silently continue implementation in the meantime.

## 2026-12-27 — Research hypothesis approved: conditional daily process and aggregation closure

**Owner decision**
- The next research hypothesis is approved: investigate whether a point-in-time conditional daily return process can reproduce the observed multi-horizon return distributions and path-dependent market behaviour when simulated forward.
- The research object is the **conditional law of daily increments together with the evolution of the process state**, not a set of independently estimated terminal-return distributions at 5/20/60/240 sessions.
- The central identification question is whether conditional location, scale and innovation shape are sufficient to describe the daily process, and whether aggregation of that process is empirically consistent with observed outcomes across the existing horizons.

**Research questions**
- Does the shape of standardized daily innovations remain stable across observable point-in-time conditions after accounting for conditional scale, or does it change with volatility conditions and recent shock history?
- How much observed volatility-state persistence remains after separating it from mechanical overlap introduced by rolling volatility measurements?
- Can a daily conditional process reproduce the observed 5/20/60/240-session return distributions and path statistics, including drawdown behaviour, time under water, volatility clustering and time to tail events?
- How many effectively independent episodes support each conditional estimate, and which forecast horizons are empirically identifiable with the available history?

**Evidence discipline**
- Treat differences in terminal conditional distributions as diagnostics, not by themselves as proof that the standardized daily innovation law changes shape.
- Distinguish location, scale and shape effects; do not infer innovation-shape non-invariance solely from terminal quantile ratios across horizons.
- Use point-in-time information for conditioning. Separate mechanical persistence from genuine dependence with a surrogate process using the same volatility-window and state-construction procedure.
- Account for overlapping forward windows and episode dependence. Report effective episode support, not only row counts.
- Preserve 60/240-session analysis as exploratory where support is weak; do not interpret zero observed tail events as zero underlying risk.
- Treat related index/total-return series as dependent methodological variants, not independent replications. Do not infer an exact number of independent market drivers from pairwise correlations alone.

**Research direction**
- Combine Claude's scale-versus-shape identification question with Qwen's daily-process and aggregation-closure framing.
- A simple coherent daily process may be used as a null/baseline for the closure test; filtered historical simulation is a candidate, not an approved final model.
- The key acceptance test is whether simulated paths from the candidate daily process reproduce empirical horizon distributions and path statistics within appropriately estimated uncertainty. Any mismatch should be diagnosed by component rather than hidden by separately fitting each horizon.

**Scope boundary for this approval**
- This approval is for the research hypothesis and direction only.
- Conceptual decomposition in detail, research design, target/conditioning definitions, process architecture, statistical procedures, engineering plan and implementation scope remain open for the next discussion.
- No code, model, parameter, feature/target list, JSON contract change, or generator architecture is authorized by this entry.

**Checkpoint**
- Research hypothesis approved and recorded.
- This commit closes the current decision episode.
- Concept, design, architecture and engineering are explicitly deferred to the next work session. No further work is authorized in this episode.


## 2026-12-28 — Research plan approved: conditional daily process and aggregation closure

**Approval status**
- The owner approved the research plan following clarification of volatility measurement scales and EWMA treatment.
- This entry records the agreed research sequence and methodological boundaries. It does not authorize implementation beyond the separately approved stages.
- The research object remains a point-in-time conditional daily return process, including evolution of process state, evaluated through multi-horizon aggregation and path behaviour.

**Research sequence**

0. **Research design and operational definitions**
   - Freeze the point-in-time information boundary: every conditioning feature at date t may use only information available by the close of t; future returns and realized outcomes are stored separately as targets.
   - Specify exact timestamp alignment, warm-up, missing-data handling, volatility calculations, state assignment and sampling grids before constructing the panel.
   - Predefine the scale-versus-shape hypotheses and practical equivalence margins. Lack of statistical significance alone is not evidence for the scale-only null.
   - Define dependence-aware uncertainty and effective-support reporting before interpreting conditional effects.
   - Numerical equivalence margins and final operational support rules must be specified before the corresponding identification tests; they must not be selected after inspecting results.

1. **One-day exploratory data analysis**
   - Restrict this stage to daily returns.
   - Examine daily return distribution, sign and magnitude dependence, tail behaviour, skewness, volatility clustering and temporal stability.
   - Do not draw 5/20/60/240-session forecasting conclusions from this stage.

2. **Point-in-time panel construction**
   - Build a date-indexed panel whose predictors contain only information observable at the relevant date.
   - Keep future returns and realized volatility outcomes in separate target fields, with explicit horizon alignment.
   - Candidate trailing volatility measurements:
     - RV5, RV20, RV60 and RV240, each calculated from past daily returns ending at the information cutoff.
     - Fixed-grid non-overlapping RV5 and RV20 variants for diagnostics of mechanical overlap and persistence.
     - Original rolling RV20 retained as a comparison/control where useful.
   - Candidate EWMA measurements use fixed, non-trained settings during the initial identification stages. Use variance recursion with half-life parameterization lambda = 2^(-1 / h) and half-lives h = 5, 20, 60 and 120 trading sessions. These are diagnostic alternatives, not fitted submodels.
   - No parameter optimization or training of an EWMA volatility model in these stages. If EWMA later becomes part of the process dynamics, parameter estimation requires a separate point-in-time training and walk-forward protocol.
   - Compare candidate measurements for redundancy and incremental information; do not assume that a volatility lookback window must equal a forecast horizon.

3. **Scale-versus-shape identification**
   - Null hypothesis H0 (scale-only): conditional changes in daily return distributions are adequately explained by conditional scale; after scale normalization, standardized innovation shape is stable across the observable point-in-time conditions under test.
   - Alternative H1 (conditional shape): after scale adjustment, standardized innovation distribution shape varies systematically with point-in-time information such as volatility level/change or recent shock history.
   - Separate conditional location, scale and innovation shape. Do not infer shape changes solely from differences in terminal-return quantiles.
   - Decision outcomes:
     1. H1 is not supported and differences fall within pre-specified practical equivalence margins: retain H0 as the working baseline.
     2. H1 is supported robustly: retain conditional innovation shape as a modelling dimension for further research.
     3. Evidence is insufficient or unstable: classify the result as unresolved, not as confirmation of H0 or H1.
   - Use a simple scale-only construction as a null/baseline where appropriate. Filtered Historical Simulation is a candidate construction, not an approved final generator architecture.

4. **Robustness and effective support**
   - Recheck identified effects across alternative point-in-time volatility thresholds and measurement methods.
   - Primary discrete-state thresholds: expanding past-only P50/P80/P95, with states low (<P50), normal (P50–P80), high (P80–P95) and extreme (>P95).
   - Alternative threshold schemes: P40/P75/P90 and P60/P85/P97. Use a past-only expanding estimation window; the proposed initial warm-up is 252 trading sessions.
   - Preserve continuous volatility ranks/percentiles as diagnostics so results do not depend solely on discretization.
   - Report, by series, horizon and condition: valid start dates, non-overlapping forward blocks, distinct stress episodes, left/right tail event counts, concentration of observations in the largest episode and dependence-aware confidence-interval width.
   - Do not equate raw row counts with independent support. Define episode clustering and block construction explicitly; account for overlapping forward windows and dependence within stress episodes.
   - Provisional support labels may be used for communication (A: at least 100 independent blocks/episodes; B: 40–99; C: 20–39; D: fewer than 20), but these are diagnostics rather than universal guarantees of statistical power. Tail claims additionally require explicit event counts; resampling cannot manufacture tail support.
   - Use block/episode-aware uncertainty. Treat 60-session estimates as exploratory when support is weak; use 240-session estimates only where independent episode support justifies them, otherwise mark them as not identifiable.

5. **Daily process baseline**
   - Only after the conditional empirical structure is understood, define a simple coherent daily increment process and its state evolution as a baseline.
   - Keep conditional location, scale and innovation shape distinct.
   - Any fitted volatility dynamics or innovation resampling procedure must use point-in-time training data and a defined walk-forward protocol.
   - Do not assume IID innovation resampling preserves shock clustering; evaluate that limitation explicitly.
   - Cross-market dependence is a later extension, not a prerequisite for the initial marginal process.

6. **Aggregation closure and path validation**
   - Generate coherent daily paths from the candidate process and aggregate the same paths to 5/20/60/240 trading sessions.
   - Compare simulated and empirical horizon return distributions and path-dependent statistics, including drawdown depth/duration, time under water, volatility clustering and time to tail events.
   - Evaluate within appropriately estimated uncertainty and diagnose mismatches by location, scale, shape, state evolution or dependence.
   - Do not fit each forecast horizon independently to conceal a daily-process mismatch.
   - Treat 5/20 sessions as primary closure horizons; 60 sessions as exploratory subject to support; 240 sessions only where effective support is sufficient.

**Core methodological constraints**
- Predictor windows and forecast horizons are distinct concepts. RV5/20/60/240 are candidate summaries of past state, not one-to-one matches for 5/20/60/240-day forecasts.
- RV and EWMA variants are candidate measurements. Retain only those that demonstrate incremental information and stable behaviour.
- All conditioning and model fitting must respect point-in-time availability.
- Separate aleatory variability from epistemic uncertainty.
- Historical conditional frequencies are evidence for research and calibration, not automatically forecast probabilities.
- Related price-return/total-return series remain dependent methodological variants, not independent replications.
- No ML, hidden-state model, cross-market joint-tail calibration or production generator design is implied by approval of this research plan.

**Checkpoint**
- Research plan approved and recorded.
- No code, data pipeline, model, schema or generator implementation was changed by this plan commit.
- Next work begins with the operational details of Stage 0 and then the 1D EDA stage; later stages remain sequential and evidence-gated.


## 2026-12-28 — Research track context recovery

**Entry type:** retrospective reconstruction from the repository history and the owner's approved research sequence.

### Research track

- The research hypothesis approved on 2026-12-26 concerns the point-in-time conditional law of daily return increments, state evolution, multi-horizon aggregation and path behaviour.
- The approved sequence covered operational definitions, one-day EDA, point-in-time panel construction, scale-versus-shape identification, robustness/effective support, daily-process baselines and aggregation closure.
- Stage 1 (EDA_1D) was executed against the owner's frozen local series and its report was committed. Stage 2 PIT Panel and subsequent research stages are recorded in their canonical method/report files.
- Historical EDA, regimes/tails, calendar and futures-behaviour work remain supporting evidence. The dataset remains frozen; no refresh or repeat audit is authorized without a demonstrated material defect and explicit owner approval.

### Research infrastructure

- The EDA State Tool is a read-only descriptive report generator. It reads frozen local series and writes a research-context report; it is not a forecast or signal.
- Data ingestion, point-in-time alignment, statistical diagnostics and walk-forward evaluation are research infrastructure. Runtime datasets and generated arrays remain local-only.
- Former production runtime components were removed by the Research Only architecture reset. Historical research results remain archived.

### Current boundary at the time of this entry

- Research stages and their evidence are governed by the method files and current state in `llm_memory/system/STATE.md`.
- No data refresh, local data run or new validation result is implied by this retrospective entry.
- Research methods remain hypotheses until supported by reproducible statistical evidence.
## 2026-12-28 — Stage 1 EDA_1D completed; research status reconciled

**Execution evidence**
- The owner ran the standalone EDA_1D against the existing local Parquet series. The resulting report was committed on main as docs/research/EDA_1D_REPORT.md, commit 575f5eaf842331b178637ad95c3f3c07dd8e2d67 (2026-12-27 22:38:43 UTC).
- GitHub Actions run 52182457402 for that exact commit completed with conclusion success. This validates repository tests; it is not a second run against the owner's local Parquet data.
- The committed report covers six series, with no invalid dates or closes dropped by this EDA run:
  - IMOEX: 7,335 one-step returns, 1997-09-23 to 2026-12-26.
  - MCFTR: 2,540, 2016-11-21 to 2026-12-25.
  - GOLD/RUB: 3,116, 2013-10-23 to 2026-12-25.
  - CNY/RUB: 3,446, 2013-04-16 to 2026-12-25.
  - RGBI: 6,010, 2003-01-04 to 2026-12-26.
  - RGBITR: 6,005, 2003-01-04 to 2026-12-26.
- A one-step return is defined as the close-to-close change between consecutive available source observations. The elapsed calendar interval is retained; the step is not guaranteed to equal one calendar day. The report counts intervals longer than three calendar days and does not rescale those returns.

**Empirical findings**
- Signed-return lag-1 autocorrelation is weak: approximately -0.074 to +0.065 across the six series.
- Absolute-return lag-1 autocorrelation is positive across all six: approximately 0.276 to 0.399. Squared-return lag-1 autocorrelation is also positive: approximately 0.125 to 0.302.
- Fixed non-overlapping block RMS remains persistent in the reported samples. Lag-1 block RMS autocorrelation ranges approximately 0.374 to 0.721 for 20-observation blocks.
- All six one-step distributions are non-Gaussian with substantial excess kurtosis, approximately 13.99 to 177.05. Tail asymmetry differs by instrument; it is not one common market-wide shape.
- These results support persistent conditional scale / volatility clustering and weak linear directional dependence. They do not establish that standardized innovation shape changes conditionally, do not establish H1, and do not confirm H0.

**Artifact limitations**
- The committed Markdown report does not include the yearly stability table, extreme-observation table or explicit tail-event counts described in the method document. The method specifies local CSV outputs for these items under data/processed/eda_1d/; those local CSVs are not committed and were not independently inspected in this reconciliation. Do not claim those details are available in the GitHub report.
- Full-sample tail thresholds used for subperiod crossing shares are retrospective and cannot be treated as point-in-time states.
- The report's autocorrelations are descriptive; no iid-based significance or independence claims are made.
- EDA_1D does not construct a PIT panel, future-return targets, conditional volatility states, fit EWMA/GARCH, or run a walk-forward experiment.
- No dataset refresh, rewrite or repair was performed.

**Decision and next stage**
- Stage 0 operational definitions/research plan: approved.
- Stage 1 EDA_1D: completed and committed.
- Stage 2 Point-in-Time Panel Construction: next. The panel must preserve each series' native observation timestamps rather than forcing a global common-date intersection. Predictors must be computed using information available no later than the row's timestamp; future returns and future realized-volatility targets must remain separate from predictors and be aligned strictly after the cutoff.
- The approved candidate predictor set is RV5/RV20/RV60/RV240; fixed-grid non-overlapping RV5/RV20 diagnostics; rolling RV20 as a comparison; and fixed, non-trained EWMA variance measurements with half-lives 5/20/60/120. These are candidate measurements, not assumed useful predictors.
- Stage 2 must report warm-up, per-series valid row counts, target availability by horizon, missingness, elapsed-calendar-gap distribution and first eligible timestamp. The frozen dataset is read-only; no refresh or broad re-audit.
- H0 versus H1 scale-versus-shape identification is Stage 3, not completed by EDA_1D. It starts only after the PIT panel and target alignment have been specified and checked.
- The next owner-review deliverable is the bounded PIT panel specification (row clock, target horizons, forward alignment, gap handling and feature formulas). No Stage 2 implementation is authorized merely by the Stage 1 completion record.


## 2026-12-28 — Stage 2 PIT Panel implementation checkpoint

**Implementation**
- Added `src/generative_agent/research/pit_panel.py` and CLI entry point `scripts/research/run_pit_panel.py`.
- Added `config/research/pit_panel.yaml` with trailing RV windows 5/20/60/240, fixed non-overlapping diagnostics 5/20, fixed EWMA variance half-lives 5/20/60/120 with five-half-life warm-up, and forward horizons 1/5/20/60/120/240.
- Added `docs/research/PIT_PANEL_METHOD.md` and synthetic tests in `tests/test_pit_panel.py`.
- Predictors retain each series' native observation timestamps. No global common-date join, interpolation or calendar resampling is performed.
- Predictors use returns through and including timestamp t only. Future outcomes use exactly the next h observations, t+1 through t+h, and are written to a separate long-form targets file.
- Forward return is the sum of future log returns; forward RV is the RMS of those same future returns. Target end timestamp and actual elapsed calendar days are retained.
- Trailing RV is RMS of trailing one-step returns, not annualized. Non-overlapping RV diagnostics are populated only at complete fixed-block endpoints. EWMA is fixed, non-trained and withheld for five half-lives.
- Per-series audit reports feature valid counts, missing shares, first eligible timestamps, target coverage by horizon and elapsed-calendar-gap distribution.
- Runtime outputs are local-only under `data/processed/pit_panel/`; no market data or generated CSV was added to Git.

**Validation status**
- Synthetic regression tests were authored for strict forward alignment, exact target windows, predictor causality under future-data perturbation, complete non-overlapping blocks, native per-series clocks and horizon validation.
- Tests have not yet been executed. GitHub Actions was not dispatched; no CI pass is claimed.
- The owner's frozen local Parquet dataset was not read or modified by this implementation. The full panel has not yet been generated from local data.

**Next execution gate**
- Run `python -m pytest tests/test_pit_panel.py -q` locally. Resolve any synthetic-test failure before touching the local data.
- After tests pass, run `python scripts/research/run_pit_panel.py` against the existing frozen Parquet dataset, inspect the generated report and audit, and commit only `docs/research/PIT_PANEL_REPORT.md`. Keep CSVs local.
- Stage 3 H0/H1 identification remains not started and must use the validated panel and target alignment.


## 2026-12-28 — Stage 3A Scale-versus-shape: owner-data result reviewed

**Execution and artifacts**
- The owner ran `python scripts/research/run_scale_shape.py` against the frozen local dataset and committed the generated report at `docs/research/SCALE_SHAPE_REPORT.md`.
- The v0.2 method is recorded at `docs/research/SCALE_SHAPE_METHOD.md`; implementation is `src/generative_agent/research/scale_shape.py`.
- This entry supersedes the earlier Stage 3A checkpoint that said the owner-data run/report had not yet been received. The dataset was not refreshed or modified.

**Question and intended use**
- H0: after causal scale normalization, standardized daily innovation shape is sufficiently stable across the tested volatility states.
- H1: standardized innovation shape varies with the point-in-time volatility state.
- The intended downstream use is to determine whether conditional innovation shape deserves a place in a coherent daily return process and ultimately improves generated multi-horizon distributions and paths. The Stage 3A prequential comparison is the first forecast-utility check; it is not the final generator/path-closure test.

**Full-sample inference**
- Primary HL20 analysis found 0/144 Holm-adjusted primary difference tests rejected at block length 20.
- No primary TOST equivalence result passed. Therefore neither H1 nor practical equivalence/H0 is established by the full-sample tests. The result is unresolved, not evidence that all conditional shapes are identical.
- Descriptive state differences exist, but they are not promoted to confirmed conditional-shape effects. HL60, RV240 and location variants remain robustness views, not independent opportunities to select a positive result.

**Mandatory prequential forecast-utility check**
- The method explicitly required a chronological comparison of pooled scale-only empirical distributions against state-conditional empirical distributions, scored on common origins using CRPS, q05/q50/q95 quantile loss, calibration coverage and paired moving-block confidence intervals.
- RGBI: CRPS improvement = 1.261e-5; 95% block-bootstrap CIs were [4.3201e-6, 2.1854e-5] at block 10, [2.4650e-6, 2.4250e-5] at block 20 and [5.1392e-9, 2.7674e-5] at block 40.
- RGBITR: CRPS improvement = 1.5567e-5; corresponding CIs were [4.2659e-6, 2.8202e-5], [2.1546e-6, 3.0545e-5] and [5.8391e-7, 3.4904e-5]. Positive values mean lower CRPS for conditional-shape.
- The quantile-loss evidence is mixed, not a consistent improvement across q05/q50/q95. Overall conditional-shape coverage was RGBI 0.05241 / 0.50100 / 0.94426 and RGBITR 0.05647 / 0.50067 / 0.94509 against nominal 0.05 / 0.50 / 0.95.
- The prequential confidence intervals were not multiplicity-adjusted across the six series and multiple scores. The positive bond CRPS result is therefore exploratory. RGBI and RGBITR are related government-bond index variants, not independent replications. Their dependence does not invalidate a bond-domain observation, but it prevents counting them as two independent confirmations.
- Other instruments did not show a comparably consistent CRPS improvement. This is not a requirement that a useful effect generalize across asset classes.

**Decision**
- The broad claim that conditional shape improves forecasts across the full six-series universe is **not supported** by Stage 3A.
- The Russian government-bond observation is **not dead**. Retain it as a bond-domain candidate with preliminary chronological CRPS evidence, not as a confirmed model capability or production input.
- This research result does not authorize runtime changes. Production path-generation components were subsequently removed by the Research Only reset.

**What the approved research plan requires next**
- Stage 3A is not the terminal research stage. The approved 2026-12-28 research sequence continues with Stage 4 robustness/effective-support assessment, Stage 5 a simple coherent daily-process baseline, and Stage 6 aggregation closure/path validation.
- Stage 4 must test the identified per-instrument/domain effects under the already approved alternative point-in-time thresholds and scale measurements, continuous ranks, and dependence-/episode-aware effective support. It must not impose cross-asset universality or treat RGBI/RGBITR as independent replications.
- Stage 5 must define a coherent daily process only after the conditional empirical structure is understood, keeping location, scale and innovation shape distinct and respecting point-in-time fitting.
- Stage 6 is the direct generator-relevance gate: generate coherent daily paths, aggregate the same paths to 5/20/60/240 observations, and compare simulated versus empirical horizon distributions and path statistics under uncertainty. This is where conditional shape must demonstrate incremental path/distribution value against the simpler scale-only baseline. It is not replaced by Stage 3A's one-step CRPS result.

**Checkpoint**
- Stage 3A owner-data run and report review: complete.
- H0/H1 identification outcome: unresolved; no confirmed full-sample shape effect and no equivalence finding.
- Bond-domain prequential observation: retained as preliminary, requiring the approved robustness/effective-support and process/aggregation checks.
- Stage 3B / subsequent implementation remains gated by explicit review and owner approval. No new method, data mutation, JSON change or production integration is authorized by this journal entry.


## 2026-12-28 — Stage 4 robustness/effective-support design approved

**Owner decision**
- The Stage 4 v0.1 design is approved. Its immediate objective is to reach an evidence-based **DEAD**, **GO TO PASS B**, or **UNRESOLVED** verdict as quickly as practical.
- Stage 4 is a bond-domain investigation. No cross-asset universality is required.
- RGBI is the primary target. RGBITR is a related representation/consistency check, not an independent replication; never pool its support units or evidence with RGBI.
- The same frozen sample was used to notice/select the bond candidate after reviewing six series. Stage 4 can test robustness and effective support but cannot erase that selection history or count as independent external confirmation.

**Approved method**
- Causal four-state volatility classification from expanding past-only scale quantiles, with 252 prior valid scale observations:
  - Primary P50/P80/P95.
  - Alternatives P40/P75/P90 and P60/P85/P97.
- Pass A scale screen: fixed EWMA HL20, EWMA HL60 and trailing RMS RV240. Other approved measurements (EWMA HL5/HL120, RV5/RV20/RV60, non-overlapping RV5/RV20) are deferred to Pass B.
- Preserve continuous past-only volatility percentile ranks and report ten fixed rank bins; no fitted functional form or model search.
- Report state/rank-bin shape and tail summaries, high-vs-normal and extreme-vs-normal primary contrasts, with low-vs-normal secondary.
- Stress episode definition: begins on a causal volatility-rank crossing above P80; ends after 20 consecutive observations below P80. A crossing before cooldown completion remains in the same episode.
- Tail-event clusters are declustered by direction with a 20-source-observation separation.
- Effective support: A >=100, B 40–99, C 20–39, D <20. For low/normal states count distinct non-overlapping 20-observation source blocks; for high/extreme report both such blocks and stress episodes, and use the more conservative relevant count. These are screening bands, not power guarantees. Tail claims require actual event/cluster support.
- Prequential pooled-vs-state-conditional empirical forecasts use only prior innovations and common origins. Minimum archives: pooled 756, conditional state 250. Report raw-return and standardized CRPS/quantile-loss diagnostics and q05/q50/q95 coverage. Pass A uses 1,000 paired moving-block bootstrap replicates at blocks 10/20/40; full uncertainty work is deferred to Pass B.
- Pass A scope is RGBI primary and RGBITR separately as representation consistency. It does not impose cross-asset evidence.

**Decision rules**
- DEAD requires affirmative practical-equivalence evidence within Stage 3A margins, robustness across the screened specifications, adequate support and no meaningful prequential proper-score/tail-calibration advantage. Non-significance alone is not equivalence.
- GO TO PASS B requires coherent effect direction across threshold schemes, no dependence on one scale specification, directionally consistent continuous-rank diagnostics, no material prequential proper-score deterioration and at least grade B effective support.
- UNRESOLVED applies when intervals are wide, findings are specification-dependent, support is C/D, or descriptive differences lack reliable utility evidence.
- A/B support may justify considering 5/20 Stage 5/6 work; C is diagnostic only and D is not identifiable. Stage 5/6 are not automatically authorized by a Pass A result.
- No data mutation or changes to the research data foundation are authorized.

**Implementation sequence**
- Commit this design and journal entry before code.
- Implement only the fast Pass A screen, its focused synthetic tests, CLI/config and report. The owner runs tests and the local frozen-data command. Raw data and runtime outputs remain local-only.


## 2026-12-28 — Stage 4 Pass A implementation committed

**Implementation**
- Added `src/generative_agent/research/stage4.py`, CLI `scripts/research/run_stage4.py`, config `config/research/stage4.yaml`, and focused tests `tests/test_stage4.py`.
- Added implementation note `docs/research/STAGE4_PASS_A_IMPLEMENTATION.md`.
- The runner reuses the established frozen-data EDA loader and native-observation return construction. It reads the configured local Parquet histories but does not refresh, rewrite or repair them.
- Canonical configured series IDs are `rgbi` (primary RGBI) and `rgb_itr` (RGBITR representation check). They are analyzed separately; evidence/support is never pooled.
- Pass A runs the approved three fixed scale specifications × three causal threshold schemes for each bond series. It reports state and rank-decile distribution/tail summaries, high-vs-normal and extreme-vs-normal contrasts, 20-observation stress episodes, declustered tail events, non-overlapping block support and support grades.
- The prequential empirical forecast comparison uses prior-only pooled and state-specific archives, common forecast origins, raw-return and standardized CRPS/quantile-loss diagnostics, q05/q50/q95 coverage, and paired block-bootstrap intervals at 10/20/40 observations (1,000 replicates).
- RGBI shape-equivalence screening uses 90% moving-block intervals at block 20 (1,000 replicates) for both primary contrasts across all screened scale/threshold combinations. DEAD is an intersection-union gate: every required interval must fit inside its practical margin, support must be A/B, and prequential CRPS/tail-loss/calibration diagnostics must show no conditional-shape advantage. Non-significance alone cannot produce DEAD.
- GO TO PASS B requires coherent q05/q95 contrast direction across all screened cells, A/B support, a positive primary RGBI/HL20/primary-threshold raw-return CRPS interval at block 20, and no q05/q95 loss or coverage deterioration. All other outcomes remain UNRESOLVED.
- Eight focused synthetic tests cover causal ranks/states, next-return alignment, episode cooldown, contiguous block sampling, support grades, four-state contrasts, deterministic equivalence bootstrap and prequential archive/scoring behavior.

**Validation status**
- Code and synthetic tests are committed. They have **not** been executed in the owner's local environment; no test-pass claim is made.
- The owner's frozen Parquet dataset has not been accessed or run by the assistant. No Stage 4 report has been generated from local data.
- Next owner-side commands:
  - `python -m pytest tests/test_stage4.py -q`
  - `python scripts/research/run_stage4.py`
- Expected committed artifact after owner review: `docs/research/STAGE4_PASS_A_REPORT.md`. Runtime/raw data remains local-only.

**Boundary**
- Pass A implementation does not authorize Stage 5/6 code or changes to the research data foundation.


**Pass A implementation detail clarified**
- The automatic GO gate also requires directionally consistent continuous-rank diagnostics across all three scale specifications. These include rank association with standardized cubic innovations and left/right tail indicators, plus decile-rank trends in q05/q95.
- Paired prequential block intervals cover raw-return and standardized CRPS plus q05/q50/q95 quantile losses, using the same sampled source blocks across score columns. The report also shows common-origin score and coverage aggregates.
- The eight synthetic tests cover causal state/rank construction, next-return alignment, stress-episode cooldown, contiguous block sampling, support grades, four-state contrasts, deterministic equivalence bootstrap and prequential archive/scoring behavior.


## Stage 4 Pass A — owner-data result and decision (2026-12-28)

**Execution**
- The owner ran the Pass A experiment on the frozen local dataset and committed `docs/research/STAGE4_PASS_A_REPORT.md`.
- This result supersedes the earlier implementation checkpoint above that described the report and local run as pending. The earlier entry is retained as a historical record.
- Verdict: **UNRESOLVED**.

**Evidence**
- Primary comparison: RGBI, EWMA HL20, primary past-only expanding P50/P80/P95 state scheme.
- High-volatility versus normal-volatility observations show distribution-shape differences: skewness difference −5.113 (90% interval [−7.204, −0.433]); excess-kurtosis difference +65.536 ([+1.611, +95.919]); q05 difference +0.301 ([+0.011, +0.624]); q95 difference −0.197 ([−0.400, −0.003]).
- Effective support is inadequate in the regimes that matter most: high state has 15 stress episodes (grade D); extreme state has 3 (grade D). Low/normal support is grade A. Largest-episode concentration is 24.4% for high and 50.0% for extreme.
- Prequential pooled-versus-conditional primary raw-return CRPS improvement is +3.8361e−7, with 95% paired block interval [−9.0039e−6, +9.5788e−6], crossing zero. Standardized CRPS interval also crosses zero.
- q05 quantile loss deteriorates in the primary comparison; q95 coverage moves from 0.95071 to 0.94142. Continuous-rank diagnostics are not directionally consistent across scale specifications.
- RGBI and RGBITR remain related representations; their support and evidence are not pooled or counted as independent replications.

**Interpretation**
- The shape contrasts are descriptive/inferential evidence of differences in the primary sample, but the high/extreme regimes have weak independent episode support and the prequential forecast-utility gate is not passed.
- The result is **not DEAD**: practical equivalence has not been established with adequate support.
- The result is **not GO TO PASS B**: support is grade D in high/extreme states, the primary CRPS interval crosses zero, rank diagnostics are inconsistent, and quantile/tail calibration does not show a coherent advantage.
- UNRESOLVED means neither useful conditional-shape value nor practical equivalence has been demonstrated. It is not evidence that the effect is absent.

**Decision**
- Close Stage 4 Pass A as **UNRESOLVED**.
- Do not advance to Pass B, Stage 5 or Stage 6 on the current evidence. Any new experiment requires a separately justified hypothesis and explicit scope approval.
- Preserve the frozen dataset. No refresh, repair or broad re-audit.
- No production runtime or research data foundation is changed by this result.
- Full numerical tables, robustness cells and diagnostics are in `docs/research/STAGE4_PASS_A_REPORT.md`.


## 2026-12-29 — Statistical model validation program initially approved

The owner approved a bounded research program to evaluate the existing multivariate moving-block resampling approach, test whether point-in-time conditioning adds predictive information, and preserve a separate model-selection path if the current method is inadequate.

The initial plan bundled multiple components and was subsequently revised. Its durable principles remain:
- statistical methods must be tested on future realized observations, not judged from plausible simulated paths;
- use chronological walk-forward origins and strict point-in-time inputs;
- distinguish predictive scores, calibration, dependence, tail support and path behaviour;
- allow only bounded, predeclared remediation;
- preserve unresolved and negative results;
- do not treat synthetic tests as evidence of empirical model adequacy.

The detailed original sequence is superseded by the Research Only absolute MBB validation plan in `docs/research/PLAIN_MBB_ABSOLUTE_VALIDATION.md`.
## 2026-12-29 — Research memory and documentation structure established

- Established a compact repository-owned memory index, role instructions, governance, current state and learning policy.
- Separated current research state, historical evidence and chronological journal entries.
- Kept assistant collaboration calibration distinct from research method records.
- The 2026-12-30 Research Only reset supersedes the earlier multi-role structure and removes obsolete operational responsibilities.
## 2026-12-30 — MBB validation sequence revised

The first statistical experiment isolated the quantile bridge by comparing MBB with bridge against plain unconditional MBB on identical raw paths. The owner reviewed the real-data walk-forward report and rejected the bridge as an active component: it showed no demonstrated incremental value and several negative signals.

Plain unconditional MBB was retained as a research candidate, not certified as an adequate model. The owner explicitly required a separate absolute validation of MBB's own calibration and predictive properties. A relative comparison alone cannot establish that the winning candidate is good, and a weak comparator can hide an acceptable model.

The current validation question, metrics, tests and interpretation limits are specified in `docs/research/PLAIN_MBB_ABSOLUTE_VALIDATION.md`. The previously inspected sealed period is exploratory, not untouched confirmation. FHS remains a candidate for a separate model-selection program, not part of this MBB implementation.
## 2026-12-30 — Historical MBB bridge comparison completed

The owner ran the real-data walk-forward comparison between plain unconditional MBB and MBB with a quantile bridge, using identical raw MBB paths at every origin. The report was reviewed and the bridge was removed from the active research path.

Key findings:
- No primary marginal-CRPS comparison survived Holm correction.
- Bridge CRPS was worse in six of eight primary series/horizon cells and all eight development cells.
- The short-horizon Energy Score also deteriorated in the sealed segment.
- Calibration and tail support were insufficient for strong claims at several horizons.
- The operational decision was to retain plain MBB as the unconditional research candidate by parsimony, not to certify its absolute adequacy.

The full historical report is preserved at `docs/research/GENERATOR_WF_TEST1_REPORT.md`. It is an archived experiment result; its former production wrapper and bridge implementation are no longer active code.

## 2026-12-30 — Research Only reset and plain MBB absolute validation implemented

**Research Only reset**
- Removed the production path-generation service, scenario and daily operational wrappers, legacy JSON input schemas/examples/vintages, and obsolete operational documentation.
- Removed obsolete multi-role memory. `llm_memory/` now defines one Research Only role.
- Removed obsolete operational decision records from the journal and learning taxonomy.
- Preserved frozen data foundations, EDA, PIT Panel, Regimes & Tails, Scale & Shape, Stage 4, futures research and the historical bridge-comparison report.
- Preserved the mathematical MBB primitive in `src/generative_agent/research/mbb.py`; no scenario allocation, quantile bridge or production contract remains.

**Plain MBB absolute validation**
- Added `src/generative_agent/research/mbb_absolute_validation.py` and `scripts/research/run_plain_mbb_absolute.py`.
- Reuses the existing frozen-data loader, common panel and Test 1 origin calendar. No new data audit or refresh is performed.
- Primary tests: dependence-aware randomized PIT CvM; q05/q95 coverage with exact binomial and origin-block intervals; Berkowitz LR plus a separate block-bootstrap score test; Holm correction within predeclared test families.
- Additional diagnostics: CRPS and q05/q50/q95 quantile-loss intervals; Ljung–Box; q01/q99 coverage; Kupiec and Christoffersen; tail severity; ES support gate; FZ0 VaR/ES score; Energy and Variogram scores; joint-tail Brier; drawdown distribution scores and event Brier; cross-series Pearson/Spearman dependence error with block-bootstrap intervals.
- Main block length is 5; sensitivity lengths 3/10/20 are available through the CLI. The previously inspected sealed period remains exploratory.
- Added focused synthetic tests for the MBB primitive, scoring functions, calibration tests and fixed origin split. No test or CI result is claimed until execution is reported.

**Commits**
- `b6bbade` — Research Only reset.
- `1197b58` — Research Only architecture docs and restored historical bridge WF report.
- `091f256` — MBB research primitive and initial tests.
- `292c715`, `ddd58c5`, `7a35ce2`, `fc68db1`, `3df0643`, `6e9a45a`, `2bf024d`, `e6580ab`, `65dd0fd`, `4ae2af1`, `e53c1bc`, `c60e36a`, `dac0894`, `4fcea17`, `a365a74` — absolute WF implementation, inference refinements, dependence/event calibration, rolling-window support, drawdown scoring and tests.
- `479eccc`, `7c3950e` — removed obsolete operational decision references from the journal and architecture.

**Status:** implementation is on `main`; synthetic execution and the owner's local-data WF run remain pending. No production service, capital workflow or model-adequacy verdict exists.


## 2026-12-30 — Plain MBB WF boundary fix and resumable checkpoints

The first local execution completed all 247 origins but failed during tail-diagnostic aggregation. The defect was in the Bernoulli log-likelihood boundary handling shared by Kupiec and Christoffersen tests: using machine `tiny` as an epsilon did not keep `1 - epsilon` below one in floating-point arithmetic, so `log1p(-1)` raised a domain error when an empirical transition probability was exactly one.

The likelihood now handles exact zero/one MLE probabilities directly, omitting zero-count terms and returning the correct finite boundary likelihood. Synthetic cases cover all-zero/all-one exceptions, alternating exceptions and isolated first/last exceptions.

The WF runner now writes an atomic per-origin checkpoint containing marginal, joint and dependence score rows. Cache identity includes data/configuration hashes, the MBB primitive source hash, explicit origin-scoring/checkpoint schema versions and forecast-generation parameters. Aggregation-only settings and changes elsewhere in the validation module do not invalidate completed origins, allowing aggregation fixes to resume without regenerating forecasts. Matching completed origins are reused after restart; incomplete or unreadable checkpoints are treated as cache misses. The large temporary path ensemble remains separate and is not retained as a checkpoint.

The failed pre-cache execution cannot be recovered: its origin results existed only in process memory and were lost when aggregation raised. The first run with this implementation must therefore calculate the origins once more. Subsequent interruptions resume from the last completed origin. No local tests or empirical rerun are claimed by this commit.



## 2026-12-30 — Plain MBB coverage inference and aggregation/report correction

The first committed absolute-validation report was reviewed against the current runner. Two implementation defects were identified:

- Quantile-coverage null bootstrap samples were centered at the nominal rate rather than the observed hit rate. The corrected test centers the empirical hit process at its observed mean and compares the null bootstrap distribution with the observed deviation from nominal.
- Constant all-zero/all-one hit sequences have a degenerate empirical block-bootstrap distribution. The runner now withholds the dependent-bootstrap p-value and interval for these cases instead of emitting the artificial minimum p-value; exact binomial intervals remain descriptive iid references.
- Joint-distribution, dependence and joint-event summaries were outside the per-split aggregation loop and therefore only included the final split. They now run independently for development and sealed.
- Reports now distinguish the MBB generation block length from the origin-resampling block length and include dependence and event-calibration summaries.
- Added synthetic tests for null-sized, over-frequency and under-frequency hit processes, degenerate hit sequences and invalid inputs.

This is an aggregation/inference/reporting correction only. Per-origin forecast generation and scoring are unchanged; origin-scoring and checkpoint schema versions remain unchanged. The owner should rerun the report generator with identical data/config/forecast parameters. Matching cached per-origin records should be loaded, so the 247 origins should not be regenerated. The prior report is marked superseded until that corrected aggregation run is pushed. No local test or empirical rerun is claimed here.

## 2026-12-30 — Holm aggregation missing-value dtype fix

The owner-side absolute-validation rerun successfully reused all 247 origin checkpoints, then failed while assigning Holm-adjusted p-values. The Holm helper returned None for unavailable p-values, while pandas had inferred the destination p_holm column as float64; current pandas rejects assigning a mixed float/None list into that numeric column.

Changed the helper to return NaN for unavailable adjusted p-values. This preserves the statistical meaning of an uncomputable adjustment, keeps the column numeric, and avoids changing origin-level scoring or checkpoint signatures. Added a regression test that reproduces assignment into a float DataFrame column. No local pytest, empirical rerun or CI success is claimed.


## 2026-12-31 — Plain MBB absolute validation closed; baseline decision

The corrected owner-side run completed using all 247 cached origin checkpoints. The report was pushed to `docs/research/PLAIN_MBB_ABSOLUTE_REPORT.md`. The run used 20,000 paths, MBB generation block length 5, seed 20261230, 149 development origins, 48 purged origins and 50 previously inspected sealed origins. The common frozen panel contains 2,466 return observations across MCFTR, RGBITR, CNY/RUB and RUB gold. No data refresh, rewrite or new audit was performed.

**Decision: Plain unconditional MBB is SUITABLE AS THE RESEARCH BASELINE. It is NOT SUITABLE for the other four tasks:**
1. Standalone calibrated marginal predictive distribution.
2. Tail-risk estimation and VaR/ES inference.
3. Joint multivariate distribution and cross-series dependence modelling.
4. Drawdown/path-risk and event-probability estimation.

The baseline designation means it is retained as the common unconditional control against which subsequent statistical candidates are evaluated. It does not certify MBB as an adequate standalone forecasting or risk model and does not authorize operational use.

The absolute-validation evidence supports this boundary: development primary calibration contains Holm-significant PIT CvM rejections for RGBITR at horizons 5 and 20, and Holm-significant dependence-aware Berkowitz score rejections across the four series at horizon 20. Tail/ES support is insufficient for several cells; joint dependence errors are material and inconsistent; drawdown event calibration is unstable/support-limited. Horizons 60/120/240 remain exploratory. The sealed segment was previously inspected in Test 1 and is not independent confirmation.

**Checkpoint closed:** Plain MBB Absolute Validation. The earlier Test 1 (MBB + quantile bridge versus plain MBB) is also closed; the bridge remains rejected as an active component.

**Next stage: Test 2 — feature-conditioned statistical generator versus plain MBB baseline.** The next experiment must test whether conditioning adds predictive value over this fixed baseline. Do not tune MBB to rescue its standalone calibration, do not reopen the data audit, and do not begin Test 3 remediation/confirmation until Test 2 results are reviewed. FHS remains reserved for the separate Path 2 programme.


## 2026-12-31 — Test 2A specification and standalone conditional marginal implementation

**Owner decisions**
- Candidate A: EGARCH(1,1) with standardized skewed Student-t innovations, both leverage-disabled and leverage-enabled.
- Candidate B: regularized distributional regression, independently evaluated with volatility-only and volatility-plus-tail/asymmetry features at three log-spaced ridge penalties 0.03, 0.3 and 3.0. The standalone registry therefore contains eight candidates total.
- No directional or cross-market predictors in this experiment. Cross-market interaction remains a separate research stage.
- Evaluate conditional marginal distributions only. No copula or joint-dependence requirement.
- Integration C is a second-pass gate only on series × horizon cells where at least one A and one B candidate independently pass absolute calibration in that same cell.
- Multiple-comparison correction and PBO are mandatory across the full candidate search.

**Specification**
- Added `docs/research/TEST_2_METHOD.md`.
- Primary horizons are 5 and 20. The exact Test 1 origin/split map is reused: 247 eligible origins, 149 development, 48 purged, 50 previously inspected sealed.
- The control is not regenerated: the runner loads the exact Test 1 per-origin MBB marginal scores at `data/processed/plain_mbb_absolute/marginal_scores.parquet` and validates against its origin manifest.
- The sealed period remains exploratory and cannot support independent confirmation.

**Implementation**
- Added `config/research/test2.yaml`, `src/generative_agent/research/test2.py`, `scripts/research/run_test2.py` and focused synthetic tests in `tests/research/test_test2.py`.
- A uses a standardized Fernández-Steel skewed Student-t likelihood and EGARCH recursion, with leverage as a predeclared toggle.
- B estimates conditional scale, skewness and degrees of freedom by ridge-regularized distributional likelihood. Simulated paths recursively update causal features; no point forecasts are interpolated into paths.
- Candidate comparison uses paired origin-block bootstrap CRPS improvements, a 2% practical threshold and Holm correction across all eight candidates × four series (32 slots) for each primary horizon. Unavailable tests occupy their predeclared family slot conservatively but remain explicitly missing.
- Absolute diagnostics include randomized finite-ensemble PIT CvM, dependence-aware Berkowitz score, q05/q95 coverage intervals and secondary Ljung-Box dynamics. Tail support and fit/convergence coverage are explicit gates.
- PBO uses CSCV over 10 contiguous development blocks, 5/5 combinations, purging at split boundaries, and separate estimates per series/horizon. PBO above 0.50 is a selection-risk warning, not automatic rejection.
- Run artifacts are signature-scoped and local-only; origin checkpoints permit restart. Raw data and runtime outputs are not committed.
- Updated `llm_memory/system/STATE.md` and `llm_memory/research/AGENT.md` to reflect the active checkpoint.

**Verification status**
- The focused GitHub Actions workflow was added and runs are queued. No CI success is claimed yet.
- No owner-side local-data execution has been performed. Test 2A empirical conclusions remain unavailable.
- Integration C is intentionally not implemented/run in this first pass. It is eligible only after independent A/B absolute-calibration review.


### Test 2A implementation hardening addendum

- The origin calendar now reproduces Test 1's warm-up offset exactly and validates every origin/split against the frozen origin manifest before running.
- The runner consumes the cached Test 1 marginal scores directly, so the baseline is not regenerated with a different seed or path count.
- Regression path features are updated incrementally from causal EWMA, rolling-volatility and standardized-shape state. A focused synthetic invariant compares incremental state against full causal feature recomputation after each simulated step.
- Origin checkpoints are atomic, signature-scoped and schema-versioned. The candidate ledger records fitted parameter vectors, convergence status, split, and failures.
- Candidate decisions are explicitly GO / DEAD / UNRESOLVED. DEAD requires a calibration rejection or a sufficiently tight upper confidence bound below the 2% practical CRPS threshold; lack of power remains UNRESOLVED.
- The initial ridge grid is three log-spaced values (0.03, 0.3, 3.0), yielding eight standalone candidates and Holm families of 32 CRPS comparisons per horizon and 72 calibration diagnostics per family.
- Focused CI remains queued; no synthetic test success or empirical result is claimed until the workflow completes.


### Test 2 runtime optimization

### Test 2A — optimizer audit opened

- The first local Test 2A report shows only roughly 20–55% convergence across candidate/series combinations, below the frozen 95% fit/convergence gate. PBO has no eligible candidate support; integration C remains closed.
- Opened a read-only optimizer/estimation audit in `docs/research/TEST_2_OPTIMIZER_AUDIT.md`. Scope covers ledger census, optimizer telemetry, A/B likelihood and parameterization, numerical checks, and the influence of non-converged fits that nevertheless generated forecast scores.
- No dataset, model, optimizer settings, thresholds, candidate registry or sealed-sample usage changed as part of opening the audit.
- Decision: do not launch a second WF before the estimator audit. A corrected rerun of the first WF is required if a material implementation correction changes estimates or scores. A genuinely independent second WF is considered only after the corrected first run passes and choices are frozen, preferably on future unseen observations. The previously inspected sealed segment is not independent confirmation.


- Replaced Python loops in EGARCH and distributional-regression likelihood evaluations with Numba-compiled kernels. The EGARCH centering quadrature remains unchanged.
- Compiled the causal regression training-matrix builder and pathwise conditional-parameter/state updates.
- Regression training matrices are built once per feature set and reused across the three ridge penalties. Initial 240-observation path state is computed once per origin × series and reused across regression candidates.
- Removed per-path copies of the common 240-observation history. The simulator stores one shared historical window plus path-specific simulated observations, preserving the rolling 20/60/240 state transitions.
- Numba path kernels are capped at four threads. RNG draws remain generated serially from the existing deterministic candidate seeds; independent path calculations are parallelized without changing candidate/origin orchestration.
- Added numerical-equivalence tests for both likelihood objectives, training features and recursive path generation. Added per-candidate fit/simulation timing to the local candidate ledger.
- Model version incremented to 2 so checkpoints from the pre-optimization implementation cannot be reused. Numba kernels and dependency metadata are included in the run signature.
- CI is still pending. No runtime speedup or empirical equivalence result is claimed until the focused workflow completes and the owner runs the frozen-data benchmark.


### Test 2A audit scope corrected to comprehensive model-failure diagnosis

- The initial optimizer-only audit scope was too narrow and did not answer the research question of why A/B failed to produce sufficiently accurate, calibrated and statistically significant forecasts.
- Replaced it with a comprehensive audit covering evidence integrity and optimizer/estimation correctness; conceptual adequacy of A and B; point-in-time predictive information in the frozen feature groups; forecast error decomposition by scale, location, asymmetry, tails, dynamics, state, series and horizon; and dependence-aware power / minimum-detectable-effect analysis alongside the registered Holm families.
- Reaffirmed the roadmap: first WF → comprehensive audit → one bounded fine-tuning cycle → second WF → GO / DEAD / UNRESOLVED. The second WF remains planned and is not cancelled by the first-run failure.
- If the second run reuses the same historical origins after fine-tuning, it is development evidence rather than independent confirmation. The previously inspected sealed segment remains exploratory.
- No dataset, candidate registry, primary horizon, MBB baseline, optimizer acceptance gate, 2% practical threshold, multiplicity family or calibration threshold was changed by this documentation update.


### Test 2A comprehensive audit — preliminary evidence review

- Added `docs/research/TEST_2_AUDIT_REPORT.md` with the first evidence review. It is explicitly PARTIAL; local origin-level artifacts are still required.
- The committed report contains 6,368 candidate-origin fits, 3,907 optimizer warnings and 14 failed fits. Finite parameters from warning fits are still simulated and scored, so descriptive CRPS/calibration results are contaminated by non-converged estimates.
- H5: all 32 candidate-cell mean CRPS effects are positive (unweighted mean +3.72%); 16/32 intervals exclude zero, but minimum Holm p=0.176. H20: 21/32 effects positive (unweighted mean +2.47%); only 1/32 intervals excludes zero, minimum Holm p=0.272. These are descriptive, not validated performance.
- A/B absolute calibration has no passing cells (21 rejected, 43 unresolved); MBB has 4 passing and 4 unresolved cells. PBO is unsupported because zero candidates satisfy the 95% convergence requirement.
- Preliminary conceptual explanations include A's static standardized shape, B's linear/possibly weakly identified distributional mapping, insufficient stable incremental feature information, and recursive path dynamics relative to MBB. No root cause is confirmed yet.
- Stage 3A conditional-shape prequential evidence is series-specific: stronger in RGBI/RGBITR and not established in CNY/RUB, Gold, IMOEX or MCFTR. It does not directly validate Test 2's B model.
- The current report generator has a stale “implementation run required” status string despite the completed numerical report; the `fit_coverage` field is score-record coverage rather than converged-fit coverage. Both are recorded as reporting defects, with no source changes made in this audit pass.
- Next evidence required from the exact run directory: `candidate_ledger.csv`, `origin_scores.csv`, `run_manifest.json`. No raw market data or runtime CSVs are to be committed.
- Fine-tuning remains blocked until origin-level audit is complete.


### Test 2A audit runner implemented

- Added `scripts/research/run_test2_audit.py` to process local `candidate_ledger.csv`, `origin_scores.csv` and `run_manifest.json` without loading raw market data or exposing CSV contents in the research discussion.
- The runner generates only `docs/research/TEST_2_AUDIT_REPORT.md`: fit/message census; non-converged-score contamination; all-scored versus converged-only CRPS and quantile-loss sensitivity; paired circular block inference at lengths 4 and 8; lag-1 dependence, approximate effective support and empirical MDE80; matched B tail-feature ablation and A leverage comparisons; parameter stability summaries.
- Added synthetic tests and included them in the focused Test 2 workflow.
- No local empirical audit has been run yet. The existing report remains PARTIAL until the runner is executed against the exact first-WF local run directory.
- The current run did not persist per-origin features, realized outcomes and forecast quantiles, optimizer gradient/Hessian telemetry or daily path diagnostics. The runner explicitly marks those questions unresolved instead of fabricating feature importance or forecast-error decomposition.
- No dataset, model, candidate, threshold or research-method change.



## 2026-12-31 — Test 2A comprehensive audit runner correction

Corrected the audit implementation after review found defects in the first generated audit report:
- Parameter summaries now exclude sealed/purged origins and split converged from non-converged fits.
- Holm adjustment is applied independently to all-scored and converged-only comparisons, preserving the registered 32-slot family per horizon.
- Paired circular block bootstrap now retains the full development-origin calendar and missingness mask; sparse converged-only observations are not compressed into artificial adjacency.
- Power is estimated at relative CRPS effects of 1%, 2%, 3% and 5%, scaled by paired MBB CRPS.
- B coefficients are mapped to the exact registered feature order.

The report explicitly marks feature-level predictive attribution, location/scale/asymmetry/tail decomposition, daily recursive-path errors, causal regime-conditioned performance and optimizer geometry unresolved where the first WF did not persist the necessary telemetry. No proxies are substituted.

Implementation commits: `cc5d86a`, `d45f755`, `10bf6e2`. Synthetic tests were expanded, but CI has not yet reported a run for the latest commit. No owner-side empirical report regeneration has occurred. Fine-tuning remains blocked.

## 2026-12-31 — Test 2A full first-WF audit completed; second-WF decision opened

**Evidence and integrity**

- The owner-committed full report is `docs/research/TEST_2_AUDIT_REPORT.md` (historical run signature `f8449739b4a1cf717f259b219004d5ced1f74caa852f0dfe8c91967541dd4289`; report commit `ff458e1617d943257c829ae3cd6c046817c62d1a`).
- Frozen provenance: 15/15 input hashes match. Cached Plain MBB baseline: 1,192 rows reconciled, no missing rows or discrepancies.
- Deterministic reconstruction: 9,524 forecast distributions; zero reconstruction failures. Maximum absolute CRPS difference is (9.9963\times10^{-17}), maximum PIT difference (1.1102\times10^{-16}). Exact CRPS/PIT reproduction passes. Forecast decomposition is therefore interpretable for the historical v2 run.
- The report is based on the frozen local panel and saved v2 parameters. It does not refit the models or refresh data. Purged and previously inspected sealed origins are excluded from tuning-facing diagnostics.

**Estimation and score integrity**

- Development fit census: 4,768 origin × series × candidate fits; 1,733 converged (36.3%), 3,029 optimizer warnings (ABNORMAL), 6 failures.
- Of 9,524 model score rows, 6,058 (63.6%) were generated from non-converged fits. Consequently, all-scored performance is contaminated and remains descriptive; converged-only is a sensitivity analysis and cannot bypass the 95% fit-coverage gate.
- Family-level fit success: A-EGARCH 532/1,192 (44.6%); B volatility-only 669/1,788 (37.4%); B volatility + tail/asymmetry 532/1,788 (29.8%). Adding tail/asymmetry features is associated with materially worse fit success in this implementation.
- Saved-fit gradients and sampled Hessian curvature indicate weak optimization/identification in many fits. The original L-BFGS iteration/evaluation trace (including nit/nfev and termination details) was not persisted; the exact stopping mechanism remains unresolved. A nominal `FIT_OK` is not treated as proof of stationarity.

**Forecast accuracy and calibration**

- All-scored CRPS: H5 improvements are positive in 32/32 candidate × series cells, mean +3.72%; H20 positive in 21/32, mean +2.47%. No all-scored candidate survives the registered Holm correction (smallest adjusted p approximately 0.272).
- Converged-only sensitivity has one Holm-significant cell: RGBITR H20, B volatility + tail, Ridge 3.0, +13.108% CRPS improvement, Holm p=0.031984. It has only 50/149 converged origins (33.6% coverage), while the all-scored comparison is not significant. This is selection-sensitive sensitivity evidence, not a pass.
- A/B absolute calibration: 21 REJECTED, 43 UNRESOLVED, zero ABSOLUTELY_PASSING cells (64 A/B cells total). Plain MBB: 4 ABSOLUTELY_PASSING, 4 UNRESOLVED (8 MBB cells). MBB remains the fixed comparator, not a certified standalone risk model.
- PBO is unavailable: zero valid CSCV splits / eligible candidates in all eight series × horizon cells. This is INSUFFICIENT_SUPPORT, not a measured low or high PBO. Integration C remains closed because no same-cell A/B pair independently passes.

**Model-specific diagnosis**

- A-EGARCH changes conditional scale, while standardized skew/tail shape is static within each fit. The fitted skew parameter is generally small. The transformed Student-t degrees-of-freedom parameter kappa repeatedly sits near its upper bound (about 4.99, corresponding to nu around 7.1); combined with large local gradients this is boundary pressure / weak identification evidence, not proof of a well-identified optimum. Leverage did not establish robust incremental value.
- B learns some conditional-scale dependence: the stronger registered volatility features have nontrivial coefficients. Its skew head slopes are generally small, and tail-feature slopes are close to zero; the tail intercept remains near its starting level (around 6). In this fitted implementation, B does not demonstrate meaningfully dynamic conditional skew/tail shape.
- Adding tail/asymmetry features worsens B fit success and sampled conditioning. Matched tail ablations have too few common successful origins for a strong incremental-value conclusion.
- The feature-to-forward-target diagnostics show the clearest individual-feature evidence for future realized volatility: 57/72 comparisons have positive expanding-OOS MSE gain and 18/72 intervals have a positive lower bound. For future cumulative return the corresponding counts are 11/72 and 0/72; for future absolute cumulative return 50/72 and 0/72; for future standardized skew 8/72 and 1/72; for future tail rate 11/72 and 0/72. These are one-feature diagnostics, overlapping targets and an uncorrected 360-comparison family; they are suggestive, not confirmatory evidence of joint predictive information.
- The combined evidence is consistent with scale being more predictable than standardized shape under the tested feature pool. It does not prove that no joint or nonlinear shape information exists.

**Confirmed implementation defect and version boundary**

- Historical B v2 used an incorrect degrees-of-freedom transform for negative linear predictors. Production model version 3 now uses stable softplus; the historical v2 transform is isolated behind an explicit legacy path for exact reconstruction. The Python recursive reference and float32 PIT rank reconstruction were also corrected.
- The empirical audit remains evidence about the historical v2 run. No v3 walk-forward has been run. A v3 rerun on the same frozen origins would be corrected development evidence, not independent confirmation and not a genuinely independent second WF.
- Latest inspected focused CI run `52966587032`: 20 passed, 2 failed. Failures are in the legacy-transform compatibility test (the deliberately defective v2 transform returns a non-finite value for the negative-predictor fixture) and the implementation-check synthetic fixture. CI is not green; no full-suite success is claimed.

**Scientific interpretation and decision boundary**

- The audit rejects suitability of the tested A/B implementations under the registered gates. It does not establish that conditional distribution forecasting as a general concept is invalid.
- The strongest supported mechanisms are: severe estimation/convergence failure; score contamination from non-converged fits; A's static standardized shape; B's weakly dynamic shape heads; stronger feature information for scale than for shape; no robust CRPS advantage after multiplicity correction; and inadequate support for PBO.
- The audit does not justify adding nonlinear models, regime models, cross-market predictors or integration C automatically. Nor does it justify treating a scale-only signal as proof that the full conditional distribution is predictable.
- **Test 2A audit checkpoint: CLOSED. Second-WF decision: OPEN / NOT AUTHORIZED.** The owner must choose among stopping the tested A/B line, a corrected v3 replication on the same historical origins, or a separately specified narrower scale-only experiment. No second WF or fine-tuning is launched by this journal entry.

**Literature consulted**

- Gneiting, Balabdaoui & Raftery (2007), “Probabilistic forecasts, calibration and sharpness,” *JRSS B*, DOI: https://doi.org/10.1111/j.1467-9868.2007.00587.x. Proper scores must be interpreted together with calibration and sharpness; PIT diagnostics are not interchangeable with forecast skill.
- Giacomini & White (2006), “Tests of Conditional Predictive Ability,” *Econometrica*, DOI: https://doi.org/10.1111/j.1468-0262.2006.00618.x. Forecast comparisons can be conditional on available information and accommodate potentially misspecified forecasting models.
- Berkowitz (2001), “Testing Density Forecasts, with Applications to Risk Management,” *JBES*, DOI: https://doi.org/10.1198/07350010152596718. Density forecasts should be assessed as distributions, while finite-sample power and support remain important.
- Patton (2011), “Volatility forecast comparison using imperfect volatility proxies,” *Journal of Econometrics*, DOI: https://doi.org/10.1016/j.jeconom.2010.03.034. Noisy realized-volatility proxies and loss-function choice can distort forecast rankings; the feature-to-future-RV results are therefore diagnostic, not a direct validation of distribution forecasts.
- Rigby & Stasinopoulos (2005), “Generalized additive models for location, scale and shape,” *JRSS C*, DOI: https://doi.org/10.1111/j.1467-9876.2005.00510.x. Distributional regression is a broad model class, but a valid class does not validate this experiment's linear parameter maps or available predictors.
- Wang, Hyndman, Li & Kang (2023), “Forecast combinations: An over 50-year review,” *International Journal of Forecasting*, DOI: https://doi.org/10.1016/j.ijforecast.2022.11.005. Combination is a legitimate later research family, not a shortcut around failed component calibration.

## 2026-12-31 — Test 2B commissioned; Path 2 transition fixed

The owner commissioned a new scale-only Test 2B with the sequence: specification → code → walk-forward run → result analysis → (if failure) one comprehensive single-script knowledge audit, or (if positive) one positive-result verification → mandatory transition to Path 2 regardless of Test 2B outcome.

- Test 2B is a new, narrower hypothesis following the negative Test 2A audit. It is not a rescue or relabeling of A/B.
- Proposed method is documented in `docs/research/TEST_2B_METHOD.md` (commit `47370cbb6ab37e3530d6ca43c2b264309e08b6a8`). The detailed specification is marked PROPOSED pending owner approval. It proposes a fixed symmetric standardized Student-t(8.0) innovation and a causal scale-only log-variance regression using the five existing volatility features; no dynamic skew/tail heads.
- Test 2B is a development experiment on the frozen existing panel/origin design; it is not independent confirmation. The previously inspected sealed origins remain excluded from selection and confirmation.
- The owner requires only one audit script if Test 2B fails, solely to understand the failure. No iterative audit layers or automatic tuning are authorized. If positive, run a bounded positive-result verification, not a second WF.
- **After Test 2B reaches GO / DEAD / UNRESOLVED and its conditional audit/verification is complete, transition to Path 2: Filtered Historical Simulation (FHS), regardless of outcome.** FHS is a separate branch, not a Test 2B fallback or candidate.
