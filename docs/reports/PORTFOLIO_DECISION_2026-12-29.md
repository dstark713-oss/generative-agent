# Portfolio Decision Record — 2026-12-29

**Status:** owner-approved portfolio definition; no trade execution is performed by this repository.
**Source context:** Probability Input `ru-macro-2026-12-28-v2`, generator audit and owner discussion on 2026-12-29.
**Decision scope:** distinguish the generator's test candidate from the owner's actual allocation.

## 1. Model portfolio used for tests

Keep `bear_core` as a model candidate, not as the live portfolio:

| Series | Weight |
|---|---:|
| RGBITR | 20% |
| CNY/RUB | 80% |
| **Total** | **100%** |

This candidate exists to test a BEAR-oriented allocation hypothesis under the generator. It is not the owner's real allocation and must not be silently substituted for it.

## 2. Owner's real portfolio

| Fund | Weight |
|---|---:|
| SBMM | **76%** |
| SBCN | **21%** |
| SBCB | **3%** |
| **Total** | **100%** |

This is the owner's explicit allocation decision. It is a portfolio definition, not an instruction to place orders. The remaining allocation is held in SBMM.

## 3. Mapping logic

The owner started from `bear_core` (20% RGBITR / 80% CNY/RUB), replaced the bond-return leg with a split between ruble money-market exposure and an FX-bond sleeve, mapped the currency leg to SBCN while deducting the SBCB replacement share, and scaled the resulting non-cash structure to 30% of total capital. The remainder is assigned to SBMM.

The 76/21/3 result is the owner's accepted construction. It is not volatility targeting, risk parity, or a statistical risk-budget optimization. Volatility is not used as a synonym for risk.

## 4. Independent assessment of the thesis

The strongest part of the owner's reasoning is the decomposition of nominal bond total return into income/carry and price/duration effects. A positive total-return index does not mean the underlying bond price is safe; coupons can offset a price decline without eliminating duration risk. Replacing some OFZ duration exposure with a money-market sleeve is therefore a coherent response to concern about ruble duration.

The SBCB substitution is directionally coherent but not a clean replication of either component. SBCB is a fund of foreign-currency bonds, not a pure FX cash instrument. Its return can contain currency translation, coupon accrual/reinvestment, issuer credit-spread changes, default risk, and bond duration. The 3% position is small, but its risk is not reducible to "coupon plus FX". SBCN and SBMM also have different currency and liquidity exposures; the resulting portfolio is a mixed RUB/CNY/USD structure, not the original 80% CNY hedge.

The 30% scaling rule is a capital-exposure choice made by the owner. It does not prove that the portfolio has only 30% risk or that 24% foreign-currency fund exposure contributes 24% of total risk. Risk contribution depends on the joint distribution, nonlinear tails, liquidity, fund structure and stress correlations. Do not infer a risk budget from the weight arithmetic.

## 5. Assessment of the owner's earlier instrument argument

- Negative scenario-adjusted 5-session EV for MCFTR is a reason to demand a better entry thesis, not proof that equities are categorically uninvestable. The same report's historical unconditional EV is positive, while the scenario targets are subjective. The conclusion to exclude equity is a defensible owner preference under weak conviction, but it is not established by one short-horizon EV estimate.
- RGBI price return and RGBITR total return must not be conflated. The gap is consistent with income contribution, but past income offset is not a guarantee of future carry or protection from duration repricing.
- "Why own duration when cash yields?" is a valid opportunity-cost comparison, but it requires forward net carry, expected rate path, duration, reinvestment and tax/fee comparisons. A historical total-return comparison alone cannot settle it.
- Gold versus CNY/RUB: the current scenario inputs favour CNY, but those inputs are expert assumptions and do not establish that gold is dominated in all future regimes.
- SBCB's role should be judged as a distinct credit-and-duration-bearing USD bond exposure, not as a mechanical sum of risk-free coupons and FX.

## 6. Assistant's independent position

I agree with the owner's broad move away from concentrated ruble duration and with using SBMM as the dominant liquidity/cash-management sleeve. I do not treat the generator's BEAR expected return as a reliable forecast: the audit found a material quantile-bridge implementation defect and the scenario targets are judgemental.

I accept the owner's 76/21/3 allocation as the recorded owner decision, but I would not describe it as a proven risk-optimal allocation. The most important unresolved counterargument is that SBMM's RUB exposure can lose real purchasing power under renewed devaluation/inflation, while SBCN and SBCB introduce currency, fund-structure, credit and liquidity risks. The allocation trades duration exposure for a different set of risks; it does not remove risk.

## 7. Decision status

- `bear_core`: retain as a model/test candidate, 20% RGBITR / 80% CNY/RUB.
- Real portfolio: SBMM 76% / SBCN 21% / SBCB 3%.
- No live orders or broker actions.
- Do not use the defective pre-fix generator tail metrics as validation of this allocation.
