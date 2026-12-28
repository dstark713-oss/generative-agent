# Stage 4 Pass A implementation notes

- Entry point: `python scripts/research/run_stage4.py`
- Config: `config/research/stage4.yaml`
- Engine: `src/generative_agent/research/stage4.py`
- Tests: `tests/test_stage4.py`
- Report: `docs/research/STAGE4_PASS_A_REPORT.md`

The runner reads the existing frozen local Parquet files through the established EDA loader. It does not refresh or rewrite them. It runs RGBI as the primary series and RGBITR as a separate representation check. No output except the human-readable Markdown report is written to the repository.


## Execution

```powershell
python -m pytest tests/test_stage4.py -q
python scripts/research/run_stage4.py
```

The first command runs only the eight focused synthetic tests. Run the frozen-data screen only after the tests pass. The report is written to `docs/research/STAGE4_PASS_A_REPORT.md`. The runner reads the existing local Parquet histories through the established EDA loader; it does not refresh or mutate them. Commit the Markdown report only after reviewing the verdict and the support/score tables. Keep raw data, runtime CSVs, arrays and caches local.
