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

