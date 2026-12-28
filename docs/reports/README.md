# Research reports

Committed, human-readable reports that the reasoning layer must be able to read are stored here. Research tools may write reports here; generated local tables, caches and raw data remain outside Git.

Current reports:
- [EDA State Tool](EDA_STATE_REPORT.md) — point-in-time descriptive market context.
- Generator Decision Reports are written under generator/ with immutable run-specific filenames. They contain candidate/baseline outcomes, aggregate portfolio return and drawdown quantiles, scenario-conditioned portfolio distributions, instrument distributions and dependence evidence.
- A report can be rebuilt from saved local artifacts without rereading market data: `python scripts/generation/rebuild_decision_report.py --forecast workbench/probability_inputs/<forecast>.json --run-log outputs/generator/<run_id>/run_log.json`.
- The rebuild verifies the exact forecast hash and uses only the saved run log, joint paths and scenario labels. It does not regenerate paths or access Parquet.
- Technical execution details are stored separately in local outputs/generator/<run_id>/run_log.json; large path arrays and machine artifacts remain local.


## Catalog rules

- Generator run decision reports: `generator/`.
- Sensitivity analyses: `sensitivity/`.
- Independent audits and audit dispositions: `audits/`.
- Owner-approved portfolio decisions are stored canonically in `llm_memory/portfolio/decisions/`, not duplicated here.
- Pre-generator portfolio review snapshots and approval-gate working artifacts are stored under `workbench/portfolio_reviews/`, not mixed with research reports.
