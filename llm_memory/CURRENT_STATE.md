# Current State

Updated: 2026-12-26

## Project status

Repository created. Bootstrap and data-discovery phase. No validated forecasting model exists.

## Initial universe

- IMOEX — MOEX equity index.
- GLDRUB_TOM — gold/ruble instrument.
- CNYRUB_TOM — yuan/ruble instrument.
- RGBI — Russian government bond index.

ETF and futures instruments are not yet registered. They require separate instrument definitions and audited adjustment/roll conventions.

## Immediate work queue

1. Probe MOEX ISS access and discover exact instrument/market/board metadata.
2. Download public historical index series for IMOEX and RGBI.
3. Determine whether GLDRUB_TOM and CNYRUB_TOM historical security data is accessible under current account entitlements.
4. Run initial raw-data audit and publish a report that distinguishes unavailable data from missing observations.
5. Establish common trading calendar and synchronized panel without silently filling gaps.
6. Begin historical regime and cross-asset dependency research only after data limitations are understood.

## Execution boundary

The assistant can author repository files and inspect public GitHub/API documentation. It cannot execute code on the owner's local Windows machine or write local datasets directly. Local commands must be run by the owner; returned logs/artifacts can then be audited.
