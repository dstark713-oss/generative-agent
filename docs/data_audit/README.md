# Data Audit

The first audit is deliberately staged.

1. **Access and identity:** confirm SECID, engine, market, board, candle endpoint and entitlement.
2. **Candle availability:** query `candleborders` for supported intervals and available date ranges before bulk download.
3. **Structural integrity:** schema, nulls, duplicates, timestamp parsing, numeric validity, OHLC invariants and volume/value validity.
4. **Temporal integrity:** authoritative trading calendar, missing sessions, stale observations, timezone and session alignment.
5. **Instrument integrity:** index methodology changes, FX quotation conventions, units, board/session changes, ETF corporate actions and futures expiry/roll/basis.
6. **Economic comparability:** total-return versus price-return indices, currency denomination, fees and investability.

Price bars are downloaded from the MOEX ISS `candles` endpoint, not constructed from `/history` records. Daily bars use interval `24`. The raw candle responses and candle-availability metadata are retained locally.

A structural pass is not a clean-data certification. The audit must report unavailable data separately from missing observations. An empty candle response is not evidence that the market had zero activity.
