# Portfolio decision proposal — 2026-12-30

**Status:** final LLM recommendation after the independent Qwen audit. Awaiting the user's decision; this is not an execution record.

## Actual portfolio at decision time

| Instrument | Actual weight |
|---|---:|
| SBMM | 79% |
| SBCN | 21% |
| SBCB | 0% |

The unfilled 3% SBCB order remained in SBMM. The analysis starts from the actual 79/21 portfolio, not the earlier 76/21/3 target.

## Initial proposal, superseded after audit

The initial 45/15/20/10/10 proposal was sent for independent audit. It is not the final LLM recommendation.

## Final LLM target allocation

| Instrument | Target weight |
|---|---:|
| SBMM | 55% |
| SBCN | 20% |
| SBFR | 5% |
| SBGD | 10% |
| SBMX | 10% |
| SBCB | 0% |
| **Total** | **100%** |

## Rationale

- Reject the initial 20% SBFR allocation: corporate floating-rate credit exposure is not represented as a separate risk factor in the generator and is too large to justify from the available evidence.
- Keep SBMM at 55% as the largest carry-like allocation while reducing the actual 79% concentration.
- Set SBCN at 20% as a deliberate currency-linked exposure, while recognizing that it is a CNY money-market fund rather than spot FX and has a meaningful carry cost relative to SBMM.
- Limit SBFR to 5% because its floating-rate profile may be useful under higher rates, but it introduces corporate credit risk not explicitly modeled by the generator.
- Retain 10% each in SBGD and SBMX as bounded gold and equity exposures.
- Do not include SBCB in the target allocation.

## Audit findings incorporated

The generator's sticky_inflation model portfolio (MCFTR 10 / RGBITR 40 / CNY/RUB 30 / GLDRUB 20) had slightly lower EV than its equal-weight baseline, but lower modeled volatility and downside quantiles. This is a risk/return trade-off, not evidence that the proposed ETF portfolio has the same properties.

The generator portfolio and the ETF portfolio are not directly interchangeable:
- RGBITR is fixed-rate government bond exposure; SBFR is corporate floating-rate exposure and is not its substitute.
- SBCN is a CNY money-market fund, not spot CNY/RUB exposure.
- SBGD and SBCN weights in the ETF proposal differ materially from the generator's modeled weights.
- SBMM introduces a large cash/money-market allocation absent from the modeled sticky-inflation portfolio.

The audit also identified a questionable CNY/RUB response in the policy-tightening scenario and shared BEAR marginal targets across stress scenarios. These issues limit scenario-specific interpretation.

## Evidence boundary

No directly calculated q05, MDD, ES, or CVaR is available for this exact ETF allocation. The independent alternative is also not a validated optimizer output. The final 55/20/5/10/10 allocation is an expert portfolio composition based on the available model evidence and instrument roles, not a mathematically optimized portfolio.

Known generator limitations include winsorized marginal tails at q05/q95, shared historical dependence across scenarios, reused BEAR marginal targets for three stress scenarios, no Monte Carlo uncertainty or seed/block-length sensitivity, and simplified daily-rebalanced accounting without full execution costs, basis, roll, margin, or tax modeling. Futures OI/volume observations are descriptive only and do not establish participant direction or intent.

Execution timing and order placement remain the user's responsibility. The recommendation does not prescribe unvalidated technical triggers as evidence-based timing rules.

## Separate equity-selection protocol proposed for future cycles

When a scenario allocation includes IMOEX or MCFTR equity exposure, consider a separate equity-selection branch before choosing an index ETF:
1. Run the relevant tools in the dstark713-oss/pipeline repository's scripts/tools directory and provide the resulting quantitative report for review.
2. Review the quantitative equity universe and local market context.
3. Select a bounded candidate list for fundamental analysis; do not perform full fundamental valuation of every listed company by default.
4. Analyze candidates using fit-for-purpose valuation methods: DCF/DDM where appropriate, and other economic/valuation models where those methods do not fit the business. Include financial quality, industry structure, corporate events, liquidity, and local macro/context.
5. Prioritize fundamental analysis, regime, and local context. Use quantitative outputs and relative strength as supporting evidence and for candidate selection, not as a substitute for fundamental judgment.
6. Compare the candidate basket with the index exposure, explicitly accounting for single-name, sector, liquidity, and concentration risks.
7. The user then provides a ticker-by-ticker view; reconcile it with the independent analysis before making the final instrument choice.

This branch is conditional on equity exposure appearing in the scenario allocation. It does not automatically replace an index with individual stocks.

**Decision status:** recommendation and proposed research protocol are documented. Awaiting the user's approval or revision; no trade execution is implied.
