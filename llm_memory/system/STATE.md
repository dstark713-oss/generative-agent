# Current Research State

Updated: 2026-12-31

## Project identity

The repository is a **Research Only** system. Production path generation and external model-input contracts are not part of the active architecture.

- Charter: `llm_memory/system/CHARTER.md`.
- Architecture: `llm_memory/system/ARCHITECTURE.md`.
- Research role: `llm_memory/research/AGENT.md`.
- Governance: `llm_memory/research/GOVERNANCE.md`.
- Collaboration rules: `llm_memory/assistant/WORKING_MODEL.md`.

## Research foundation

- The frozen market dataset and existing data-audit artifacts are preserved.
- EDA, PIT Panel, Regimes & Tails, Scale & Shape, futures behaviour and Stage 4 research artifacts remain.
- The dataset is not to be refreshed, rewritten or broadly re-audited. Only a demonstrated critical defect can justify a narrowly scoped review, with owner authorization.
- The historical MBB + quantile-bridge comparison remains archived; the bridge is not active.
- Plain unconditional MBB absolute validation is closed. Decision: suitable only as the research baseline; not suitable for standalone calibrated marginal forecasting, tail-risk/VaR/ES inference, joint dependence modelling or drawdown/path-risk estimation. It is not approved for operational use.

## Active checkpoint: Test 2B scale-only conditional marginal model

**Status:** high-level scope approved by owner; detailed method specification proposed, awaiting approval before implementation. Method: `docs/research/TEST_2B_METHOD.md`. Chronological record: `docs/JOURNAL.md`.

Owner-mandated sequence:
1. Freeze Test 2B specification.
2. Implement isolated Test 2B code/config/tests.
3. Owner runs the frozen local-data walk-forward.
4. Analyze the empirical result.
5. If failure/underperformance: exactly one comprehensive audit script/report, only to gain knowledge and understand failure. No iterative audit layers or automatic tuning.
6. If positive: one bounded positive-result verification of provenance, score/PIT reconstruction, calibration, gates and sensitivity.
7. After terminal classification and conditional audit/verification, transition to Path 2 / Filtered Historical Simulation (FHS), regardless of Test 2B outcome.

Test 2B is separate from historical Test 2A and uses the frozen dataset. The 50 previously inspected sealed origins cannot be used for selection or confirmation. No dataset refresh or mutation. No cross-market, directional, conditional skew or conditional tail features in Test 2B. The proposed fixed Student-t shape is not a claim that the true returns are symmetric.

**Path 2 is mandatory after Test 2B and remains a separate research branch.** Do not merge FHS into Test 2B or cancel Path 2 because Test 2B fails or succeeds.

## Completed checkpoint: Test 2A comprehensive audit

**Status:** audit CLOSED; second-WF decision OPEN and NOT AUTHORIZED. The full empirical result is committed at `docs/research/TEST_2_AUDIT_REPORT.md`; chronological decision record is in `docs/JOURNAL.md`.

### Frozen historical experiment

- Test 2A scope remains the historical registered experiment: MCFTR, RGBITR, CNY/RUB and RUB gold; H5/H20; 149 development origins, 48 purged, 50 previously inspected sealed; A = EGARCH/skew-t leverage variants; B = regularized distributional regression volatility-only and volatility + tail/asymmetry variants; Plain MBB is the fixed comparator.
- No dataset refresh or mutation. Sealed data remains exploratory and cannot be used for selection or confirmation.
- Historical run signature: `f8449739b4a1cf717f259b219004d5ced1f74caa852f0dfe8c91967541dd4289`.

### Audit findings

- Provenance 15/15 and cached MBB baseline 1,192/1,192 reconcile. All 9,524 reconstructed distributions reproduce CRPS/PIT to floating-point tolerance; zero reconstruction failures.
- Development fits: 4,768 attempts; 1,733 converged (36.3%); 3,029 ABNORMAL warnings; 6 failures. 63.6% of model score rows came from non-converged fits.
- A/B absolute calibration: 21 rejected, 43 unresolved, zero passing across 64 A/B cells; MBB has 4 passing and 4 unresolved across 8 cells. All-scored CRPS gains do not survive Holm. One converged-only significant cell has only 50/149 origins and is sensitivity, not a pass. PBO has zero valid splits/eligible candidates and is unsupported. C remains closed.
- A is dynamic in scale but static in standardized shape; kappa repeatedly presses against its upper bound. B shows some scale signal but skew/tail heads are nearly constant; adding tail features worsens fit success. Forward-feature evidence is materially stronger for future volatility than for future skew/tail outcomes, but the 360 diagnostic comparisons are uncorrected and overlapping.
- Historical B v2 had a confirmed softplus defect. Production model version is now 3 with stable softplus; v2 behavior is retained only for historical reconstruction. No v3 WF has been run.
- Latest inspected focused CI run `52966587032`: 20 passed / 2 failed. CI is not green. See the run and the audit report; do not claim a clean test suite.
- Original L-BFGS iteration/evaluation telemetry was not saved; exact termination causes remain unresolved.

### Decision boundary

The audit rejects suitability of the tested A/B implementations under the registered gates. It does **not** prove that conditional distribution forecasting in general is invalid. No automatic fine-tuning, second WF, nonlinear expansion, regime model or integration C.

Available owner decisions:
1. Stop Test 2A and close the tested A/B line as not suitable / concept unresolved.
2. Run one corrected v3 replication on the same frozen origins, explicitly labelled corrected development evidence, not independent confirmation.
3. Propose a separate, narrower scale-only conditional-distribution experiment if the owner wishes to test the strongest remaining predictive signal. This is a new specification, not a silent edit to Test 2A.

No choice is made on the owner's behalf. Any new WF requires an explicit approved specification and frozen gates.
