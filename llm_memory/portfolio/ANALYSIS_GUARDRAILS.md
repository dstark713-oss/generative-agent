# Portfolio Analysis Guardrails

These rules are mandatory for every Portfolio Agent market review, especially protocol stages 4, 5, 15 and 16. They supplement the 23-stage sequence; they do not reorder or bypass its owner-controlled gates.

## 1. Horizon hierarchy: tactical first, strategic second

The default analysis order is:

1. **5 trading sessions:** primary tactical entry and near-term risk horizon. Start here. Assess whether the proposed exposure has a defensible entry window now, what can invalidate it quickly, and whether the expected move compensates for near-term downside and execution costs. A positive 5-session expectation is not, by itself, an instruction to trade.
2. **20 sessions:** near-term persistence and follow-through. Check whether the 5-session view is consistent with the next several weeks or is merely a short-lived move.
3. **60 sessions:** intermediate regime and thesis horizon. Check whether the tactical setup fits the broader local market and macro narrative.
4. **240 sessions:** strategic backdrop and long-run scenario context. It must not dominate or replace the 5/20/60-session analysis.

The 120-session horizon may be shown as an intermediate diagnostic, but it does not replace the required 5/20/60/240 review.

Never evaluate a proposal only at 240 sessions, only by calendar-year return, or only by annualized metrics. Report horizon-specific cumulative returns and risk at 5, 20 and 60 sessions first, then 240 sessions. Include, where supported, EV/mean, median, q05/q50/q95, drawdown or MDD, volatility, tail measures and comparison with the same-horizon baseline. Keep cumulative-period and annualized quantities distinct. Do not compare a 5-session result to an annualized 240-session figure as if they were like-for-like.

A horizon mismatch is a finding, not something to smooth away. State explicitly when a thesis is attractive strategically but lacks a tactical entry, or when a 5-session opportunity conflicts with 20/60-session risk.

## 2. Local market context and narrative

Do not reduce the market view to macro variables or a long-horizon scenario label. Integrate the current local market context with the macro narrative:

- current price and return behaviour of the relevant underlying and close comparators;
- local market breadth, sector/issuer context where relevant, liquidity and trading-session effects;
- domestic policy, rates, fiscal and regulatory developments;
- RUB, CNY/RUB, commodities and relevant cross-market transmission;
- geopolitical and event risk, calendar catalysts and known near-term information releases;
- instrument-specific structure, basis, carry, expiry/roll and implementation constraints when discussing futures or ETFs.

Timestamp every material observation. Separate verified fact, source forecast, model output, causal interpretation, narrative hypothesis and unresolved uncertainty. Explain the transmission channel from each important local or macro driver to the instrument and to the 5/20/60/240 horizons. Do not treat a compelling story as evidence unless it has observable implications and a falsification condition.

## 3. Futures behaviour: volume, open interest and price jointly

For relevant **base futures contracts** (the underlying exchange futures used to express the exposure), inspect and compare:

- traded volume and its absolute and relative change;
- open interest (OI) and its absolute and relative change;
- price/return and its change over the same observation window;
- the joint evolution of price, volume and OI across 5/20/60-session contexts where the source frequency permits;
- contract expiry, roll, session, contract multiplier and liquidity effects that can make raw series discontinuous or incomparable.

Show the actual observations and data timestamps. Normalize or contextualize volume/OI changes against the contract's own history and relevant session/expiry patterns. Separate outright contract activity from roll-related migration. If a continuous futures series is used, document its construction and roll adjustment; do not silently mix it with exchange OI for a specific expiry.

Interpret the joint pattern cautiously. For example, rising price with rising OI is consistent with an increase in outstanding exposure during a price rise; it does not identify who opened positions or prove a directional motive. Rising price with falling OI may be consistent with position reduction/short covering, but is not proof of it. Falling price with rising OI and falling price with falling OI also admit multiple explanations. Volume is two-sided activity, not directional flow. OI is the net number of outstanding contracts, not a participant identity feed.

Use behavioural finance and behavioural economics as explanatory frameworks only when supported by observable evidence: attention and salience, herding, anchoring, loss aversion, disposition effects, feedback trading, volatility clustering, crowded positioning or forced position reduction. For every behavioural interpretation, give at least one competing explanation and a possible falsification check. Do not infer hidden actors, motives or intentions from price/volume/OI alone.

**Prohibited:** trader folklore and unsupported narrative labels, including “крупный игрок”, “защита уровня”, “набор позиции”, “снятие стопов”, “манипуляция”, “умные деньги” and equivalent claims unless the claim is independently defined, operationalized and supported by evidence that can actually identify it. A price/volume/OI pattern alone cannot identify a specific participant or intention. Unsupported use of these labels fails the analysis and requires that stage to be redone.

## 4. Evidence availability and fail-closed behaviour

The current research universe in `config/instruments/universe.yaml` contains six daily macro/market index, FX and gold series. It does not define a base-futures contract universe or an OI data source. Daily candle volume, where present, is not a substitute for open interest and does not provide participant direction.

Therefore, do not claim that futures behaviour was assessed from the current six-series generator run. Before stage 16, obtain a separately sourced and timestamped futures evidence set for the relevant base contracts, including price, volume and OI with contract/expiry identity and a documented roll treatment. If any required field or reliable source is unavailable, state that explicitly and mark the instrument-level decision INCOMPLETE / BLOCKED where the missing evidence is material. Never fill gaps with folklore, proxy assumptions or invented observations.

## 5. Required presentation order

Every substantive portfolio review must present:

1. 5-session tactical entry/risk view;
2. 20-session persistence check;
3. 60-session thesis/regime check;
4. 240-session strategic context;
5. local market narrative and event map;
6. base-futures price/volume/OI behavioural evidence, limitations and competing explanations;
7. conclusion on horizon alignment, evidence gaps and what would invalidate the view.

The analysis must be independently reasoned. Do not mechanically repeat generator rankings: the generator evaluates supplied static weights on simulated paths; it does not establish a current entry signal, infer participant behaviour or choose the executable portfolio.


## 6. Equity-index exposure and individual-stock selection

When a candidate allocation includes IMOEX or MCFTR, open a separate stock-selection review rather than assuming the index is the executable choice. The index exposure is a research trigger, not an instruction to replace it with individual names.

Required sequence:
- Validate the quantitative screen's point-in-time universe, adjusted-price data, signal date, current-signal health and historical OOS evidence. Keep current signal health separate from research-evidence completeness/freshness.
- Build a bounded candidate set using independent selector overlap/disagreement. Do not interpret cross-sectional scores as return forecasts or direct buy recommendations.
- Underwrite business quality and financial statements first: revenue drivers (price/volume/mix), margins, cash conversion, debt/refinancing, capital allocation, governance and disclosure quality.
- Value each candidate with a model suited to its economics (DCF/FCF where cash flows are meaningful; dividend/ROE-based valuation for banks; asset/netback or NAV methods where relevant). Explicitly model normalized assumptions, cost of equity/capital, terminal value and sensitivity. Do not use policy rate as the equity discount rate by itself.
- Assess sector and issuer context, regulation, taxes, sanctions, export channels, FX, rates, domestic demand and the current Russian equity-market regime.
- Use RS/quantitative ranking as corroboration and timing/context evidence, not as a replacement for fundamental valuation.
- Compare the resulting basket against IMOEX/MCFTR on expected business exposure, sector and single-name concentration, liquidity, tail risk, costs and valuation dispersion.
- Record per-name thesis, valuation range, margin of safety, key catalysts, invalidation conditions, horizon and confidence. Keep unresolved items visible; do not promote a candidate to Buy merely because it appears in two TOP10 lists.

A bounded stock review does not imply a market-wide fundamental screen. Revisit only when the index allocation trigger appears or material evidence changes. No trade or weight change is implied by the research screen alone.
