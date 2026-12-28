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


## Decision-gate details

The GO gate requires continuous-rank diagnostics to be directionally consistent across EWMA HL20, EWMA HL60 and RV240. It considers the rank association with standardized cubic innovations and left/right tail indicators, plus decile-rank trends in q05/q95. Prequential paired block intervals include raw-return and standardized CRPS and q05/q50/q95 quantile losses at blocks 10/20/40. Model score and coverage summaries are calculated on the same common forecast origins.
