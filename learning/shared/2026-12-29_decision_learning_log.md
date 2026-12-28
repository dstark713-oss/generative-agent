# Decision Learning Log — 2026-12-29

## Episode

Generator audit, model-versus-live portfolio separation, and owner allocation decision.

## What the owner did better than the assistant

1. Corrected the category error between volatility and risk. Volatility is a dispersion statistic; risk is loss relative to objectives, constraints and failure modes. A volatility target was not requested and was not a valid substitute for the owner's mechanical capital-scaling instruction.
2. Insisted on decomposing bond total return into income and price effects rather than treating RGBITR as a single undifferentiated "safe bond" asset.
3. Distinguished a model candidate (`bear_core`) from the actual portfolio. The assistant had repeatedly drifted between a test portfolio and an owner allocation.
4. Required an actual arithmetic mapping from the 20/80 candidate, rather than a generic allocation recommendation.
5. Corrected the assistant's process: independent reasoning must happen before the owner has to identify basic category mistakes.

## Where the owner's reasoning still needs challenge

1. Negative 5-session scenario EV is not proof of no equity opportunity. The scenario quantiles are subjective and the unconditional historical estimate has a different sign. A short horizon may justify no entry under current conviction, but not a universal conclusion.
2. Positive total-return index performance does not mean coupon income is risk-free. It is an aggregate price-plus-reinvested-income return; future carry, duration repricing and reinvestment are separate.
3. SBCB is not pure FX plus risk-free coupon. It carries corporate issuer credit, spread, duration and foreign-currency exposure. Do not describe the fund as a riskless way to preserve both components of RGBITR.
4. The 30% capital allocation rule is not a 30% risk budget. Weights do not map one-to-one to risk contribution.
5. A fund's currency denomination does not fully describe its economic risk. Underlying holdings, issuer domicile, currency hedging, duration, credit quality, liquidity and tracking mechanics matter.

## Generator audit lessons

- Quantile calibration must be performed on the complete scenario ensemble. Per-chunk empirical knots create a mixture of different transforms and cannot guarantee the requested scenario marginal quantiles.
- Never extrapolate empirical tail slopes outside q05/q95 without an explicit tail model. Unbounded linear extrapolation can manufacture extreme returns. The current patch uses explicit winsorization at target q05/q95 and records the mass outside source knots. This is a conservative engineering choice, not a validated tail model.
- Always report the true last common observation date after inner-joining the universe. The JSON `as_of` is not proof that every input series reaches that date.
- Show the full pairwise dependence matrix, not only the strongest four pairs. Include rank dependence alongside Pearson when cumulative returns are heavy-tailed.
- Distinguish implementation correctness from model validity. Correct daily-rebalanced accounting and correct MDD calculation do not rescue a misspecified bootstrap, scenario assumptions or dependence structure.
- A 20,000-path Monte Carlo ensemble reduces simulation noise only. It does not calibrate subjective scenario probabilities, forecast quantiles or unseen joint shocks.
- Do not claim a bug is fixed because a report looks plausible. Construct an invariant, write a test that would fail before the patch, run it, and record the actual result.

## My recurring failure modes to prevent

1. **User-led debugging:** I wait for the owner to point to a defect instead of deriving invariants and checking implementation against them.
2. **Metric substitution:** I replace the requested concept with a convenient proxy (volatility for risk, terminal return for drawdown, price return for total return).
3. **Candidate/live conflation:** I mix test weights with the real portfolio.
4. **Overclaiming from generated outputs:** I treat scenario outputs as evidence even when the input quantiles are judgemental or the bridge is defective.
5. **Incomplete closure:** I report a code change without test execution, CI evidence, or an explicit unresolved-items list.
6. **Recommendation inertia:** I defend a previously proposed portfolio instead of reopening the instrument-level logic when the owner introduces a stronger decomposition.

## Required operating protocol for future portfolio work

1. Read the current repository state and source files before making claims.
2. Restate the decision object: model candidate, live portfolio, benchmark, or hypothetical scenario.
3. Separate instrument economics into carry/income, price/duration, FX, credit, liquidity, fees and taxes.
4. Separate expected return, volatility, terminal loss, pathwise drawdown, liquidity and ruin risk. Never use one as a synonym for another.
5. Check every inference against both scenario-conditioned and historical evidence, while explicitly grading the reliability of each.
6. Generate the strongest counterargument before recommending.
7. For code, derive a mathematical invariant, implement the smallest correction, add a regression test, run tests/CI, and report exact status.
8. Keep owner decisions, model outputs and assistant opinions in separate records.
9. Never call an allocation "risk-controlled" without a defined loss objective and a validated risk measurement.
10. End every episode with decisions, commits, verification status and unresolved limitations.

## Audit disposition and remaining limitations

Fixed in this commit:
- Scenario-wide source quantile estimation instead of per-chunk source quantiles.
- Bounded tail mapping: values outside source q05/q95 are clipped to target q05/q95; affected path counts and fractions are logged.
- Full pairwise dependence reporting with Pearson and Spearman.
- Explicit common-panel end date and calendar staleness in run metadata/report.

Not fixed by this commit:
- Scenario-specific dependence/copying of regime-dependent copulas.
- Block-length sensitivity at 5/20/60 and resulting MDD bias.
- Multi-seed Monte Carlo uncertainty intervals.
- A dedicated joint bond-and-FX stress scenario.
- Explicit income decomposition for MCFTR/IMOEX and RGBITR/RGBI.
- The latest common-panel date may still lag `as_of`; this patch exposes the lag rather than fabricating missing observations.
- Winsorization avoids uncontrolled extrapolation but is not a statistically justified tail distribution.

## Verification

- Qwen source audit was read from the user's Library file.
- No local Python test suite was executed in this session.
- GitHub Actions workflow query for the final code commit returned no workflow runs.
- Therefore tests are **not claimed as passing**. The added regression tests require execution by the owner or CI.
