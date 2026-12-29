# Portfolio decision proposal — 2026-12-30

**Status:** accepted by the user for independent audit and second opinion. Not yet the final post-audit decision or an execution record.

## Actual portfolio at decision time

| Instrument | Actual weight |
|---|---:|
| SBMM | 79% |
| SBCN | 21% |
| SBCB | 0% |

The unfilled 3% SBCB order remained in SBMM. The analysis starts from the actual 79/21 portfolio, not the earlier 76/21/3 target.

## Proposed target allocation

| Instrument | Target weight | Change |
|---|---:|---:|
| SBMM | 45% | -34 pp |
| SBCN | 15% | -6 pp |
| SBFR | 20% | +20 pp |
| SBGD | 10% | +10 pp |
| SBMX | 10% | +10 pp |
| **Total** | **100%** | |

## Rationale

- Reduce the 79% concentration in the money-market fund while retaining SBMM as the largest allocation.
- Keep a smaller CNY money-market exposure through SBCN; it is not a direct CNY/RUB position.
- Add floating-rate bond exposure through SBFR, with corporate credit risk.
- Add a limited gold allocation through SBGD as a distinct risk source.
- Add a limited Russian equity allocation through SBMX rather than excluding equities entirely.

This is a material rebalance, not a cosmetic adjustment. Execution should use limit orders and account for spreads and liquidity.

## Evidence boundary

The generator's sticky_inflation model portfolio (MCFTR 10 / RGBITR 40 / CNY/RUB 30 / GLDRUB 20) performed defensively versus its equal-weight baseline in the generated paths. That result is conditional on the current generator design and is not a direct mapping to these ETFs.

Known limitations include winsorized marginal tails at q05/q95, shared historical dependence across scenarios, reused BEAR marginal targets for three stress scenarios, no Monte Carlo uncertainty or seed/block-length sensitivity, and simplified daily-rebalanced accounting without full execution costs, basis, roll, margin, or tax modeling. Futures OI/volume observations are descriptive only and do not establish participant direction or intent.

**Audit request:** challenge the proposed weights, instrument roles, and assumptions; identify the strongest counterargument and provide an independent alternative allocation. Do not treat the proposal as validated merely because it was accepted for audit.
