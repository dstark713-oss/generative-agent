# Current State

Updated: 2026-12-28

## Project role

Generative Agent's primary function is to learn to calibrate joint future-path generation and use those generated futures to make defensible portfolio-allocation decisions. Research and model experiments support that objective; they are not the product or end goal.

## Implemented foundation

- Repository bootstrap, MOEX data-ingestion foundation and six initial independent daily series.
- Independent source histories are retained; ingestion does not synchronize series to a common start.
- Immutable Probability Input Contract v0 and forecast forward tester.
- Daily portfolio allocation-event ledger: owner supplies dated target weights; local code reconstructs holdings and NAV from prices.
- Portfolio benchmark analysis preserves native history per instrument and uses pairwise portfolio/benchmark overlap.
- Incremental MOEX refresh exists as an explicit command. It is not coupled to daily ledger or calibration workflows.
- Joint Future Generator design v0.1 defines conditional joint path generation, portfolio search, mandatory Decision Report and calibration/error attribution. Generator implementation has not started.

## Daily portfolio workflow

First allocation event requires initial capital and currency. Later events require only date and target weights summing to one. The ledger database, NAV and reports are local-only under data/daily/. Cash flows are recorded separately. Stale price marks are explicitly exposed with age; missing initial prices fail closed.

## Data boundary

The research dataset is frozen. Do not download, refresh, rewrite, clean, rebuild or re-audit it merely because a new hypothesis or daily operation is introduced. A genuinely new source/instrument or confirmed material defect requires a narrowly scoped impact assessment and explicit owner authorization before any data mutation.

## Remaining local verification

1. Pull main.
2. Install development dependencies and run python -m pytest -q.
3. Initialize the portfolio ledger with initial capital on the first allocation event.
4. Supply dated weights; run the ledger builder and portfolio report against the existing local Parquet series.
5. No generator execution is possible until the generator implementation passes the design acceptance gates and is separately authorized.

## Execution boundary

Repository code and documentation can be authored and CI can test synthetic fixtures. The assistant cannot inspect or mutate the owner's local Parquet dataset or run local Windows commands. No claim is made that the local dataset was read, refreshed or validated by this update.
