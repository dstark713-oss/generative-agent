# Calendar Audit Status

## Status

The original v1 report used one XMOS calendar for all six series. Its per-series missing-session counts are superseded and must not be interpreted as confirmed source-data defects. In particular, applying a securities-market calendar to FX and precious-metals series was not justified.

The v2 implementation now separates:
- equity indices: IMOEX and MCFTR;
- bond indices: RGBI and RGBITR, with a distinct 2022 reopening date;
- FX and precious-metals series: CNYRUB_TOM and GLDRUB_TOM, explicitly marked calendar-unverified rather than screened against XMOS.

The report generator is bounded to at most ten candidate intervals per series. A documented closure is treated as calendar metadata, not as a missing source observation.

## Data immutability

No source Parquet file was read or modified during this v2 code update. No data was downloaded, cleaned, rewritten, interpolated, rescaled, or re-audited. The v2 runner remains available for an explicitly requested local execution, but running it is not required for a new research hypothesis.

Calendar flags do not authorize any dataset change. The dataset remains frozen.

## Interpretation boundary

The XMOS calendar is only a third-party screening schedule. Candidate missing sessions are not proof of bad source data. FX and precious-metals calendar coverage remains unverified. Historical market exceptions beyond the explicitly documented 2022 overlays are not reconstructed.

This status document replaces the oversized v1 anomaly dump. It intentionally contains no v2 dataset-specific counts because the v2 runner was not executed against the frozen local dataset.
