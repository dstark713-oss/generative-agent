# MOEX Initial Data Access Assessment

Assessment date: 2026-12-26.

## Initial instrument map

| Research series | SECID | ISS engine / market | Candle route |
|---|---|---|---|
| IMOEX | IMOEX | stock / index | Market-level candles, subject to probe |
| RGBI | RGBI | stock / index | Market-level candles, subject to probe |
| Gold / RUB | GLDRUB_TOM | currency / selt | Market-level or board-specific candles, subject to probe |
| CNY / RUB | CNYRUB_TOM | currency / selt | Market-level or board-specific candles, subject to probe |

The exact SECID, market, board and candle availability must be confirmed by the live metadata probe. Registry values are initial hypotheses, not a substitute for exchange instrument-master validation.

## Selected price-data method

The project uses:

- `GET /iss/engines/{engine}/markets/{market}/securities/{security}/candles`
- `GET /iss/engines/{engine}/markets/{market}/securities/{security}/candleborders`

Daily OHLCV candles use `interval=24`. The downloader preserves raw candle JSON pages, source `begin`/`end` timestamps, and a per-series manifest. Pagination uses `start` and `limit`.

The project does not use `/history` to construct price candles. The `history` namespace contains a different class of daily trading-result records and has different access rules. Candle access must be probed directly; historical-trade subscription restrictions must not be mechanically assumed to apply identically to candles.

Official references:
- [MOEX ISS candle method](https://docshub.moex.com/docs/protocols/ISS/stock/stock_candles/iss_engines_stock_markets_shares_securities_candles)
- [MOEX ISS candle availability ranges](https://docshub.moex.com/docs/protocols/ISS/stock/stock_candles/iss_engines_stock_markets_shares_securities_candleborders)
- [MOEX ISS getting started and interval/pagination examples](https://docshub.moex.com/docs/protocols/ISS/developer_guide/getting_started)
- [MOEX ISS request/reference principles](https://docshub.moex.com/docs/protocols/ISS/developer_guide/reference_principles)

## Important limitations

- This is an access assessment, not a completed data download.
- The downloader has not been executed on the owner's local machine.
- Do not interpret an HTTP denial or empty candle response as a missing market observation.
- Do not substitute Yahoo Finance, broker exports or another vendor without recording a source change and validating its methodology.
- The initial index series may be price indices rather than total-return indices. Verify index methodology and return type before using them in portfolio simulations.
- RGBI is an index-level representation, not a directly investable bond portfolio.
- Gold/ruble and CNY/ruble quotation conventions, units, boards, sessions and historical continuity must be verified before modelling.
- Candle OHLC is exchange-aggregated bar data, not a trade-by-trade archive. Session boundaries and candle construction rules must be understood before cross-asset alignment.
