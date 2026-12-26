# Data Audit

The first audit is deliberately staged.

1. **Access and identity:** confirm SECID, engine, market, board and entitlement.
2. **Structural integrity:** schema, nulls, duplicates, date parsing, numeric validity and OHLC invariants.
3. **Temporal integrity:** authoritative trading calendar, missing sessions, stale observations and timestamp alignment.
4. **Instrument integrity:** index methodology changes, ETF corporate actions, futures expiry/roll/basis, FX units and quotation conventions.
5. **Economic comparability:** total-return versus price-return indices, currency denomination, fees and investability.

A structural pass is not a clean-data certification. The audit must report unavailable data separately from missing observations.
