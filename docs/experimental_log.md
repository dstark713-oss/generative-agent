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
