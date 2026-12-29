# MOEX Futures Behaviour Tool

## Purpose

A read-only descriptive analyzer for the daily price, traded volume and open-interest history of four perpetual futures: IMOEXF, CNYRUBF, GLDRUBF and RGBIF.

The analyzer does not forecast, assign probabilities, fit predictive models, classify regimes, produce trading signals, recommend positions or modify source data. It is separate from the Joint Future Generator and does not create generator inputs.

## Download

The downloader uses the MOEX ISS daily futures history endpoint and requires the returned history block to contain TRADEDATE, SECID, OPEN, HIGH, LOW, CLOSE, VOLUME and OPENPOSITION. The downloader fails closed if any required field is absent or the response contains duplicate dates or invalid values.

Example:

```powershell
python scripts/data/moex_download_futures_history.py --from 2025-01-01 --till 2026-12-30
```

Optional single-series retrieval:

```powershell
python scripts/data/moex_download_futures_history.py --from 2025-01-01 --till 2026-12-30 --secids IMOEXF
```

Files are local-only:
- `data/interim/futures/{secid}_daily.parquet`
- `data/raw/moex_iss/futures_history/{secid}_manifest.json`
- `data/interim/futures/download_summary.json`

Raw market data must not be committed to Git. The downloader uses the shared MOEX HTTP transport and does not require the main six-series dataset to be refreshed.

## Analysis

After a successful download:

```powershell
python scripts/research/run_futures_behavior.py
```

Output: `docs/reports/FUTURES_BEHAVIOR_REPORT.md`.

The report includes native data coverage, 5/20/60-session price changes, traded volume, OI changes, the largest dated daily OI percentage changes in the latest 60 observations, and descriptive correlations among price, volume and OI. It also reports counts of price/OI sign combinations without attaching trader-intent labels. Dated OI events are included to expose possible discontinuities for manual inspection, not to infer participant intent.

## Interpretation boundaries

- Volume and OI are expressed in contracts as returned by MOEX ISS.
- A positive OI change does not identify whether market participants are bullish or bearish.
- Aggregate OI does not identify participant groups or distinguish hedging from speculation.
- Correlations are descriptive and not causal.
- No missing observations are interpolated and duplicate dates are not silently removed.
- The analyzer reads local files only. Downloading and analysis are separate commands.
