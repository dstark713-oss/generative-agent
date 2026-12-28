# Research reports

Committed, human-readable reports that the reasoning layer must be able to read are stored here. Research tools may write reports here; generated local tables, caches and raw data remain outside Git. Reports must state their data cutoff, method, support and limitations.

Current reports:
- [EDA State Tool](EDA_STATE_REPORT.md) — point-in-time descriptive market context.
- Generator run reports are written under `generator/` with immutable run-specific filenames. Commit a report after reviewing the local synthetic/market run so the reasoning layer can read it from GitHub. Large path arrays and machine run artifacts remain local under `outputs/`.
