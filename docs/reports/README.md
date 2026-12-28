# Research reports

Committed, human-readable reports that the reasoning layer must be able to read are stored here. Research tools may write reports here; generated local tables, caches and raw data remain outside Git.

Current reports:
- [EDA State Tool](EDA_STATE_REPORT.md) — point-in-time descriptive market context.
- Generator Decision Reports are written under generator/ with immutable run-specific filenames. They contain portfolio candidate/baseline outcomes and compact generated-future evidence for the reasoning agent.
- Technical execution details are stored separately in local outputs/generator/<run_id>/run_log.json; large path arrays and machine artifacts remain local.
