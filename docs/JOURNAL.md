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

## 2026-12-26 — Initial operating assumptions for the Generative Agent

**Current starting point**
- The agent starts at capability/representation level 0. Its initial world representation consists of current news and external sources plus an accumulating knowledge pool. Quant signals are an additional input.
- Do not require a complete macroeconomic ontology, latent-state model, causal graph or prebuilt world model before the agent can operate.
- The agent is expected to form and investigate hypotheses as it works. The world representation and data foundation may expand in response to identified explanatory gaps and research needs.
- Broad agent freedom at this early stage is an explicit architectural assumption: the agent may interpret narratives, form hypotheses, seek evidence, identify missing data and propose research directions. The architecture and governance will become more constrained as evidence, calibration requirements and operational experience accumulate.
- Freedom to research and hypothesize does not itself authorize unreviewed changes to production code, methodology or capital execution.

**Initial reasoning-to-allocation workflow**
1. Ingest Quant signals and independently gather/review relevant news, sources and accumulated knowledge.
2. Assess the instruments and construct a probabilistic forecast representation for each relevant research series/instrument.
3. Produce a JSON forecast contract containing the probability matrix/distributions required by the path generator.
4. Generate instrument trajectories and joint market paths.
5. Evaluate portfolio variants across the generated ensemble, select a candidate allocation and reduce risk when the resulting risk profile requires it.

**Forecast contract status**
- The intended interface is conceptually a JSON object carrying probabilistic assessments from the reasoning layer to the trajectory generator.
- An illustrative set of possible fields discussed includes probability of positive return, upper/lower return quantiles, volatility increase/decrease and trajectory asymmetry, evaluated by instrument and forecast horizon.
- These examples illustrate the principle only. They are not an approved field list, probability taxonomy, schema or final contract. No schema is introduced or frozen by this journal entry.
- The user will provide or reconstruct the agreed probability-matrix skeleton. The reasoning layer can then develop its contents into a generator-ready contract in a separate design discussion.

**Research series versus investable instruments**
- Initial research/reference series:
  - Equity: IMOEX and MCFTR.
  - Government bonds: RGBI and RGBITR.
  - FX and gold: CNYRUB_TOM and GLDRUB_TOM.
- Initial instruments considered for real portfolio allocation:
  - Equity: SBMX, IMOEXF and MIX.
  - Government bonds: SBLB, SBGB and RGBIF.
  - CNY/RUB and gold exposure: relevant ETFs/funds (including CNY-denominated bond/repo exposure and a spot-gold fund), plus CNYRUBF and GLDRUBF.
- Research series describe/reference the underlying market behaviour; investable instruments are used to construct portfolio allocations. Their mapping is not assumed to be one-to-one. Fund fees/tracking differences and futures basis, expiry/roll, liquidity and margin characteristics must be accounted for when relevant.
- The specific Sber gold-fund ticker and the exact CNY fund/instrument set remain to be verified before being treated as a final instrument mapping.
- This is an initial working universe, not a permanent whitelist restricting future research or allocation candidates.

**Portfolio decision principle**
- Portfolio selection follows trajectory generation: compare candidate allocations over the generated ensemble, not by selecting one attractive path.
- Evaluate joint behaviour and portfolio-level risk, including correlated drawdowns and tail outcomes. The selected allocation may be de-risked if its risk profile is unacceptable.
- Forecast quality and portfolio preference remain distinct: the portfolio layer chooses among forecast-conditioned outcomes using the owner's objectives; it must not distort the forecast to manufacture a preferred CAGR/MDD/Sharpe result.

**Open work**
- Define the JSON forecast contract from the user's probability-matrix skeleton. This remains the next major design task and is not approved by this entry.
- Verify the exact investable fund tickers and instrument specifications for CNY and gold exposure.
- Develop the calibration/evaluation process as forecasts and realized outcomes accumulate.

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


## 2026-12-28 — Context recovery: research track, daily infrastructure detour and Portfolio Search boundary

**Entry type:** retrospective reconstruction from the current `main` tree, commit history, existing documentation and the owner's latest correction. This entry distinguishes repository evidence from work that has not been run on the owner's local dataset.

### 1. Research track before the daily-infrastructure detour

- The research hypothesis approved on 2026-12-26 is a point-in-time conditional daily return process, including evolution of process state, tested through multi-horizon aggregation and path behaviour.
- The research plan approved on 2026-12-28 defines the sequence: operational definitions and point-in-time boundary; one-day EDA; point-in-time panel; scale-versus-shape identification; robustness/effective support; daily-process baseline; aggregation closure and path validation.
- Stage 0 operational definitions and the research sequence were approved on 2026-12-28.
- Stage 1 (EDA_1D) was subsequently executed against the owner's existing local series; its report was committed to main as docs/research/EDA_1D_REPORT.md in commit 575f5eaf842331b178637ad95c3f3c07dd8e2d67. GitHub Actions run 52182457402 for that commit completed successfully. The report is empirical evidence from the owner's local run; CI success is a separate synthetic/repository test result.
- The next research stage is Stage 2: Point-in-Time Panel Construction. Stage 1 is not pending and must not be rerun merely to follow the original sequence.
- The research object is not a generic forecasting feature factory. The intended result is evidence about the conditional law of daily increments and state evolution, and whether a coherent generated process closes against empirical multi-horizon distributions and path statistics.
- Historical EDA, regimes/tails and calendar work remain supporting evidence. The dataset remains frozen; no refresh or repeat audit is authorized by this entry.

### 2. Daily infrastructure implemented while the research track was paused

The repository contains three daily-operational components. They support the future agent loop but are not substitutes for the approved conditional-process research.

**A — Forecast vintage and forward calibration**
- `src/generative_agent/daily/forward_tester.py` and `scripts/daily/forward_test.py` validate and ingest immutable Probability Input v0 vintages, then score matured forecast horizons against later observed closes.
- Current operational scoring uses a scenario-probability-weighted five-quantile approximation to univariate CRPS, median error and 90% interval coverage. It is not full multivariate path calibration or energy/variogram scoring.
- Point-in-time close availability is handled conservatively; missing scenario/asset/horizon coverage fails closed.
- Runtime store and score outputs are local. No claim is made here that the owner's local store or dataset was run in this recovery.

**B — EDA State Tool**
- `src/generative_agent/research/eda_state.py` and `scripts/research/run_eda_state.py` produce a read-only Markdown market-context report at `docs/reports/EDA_STATE_REPORT.md`.
- The report describes coverage/freshness, current returns and realized volatility, past-only historical context, distribution statistics and pairwise dependence.
- It is evidence for the reasoning layer only. It is not a forecast, trading signal, JSON state contract or generator input. The tool does not modify or refresh the frozen dataset.
- Synthetic fixture tests were added and the corresponding GitHub Actions run succeeded. This does not establish a successful run on the owner's local Parquet data.

**C — Owner-supplied allocation events and portfolio ledger**
- `src/generative_agent/daily/portfolio_ledger.py` and the daily scripts record dated owner-supplied target-weight events, reconstruct holdings and NAV from local prices, and keep deposits/withdrawals separate from investment returns.
- `src/generative_agent/daily/portfolio_analyzer.py` reports native-history metrics per instrument and pairwise portfolio/benchmark comparisons; stale marks are exposed rather than silently interpolated.
- This is recordkeeping and retrospective analysis of the owner's actual allocation. It is not the independent quantitative portfolio search that must eventually follow generated futures.
- The local SQLite/NAV/report artifacts are not in Git. The assistant has not inspected the owner's local ledger in this recovery.

**Why this is a detour:** A/B/C establish operational evidence and records around forecast vintages and the actual portfolio. They do not complete the research hypothesis, do not calibrate a daily conditional process, and do not produce a portfolio recommendation from generated future paths. Daily infrastructure is supporting plumbing, not the current research result.

### 3. Generator implementation status at this checkpoint

- Probability Input Contract v0 is the sole external input to the Joint Future Generator. Research reports and EDA outputs inform the reasoning layer and do not become additional generator inputs.
- `src/generative_agent/generation/joint_paths.py` implements a bounded, chunked, vectorized scenario allocation and multivariate moving-block bootstrap, followed by a marginal quantile bridge. Output paths are stored as float32; memory is preflighted and large arrays remain local.
- `src/generative_agent/generation/runner.py` validates the JSON, applies the forecast `as_of` cutoff to internal local histories, constructs a panel on actual dates common to all selected series, generates paths and writes local run artifacts plus a Markdown run report under `docs/reports/generator/`.
- This is a first executable engineering baseline, not a validated future-generating model. The same historical joint-return panel is used as the bootstrap source across scenarios; scenario differences are currently imposed through scenario-specific marginal quantile bridges. This does not establish scenario-specific daily dynamics or state transitions.
- The all-selected-series inner date intersection can materially reduce available history. It is a current implementation limitation, not a validated universal alignment policy.
- Portfolio Search, the internal quantitative portfolio method and the final decision process are not implemented. The current runner returns `ABSTAIN`; no allocation recommendation is produced.
- Synthetic generation tests and the deliberate full regression workflow checkpoint recorded in the commit history completed successfully. GitHub Actions run for commit `5dd0149` is successful. This is synthetic/repository-fixture evidence only, not a local market-data run, walk-forward result or validation of the bootstrap as a future model.

### 4. Owner correction: Portfolio Search must not be reduced to a conventional configured optimizer

The owner explicitly rejected the previous assistant's framing of Portfolio Search as a conventional optimizer supplied with current positions, cash, NAV, investable assets, fixed limits and a preselected objective/constraint function.

The correction recorded here is:

- The quantitative layer must search for a portfolio from scratch, without anchoring its search to the current allocation.
- Comparing the independently derived quantitative portfolio with the actual current portfolio is the agent's responsibility, not a requirement that the current portfolio be an optimization starting point.
- The assistant/reasoning agent owns the decision process. Python must not be used to hard-code unapproved agent logic, objectives or policy choices merely because those details are convenient to implement.
- Mathematical approaches after generation, including Wasserstein-based robust optimization, are research hypotheses. None is selected as the production method. Candidate approaches must be evaluated through walk-forward testing before adoption.
- The decision output remains a selected portfolio, reasons, risks, alternatives, or `ABSTAIN`. That output description must not be mistaken for a specification of the reasoning or quantitative method.

This correction supersedes the earlier assistant explanation that proposed a fixed candidate grid, a predefined utility function and a conventional hard-constraint-first optimizer as if these were the intended Portfolio Search design. Those proposals were not owner-approved implementation requirements. No Portfolio Search method is selected by this entry.

### 5. Current work position and next boundary

- Research track: Stage 0 operational definitions/research plan approved; Stage 1 EDA_1D executed and report committed (commit 575f5eaf, CI run 52182457402 passed). Stage 2 Point-in-Time Panel Construction is next; no PIT panel or H0/H1 identification has been completed.
- Daily infrastructure: A/B/C are present in the repository as supporting operational components. They were implemented during a detour from the research sequence.
- Generator: first path-generation runner exists; its bootstrap/quantile-bridge baseline is not yet validated as a calibrated future process.
- Portfolio Search: not implemented. Previous assistant's conventional optimizer proposal is rejected and must not be carried forward as an agreed design.
- No local dataset refresh, local data run, live portfolio valuation or walk-forward experiment was performed as part of this context recovery.
- No new architecture, objective, optimizer, constraint policy or mathematical method is approved by this entry.
- Immediate task is to restore the assistant's role as the reasoning/research/decision agent for Generative Agent, keep the research objective primary, and treat daily infrastructure as a supporting detour rather than the project itself.


## 2026-12-28 — Generator Decision Report and interim portfolio candidates

**Owner decision**
- The working Probability Input must carry explicit candidate portfolio variants. The generator evaluates those variants against its generated path ensemble and compares them with a fixed perpetual baseline: 25% MCFTR, 25% RGBITR, 25% CNY/RUB and 25% GLD/RUB.
- Portfolio search/optimization is deliberately deferred. At this stage the reasoning agent supplies candidate weights; Python does not search for weights, construct a candidate grid, select an allocation or encode an objective function.
- The reasoning agent retains responsibility for interpreting the report and making the portfolio decision.

**Implementation**
- Preserve Probability Input v0 unchanged. Introduce v1 with a portfolio_variants array containing unique IDs and weight maps. The v1 universe must include the four baseline series; candidate weights must be finite, non-negative, sum to one and reference only universe series.
- Evaluate all candidates and the baseline on the same generated path IDs, using the interim daily-rebalanced constant-weight accounting convention.
- At each horizon report Profit (median terminal return), DD (median pathwise maximum drawdown), Vol (median annualized realized daily volatility) and EV (mean terminal return).
- Add compact agent evidence: generated asset cumulative-return EV and q05/q50/q95, strongest pairwise dependence by horizon, scenario probabilities/path counts, and a concise support/limitations block.
- Separate the human-readable Generator Decision Report from local technical run_log.json. Execution parameters and memory details are not part of the decision report.

**Boundary**
- This is candidate evaluation, not an optimizer and not a portfolio recommendation. No current portfolio state is used as a search anchor. No optimizer method, objective, owner constraint policy or search function is selected.
- The baseline's four series are required in v1's universe. Their runtime file mapping must match the repository's local market-data naming.
- Daily rebalancing is an explicit interim accounting convention for comparing supplied candidates, not a final portfolio-management policy.
- Synthetic tests validate mechanics only. No local market dataset was run and no walk-forward evidence is claimed.


## 2026-12-28 — Decision Report implementation checkpoint

- Implementation is on main across commits b6e55c5, a28f846, e0e63da and f8ddb5e.
- Probability Input v0 remains unchanged; v1 is now the working contract for candidate portfolio evaluation.
- The Markdown Decision Report contains portfolio outcomes, generated asset distributions, strongest pairwise dependence, scenario mixture and concise support/limitations. Technical execution fields are isolated in local run_log.json.
- The runner evaluates supplied candidate portfolios plus the fixed 25% MCFTR/RGBITR/CNYRUB/GLDRUB baseline. It does not search for weights or select a portfolio.
- Synthetic tests were added/updated, but GitHub Actions has not been run for this checkpoint. The workflow is manual-dispatch only; no test-pass claim is made here.
- No local market dataset, walk-forward experiment or real forecast was run. The v1 example remains illustrative placeholder input.


## 2026-12-28 — Portfolio tail-risk and scenario-conditioned Decision Report correction

**Issue discovered in daily allocation dry run**
- The initial Generator Decision Report showed median portfolio Profit/DD/Vol and EV, but omitted portfolio terminal-return tails and scenario-conditioned portfolio distributions.
- This was decision-critical: the reasoning agent could not inspect candidate q05 outcomes, adverse pathwise drawdown quantiles or determine how each portfolio behaved inside each approved scenario.
- Scenario labels were already persisted one-for-one with generated paths in scenario_labels.npy. The missing evidence was caused by the portfolio analytics/report layer not using those labels, not by the absence of scenario identity in the saved run.

**Implementation**
- The runner now calculates, for every supplied portfolio and the fixed baseline at every horizon, aggregate terminal-return q05/q25/q50/q75/q95, signed pathwise maximum-drawdown q05/q50/q95, and annualized volatility q50/q95.
- It also calculates scenario-conditioned portfolio EV, terminal-return q05/q50/q95 and signed pathwise-MDD q05/q50/q95, with scenario probability and generated path count.
- Existing Profit/DD/Vol/EV definitions are preserved. Aggregate and conditional metrics use the same generated path IDs and the interim daily-rebalanced accounting convention.
- Added scripts/generation/rebuild_decision_report.py and rebuild_decision_report() to reconstruct a report from the exact forecast JSON, saved run_log.json, joint_paths.npy and scenario_labels.npy. The report-only path verifies the forecast SHA-256 and does not read Parquet, refresh data or regenerate paths.
- Updated the generator design and report index to document the new statistics and the report-only rebuild.
- Added llm_memory/DAILY_ALLOCATION_DECISION.md. The activation phrase "делаем дэйли по аллокации" now restores the decision protocol: independent reasoning, instrument roles and entry timing, scenario triggers, immediate/staged/conditional alternatives, portfolio-level risk targeting, policy comparison and owner approval.
- Updated ROLE_AND_RULES.md and CURRENT_STATE.md to point to the protocol and explicitly prohibit mechanical selection of the best static generator candidate.

**Important boundary**
- Current generator evaluation still covers static candidate weights under interim daily rebalancing. It does not backtest dynamic entry schedules, scenario-triggered position changes or risk-targeted dynamic policies. The reasoning agent must disclose this boundary and must not present a proposed dynamic policy as quantitatively tested.
- Scenario-conditioned quantiles are conditional descriptions of generated path groups, not proof that scenario probabilities or conditional distributions are calibrated.
- Signed MDD q05 is the adverse 5th-percentile drawdown. It is not interchangeable with terminal-return q05 or median MDD.

**Validation status**
- Synthetic regression coverage was extended for aggregate risk rows, scenario-conditioned path counts, ordered return/drawdown quantiles, zero-probability scenarios, duplicate scenario-ID rejection and report-only rebuilding after removing access to the synthetic market-data directory.
- Tests and GitHub Actions have not yet been executed for this checkpoint. No local owner dataset was read, refreshed or modified. The existing 2026-12-28 report has not yet been rebuilt from the owner's local saved path artifacts.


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
- No Probability Input field, generator interface, generator code or Portfolio Agent policy is changed by this result. The generator still receives one Probability Input JSON; any eventual benefit must be expressed through its existing forecast-distribution fields unless a separate demonstrated interface need is approved.
- No research release is accepted for Portfolio Agent use.

**What the approved research plan requires next**
- Stage 3A is not the terminal research stage. The approved 2026-12-28 research sequence continues with Stage 4 robustness/effective-support assessment, Stage 5 a simple coherent daily-process baseline, and Stage 6 aggregation closure/path validation.
- Stage 4 must test the identified per-instrument/domain effects under the already approved alternative point-in-time thresholds and scale measurements, continuous ranks, and dependence-/episode-aware effective support. It must not impose cross-asset universality or treat RGBI/RGBITR as independent replications.
- Stage 5 must define a coherent daily process only after the conditional empirical structure is understood, keeping location, scale and innovation shape distinct and respecting point-in-time fitting.
- Stage 6 is the direct generator-relevance gate: generate coherent daily paths, aggregate the same paths to 5/20/60/240 observations, and compare simulated versus empirical horizon distributions and path statistics under uncertainty. This is where conditional shape must demonstrate incremental path/distribution value against the simpler scale-only baseline. It is not replaced by Stage 3A's one-step CRPS result.
- Portfolio/agent economic usefulness is a downstream attribution question after a candidate release is explicitly accepted and used in dated forecasts/decisions. Portfolio outcomes must not be used as circular proof of the research hypothesis.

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
- No data mutation, new generator input/JSON field, generator change, Portfolio Agent policy or production release is authorized.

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
- Pass A implementation does not authorize Stage 5/6 code, generator/Probability Input changes, portfolio policy changes or production promotion.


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
- No Probability Input contract, generator, Portfolio Agent policy or production behavior is changed.
- Full numerical tables, robustness cells and diagnostics are in `docs/research/STAGE4_PASS_A_REPORT.md`.


## Generator and sensitivity reporting gap — 2026-12-28

The owner identified that the 2026-12-28 Generator Decision Report and BEAR_CORE sensitivity report show portfolio-level outcomes without a standalone instrument-level report. This is insufficient for allocation decisions.

Scope clarification:
- The six-series EDA universe is IMOEX, MCFTR, GLD/RUB, CNY/RUB, RGBI and RGBITR.
- The 2026-12-28 Probability Input and generated joint paths contain only MCFTR, RGBITR, CNY/RUB and GLD/RUB. IMOEX and RGBI are absent from this forecast run; they cannot be given scenario-conditioned generator metrics retroactively.
- The sensitivity experiment changes scenario weights and CNY/RUB assumptions, then evaluates five portfolio definitions. It is not a six-instrument sensitivity study.

Required reporting correction:
- Add standalone per-series results for every instrument present in generated paths, by scenario and horizon 5/20/60/120/240, including forecast quantiles, expected return where meaningful, volatility, tail behavior and pathwise MDD quantiles.
- Add a separate historical descriptive profile and dependence view for all six EDA series. Clearly label historical statistics versus scenario-conditioned forecast outputs.
- Preserve the distinction between related index representations (IMOEX/MCFTR and RGBI/RGBITR); do not count them as independent confirmations.
- Include contribution/attribution only where mathematically supported. Standalone quantiles and MDDs cannot be summed to reconstruct portfolio quantiles or portfolio MDD.

This is a reporting requirement, not authorization to change the generator universe or production behavior. Scenario-conditioned forecasts for IMOEX and RGBI require a separately approved Probability Input and generator run. The current local saved path arrays can support standalone outputs only for the four series already generated.

The prior recommendation of 25/25/25/25 was premature because it relied on portfolio aggregates without first reviewing the instrument-level evidence. Reassess allocation only after the missing instrument-level report is available.


## 2026-12-29 — Generator Validation & Model Selection design approved

**Owner decision**
- The current generator must be validated before further reliance or feature tuning. It was assembled quickly, had not completed a walk-forward validation, and Qwen's audit identified two confirmed implementation defects.
- The owner approved a research program to compare unconditional Monte Carlo with the current generator driven by a causal EDA-derived proxy Probability Input, audit both the input-building tool and generator, then choose between one bounded improvement of the current engine or a separate statistical-model program.
- Fine-tuning budget clarified: exactly **one consolidated fine-tuning iteration** for the current generator. This is not a one-WF cap for the entire project. After that iteration, run the second WF and issue a final verdict for that implementation. No further tuning after the second WF.

**Current implementation facts**
- Qwen's two confirmed defects are already patched on `main`: quantile knots are estimated on the complete scenario ensemble rather than separately per path chunk; unbounded linear extrapolation beyond empirical q05/q95 is replaced by bounded mapping to target outer knots with diagnostics.
- The patch is not yet locally verified: regression tests and a post-fix generator run remain pending. The Qwen audit also lists unresolved structural limitations; the patch is not a calibrated forecast-model release.

**Approved research design**
- Method: `docs/research/GENERATOR_VALIDATION_MODEL_SELECTION.md`.
- Stage 0 verifies existing fixes and hard invariants without unrelated refactoring or data mutation.
- Stage 1 uses an expanding-window development WF to compare unconditional aligned multivariate moving-block Monte Carlo against the current conditional generator.
- The proxy builder is tested separately. Proxy v0 is deliberately minimal: past-only EWMA HL20, a past-only 756-observation reference, one neutral scenario and expanding empirical matured horizon-return quantiles scaled around their median. It is not a narrative model or a claim that EDA features are predictive.
- The generator continues to receive exactly one Probability Input JSON. No new schema fields or secondary inputs are introduced.
- Primary horizons are 5/20, 60 is secondary, and 120/240 are exploratory unless effective support justifies stronger inference. Primary universe is MCFTR, RGBITR, CNY/RUB and gold/RUB; related representations are not independent replications.
- Metrics: marginal CRPS and quantile loss; randomized PIT; Berkowitz; Ljung–Box; Kupiec POF; Brier; joint Energy and Variogram Scores; stylized-fact/path diagnostics; moment and horizon aggregation consistency.
- A 2% relative primary CRPS skill is the provisional minimum practically useful effect. GO also requires a paired 95% block-bootstrap interval above zero and no material calibration/joint/path contradiction. DEAD requires affirmative evidence of failure or practical equivalence with adequate support. Otherwise UNRESOLVED. Non-significance alone is not DEAD.
- Chronological development/sealed split is required. Reserve the latest 20% of eligible origins for final confirmation and purge at least 240 source observations at the boundary. If the sealed segment lacks support, keep the relevant verdict UNRESOLVED.
- If the current generator is rejected after its one permitted iteration, close that path. ARMA-GARCH, FHS, KDE/copulas, GARCH-EVT-Vine and scenario-tree/moment-matching candidates belong to a separate program with their own WF validation. HMM and yield-curve work are deferred.

**Checkpoint status**
- Research design and documentation: approved.
- Stage 0 verification: open.
- First development WF: not started.
- No generator code beyond the already committed Qwen-audit patches, no Probability Input schema change, no data mutation, no portfolio-policy change and no production promotion are authorized by this journal entry.


## 2026-12-29 — Memory and documentation structure corrected

**Change**
- Moved the append-only project chronology to `docs/JOURNAL.md`; `docs/` root is reserved for this journal.
- Moved daily technical operations guidance to `docs/operations/DAILY_OPERATIONS.md`.
- Established `llm_memory/portfolio/CURRENT_STATE.md` as the canonical quick-read record for the owner-approved portfolio and model/test portfolio.
- Moved the dated portfolio decision to `llm_memory/portfolio/decisions/2026-12-29.md`.
- Kept the dated collaboration/decision learning episode in the existing `/learning/shared/` evidence taxonomy; assistant-specific operating lessons are captured in `llm_memory/assistant/WORKING_MODEL.md`.
- Categorized the generator audit under `docs/reports/audits/`.

**Governance**
- `llm_memory/README.md` defines load order and canonical ownership.
- Current state, historical decision rationale and chronology are separate records.
- Older research checkpoint instructions were superseded by the owner override in `llm_memory/system/STATE.md`; no research sprint is active without new owner approval.


## 2026-12-29 — Portfolio decision review archived outside reports

- Moved `docs/reports/PORTFOLIO_DECISION_REVIEW_2026-12-28.md` to `workbench/portfolio_reviews/2026-12-28_pre_generator_review.md`.
- The file is a pre-generator decision-gate snapshot: it records a proposed 50/30/20 scenario matrix, candidate grid and pending Qwen/owner approvals. It is not a research result, generator report or accepted allocation decision.
- It remains preserved as an immutable historical working artifact. The current owner-approved portfolio is recorded in `llm_memory/portfolio/CURRENT_STATE.md`; the accepted decision rationale is in `llm_memory/portfolio/decisions/2026-12-29.md`.


## 2026-12-30 — Final owner-approved portfolio allocation

**Owner decision**
- Final target allocation: SBMM 69%, SBCN 21%, SBER 4%, TATN 4%, NVTK 2% (100% total).
- SBCN remains at 21%; the owner rejected reducing an already-held position by one percentage point solely for round-number allocation.
- SBFR rejected in favour of SBMM: approximately 1 percentage point of expected incremental return at a 5% sleeve did not justify adding another instrument and operational context.
- SBGD rejected in favour of SBMM: no sufficiently strong portfolio-level rationale for the proposed geopolitical hedge; the owner judged its risk profile inferior to the existing currency sleeve and noted the absence of cash flow.
- SBMX replaced by individual stocks. Equity sleeve: SBER 4%, TATN 4%, NVTK 2%.
- CNRU excluded because the T-Technologies offer/corporate-action information creates unwanted event volatility; the owner does not plan portfolio intervention before at least 2027-01-04.
- TATN selected as the sole oil-sector name after comparison with Lukoil and Gazprom Neft.

**Execution and records**
- This is an approved target, not a broker-confirmed fill report. The last reported actual execution remains 79% SBMM / 21% SBCN / 0% SBCB until the owner reports new fills.
- Full rationale: `llm_memory/portfolio/decisions/2026-12-30.md`.
- Canonical target state: `llm_memory/portfolio/CURRENT_STATE.md`.
- Conditional IMOEX/MCFTR-to-stock-selection branch added to Stage 21 of `llm_memory/portfolio/DAILY_PROTOCOL.md`.



## 2026-12-30 — Generator validation sequence revised

The first approved design compared unconditional MBB with the full current generator driven by a causal EWMA-HL20 proxy Probability Input. Review of the implementation and EDA showed that this bundled the bridge, scenario allocation and conditional inputs, so the first result would not isolate the source of any gain or failure. The code is MBB plus a marginal quantile bridge, not FHS. Volatility clustering and short-horizon state-conditioned tail exposure justify a later conditional-model test, but sparse joint-tail support and rolling-RV overlap do not justify jumping directly to a copula or latent-state model.

The owner therefore reordered the work into three tests: (1) isolate the bridge by comparing current MBB + bridge with plain unconditional MBB on identical raw paths and past-only unconditional quantile targets; (2) compare a point-in-time feature-conditioned statistical generator with the best unconditional candidate; (3) allow one audited remediation and one sealed confirmation of that conditional candidate. FHS remains a candidate in separate Path 2 model selection. Research calls mathematical functions directly; the production one-JSON interface is unchanged.

Implemented `generate_unconditional_mbb` with descriptive marginal, temporal and cross-asset controls and focused synthetic tests. New local tests await owner execution. See `docs/research/GENERATOR_VALIDATION_MODEL_SELECTION.md` for the complete specification and decision history.


## 2026-12-30 — Test 1 real-data WF runner implemented

**Owner direction**
The owner confirmed 17 focused MBB control tests green and explicitly required a statistical walk-forward on actual market data, not another synthetic correctness exercise.

**Implementation**
- Added `src/generative_agent/research/generator_wf.py` and `scripts/research/run_generator_wf_test1.py`.
- Test compares plain unconditional MBB with the current MBB + quantile bridge using identical raw MBB paths at every origin.
- Uses the frozen local Parquet dataset; intersects MCFTR, RGBITR, CNY/RUB and RUB gold price timestamps before computing common-clock log returns.
- Forecast origins every five common observations. Bridge target quantiles use only fully matured historical cumulative-return windows.
- Reserves the latest 20% of eligible origins as sealed and purges at least 240 source observations before the sealed segment.
- Primary metrics: standardized marginal CRPS at 5/20 observations, paired moving-block bootstrap intervals and Holm correction. Additional metrics: raw/standardized quantile loss, Energy Score, Variogram Score, randomized PIT, q05/q95 coverage, archive-tail Brier, conditional Kupiec POF when at least 30 exception clusters are available, effective archive sample size, path autocorrelation, drawdown and cross-asset dependence.
- Input data are hashed for reproducibility. Raw market data and per-origin Parquet score files remain local-only.
- Report destination: `docs/research/GENERATOR_WF_TEST1_REPORT.md`.

**Status**
- Runner implementation committed; real-data execution is pending owner-side run.
- No forecast result, CI result or model verdict is claimed.
- The 17 green synthetic tests close only the technical C0b checkpoint, not statistical validation.
