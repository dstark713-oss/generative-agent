# MOEX Futures Behaviour Tool

## Purpose

A read-only descriptive analyzer for the daily price, traded volume and open-interest history of four perpetual futures: IMOEXF, CNYRUBF, GLDRUBF and RGBIF.

The analyzer does not forecast, assign probabilities, fit predictive models, classify regimes, produce trading signals, recommend positions or modify source data. It is separate from the Joint Future Generator and does not create generator inputs.

## Download

The downloader uses two MOEX ISS endpoints. Daily OHLCV comes from the futures candles endpoint (`/iss/engines/futures/markets/forts/securities/{SECID}/candles.json`, `interval=24`). Daily open interest comes separately from the futures history endpoint (`/iss/history/engines/futures/markets/forts/securities/{SECID}.json`), because the documented candles object contains HLOCV fields and does not include OPENPOSITION. The two sources are joined by native trade date using an inner join. The manifest records each source's last date and the common aligned last date separately. The downloader fails closed on missing fields, duplicate dates, invalid values or an empty overlap.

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

Raw market data must not be committed to Git. The downloader uses the shared MOEX HTTP transport and does not require the main six-series dataset to be refreshed. The common aligned dataset can still end on the OI history date if that endpoint is delayed; fresher candles do not manufacture fresher OI.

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
