# Generator Audit Review — 2026-12-29

**Source:** independent Qwen audit supplied by the owner (audit of Decision Report, Probability Input JSON, `joint_paths.py`, and `runner.py`). Qwen explicitly did not run the generator or tests.
**Implementation status:** partial remediation committed to `main`; no new generator run.
**Current main:** `c1e050e37fd3511f0b8c9d8fed9aa790d15cdd01`.

## Executive assessment

The audit's most important finding was correct: the quantile bridge estimated source quantiles separately inside each path chunk. Each chunk therefore received a different empirical transformation. The combined scenario ensemble was a mixture of transforms and could not be expected to reproduce the JSON target quantiles. The reported discrepancy for the 100% CNY/RUB candidate was a direct calibration invariant failure, not ordinary Monte Carlo uncertainty.

The second important finding was unbounded linear extrapolation beyond empirical q05/q95. The slope was inferred from sparse outer quantile knots and then extended arbitrarily far into the tails. This could manufacture extreme values and materially distort portfolio tails.

I agree with Qwen that the pre-fix report's q05/MDD outputs were not decision-grade. The audit also identified genuine reporting omissions and unresolved path-model limitations. The patch addresses the two implementation defects and improves visibility, but it does not make the generator a calibrated forecast model.

## Finding-by-finding disposition

| Qwen finding | Assessment | Disposition in this commit |
|---|---|---|
| Source quantiles estimated on chunks of at most 128 paths | Confirmed critical implementation defect | Fixed: source knots now estimated on the complete scenario ensemble; bridge is applied to that ensemble using common knots. Bootstrap generation remains internally chunked. |
| Unbounded linear extrapolation beyond q05/q95 | Confirmed critical tail defect | Fixed conservatively: clip mapped values outside source q05/q95 to target q05/q95; record counts/fractions outside source knots and policy in run log. This is winsorization, not a validated tail model. |
| Bridge can distort dependence between bridged and unbridged paired indices | Confirmed structural concern | Not fully fixed. Full pairwise dependence is now visible, but scenario-specific dependence and TR/price income decomposition remain open. |
| Inner join makes actual panel end earlier than declared as_of | Confirmed data-provenance/reporting issue | Partially fixed: report/log now expose the last common date and calendar-day staleness. Missing dates are not fabricated or forward-filled. |
| Only four strongest correlations are reported | Confirmed reporting defect | Fixed: all pairwise correlations are emitted at each horizon, with Pearson and Spearman. |
| block_length=5 may understate pathwise MDD at 240 sessions | Valid methodological risk; magnitude not established by audit | Not fixed. No sensitivity run at 5/20/60 was performed. |
| Same rank copula used in every scenario despite regime-dependent empirical dependence | Valid structural limitation | Not fixed. Scenario-specific dependence requires a separately estimated and validated method. |
| Pearson on heavy-tailed cumulative returns is fragile | Valid statistical criticism | Partially addressed by adding Spearman; Pearson remains displayed for continuity. |
| 20,000 paths create false precision; no MC intervals or seed sensitivity | Valid uncertainty/reporting concern | Not fixed. No multi-seed simulation or confidence intervals were generated. |
| Missing joint bond+FX stress scenario | Valid scenario-coverage gap | Not fixed. Requires an owner-approved scenario and new forecast vintage. |
| IMOEX/RGBI cannot be treated as scenario forecasts without explicit income/price treatment | Correct | No scenario quantiles were invented. They remain diagnostic-only. Explicit income decomposition is still required before scenario use. |
| Daily-rebalanced accounting and MDD implementation | Qwen found these calculations correct | Retained. This does not validate the bootstrap or forecast assumptions. |
| Look-ahead leakage | Qwen found no evidence of leakage in the inspected code | No change; the discovered issue was stale common information set, not look-ahead. |

## Technical changes

### 1. Scenario-wide quantile calibration

Before the patch, each chunk computed its own `source_q`. After the patch, the generator:
1. samples the full raw path ensemble for one scenario (the bootstrap sampler still generates it in internal chunks);
2. estimates one set of source quantile knots per forecasted series and horizon on that full scenario ensemble;
3. applies the same mapping to the complete scenario paths;
4. writes the bridged scenario paths to the overall output.

A memory preflight now accounts for the scenario buffer and bridge workspace. The path engine remains bounded by the configured memory budget and fails before allocation if the estimate exceeds it.

### 2. Bounded tail transformation

The bridge no longer extends empirical q05/q95 slopes beyond their observed knots. Values below/above the source outer knots map to the target outer knots. Diagnostics include source q05/q95, counts below/above, fraction outside the outer knots, and the explicit policy string.

This removes uncontrolled extrapolation but introduces point mass at target q05/q95. It must not be described as a fitted tail model or as proof that extreme risk is bounded in reality.

### 3. Dependence and data freshness reporting

The report now includes all 15 pairwise combinations for the six-series universe at every horizon, with Pearson and Spearman. It also exposes the final common panel date and its calendar-day distance from `as_of`.

This makes missing evidence visible; it does not solve the underlying stale-source issue or regime-dependent copula limitation.

## Regression tests added

- Scenario ensemble calibration test checks all five requested marginal quantiles across multiple horizons after generation with a chunk size of 128.
- Tail-map test verifies extreme inputs are clipped to target outer knots rather than extrapolated.
- Runner test checks common-panel date/staleness metadata and the complete 15-pair dependence matrix with both correlation measures.

**Verification status:** these tests were added but not executed in this session. A GitHub Actions workflow-run query for the final commit returned no runs. No generator rerun was performed. Do not treat this patch as test-passing or as a validated replacement report.

## What must remain blocked

1. Do not use the pre-fix generator tail metrics as evidence for allocation decisions.
2. Do not interpret the new winsorized q05/q95 as calibrated tail risk.
3. Do not use scenario labels on IMOEX/RGBI as scenario-conditioned forecasts.
4. Do not claim MDD is robust until block-length sensitivity is measured.
5. Do not claim scenario-specific dependence until it is estimated and tested.
6. Do not call 20,000 paths precise without Monte Carlo uncertainty analysis.
7. Do not claim the latest panel is current merely because the input JSON has a recent `as_of`; use the recorded common date.

## Conclusion

The patch removes two confirmed implementation defects and makes two hidden reporting issues visible. The generator is less misleading than before, but it remains an engineering scenario engine with subjective inputs, historical rank dependence, limited stress coverage and unquantified model uncertainty. The next valid evidence must come from executing the regression suite and running a new immutable generator vintage; neither action was performed here.
