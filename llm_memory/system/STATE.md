# Current Research State

Updated: 2026-12-30

## Project identity

The repository has been reset to **Research Only**. Production path generation and external model-input contracts are not part of the active architecture.

- Charter: `llm_memory/system/CHARTER.md`.
- Architecture: `llm_memory/system/ARCHITECTURE.md`.
- Research role: `llm_memory/research/AGENT.md`.
- Governance: `llm_memory/research/GOVERNANCE.md`.
- Collaboration rules: `llm_memory/assistant/WORKING_MODEL.md`.

## Research foundation

- The frozen market dataset and existing data-audit artifacts are preserved.
- EDA, PIT Panel, Regimes & Tails, Scale & Shape, futures behaviour and Stage 4 research artifacts remain.
- The dataset is not to be refreshed, rewritten or broadly re-audited. Only a demonstrated critical defect can justify a narrowly scoped review, with owner authorization.
- The historical MBB + quantile-bridge comparison remains an archived research result. The bridge and production wrapper are removed from active code.
- Plain unconditional MBB absolute validation is closed. Decision: suitable only as the research baseline; not suitable for standalone calibrated marginal forecasting, tail-risk/VaR/ES inference, joint dependence modelling, or drawdown/path-risk estimation. It is retained as the fixed control for Test 2. It is not approved for operational use.

## Active checkpoint: Test 2 — Feature-conditioned statistical generator vs Plain MBB baseline

Question: does a feature-conditioned statistical generator add predictive value over the fixed unconditional Plain MBB baseline?

The validation must assess its own absolute forecast quality, not merely compare it with another model.

Primary evaluation design:
- reuse the existing frozen data loader, common panel and Test 1 origin calendar;
- use only history available at each origin;
- preserve the existing chronological development/purge/sealed segmentation, while explicitly marking the previously inspected sealed period as exploratory rather than untouched confirmation;
- primary horizons 5 and 20; 60/120/240 remain support-limited exploratory horizons;
- main MBB block length 5, with 3/10/20 as predeclared sensitivity configurations;
- use origin moving-block bootstrap for uncertainty and account for overlapping targets; rolling 756/1260 history windows are available as sensitivity runs;
- apply Holm correction within predeclared primary test families.

Primary marginal calibration tests:
- randomized finite-ensemble PIT Cramér–von Mises statistic with dependence-aware bootstrap calibration;
- q05/q95 coverage deviations with origin-block bootstrap confidence intervals;
- Berkowitz transformed-PIT likelihood-ratio statistic with asymptotic reference plus a separate dependence-aware block-bootstrap score test;
- Ljung–Box PIT dynamics at lags 1/5/10 as a secondary diagnostic.

Risk/tail tests:
- q05/q95 Kupiec frequency and Christoffersen independence/conditional-coverage tests, secondary to dependence-aware intervals;
- q01/q99 exact binomial intervals and tail severity only when event support permits;
- ES backtests are reported as insufficient support unless exception counts justify inference.

Joint/path tests:
- Energy Score and Variogram Score with origin-block bootstrap intervals;
- joint-tail Brier score and calibration intervals for predeclared events;
- drawdown-distribution CRPS/quantile loss and fixed-threshold drawdown-event calibration.

Risk utility:
- VaR95 frequency/independence and ES tests only where supported;
- Fissler–Ziegel joint VaR/ES score as a comparative score, not a universal pass threshold.

## Interpretation constraints

- CRPS, Energy Score and Variogram Score have no universal absolute pass threshold. Report score levels and uncertainty; use calibration tests for calibration claims.
- Failure to reject a calibration null is not proof of calibration. Report power/support and effect intervals.
- The 2025-01-30 to 2026-01-19 sealed segment was already inspected in the MBB+bridge comparison. New absolute tests on it are exploratory, not independent confirmation.
- Do not repeat the dataset audit. Reuse the established loader and frozen data.
- Research outputs do not trigger autonomous actions.

## Verification

- Owner confirmed 17 focused synthetic tests green for the former unconditional MBB control on 2026-12-30. These tests are historical implementation evidence only.
- Test 1 real-data WF report was pushed and reviewed. Bridge showed no demonstrated incremental value and plain MBB was retained as the unconditional research candidate.
- Plain MBB absolute WF report was pushed and reviewed on 2026-12-31; the 247-origin run completed from cached checkpoints. The baseline decision and four excluded task categories are recorded in docs/JOURNAL.md.
- Next approved experiment is Test 2: feature-conditioned statistical generator versus the fixed Plain MBB baseline. Test 3 remediation and sealed confirmation remain gated on review of Test 2.
