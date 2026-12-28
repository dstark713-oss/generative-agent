# Stage 4 Pass A implementation notes

- Entry point: `python scripts/research/run_stage4.py`
- Config: `config/research/stage4.yaml`
- Engine: `src/generative_agent/research/stage4.py`
- Tests: `tests/test_stage4.py`
- Report: `docs/research/STAGE4_PASS_A_REPORT.md`

The runner reads the existing frozen local Parquet files through the established EDA loader. It does not refresh or rewrite them. It runs RGBI as the primary series and RGBITR as a separate representation check. No output except the human-readable Markdown report is written to the repository.
