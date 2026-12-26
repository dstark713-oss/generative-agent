# MOEX ISS probe report

- Source: **MOEX ISS**
- Method: **candles**
- Transport: **urllib**
- Generated (UTC): **2026-12-26 15:09 UTC**
- Instruments: **6**
- Fully successful probes: **6/6**

> Generated from the local probe JSON. Keep the JSON in data/interim/; commit this Markdown report instead.

## Summary

| SECID | Configured route | Metadata | Market route | Candleborders | First candle page | Border rows | Reported ranges |
|---|---|---|---|---|---|---:|---|
| IMOEX | stock/index/— | ok | ok | ok | ok | 7 | 2011-12-15 10:00:00 → 2026-12-26 17:49:46 [BOARDID=—, INTERVAL=1]; 1997-07-01 00:00:00 → 2026-12-26 17:49:46 [BOARDID=—, INTERVAL=4]; 1997-09-22 00:00:00 → 2026-12-26 17:49:46 [BOARDID=—, INTERVAL=7]; 2011-12-08 10:00:00 → 2026-12-26 17:49:46 [BOARDID=—, INTERVAL=10]; 1997-09-22 00:00:00 → 2026-12-26 17:49:46 [BOARDID=—, INTERVAL=24]; 1997-09-01 00:00:00 → 2026-12-26 17:49:46 [BOARDID=—, INTERVAL=31]; 2011-11-17 10:00:00 → 2026-12-26 17:49:46 [BOARDID=—, INTERVAL=60] |
| MCFTR | stock/index/— | ok | ok | ok | ok | 4 | 2016-10-01 00:00:00 → 2026-12-25 23:59:59 [BOARDID=—, INTERVAL=4]; 2016-11-14 00:00:00 → 2026-12-25 23:59:59 [BOARDID=—, INTERVAL=7]; 2016-11-18 00:00:00 → 2026-12-25 00:00:00 [BOARDID=—, INTERVAL=24]; 2016-11-01 00:00:00 → 2026-12-25 23:59:59 [BOARDID=—, INTERVAL=31] |
| GLDRUB_TOM | currency/selt/— | ok | ok | ok | ok | 7 | 2013-10-21 16:13:00 → 2026-12-25 18:59:00 [BOARDID=—, INTERVAL=1]; 2013-10-01 00:00:00 → 2026-10-01 00:00:00 [BOARDID=—, INTERVAL=4]; 2013-10-21 00:00:00 → 2026-12-21 00:00:00 [BOARDID=—, INTERVAL=7]; 2013-10-21 16:10:00 → 2026-12-25 18:50:00 [BOARDID=—, INTERVAL=10]; 2013-10-21 00:00:00 → 2026-12-25 00:00:00 [BOARDID=—, INTERVAL=24]; 2013-10-01 00:00:00 → 2026-12-01 00:00:00 [BOARDID=—, INTERVAL=31]; 2013-10-21 16:00:00 → 2026-12-25 18:00:00 [BOARDID=—, INTERVAL=60] |
| CNYRUB_TOM | currency/selt/— | ok | ok | ok | ok | 7 | 2013-04-15 10:00:00 → 2026-12-25 18:59:00 [BOARDID=—, INTERVAL=1]; 2013-04-01 00:00:00 → 2026-10-01 00:00:00 [BOARDID=—, INTERVAL=4]; 2013-04-15 00:00:00 → 2026-12-21 00:00:00 [BOARDID=—, INTERVAL=7]; 2013-04-15 10:00:00 → 2026-12-25 18:50:00 [BOARDID=—, INTERVAL=10]; 2013-04-15 00:00:00 → 2026-12-25 00:00:00 [BOARDID=—, INTERVAL=24]; 2013-04-01 00:00:00 → 2026-12-01 00:00:00 [BOARDID=—, INTERVAL=31]; 2013-04-15 10:00:00 → 2026-12-25 18:00:00 [BOARDID=—, INTERVAL=60] |
| RGBI | stock/index/— | ok | ok | ok | ok | 7 | 2011-12-15 10:30:00 → 2026-12-26 17:49:45 [BOARDID=—, INTERVAL=1]; 2002-10-01 00:00:00 → 2026-12-26 17:49:45 [BOARDID=—, INTERVAL=4]; 2002-12-30 00:00:00 → 2026-12-26 17:49:45 [BOARDID=—, INTERVAL=7]; 2011-12-08 10:30:00 → 2026-12-26 17:49:45 [BOARDID=—, INTERVAL=10]; 2002-12-30 00:00:00 → 2026-12-26 17:49:45 [BOARDID=—, INTERVAL=24]; 2002-12-01 00:00:00 → 2026-12-26 17:49:45 [BOARDID=—, INTERVAL=31]; 2011-11-17 10:00:00 → 2026-12-26 17:49:45 [BOARDID=—, INTERVAL=60] |
| RGBITR | stock/index/— | ok | ok | ok | ok | 7 | 2011-12-15 10:30:00 → 2026-12-26 17:49:45 [BOARDID=—, INTERVAL=1]; 2002-10-01 00:00:00 → 2026-12-26 17:49:45 [BOARDID=—, INTERVAL=4]; 2002-12-30 00:00:00 → 2026-12-26 17:49:45 [BOARDID=—, INTERVAL=7]; 2011-12-08 10:30:00 → 2026-12-26 17:49:45 [BOARDID=—, INTERVAL=10]; 2002-12-30 00:00:00 → 2026-12-26 17:49:45 [BOARDID=—, INTERVAL=24]; 2002-12-01 00:00:00 → 2026-12-26 17:49:45 [BOARDID=—, INTERVAL=31]; 2011-11-17 10:00:00 → 2026-12-26 17:49:45 [BOARDID=—, INTERVAL=60] |

## Instrument details

### IMOEX (imoex)

- Configured route: stock/index/—
- Data class: index
- Candle interval: 24
- Candle columns: open, close, high, low, value, volume, begin, end
- First candle sample: [100,100,100,100,0,0,"1997-09-22 00:00:00","1997-09-22 23:59:59"]
#### candleborders: complete structure

- Columns: `begin`, `end`, `interval`, `board_group_id`

| # | begin | end | interval | board_group_id |
|---:|---|---|---|---|
| 1 | 2011-12-15 10:00:00 | 2026-12-26 17:49:46 | 1 | 9 |
| 2 | 1997-07-01 00:00:00 | 2026-12-26 17:49:46 | 4 | 9 |
| 3 | 1997-09-22 00:00:00 | 2026-12-26 17:49:46 | 7 | 9 |
| 4 | 2011-12-08 10:00:00 | 2026-12-26 17:49:46 | 10 | 9 |
| 5 | 1997-09-22 00:00:00 | 2026-12-26 17:49:46 | 24 | 9 |
| 6 | 1997-09-01 00:00:00 | 2026-12-26 17:49:46 | 31 | 9 |
| 7 | 2011-11-17 10:00:00 | 2026-12-26 17:49:46 | 60 | 9 |

#### candleborders: durations

- Columns: not returned
- Rows: none


### MCFTR (mcftr)

- Configured route: stock/index/—
- Data class: total_return_index
- Candle interval: 24
- Candle columns: open, close, high, low, value, volume, begin, end
- First candle sample: [2856.55,2856.55,2856.55,2856.55,0,0,"2016-11-18 00:00:00","2016-11-18 23:59:59"]
#### candleborders: complete structure

- Columns: `begin`, `end`, `interval`, `board_group_id`

| # | begin | end | interval | board_group_id |
|---:|---|---|---|---|
| 1 | 2016-10-01 00:00:00 | 2026-12-25 23:59:59 | 4 | 9 |
| 2 | 2016-11-14 00:00:00 | 2026-12-25 23:59:59 | 7 | 9 |
| 3 | 2016-11-18 00:00:00 | 2026-12-25 00:00:00 | 24 | 9 |
| 4 | 2016-11-01 00:00:00 | 2026-12-25 23:59:59 | 31 | 9 |

#### candleborders: durations

- Columns: not returned
- Rows: none


### GLDRUB_TOM (gold_rub)

- Configured route: currency/selt/—
- Data class: commodity_fx
- Candle interval: 24
- Candle columns: open, close, high, low, value, volume, begin, end
- First candle sample: [1351.35,1350.75,1351.35,1350.75,null,null,"2013-10-21 00:00:00","2013-10-21 23:59:59"]
#### candleborders: complete structure

- Columns: `begin`, `end`, `interval`, `board_group_id`

| # | begin | end | interval | board_group_id |
|---:|---|---|---|---|
| 1 | 2013-10-21 16:13:00 | 2026-12-25 18:59:00 | 1 | 13 |
| 2 | 2013-10-01 00:00:00 | 2026-10-01 00:00:00 | 4 | 13 |
| 3 | 2013-10-21 00:00:00 | 2026-12-21 00:00:00 | 7 | 13 |
| 4 | 2013-10-21 16:10:00 | 2026-12-25 18:50:00 | 10 | 13 |
| 5 | 2013-10-21 00:00:00 | 2026-12-25 00:00:00 | 24 | 13 |
| 6 | 2013-10-01 00:00:00 | 2026-12-01 00:00:00 | 31 | 13 |
| 7 | 2013-10-21 16:00:00 | 2026-12-25 18:00:00 | 60 | 13 |

#### candleborders: durations

- Columns: not returned
- Rows: none


### CNYRUB_TOM (cny_rub)

- Configured route: currency/selt/—
- Data class: fx
- Candle interval: 24
- Candle columns: open, close, high, low, value, volume, begin, end
- First candle sample: [5.058,5.06,5.0795,5.0567,null,null,"2013-04-15 00:00:00","2013-04-15 23:59:59"]
#### candleborders: complete structure

- Columns: `begin`, `end`, `interval`, `board_group_id`

| # | begin | end | interval | board_group_id |
|---:|---|---|---|---|
| 1 | 2013-04-15 10:00:00 | 2026-12-25 18:59:00 | 1 | 13 |
| 2 | 2013-04-01 00:00:00 | 2026-10-01 00:00:00 | 4 | 13 |
| 3 | 2013-04-15 00:00:00 | 2026-12-21 00:00:00 | 7 | 13 |
| 4 | 2013-04-15 10:00:00 | 2026-12-25 18:50:00 | 10 | 13 |
| 5 | 2013-04-15 00:00:00 | 2026-12-25 00:00:00 | 24 | 13 |
| 6 | 2013-04-01 00:00:00 | 2026-12-01 00:00:00 | 31 | 13 |
| 7 | 2013-04-15 10:00:00 | 2026-12-25 18:00:00 | 60 | 13 |

#### candleborders: durations

- Columns: not returned
- Rows: none


### RGBI (rgbi)

- Configured route: stock/index/—
- Data class: index
- Candle interval: 24
- Candle columns: open, close, high, low, value, volume, begin, end
- First candle sample: [100,100,100,100,0,0,"2002-12-30 00:00:00","2002-12-30 23:59:59"]
#### candleborders: complete structure

- Columns: `begin`, `end`, `interval`, `board_group_id`

| # | begin | end | interval | board_group_id |
|---:|---|---|---|---|
| 1 | 2011-12-15 10:30:00 | 2026-12-26 17:49:45 | 1 | 9 |
| 2 | 2002-10-01 00:00:00 | 2026-12-26 17:49:45 | 4 | 9 |
| 3 | 2002-12-30 00:00:00 | 2026-12-26 17:49:45 | 7 | 9 |
| 4 | 2011-12-08 10:30:00 | 2026-12-26 17:49:45 | 10 | 9 |
| 5 | 2002-12-30 00:00:00 | 2026-12-26 17:49:45 | 24 | 9 |
| 6 | 2002-12-01 00:00:00 | 2026-12-26 17:49:45 | 31 | 9 |
| 7 | 2011-11-17 10:00:00 | 2026-12-26 17:49:45 | 60 | 9 |

#### candleborders: durations

- Columns: not returned
- Rows: none


### RGBITR (rgb_itr)

- Configured route: stock/index/—
- Data class: total_return_index
- Candle interval: 24
- Candle columns: open, close, high, low, value, volume, begin, end
- First candle sample: [100,100,100,100,0,0,"2002-12-30 00:00:00","2002-12-30 23:59:59"]
#### candleborders: complete structure

- Columns: `begin`, `end`, `interval`, `board_group_id`

| # | begin | end | interval | board_group_id |
|---:|---|---|---|---|
| 1 | 2011-12-15 10:30:00 | 2026-12-26 17:49:45 | 1 | 9 |
| 2 | 2002-10-01 00:00:00 | 2026-12-26 17:49:45 | 4 | 9 |
| 3 | 2002-12-30 00:00:00 | 2026-12-26 17:49:45 | 7 | 9 |
| 4 | 2011-12-08 10:30:00 | 2026-12-26 17:49:45 | 10 | 9 |
| 5 | 2002-12-30 00:00:00 | 2026-12-26 17:49:45 | 24 | 9 |
| 6 | 2002-12-01 00:00:00 | 2026-12-26 17:49:45 | 31 | 9 |
| 7 | 2011-11-17 10:00:00 | 2026-12-26 17:49:45 | 60 | 9 |

#### candleborders: durations

- Columns: not returned
- Rows: none


## Interpretation limits

- Every returned candleborders row is shown with its original column names and all values, including BOARDID and INTERVAL where supplied.
- Candleborders reports server-provided bounds; it does not prove continuous trading-session coverage.
- A market-level candle request is not automatically equivalent to downloading each board separately. Board semantics must be resolved before treating board rows as independent series.
- A successful first-page request proves endpoint access for the tested route, not full-history availability.
- Missing sessions must not be inferred from calendar dates alone; an authoritative trading calendar is required.
