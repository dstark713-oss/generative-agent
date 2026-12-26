# Current State

Updated: 2026-12-26

## Project status

Repository bootstrap committed. Initial MOEX ingestion and structural-audit scripts are authored, but have not yet been executed on the owner's local Windows machine. No downloaded dataset has been verified and no forecasting model exists.

## Initial universe

- IMOEX — MOEX equity index.
- GLDRUB_TOM — gold/ruble instrument.
- CNYRUB_TOM — yuan/ruble instrument.
- RGBI — Russian government bond index.

ETF and futures instruments are not yet registered. They require separate instrument definitions and audited adjustment/roll conventions.

## Implemented

- Repository README, Python project configuration and local-data ignore rules.
- Instrument and MOEX ISS source registries.
- Agent role, research governance, skill stack and current-state memory.
- MOEX metadata/access probe.
- Paginated downloader for public historical index series.
- First-pass structural audit for downloaded index Parquet files.
- MOEX access assessment and staged audit documentation.

## Current data-access hypothesis

MOEX documentation indicates historical index data is publicly available, while historical security trade data is subscription-controlled. Therefore IMOEX and RGBI are the expected first public historical batch. GLDRUB_TOM and CNYRUB_TOM access must be checked against live metadata and the owner's actual ISS entitlement. The configured SECIDs/markets remain provisional until the probe confirms them.

## Next actions

1. Owner runs the MOEX probe and returns `data/interim/moex_probe.json` or its console output.
2. Review exact SECID, engine, market, board and access results. Correct the registry before treating it as canonical.
3. Download IMOEX and RGBI from 2010 onward; retain raw response pages.
4. Run the initial structural audit.
5. Inspect index methodology, trading calendars, missing sessions and historical continuity.
6. Determine a licensed historical route for the two currency instruments if ISS access is denied.
7. Only then begin regime and cross-asset dependency research.

## Execution boundary

The assistant can author repository files and inspect public GitHub/API documentation. It cannot execute code on the owner's local Windows machine or write local datasets directly. No claim of successful local download or test execution has been made.
