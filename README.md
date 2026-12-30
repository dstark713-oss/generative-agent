# Market Research

Research-only repository for reproducible statistical analysis of financial time series.

## Scope

The repository contains:
- point-in-time market-data ingestion and frozen data foundations;
- data-quality and calendar documentation;
- exploratory and inferential research on return distributions, volatility, regimes, tails and cross-series dependence;
- statistical model experiments and walk-forward validation;
- reproducible research reports, synthetic tests and method specifications.

The initial research universe includes Russian equity total-return indices, government-bond indices, CNY/RUB and RUB gold. Each research question defines its own valid universe and observation clock. Related index representations are not independent replications.

## Research principles

- Formulate falsifiable hypotheses before evaluating results.
- Preserve point-in-time boundaries and prevent look-ahead leakage.
- Keep source histories and missingness explicit; do not silently interpolate or splice.
- Separate descriptive evidence, statistical inference, predictive utility and practical relevance.
- Report uncertainty, effective support, multiplicity and limitations.
- Preserve negative and unresolved results.
- Synthetic tests establish implementation invariants, not empirical model validity.
- The frozen dataset is read-only. Do not refresh, rewrite or re-audit it without a demonstrated material defect and explicit owner authorization.
- Raw data, generated arrays, caches and runtime databases remain local-only.

## Repository map

- `config/` — source and research configurations.
- `data/` — local-only raw, interim and processed datasets.
- `docs/data_audit/` — existing data-foundation audit artifacts.
- `docs/research/` — methods, research reports and experiment history.
- `docs/architecture/` — research-system architecture.
- `learning/` — durable research and collaboration lessons.
- `llm_memory/` — Research Only role, governance and current state.
- `scripts/data/`, `scripts/audit/`, `scripts/research/` — research and data CLI entrypoints.
- `src/generative_agent/research/` — reusable research implementations.
- `tests/` — synthetic and unit tests.

The separate `pipeline` repository remains a frozen knowledge archive and is not modified here.
