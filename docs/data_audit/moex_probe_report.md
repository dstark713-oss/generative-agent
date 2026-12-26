# MOEX ISS probe report

- Source: **MOEX ISS**
- Method: **candles**
- Transport: **urllib**
- Generated (UTC): **2026-12-26 13:22 UTC**
- Instruments: **4**
- Fully successful probes: **4/4**

> Generated from the local probe JSON. Keep the JSON in data/interim/; commit this Markdown report instead.

## Summary

| SECID | Configured route | Metadata | Market route | Candleborders | First candle page | Reported range |
|---|---|---|---|---|---|---|
| IMOEX | stock/index/— | ok | ok | ok | ok | 2011-12-15 10:00:00 → 2026-12-26 16:06:15; 1997-07-01 00:00:00 → 2026-12-26 16:06:15; 1997-09-22 00:00:00 → 2026-12-26 16:06:15; 2011-12-08 10:00:00 → 2026-12-26 16:06:15; 1997-09-22 00:00:00 → 2026-12-26 16:06:15; … ещё 2 записей |
| GLDRUB_TOM | currency/selt/— | ok | ok | ok | ok | 2013-10-21 16:13:00 → 2026-12-25 18:59:00; 2013-10-01 00:00:00 → 2026-10-01 00:00:00; 2013-10-21 00:00:00 → 2026-12-21 00:00:00; 2013-10-21 16:10:00 → 2026-12-25 18:50:00; 2013-10-21 00:00:00 → 2026-12-25 00:00:00; … ещё 2 записей |
| CNYRUB_TOM | currency/selt/— | ok | ok | ok | ok | 2013-04-15 10:00:00 → 2026-12-25 18:59:00; 2013-04-01 00:00:00 → 2026-10-01 00:00:00; 2013-04-15 00:00:00 → 2026-12-21 00:00:00; 2013-04-15 10:00:00 → 2026-12-25 18:50:00; 2013-04-15 00:00:00 → 2026-12-25 00:00:00; … ещё 2 записей |
| RGBI | stock/index/— | ok | ok | ok | ok | 2011-12-15 10:30:00 → 2026-12-26 16:06:15; 2002-10-01 00:00:00 → 2026-12-26 16:06:15; 2002-12-30 00:00:00 → 2026-12-26 16:06:15; 2011-12-08 10:30:00 → 2026-12-26 16:06:15; 2002-12-30 00:00:00 → 2026-12-26 16:06:15; … ещё 2 записей |

## Instrument details

### IMOEX (imoex)

- Configured route: stock/index/—
- Data class: index
- Candle interval: 24
- Candleborders range: 2011-12-15 10:00:00 → 2026-12-26 16:06:15; 1997-07-01 00:00:00 → 2026-12-26 16:06:15; 1997-09-22 00:00:00 → 2026-12-26 16:06:15; 2011-12-08 10:00:00 → 2026-12-26 16:06:15; 1997-09-22 00:00:00 → 2026-12-26 16:06:15; … ещё 2 записей
- Candle columns: open, close, high, low, value, volume, begin, end
- First candle sample: [100,100,100,100,0,0,"1997-09-22 00:00:00","1997-09-22 23:59:59"]

### GLDRUB_TOM (gold_rub)

- Configured route: currency/selt/—
- Data class: commodity_fx
- Candle interval: 24
- Candleborders range: 2013-10-21 16:13:00 → 2026-12-25 18:59:00; 2013-10-01 00:00:00 → 2026-10-01 00:00:00; 2013-10-21 00:00:00 → 2026-12-21 00:00:00; 2013-10-21 16:10:00 → 2026-12-25 18:50:00; 2013-10-21 00:00:00 → 2026-12-25 00:00:00; … ещё 2 записей
- Candle columns: open, close, high, low, value, volume, begin, end
- First candle sample: [1351.35,1350.75,1351.35,1350.75,null,null,"2013-10-21 00:00:00","2013-10-21 23:59:59"]

### CNYRUB_TOM (cny_rub)

- Configured route: currency/selt/—
- Data class: fx
- Candle interval: 24
- Candleborders range: 2013-04-15 10:00:00 → 2026-12-25 18:59:00; 2013-04-01 00:00:00 → 2026-10-01 00:00:00; 2013-04-15 00:00:00 → 2026-12-21 00:00:00; 2013-04-15 10:00:00 → 2026-12-25 18:50:00; 2013-04-15 00:00:00 → 2026-12-25 00:00:00; … ещё 2 записей
- Candle columns: open, close, high, low, value, volume, begin, end
- First candle sample: [5.058,5.06,5.0795,5.0567,null,null,"2013-04-15 00:00:00","2013-04-15 23:59:59"]

### RGBI (rgbi)

- Configured route: stock/index/—
- Data class: index
- Candle interval: 24
- Candleborders range: 2011-12-15 10:30:00 → 2026-12-26 16:06:15; 2002-10-01 00:00:00 → 2026-12-26 16:06:15; 2002-12-30 00:00:00 → 2026-12-26 16:06:15; 2011-12-08 10:30:00 → 2026-12-26 16:06:15; 2002-12-30 00:00:00 → 2026-12-26 16:06:15; … ещё 2 записей
- Candle columns: open, close, high, low, value, volume, begin, end
- First candle sample: [100,100,100,100,0,0,"2002-12-30 00:00:00","2002-12-30 23:59:59"]

## Interpretation limits

- A successful first-page request proves endpoint access for the tested route, not full-history availability.
- candleborders reports server-provided bounds; it does not prove continuous trading-session coverage.
- The probe does not validate index methodology, session alignment, revisions, corporate actions, or modelling suitability.
- Configured engine/market/board values must be compared with returned security identity before bulk download.
- Missing sessions must not be inferred from calendar dates alone; an authoritative trading calendar is required.
