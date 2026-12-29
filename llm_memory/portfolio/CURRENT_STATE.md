# Portfolio Current State

Updated: 2026-12-30

This file is the canonical quick-read state for the Portfolio Agent. Historical rationale belongs in `decisions/`; the project chronology belongs in `docs/JOURNAL.md`.

## Owner-approved target portfolio (2026-12-30)

| Instrument | Target weight |
|---|---:|
| SBMM | 69% |
| SBCN | 21% |
| SBER | 4% |
| TATN | 4% |
| NVTK | 2% |
| **Total** | **100%** |

This is the latest owner-approved target structure, not the executed portfolio. It supersedes the 2026-12-29 target of SBMM 76% / SBCN 21% / SBCB 3%. The owner has not yet supplied a new execution report for this target; preserve the latest owner-reported actual execution below until updated.

## Latest owner-reported actual execution (2026-12-29)

| Instrument | Actual weight |
|---|---:|
| SBMM | 79% |
| SBCN | 21% |
| SBCB | 0% |
| **Total** | **100%** |

Execution facts supplied by the owner: the full 21% SBCN target was filled; the 3% SBCB limit order was not filled. The unfilled SBCB allocation remains in SBMM. This 79/21/0 split is the current owner-reported actual portfolio for daily reasoning until superseded by a newer execution update. It is not independently verified against broker records or the local ledger.

The reported daily portfolio result is 0% (owner-supplied; calculation basis and ledger reconciliation not independently verified).

## Model/test portfolio

`bear_core` remains a generator candidate, not the live portfolio:

| Series | Weight |
|---|---:|
| RGBITR | 20% |
| CNY/RUB | 80% |
| **Total** | **100%** |

Do not conflate this historical model candidate with the real SBMM/SBCN/SBCB portfolio. It is not a template or an automatically approved starting point for the next scenario cycle.

## Critical scope firewall: actual holdings versus model tickers

The SBMM/SBCN/SBCB rows above are the owner's actual/approved execution-portfolio instruments. They are **not** research-dataset tickers and must never be copied into scenario-conditioned model portfolios or Probability Input portfolio weights.

The construction note below records a historical mapping from an earlier model candidate into fund exposures. It is historical provenance only. It does not authorize repeating that mapping, substituting funds for research series, or using the live execution universe at protocol stages 7 or 11.

For the current 23-stage workflow:
- stages 1–3 capture the actual execution portfolio and refresh the research dataset;
- stages 7 and 11 construct conditional model portfolios using only verified tickers/series IDs present in that refreshed dataset;
- stage 16 is the first and only stage that translates model conclusions into executable ETF/futures instruments, after generation analysis and instrument-level checks.

Never infer that an ETF/fund is a dataset series because it tracks, resembles or economically corresponds to one. Never infer that a dataset series is directly tradable.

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

- Latest owner-approved allocation decision: `llm_memory/portfolio/decisions/2026-12-30.md`.
- Previous allocation decision and independent assessment: `llm_memory/portfolio/decisions/2026-12-29.md`.
- Portfolio Agent role: `llm_memory/portfolio/AGENT.md`.
- Daily workflow: `llm_memory/portfolio/DAILY_PROTOCOL.md`.
- Shared system state: `llm_memory/system/STATE.md`.
