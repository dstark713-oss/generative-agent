# Russian equities: selection and fundamental review

Date: 2026-12-30  
Signal date: 2026-12-29  
Status: research assessment; not an executable portfolio decision  
Owner-approved candidate set: SBER, LKOH, SIBN, TATN, NVTK, CNRU

## 1. Selection decision

The approved six are the intersection of the current RS 240/60 TOP10 and Ridge Target B / H20 TOP10.

| Ticker | Company | RS rank | Ridge rank |
|---|---|---:|---:|
| LKOH | Lukoil | 1 | 2 |
| CNRU | Cian | 2 | 7 |
| SIBN | Gazprom Neft | 4 | 6 |
| TATN | Tatneft | 5 | 1 |
| NVTK | Novatek | 9 | 5 |
| SBER | Sberbank | 10 | 3 |

The signal report dated 2026-12-29 marks RS, Ridge and the overall current signal HEALTHY. The historical OOS monitor is HEALTHY and research evidence is COMPLETE, with 2,434 paired dates across wf1-wf4 and final_lockbox. The latest paired OOS date is 2026-11-11 (48 calendar days old). Trailing 63- and 126-date Ridge lift is still negative in absolute terms, although less negative than the RS comparator; the 252-date window is positive for Ridge and negative for RS. The lockbox was previously inspected and is not untouched independent confirmation.

Interpretation:
- Intersection is a transparent and conservative candidate filter, not a proof that these six are the six best stocks in the market.
- RS and Ridge scores are not comparable to each other, not return forecasts and not buy signals.
- Current-signal HEALTHY does not mean the underlying market regime is healthy, nor does it eliminate valuation or company-specific risk.
- Candidates outside the intersection may still be investable; they were excluded by this selection rule, not declared unattractive.

Source: [RS/Ridge current report](https://github.com/dstark713-oss/pipeline/blob/main/docs/tools/rs_ru_stocks/latest.md) and [tool methodology](https://github.com/dstark713-oss/pipeline/blob/main/docs/tools/rs_ru_stocks/README.md).

## 2. Market and valuation context

The Bank of Russia kept the key rate at 14% on 18 December 2026. It reported intensified price pressure, high inflation expectations and underlying inflation in a 5-7% annualised range; it explicitly retained the possibility of a rate increase at a future meeting. November annual inflation was 7.29%. This is a restrictive financing backdrop, not a clean easing cycle.

Implications:
- SBER: loan quality, funding costs, capital and sustainable ROE matter more than headline profit growth.
- CNRU: high mortgage rates and weak transaction volumes can delay housing-market recovery and constrain customer monetisation.
- Oil and gas: the rate affects financing and valuation multiples, but realized export prices, FX, taxes, discounts, sanctions, capex and logistics dominate operating earnings.
- A high nominal dividend yield is not a substitute for normalized free cash flow or a margin of safety.

Reference: [Bank of Russia, 18 December decision](https://www.cbr.ru/eng/press/pr?file=18122026_133000key_e.htm); [inflation and key-rate series](https://www.cbr.ru/eng/hd_base/infl/).

Indicative market snapshots for 29 December 2026 (different providers/timestamps; use as a price reference, not as audited valuation inputs):

| Ticker | Price, RUB | Market cap, RUB |
|---|---:|---:|
| SBER | ~275.5 | ~5.95 tn |
| LKOH | ~5,054.5 | ~3.51 tn |
| SIBN | ~487.3 | ~2.31 tn |
| TATN | ~549.1 | ~1.19 tn |
| NVTK | ~897.7 | ~2.73 tn |
| CNRU | ~860 | ~66.9 bn |

Sources: [SBER](https://finance.mail.ru/currency/moex/sber/), [LKOH](https://finance.mail.ru/currency/moex/lkoh/), [SIBN](https://investfunds.ru/stocks/Gazprom-Neft/), [TATN](https://finance.mail.ru/currency/moex/tatn/), [NVTK](https://finance.mail.ru/currency/moex/nvtk/), [CNRU](https://investfunds.ru/stocks/Cyan-200647/).

## 3. Company assessments

### SBER — strongest fundamental core candidate, conditional

9M 2026 IFRS net profit was RUB 1,529.9bn (+17% y/y), with ROE 24%. The franchise combines scale, diversified revenue, a large deposit base and strong profitability. This is the best-quality bank exposure in this six-name set. State influence and policy priorities remain governance variables: they can affect lending composition, payout and capital allocation independently of minority-shareholder returns.

The counterweight is capital and credit-cycle risk. The H20.0 capital ratio was 13.7% at 30 September, after a large dividend distribution; loan quality, provisions, capital adequacy and payout capacity need to be tested through a weaker macro regime. High current ROE should not be extrapolated mechanically.

Valuation method: residual-income / justified P/B using sustainable ROE, cost of equity and long-run growth, cross-checked with a dividend discount model. Current provider snapshots place P/B roughly around 0.66-0.76 and P/E around 3.0-3.8, but these are not synchronized and should not be treated as a definitive valuation. A discount to book is meaningful only if sustainable ROE exceeds the required return after credit and capital normalization.

Preliminary view: strongest relative candidate; medium confidence. No quantified margin of safety until sustainable ROE, CoE and credit-cycle assumptions are made explicit.

Sources: [Sber 9M 2026 IFRS results](https://www.sberbank.ru/ru/sberpress/all/article?blockID=1303&lang=ru&newsID=82812c67-6834-41db-a137-a71b465535ef&regionID=77&type=NEWS), [Sber presentation](https://www.sberbank.com/common/img/uploaded/files/info/presentation_q3_1qac7onv_2026.pdf).

### LKOH — high-quality integrated business, material event/asset uncertainty

Lukoil has a large integrated upstream/downstream platform and historically strong cash generation. The 1H 2026 IFRS net profit was RUB 430.9bn, 1.5 times the prior-year period. Russian hydrocarbon production in 1H 2026 was 5.2% lower y/y, mainly due to infrastructure constraints. The 9M 2026 RAS parent-company result is not a substitute for consolidated group IFRS: RAS net profit of RUB 457.5bn and revenue of RUB 1.968tn describe the parent, not the full group.

The central issue is not ordinary oil-price volatility alone. Lukoil's overseas assets and sanctions-related access/transaction uncertainty remain material. The terms and value of asset disposals, counterparties and residual control rights are also governance questions, not just a commodity-price discount. On 11 December Reuters reported that Lukoil's co-founder said the West Qurna 2 stake had been sold to Chevron, while Chevron said negotiations with Iraq were still ongoing and commercial agreements remained to be completed. Do not book the asset as a completed cash realization.

The RUB 535/share 9M dividend recommendation is a historical distribution, not a forward yield at the current ex-dividend price. Lukoil's stated dividend framework is linked to adjusted FCF, but prior distributions included adjustments and use of retained earnings.

Valuation method: mid-cycle FCFF DCF and EV/EBITDA, with separate scenarios for realized Urals/netback, export discount, FX, taxes, sustaining capex, asset access and sanctions-related proceeds. Annualizing 1H net income mechanically implies a low headline multiple, but that is not a normalized valuation and ignores asset uncertainty.

Preliminary view: conditional/watch candidate; high underlying business quality, low-to-medium confidence in equity value until asset treatment and normalized FCF are rebuilt.

Sources: [Interfax on 1H IFRS, production and 9M dividend](https://www.interfax.ru/business/1121330), [Lukoil 9M RAS filing index](https://e-disclosure.ru/portal/files.aspx?id=17&type=3), [9M 2026 RAS results](https://www.kommersant.ru/doc/9077656), [Reuters on West Qurna 2 negotiations](https://www.reuters.com/business/energy/lukoil-sells-west-qurna-2-stake-iraq-chevron-co-founder-says-2026-12-11/).

### SIBN — attractive earnings rebound, but capex and leverage absorb much of it

Gazprom Neft reported 9M 2026 IFRS revenue of RUB 3.078tn (+13.9%), adjusted EBITDA of RUB 1.266tn (+60.4%) and attributable net profit of RUB 495.3bn (2.1x y/y). Production was broadly flat at nearly 98m tonnes of oil equivalent. These are strong reported earnings.

The quality of the earnings rebound needs a cash-flow bridge. Gazprom's controlling influence makes group capital allocation, related-party economics and dividend policy relevant to minority holders. 9M operating cash flow was about RUB 704.7bn. Reported capex/investment-program cash use is described around RUB 641.6bn, leaving only about RUB 63bn on a simple OCF-minus-capex basis; other sources distinguish cash purchases of fixed assets from construction-financing payments and therefore report a larger pre-financing FCF. This definition difference must be reconciled before using FCF yield. Net debt was reported around RUB 1.28tn, up y/y, with net debt/EBITDA around 0.94-0.97x.

At a market cap near RUB 2.31tn, the headline multiple appears low, but it is based on a cyclical profit rebound and elevated commodity conditions. The high capex program and rising net debt reduce the attractiveness of the headline P/E.

Valuation method: mid-cycle EV/EBITDA and FCFF DCF, with a transparent bridge between company capex, cash asset purchases and construction financing. Stress Urals, export discounts, FX, taxes, refining margins, capex and debt cost.

Preliminary view: conditional candidate; strong current earnings and RS, but medium confidence until cash capex and normalized FCF are reconciled.

Sources: [Finam, Gazprom Neft 9M IFRS results](https://www.finam.ru/publications/item/chistaya-pribyl-gazprom-nefti-po-msfo-za-9-mesyatsev-vyrosla-v-21-raza-20261127-1741/), [Vedomosti, 9M results and net debt](https://www.vedomosti.ru/investments/news/2026/11/27/1416140-gazprom-neft), [Frontier analysis of cash-flow definitions](https://frontier.eninvs.com/region/ru/article/sibn-q32026).

### TATN — integrated economics and cash position are promising, but 9M RAS is not group IFRS

Tatneft combines upstream, refining, petrochemicals, retail and other businesses. 1H 2026 IFRS revenue was RUB 881.6bn, EBITDA RUB 259.2bn, net profit RUB 165.2bn and operating cash flow RUB 207.9bn. 1H FCF was reported around RUB 145.5bn and net cash around RUB 133.4bn.

9M 2026 RAS parent-company net profit was RUB 299.3bn, revenue RUB 1.331tn and operating cash flow RUB 433.6bn. This is not the consolidated group: it excludes key subsidiaries such as TANEKO, KAMA TYRES and the retail network. It is nevertheless relevant to interim dividend capacity. The reported profit surge was materially supported by higher Urals prices, a weaker ruble and the fuel-damper/refundable excise mechanism. The damper is a state-policy variable, not a permanent competitive advantage; budget plans imply lower damper payments in 2027 than in 2026.

Valuation method: consolidated mid-cycle FCFF DCF and EV/EBITDA, with a separate parent RAS-to-group IFRS bridge. Model Urals, FX, damper, tax, refinery margin, volumes, capex and dividend payout. Do not value the whole group by annualizing parent RAS profit.

Preliminary view: conditional candidate; attractive balance-sheet and integrated-business features, but current profit quality is unusually exposed to oil-price/tax/damper conditions. Medium-low confidence until 9M consolidated IFRS and normalized FCF are reconciled.

Sources: [FAKInvest line-by-line 9M RAS analysis](https://fakinvest.ru/blog/tatneft-za-9-mesyatsev-2026-goda-pribyl-pochti-3-razbiraem-otkuda-rost-chto-s-nalogami), [Finmarket, 1H FCF and net cash](https://www.finmarket.ru/database/news/6714465?fid=7319&fs=T), [InvestFuture 2Q IFRS data](https://investfuture.ru/financials/tatn/reports/msfo/2026q2).

### NVTK — strategic LNG optionality, but current earnings/cash trend weakened

NOVATEK's 1H 2026 revenue was RUB 836.3bn (+4.0%), normalized EBITDA RUB 430.4bn (-8.8%), normalized profit attributable to shareholders RUB 216.5bn (-8.7%), operating cash flow RUB 172.2bn (-12.0%) and capex RUB 91.7bn (+20.0%). Net cash was RUB 43.5bn. Production grew modestly.

The asset base and LNG expertise are strategically valuable, but cash earnings are under pressure. The ownership and control structure around strategic LNG projects, foreign partners and sanctions-sensitive counterparties adds a governance/execution layer to the valuation. The EU's ban on Russian LNG imports from existing long-term contracts is due to take effect on 1 January 2027. Asian redirection is real: reported June-November 2026 Arctic shipments to Asia increased, with Yamal LNG at 2.63m tonnes and sanctioned Arctic LNG 2 at 1.54m tonnes. That is evidence of partial rerouting, not proof that all European volumes can be replaced at equivalent netbacks, logistics cost or margin.

Valuation method: project-level NAV/DCF for producing and development assets, with separate probability-weighted cases for LNG output, shipping capacity, Asian netbacks, sanctions, technology, capex and project delays. A simple P/E multiple misses the long-duration project and sanctions risk.

Preliminary view: watch/conditional candidate; balance sheet is not distressed, but 1H earnings and OCF weakened while capex rose. Medium-low confidence until post-EU-ban routing and project cash economics are visible.

Sources: [NOVATEK 1H 2026 official results](https://www.novatek.ru/en/investors/events/index.php?id_4=7822), [Arctic LNG shipments to Asia, 4 Dec 2026](https://oilprice.com/Latest-Energy-News/World-News/Russia-Ramps-Up-Arctic-LNG-Shipments-to-Asia-Ahead-of-EU-Ban.html), [EU LNG ban and market transition, 2 Dec 2026](https://www.thebarentsobserver.com/news/russian-tremors-ahead-of-eu-ban/463161), [Reuters on Arctic LNG 2 tanker constraints](https://live.euronext.com/en/financial-news/russias-arctic-lng-2-seeks-1-billion-damages-south-koreas-hanwha).

### CNRU — asset-light growth platform, but materially higher valuation

Cian's 9M 2026 revenue was RUB 13.069bn (+18.9%), adjusted EBITDA RUB 4.159bn (+50.7%) with 31.8% margin, and net profit RUB 2.997bn (+45.3%). Operating cash flow was RUB 3.671bn, down 1.9% y/y. Cash at period-end was RUB 3.656bn, down from RUB 6.120bn at year-end after RUB 4.633bn of dividends and RUB 1.224bn of buybacks. Receivables increased; the company attributed part of the cash-flow comparison to a high base and working-capital payment timing.

The core platform has pricing power and operating leverage across listings, lead generation and media advertising; transaction monetization is growing from a smaller base. Review post-restructuring shareholder rights, buyback execution and capital-return policy rather than treating the recent dividend as a permanent yield. However, the residential property market has not recovered as much as management expected, and high rates constrain mortgage activity and transaction volumes. The stock rose roughly 43% over the year to 29 December. Market cap was around RUB 66.9bn and provider P/E around 17.3-17.6x, materially above the other five names.

A data inconsistency needs caution: the company's 18 November release described the RUB 33 interim dividend as a 14.2% yield, which does not reconcile with the 29 December quote near RUB 860 (33/860 is about 3.8%). Do not use the release's stated yield without reconciling the share-price reference or corporate-action basis. The prior RUB 53 distribution also needs to be considered separately from a forward yield.

Valuation method: FCFF DCF based on normalized FCF conversion, recurring monetization, advertising, transaction services, stock-based compensation, working capital and reinvestment. Use revenue/EBITDA multiples only as cross-checks; EBITDA is not FCF.

Preliminary view: quality growth candidate and useful sector diversifier, but not a value stock at the current multiple. Medium confidence in operating quality, medium-low confidence in valuation margin of safety.

Sources: [Cian 9M 2026 official release](https://ir.ciangroup.ru/ru/press-center/press-releases/tsian-prodolzhaet-obespechivat-rost-i-narashchivat-rentabelnost-vyruchka-tsiana-vyrosla-na-16-a-rent/), [Cian 9M cash-flow statement](https://ir.ciangroup.ru/files/ru/cian-q3-2026-financial-results-rus.pdf), [Cian quote and valuation snapshot](https://investfunds.ru/stocks/Cyan-200647/).

## 4. Illustrative valuation scenarios

These are screening-level valuation envelopes, not precise price targets. They expose the assumptions that dominate value and prevent the use of one current-year earnings print as normalized earning power. Values are rounded. Current market prices/capitalizations are the 29 December 2026 snapshots in section 2. Base/bull/bear are conditional valuation states, not scenario probabilities.

| Ticker | Method and key assumptions | Bear value | Base value | Bull value | Base vs current |
|---|---|---:|---:|---:|---:|
| SBER | Residual income / justified P/B. Bear: sustainable ROE 17%, CoE 23%, g 4%; base: 20%, 21%, 5%; bull: 22%, 19%, 5%. Current P/B proxy ~0.74; implied BVPS ~372 RUB. | ~253 RUB | ~350 RUB | ~450 RUB | +27% |
| LKOH | EV/EBITDA. Normalized EBITDA 0.8/1.0/1.2 tn RUB; multiples 3.0x/4.0x/4.5x; net cash ~0.34 tn. | ~3,960 RUB | ~6,260 RUB | ~8,280 RUB | +24% |
| SIBN | EV/EBITDA. Normalized EBITDA 0.85/1.10/1.30 tn RUB; multiples 3.0x/3.6x/4.2x; net debt ~1.28 tn. | ~268 RUB | ~566 RUB | ~883 RUB | +16% |
| TATN | EV/EBITDA. Normalized EBITDA 0.35/0.42/0.48 tn RUB; multiples 3.0x/3.5x/4.0x; net cash ~0.13 tn. | ~543 RUB | ~736 RUB | ~943 RUB | +34% |
| NVTK | EV/EBITDA. Normalized EBITDA 0.75/0.85/1.00 tn RUB; multiples 3.0x/4.0x/4.5x; net cash ~0.04 tn. | ~753 RUB | ~1,130 RUB | ~1,492 RUB | +26% |
| CNRU | Equity FCF multiple. Normalized FCF 2.5/3.6/4.5 bn RUB; P/FCF 12x/15x/18x; cash ~3.7 bn RUB. | ~433 RUB | ~741 RUB | ~1,088 RUB | -14% |

### Interpretation and sensitivity

- **SBER:** the range is driven by sustainable ROE versus cost of equity. If normalized ROE falls toward the required return, the current discount to book may be justified. The base case requires a durable ROE premium; it is not guaranteed by 9M26's 24% ROE.
- **LKOH:** the range is driven by normalized EBITDA and the multiple assigned to a business with sanctions-related asset uncertainty. The 1H26 EBITDA run-rate is not a clean mid-cycle base because the group perimeter changed after deconsolidation of overseas assets and oil/refining conditions were unusually supportive.
- **SIBN:** the equity value is highly levered to EBITDA because net debt is large relative to market capitalization. A 0.25tn change in normalized EBITDA changes equity value by roughly 0.75-1.05tn at 3.0-4.2x multiples, before any debt movement. The cash-capex definition is therefore a valuation-critical unresolved item.
- **TATN:** value depends on whether 2026 integrated margins, refundable excise/damper and tax conditions normalize closer to the 0.35tn or 0.48tn EBITDA cases. The group IFRS bridge is not yet available for 9M26 in the material reviewed; the 9M RAS parent result cannot be substituted for group earnings.
- **NVTK:** the base case assumes the annualized 1H26 normalized EBITDA is broadly sustainable. If EU restrictions and Asian logistics force lower netbacks or idle capacity, the bear case is more relevant. The bull case requires successful rerouting and monetization of LNG project capacity.
- **CNRU:** value is most sensitive to sustainable FCF conversion and the multiple investors will pay for growth. The current price requires sustained double-digit revenue growth, margin expansion and monetization; a slowdown in property transactions or a higher discount rate compresses the multiple quickly.

Important limitations:
1. These are scenario envelopes using explicit analyst assumptions, not a fully audited DCF. They are intended to show the price sensitivity, not to manufacture precision.
2. The multiples are not directly comparable across sectors. Oil and gas EV/EBITDA is exposed to commodity-cycle normalization; bank residual income is driven by ROE/CoE; CNRU's FCF multiple is exposed to growth duration and reinvestment.
3. No synchronized full-year 2026 audited statements exist for all six at the cutoff. SIBN/TATN/LKOH use different reporting periods and/or reporting perimeters; this is reflected in wider uncertainty.
4. The hurdle rates and valuation multiples are assumptions, not externally validated constants. A more formal DCF/DDM/ROE-CoE model is required before calling any price a precise fair value.

## 5. Comparable six-name decision matrix

| Rank | Ticker | Business quality | Balance-sheet risk | Valuation / margin of safety | Regime sensitivity | Catalysts | Thesis breakers | Tactical entry | Preliminary classification |
|---:|---|---|---|---|---|---|---|---|---|
| 1 | SBER | High | Medium | Attractive if ROE normalizes above CoE; base value ~350 RUB | High to rates, credit and regulation | Stable ROE, benign CoR, capital/payout clarity | Persistent CoR rise, ROE normalization below hurdle, capital erosion | Not cleared: need 5/20/60 price and breadth check | Fundamentally investable candidate; tactical entry unconfirmed |
| 2 | TATN | Medium-high | Low-medium | Attractive in base case ~736 RUB; sensitive to damper/tax normalization | High to Urals, FX, taxes and damper | Confirmed group FCF, resilient refining economics, cash balance | Margin/damper normalization worse than assumed, group FCF deterioration | Not cleared: need 5/20/60 check | Fundamentally investable candidate; conditional |
| 3 | LKOH | High | Low financial leverage; high event/asset risk | Base ~6,260 RUB, but asset-value uncertainty widens range | Very high to sanctions, overseas assets, export netback and FX | Definitive asset transaction/access resolution, normalized FCF | Adverse asset realization/access, structurally lower netback or capex | Not cleared: event-driven gap risk; need 5/20/60 check | Watchlist-only pending asset clarity |
| 4 | SIBN | Medium-high | Medium-high | Base ~566 RUB; equity highly sensitive to net debt and capex | High to oil, refining, taxes and financing | FCF after full investment program, stable leverage | Capex absorption, debt rise, normalized EBITDA decline | Not cleared: need 5/20/60 check | Watchlist-only pending FCF/debt reconciliation |
| 5 | CNRU | High platform quality; concentrated model | Low-medium | Base ~741 RUB below current ~860; no clear margin of safety | High to mortgage rates, housing transactions and ad budgets | Transaction monetization, recurring ad growth, FCF conversion | Revenue/FCF slowdown, working-capital deterioration, multiple compression | Not cleared: strong RS but valuation stretched; need 5/20/60 check | Watchlist-only at current price |
| 6 | NVTK | High asset/technical capability; project execution risk | Low current net debt; high project/capex risk | Base ~1,130 RUB; upside depends on rerouting and netbacks | Very high to sanctions, LNG logistics, capex and export access | Asian LNG rerouting, Arctic LNG 2 ramp, new shipping capacity | EU ban disruption, failed rerouting, capex overruns, weaker netbacks | Not cleared: 1H earnings trend weak; need 5/20/60 check | Watchlist-only pending post-ban evidence |

### Ranking logic

This is a current fundamental/risk-adjusted research priority, not a return forecast or portfolio weight. SBER ranks first because the franchise and current book discount offer the clearest combination of quality and valuation, provided sustainable ROE survives credit normalization. TATN ranks second because of integration and net cash, but its recent earnings are exposed to the damper and the consolidated reporting bridge remains incomplete. LKOH ranks third on business quality and valuation, with sanctions/asset uncertainty preventing a higher confidence rating. SIBN ranks fourth because the profit rebound is real but leverage and capex consume a meaningful part of it. CNRU has the strongest growth/sector-diversification role but its price already discounts a good deal of that growth. NVTK has strategic LNG assets but the current operating/cash trend and imminent EU market transition make the thesis more conditional.

**No name is classified as rejected on business quality alone.** SBER and TATN are the only two that pass the combined preliminary business-quality, valuation and evidence gate as potentially investable at current prices. This is not a statement that they should be bought immediately: the 5/20/60 tactical entry check is not present in the RS/Ridge report and remains unconfirmed. LKOH, SIBN, CNRU and NVTK remain watchlist-only pending their named evidence gates.

## 6. Cross-company conclusions

1. **SBER is the strongest fundamental core candidate** in the six-name set, subject to normalized ROE, capital and credit-risk underwriting.
2. **TATN and SIBN have attractive reported operating results**, but the former needs a parent-RAS-to-group-IFRS bridge and the latter a capex/FCF/debt reconciliation.
3. **LKOH has strong underlying business quality but unresolved sanctions/overseas-asset value**, so its headline valuation is not a sufficient margin of safety.
4. **CNRU is the strongest growth/sector-diversification candidate**, but its current valuation is materially more demanding and depends on sustained monetization in a high-rate property market.
5. **NVTK has strategic LNG optionality**, but its latest available 1H 2026 results show weaker normalized EBITDA, profit and operating cash flow with higher capex; the 2027 EU ban makes export rerouting economics decisive.
6. Four of the six candidates are oil-and-gas companies (LKOH, SIBN, TATN, NVTK). An equal-weight basket of the six would therefore put 2/3 of its weight in one sector. This is not a diversified replacement for MCFTR/IMOEX. A stock basket would require explicit sector and single-name risk limits and a comparison with the index proxy.
7. No universal required-return / cost-of-equity framework or quantified margin-of-safety model has been completed for all six. Policy rate is not a direct equity discount rate. The valuation envelopes are assumption-driven screening ranges, not independently validated fair values.

## 7. Scope boundary and next owner input

This closes the selection and comparative fundamental valuation screening of the six approved candidates. It does not set portfolio weights, recommend execution, or replace the separate decision process.

The 5/20/60 tactical entry check remains open because the pushed RS/Ridge report provides cross-sectional ranks, not the complete per-name price/volatility/breadth evidence required for an entry decision.

The next decision input is the owner's ticker-by-ticker view. Reconcile those views against the evidence above before any portfolio-level stock-versus-index choice.
