# BEAR_CORE sensitivity analysis

- Input SHA256: 50f250142c47fdc1aef2dbbbedc73f278b1fdc2e539b83b2d1d5e8799b018277
- Grid cells: 240; portfolios per cell: 5
- Horizon: 240 sessions; saved joint paths reused, no path regeneration.
- BEAR probability: 15%–50% in 5pp steps. Remaining probability is split BASE:BULL = 3:1.
- BASE CNY/RUB 240-session cumulative log-return median: −5% to +10%; BEAR: +10% to +35%, in 5pp steps.
- Original input medians are BASE +7% log (about +7.25% simple) and BEAR +30% log (about +34.99% simple).
- BULL CNY/RUB distribution unchanged.
- CNY shifts are constant daily log-return offsets within BASE/BEAR, moving the 240-session cumulative log-return median while preserving path ranks, dispersion and dependence structure.
- Portfolio accounting follows the generator's interim daily-rebalanced convention.
- q05 MDD is the adverse 5th percentile of pathwise maximum drawdown, not terminal-return q05.
- CSV also reports BASE- and BEAR-conditional q05 terminal return and q05 MDD; these are conditional tails, not mixture tails.

## BEAR_CORE robustness

- Highest-EV candidate in 0/240 cells (0.0%).
- Aggregate q05 MDD no worse than −25% in 202/240 cells (84.2%).
- Both highest EV and q05 MDD ≥ −25% in 0/240 cells (0.0%).
- Lowest EV: -0.84% at BEAR p=15%, BASE CNY log median=-5%, BEAR CNY log median=10%.
- Highest EV: 20.30%.
- Worst q05 MDD: -28.36% at BEAR p=50%, BASE CNY log median=-5%, BEAR CNY log median=10%.

## Interpretation boundary

This is a sensitivity analysis of the current generated path ensemble, not a new calibrated forecast. Probability changes reweight existing conditional ensembles. CNY/RUB median changes translate cumulative log-return paths. The study does not create new dependence structures, volatility regimes, structural breaks or path dynamics. It tests robustness to selected assumptions, not all possible worlds.
The CSV contains one row per portfolio per grid cell. Compare EV winner, BEAR_CORE rank and q05 MDD together; highest EV with a breached risk reference is not automatically an acceptable allocation.
