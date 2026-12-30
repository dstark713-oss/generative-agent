# Research System Design

**Status:** Research Only architecture  
**Date:** 2026-12-30

## 1. Purpose

This repository is a reproducible research environment for financial time series. Its purpose is to investigate data properties, formulate falsifiable hypotheses, test statistical models and evaluate predictive distributions against future realized observations.

It is not a portfolio decision system, production forecast service, broker, trading bot or LLM probability generator.

## 2. Research lifecycle

1. Preserve native source histories and provenance.
2. Build point-in-time research panels appropriate to each question.
3. Describe distributional, temporal, cross-series and regime properties.
4. Form explicit hypotheses and competing explanations.
5. Implement statistical methods with synthetic invariants and bounded computation.
6. Evaluate models chronologically with proper scores, calibration tests and uncertainty intervals.
7. Record limitations, negative results and unresolved conclusions.
8. Update research priorities only from accumulated evidence.

## 3. Architecture

1. **Data Foundation** — source identity, timestamps, local histories and ingestion provenance.
2. **Research Configuration** — versioned YAML settings for each experiment.
3. **Descriptive Research** — EDA, scale/shape, regimes, tails, calendars and dependence.
4. **Statistical Methods** — reusable mathematical primitives and candidate models.
5. **Validation** — walk-forward evaluation, proper scores, calibration tests, bootstrap uncertainty, multiplicity and robustness.
6. **Evidence** — method notes, reports, journal and learning records.

## 4. Data and point-in-time rules

- Native histories remain independent unless a research design explicitly requires a common panel.
- Do not silently interpolate, forward-fill or splice incompatible series.
- At each forecast origin, only information available at that origin may enter model fitting or forecast construction.
- The frozen dataset is read-only. A new hypothesis does not trigger a refresh or broad re-audit.
- A narrow data review is considered only after a concrete material defect is demonstrated and the owner authorizes it.

## 5. Statistical validation

- Synthetic tests establish implementation invariants, not empirical model validity.
- Use chronological splits and walk-forward scoring.
- Preserve untouched confirmation data where the design requires it; once inspected, a holdout is no longer untouched.
- Report sample size, effective support, uncertainty and multiplicity-adjusted inference.
- Separate proper predictive scores from calibration tests.
- Do not interpret failure to reject as proof of adequacy.
- No universal absolute pass threshold exists for CRPS, Energy Score or Variogram Score.

## 6. Reproducibility and governance

Every research run should identify source commit, method/config version, data vintage/cutoff, universe, forecast origins, horizons, random seeds, metrics, tests and report location.

Raw data, generated arrays, caches, local databases and credentials remain outside Git. Commit compact methods, synthetic tests and human-readable reports.

All repository work defaults to `main`. No branches, worktrees or pull requests without explicit owner approval.
