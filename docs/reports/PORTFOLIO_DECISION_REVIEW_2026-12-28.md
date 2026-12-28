# Portfolio Decision Review — 2026-12-28

**Status:** owner-approved candidate-grid stage; awaiting Qwen audit.  
**Purpose:** review the proposed scenario probabilities, their rationale and five portfolio candidates before any Probability Input JSON is authored.  
**Decision boundary:** this is a real portfolio decision workflow, not a test. No allocation is being executed or accepted by this document.

## 1. Decision frame

- Equity exposure is represented only by **MCFTR**. No individual securities or tickers are in scope.
- Current comparison portfolio: **8% MCFTR / 92% RGBITR**.
- Fixed generator baseline: **25% MCFTR / 25% RGBITR / 25% GLD/RUB / 25% CNY/RUB**.
- The four-series candidate portfolios are fully invested and sum to 100%.
- Evaluation horizons: **5, 20, 60, 120 and 240 trading sessions**, on one 240-session generated path.
- The v1 generator evaluates supplied static weights under its interim daily-rebalanced convention. It does not optimize, rank, select or backtest dynamic entry schedules.

## 2. Proposed scenario probabilities

These are the Portfolio Agent's **subjective prior weights**, not empirically calibrated event frequencies and not owner-approved beliefs.

| Scenario | Probability | Core path |
|---|---:|---|
| BASE — restrictive stability / slow normalization | **50%** | Inflation remains above target; policy stays restrictive before gradual easing. Domestic demand and earnings remain subdued. Bonds retain carry support; equities recover unevenly rather than entering a broad durable rally. |
| BEAR — renewed risk-off / fiscal and FX stress | **30%** | Weak commodity/fiscal receipts, persistent inflation or external/geopolitical stress pressure risk assets. The ruble weakens and risk premia rise. Gold and CNY/RUB may help, but their hedge behaviour is conditional rather than guaranteed. |
| BULL — disinflation / domestic risk recovery | **20%** | Inflation cools sustainably, rate cuts resume, risk premia compress and domestic equities re-rate. Bonds may also benefit from lower yields; RUB strength can constrain RUB returns on gold and CNY. |

**Probability sum: 100%.**

### Why 50 / 30 / 20

1. **The starting market state is weak, not a clean recovery.** In the latest EDA report, IMOEX was down 15.7% over 60 observations and 25.9% over 240; MCFTR was down 0.6% over 60 and 13.1% over 240. MCFTR's latest observation is 25 December, while several other series are current through 28 December.
2. **RGBITR has been materially more stable than equities**, with a 60-observation return of -0.66% and a 240-observation return of -0.11%. Its annualized RV240 was about 5.34%, versus 22.22% for MCFTR. This supports a high bond allocation in the base and bear candidates, but does not make duration risk disappear.
3. **The rate/inflation mix argues against assuming an easy bull case.** Bank of Russia data show a 14% key rate and November inflation of 7.29%, against a 4% target. Inflation had risen from 5.98% in July to 7.29% in November, making rapid and smooth easing an unsafe central assumption.
4. **Fiscal and export receipts are a downside channel.** Reuters reported 2026 oil-and-gas revenue projected at RUB 7.94tn, 6% below 2025 and 11% below the original budget target. KSE Institute reported November oil export earnings down 22% month-on-month, with the average Russian export price falling from $102.7 to $74.1/bbl.
5. **The bear case is meaningful but not the base case.** The bond return profile and carry provide a counterweight to the weak equity trend. That supports keeping BASE at 50%, while 30% BEAR recognizes that sticky inflation, fiscal pressure and external shocks can break the benign bond-heavy path.
6. **The bull case remains possible, but needs confirmation.** A durable disinflation trend and improving earnings/risk appetite are not yet established by the current state report, so BULL receives 20%, not a dominant weight.

### Main objections to this matrix

- BEAR at 30% may still be too low if inflation accelerates, oil receipts deteriorate further or the ruble comes under renewed pressure.
- BASE at 50% may be too high if the apparent stability in RGBITR is merely a lagged response to restrictive rates and fiscal stress.
- BULL at 20% may be too low if the market has already discounted much of the bad news and policy easing resumes faster than expected.

Qwen should challenge the weights rather than merely endorse the narrative. A probability sensitivity check of at least ±10 percentage points should be performed after the first candidate evaluation.

## 3. Evidence snapshot

Source: `docs/reports/EDA_STATE_REPORT.md`, report timestamp 2026-12-28 17:19:08 UTC.

| Series | 5 obs | 20 obs | 60 obs | 240 obs | Annualized RV240 |
|---|---:|---:|---:|---:|---:|
| MCFTR | +1.30% | -4.98% | -0.55% | -13.12% | 22.22% |
| RGBITR | +0.41% | +0.34% | -0.66% | -0.11% | 5.34% |
| GLD/RUB | -2.68% | -2.74% | -16.17% | -22.20% | 30.72% |
| CNY/RUB | -0.59% | -1.01% | -1.91% | +9.49% | 14.42% |

Additional context:
- Current 60-observation correlation between GLD/RUB and CNY/RUB: **0.488**. They are not independent hedges.
- Current 60-observation correlation between RGBI and RGBITR: **0.994**. RGBI and RGBITR are alternative representations of the same bond domain, not separate diversification legs. Only RGBITR is used in the candidate portfolios.
- MCFTR's report cutoff is 25 December; do not describe it as a 28 December close.
- The EDA report is descriptive evidence, not a forecast or calibrated probability source.

Macro references:
- Bank of Russia, inflation and key-rate series: https://www.cbr.ru/eng/hd_base/infl/
- Bank of Russia, monetary policy snapshot: https://cbr.ru/eng/dkp/
- Reuters, 23 December 2026, oil-and-gas revenue outlook: https://www.reuters.com/business/energy/russias-oil-gas-revenue-seen-six-year-low-despite-price-surge/
- KSE Institute, December 2026 chartbook: https://sanctions.kse.ua/en/lower-crude-prices-cut-oil-earnings-accelerating-inflation-pressures-the-cbr/

## 4. Portfolio candidates for common-path evaluation

All weights are percentages of the fully invested candidate. They are **evaluation hypotheses**, not final recommendations.

| ID | Role / hypothesis | MCFTR | RGBITR | GLD/RUB | CNY/RUB |
|---|---|---:|---:|---:|---:|
| CURRENT_8_92 | Current owner structure | **8%** | **92%** | 0% | 0% |
| BASELINE_25 | Fixed equal-weight benchmark | **25%** | **25%** | **25%** | **25%** |
| BASE_CASE | Base: balanced risk with bond anchor | **35%** | **35%** | **15%** | **15%** |
| BEAR_DEFENSE | Bear: bond-heavy with partial FX/metal protection | **10%** | **55%** | **25%** | **10%** |
| BULL_RECOVERY | Bull: equity-led recovery exposure | **60%** | **25%** | **10%** | **5%** |

### Candidate logic and failure conditions

- **CURRENT_8_92:** preserves the owner's current structure as the live comparison point. It is not assumed to be optimal. Its main risk is concentration in one bond-return domain and sensitivity to renewed inflation / rising yields.
- **BASELINE_25:** neutral reference, not a recommended allocation. Its weakness is that equal weights can over-allocate to volatile or correlated hedge legs without regard to the current regime.
- **BASE_CASE:** balances equity recovery participation with a bond anchor and modest non-bond diversification. It fails if equities remain structurally weak while bond duration is hit by sticky inflation.
- **BEAR_DEFENSE:** reduces equity exposure and adds gold/FX exposure while keeping bonds as the largest leg. It fails if the ruble strengthens, gold falls in RUB terms, or inflation pushes bond yields higher. GLD/RUB and CNY/RUB have meaningful positive recent correlation, so the two hedge legs should not be counted as fully independent.
- **BULL_RECOVERY:** gives equities the largest share while retaining bonds and small diversifiers. It fails if recovery does not materialize or if renewed risk-off causes equity drawdowns before the thesis is confirmed.

The scenario label describes the hypothesis behind a candidate; **every candidate must be evaluated in every scenario**, not only in its matching scenario. Compare aggregate and scenario-conditional return distributions, terminal q05/q50/q95, pathwise MDD q05/q50/q95, volatility, expected value and regret versus the best candidate in each scenario. Do not rank solely by unconditional EV.

## 5. Generator / contract handling

- Probability Input v1 remains the only external generator input.
- The generator automatically appends its fixed 25%-each baseline. Do **not** manually add `BASELINE_25` to `portfolio_variants` in the JSON; retain it here as an explicit review item.
- Supply `CURRENT_8_92`, `BASE_CASE`, `BEAR_DEFENSE` and `BULL_RECOVERY` as the four explicit `portfolio_variants`.
- Use the exact v1 schema and its required horizons. No cash series or cash-weight extension is needed for the current 8% MCFTR / 92% RGBITR representation.
- No Probability Input JSON is authored by this review note. Wait for Qwen's audit and owner approval of the probability matrix before creating the immutable JSON vintage.

## 6. Qwen audit request

Please independently review:

1. Are BASE 50% / BEAR 30% / BULL 20% defensible given the EDA and cited macro evidence? Give an alternative matrix if not.
2. Which causal links are weak, missing or double-counted?
3. Is the base/bear/bull portfolio grid sufficiently distinct and economically coherent?
4. Are the bond, gold and FX exposures being treated as safer or more diversifying than the evidence supports?
5. What is the strongest contrarian argument against the proposed BASE-heavy probability mix?
6. What additional minimum evidence is required before approving the Probability Input JSON?

Return concrete objections and suggested revisions. Do not claim to have generated or evaluated portfolio paths. The generator has not been run on this proposed decision vintage.

## 7. Approval state

- Candidate-grid stage: **accepted by owner**, with current portfolio explicitly set to 8% MCFTR / 92% RGBITR.
- Scenario probabilities: **proposed by Portfolio Agent; pending Qwen audit and owner approval**.
- Candidate allocations: **proposed evaluation set; pending Qwen audit and owner approval**.
- Generator run and allocation decision: **not yet authorized by this review note**.
