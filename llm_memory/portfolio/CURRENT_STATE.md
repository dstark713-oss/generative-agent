# Portfolio Current State

Updated: 2026-12-29

This file is the canonical quick-read state for the Portfolio Agent. Historical rationale belongs in `decisions/`; the project chronology belongs in `docs/JOURNAL.md`.

## Owner-approved real portfolio

| Instrument | Weight |
|---|---:|
| SBMM | 76% |
| SBCN | 21% |
| SBCB | 3% |
| **Total** | **100%** |

Status: owner-approved portfolio definition recorded on 2026-12-29. This is not an order or evidence of broker execution. Do not infer a later change unless a newer owner-approved decision is recorded.

## Model/test portfolio

`bear_core` remains a generator candidate, not the live portfolio:

| Series | Weight |
|---|---:|
| RGBITR | 20% |
| CNY/RUB | 80% |
| **Total** | **100%** |

Do not conflate this model candidate with the real SBMM/SBCN/SBCB portfolio.

## Construction note

The owner mapped the original 20% RGBITR / 80% CNY-RUB candidate into fund exposures, scaled the non-cash structure to 30% of total capital, and assigned the remainder to SBMM. The resulting accepted weights are 76/21/3. This is a capital-allocation construction, not volatility targeting, risk parity or a validated risk-budget optimization.

## Current instrument knowledge

- SBMM: RUB money-market/repo sleeve.
- SBCN: CNY money-market/short-term yuan exposure.
- SBCB: foreign-currency bond exposure with FX, coupon, credit-spread, issuer-credit, duration and liquidity risks.
- SBBY: documented as a separate CNY bond-plus-repo exposure class for reference only. It has not been added to the owner-approved allocation or generator universe.

## Active constraints and interpretation rules

- No live orders, broker access or autonomous capital movement.
- Owner retains approval over allocation changes.
- Keep expected return, volatility, terminal loss, pathwise drawdown, liquidity and ruin risk separate.
- A 30% capital scaling rule is not a 30% risk budget.
- Do not use the defective pre-fix generator tail metrics as validation of the allocation.
- Generator scenario inputs are subjective unless separately calibrated; Monte Carlo path count does not remove epistemic uncertainty.
- The Portfolio Agent must produce its own target-allocation/action proposal; it must not use HOLD as its own decision. Any advice to retain the owner's current structure is separate from the agent's own proposal.

## Canonical records

- Full allocation decision and independent assessment: `llm_memory/portfolio/decisions/2026-12-29.md`.
- Portfolio Agent role: `llm_memory/portfolio/AGENT.md`.
- Daily workflow: `llm_memory/portfolio/DAILY_PROTOCOL.md`.
- Shared system state: `llm_memory/system/STATE.md`.
