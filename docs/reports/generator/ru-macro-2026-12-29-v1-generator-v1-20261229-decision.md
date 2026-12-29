# Generator Decision Report

**Forecast:** ru-macro-2026-12-29-v1  
**As of:** 2026-12-28T17:19:08.950729Z  
**Base currency:** RUB  
**Generated paths:** 20,000 through 240 sessions

## IMOEX and RGBI: visible diagnostic output
Both instruments are included in every generated joint path. This section makes their output explicit. Their paths use the historical multivariate bootstrap without scenario quantile bridging; the scenario labels do not turn these rows into scenario forecasts.

| Horizon | Instrument | Generated EV | Generated q05 | Generated q50 | Generated q95 | Historical windows | Historical q05 | Historical q50 | Historical q95 | Historical ann. vol |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 5 | imoex | 0.13% | -4.74% | 0.32% | 4.79% | 2462 | -4.78% | 0.26% | 4.73% | 25.55% |
| 5 | rgbi | -0.02% | -1.57% | -0.02% | 1.67% | 2462 | -1.62% | -0.03% | 1.62% | 8.11% |
| 20 | imoex | 0.39% | -10.29% | 0.67% | 10.56% | 2447 | -10.11% | 0.95% | 9.17% | 25.55% |
| 20 | rgbi | -0.13% | -3.52% | -0.11% | 3.53% | 2447 | -3.97% | -0.08% | 3.88% | 8.11% |
| 60 | imoex | 0.98% | -18.63% | 1.10% | 19.86% | 2407 | -18.11% | 2.53% | 17.19% | 25.55% |
| 60 | rgbi | -0.40% | -7.31% | -0.35% | 6.71% | 2407 | -6.83% | -0.23% | 7.21% | 8.11% |
| 120 | imoex | 1.97% | -24.89% | 1.59% | 30.47% | 2347 | -29.27% | 3.92% | 24.84% | 25.55% |
| 120 | rgbi | -0.73% | -11.31% | -0.63% | 9.23% | 2347 | -11.26% | -1.00% | 8.83% | 8.11% |
| 240 | imoex | 3.79% | -34.38% | 2.19% | 47.52% | 2227 | -41.86% | 6.49% | 43.77% | 25.55% |
| 240 | rgbi | -1.39% | -16.41% | -1.36% | 13.13% | 2227 | -15.63% | -3.65% | 13.16% | 8.11% |

## Portfolio outcomes
Profit = median terminal cumulative return; DD = median pathwise maximum drawdown; Vol = median annualized realized daily volatility; EV = mean terminal cumulative return. Weights use the interim daily-rebalanced convention.

| Horizon | Portfolio | Profit | DD | Vol | EV |
|---:|---|---:|---:|---:|---:|
| 5 | sticky_inflation | 0.15% | -0.51% | 5.29% | 0.22% |
| 20 | sticky_inflation | 0.72% | -1.52% | 6.74% | 0.83% |
| 60 | sticky_inflation | 1.84% | -3.23% | 7.50% | 2.10% |
| 120 | sticky_inflation | 3.73% | -4.85% | 7.88% | 4.24% |
| 240 | sticky_inflation | 6.63% | -6.92% | 8.23% | 7.62% |
| 5 | policy_tightening | 0.28% | -0.86% | 8.96% | 0.40% |
| 20 | policy_tightening | 1.02% | -2.53% | 11.31% | 1.42% |
| 60 | policy_tightening | 2.68% | -5.38% | 12.43% | 3.52% |
| 120 | policy_tightening | 5.28% | -8.07% | 13.09% | 7.07% |
| 240 | policy_tightening | 9.17% | -11.82% | 13.65% | 12.83% |
| 5 | disinflation | -0.01% | -0.62% | 5.64% | 0.02% |
| 20 | disinflation | -0.01% | -2.10% | 7.39% | 0.17% |
| 60 | disinflation | 0.21% | -4.39% | 8.33% | 0.71% |
| 120 | disinflation | 0.62% | -6.93% | 8.80% | 1.75% |
| 240 | disinflation | 1.66% | -10.60% | 9.15% | 3.75% |
| 5 | export_revenue_shock | 0.28% | -0.83% | 8.72% | 0.40% |
| 20 | export_revenue_shock | 1.04% | -2.46% | 11.02% | 1.43% |
| 60 | export_revenue_shock | 2.68% | -5.25% | 12.17% | 3.53% |
| 120 | export_revenue_shock | 5.30% | -7.89% | 12.85% | 7.11% |
| 240 | export_revenue_shock | 9.17% | -11.58% | 13.45% | 12.89% |
| 5 | geopolitical_shock | 0.30% | -0.94% | 9.68% | 0.43% |
| 20 | geopolitical_shock | 1.06% | -2.75% | 12.20% | 1.51% |
| 60 | geopolitical_shock | 2.79% | -5.82% | 13.42% | 3.73% |
| 120 | geopolitical_shock | 5.47% | -8.72% | 14.08% | 7.52% |
| 240 | geopolitical_shock | 9.44% | -12.80% | 14.63% | 13.68% |
| 5 | baseline_25 | 0.13% | -0.61% | 6.37% | 0.20% |
| 20 | baseline_25 | 0.71% | -1.88% | 7.92% | 0.78% |
| 60 | baseline_25 | 1.86% | -4.07% | 8.84% | 2.05% |
| 120 | baseline_25 | 3.77% | -6.02% | 9.28% | 4.17% |
| 240 | baseline_25 | 6.73% | -8.56% | 9.59% | 7.70% |

## Portfolio path-risk distributions
Terminal cumulative-return quantiles and pathwise maximum-drawdown quantiles across the full scenario mixture. MDD quantiles are signed: q05 is the adverse 5th-percentile drawdown. Vol is annualized realized daily volatility.

| Horizon | Portfolio | Paths | EV | Return q05 / q50 / q95 | MDD q05 / q50 / q95 | Vol q50 / q95 |
|---:|---|---:|---:|---:|---:|---:|
| 5 | sticky_inflation | 20,000 | 0.22% | -1.34% / 0.15% / 1.97% | -1.97% / -0.51% / 0.00% | 5.29% / 15.12% |
| 20 | sticky_inflation | 20,000 | 0.83% | -2.73% / 0.72% / 4.69% | -4.52% / -1.52% / -0.50% | 6.74% / 14.89% |
| 60 | sticky_inflation | 20,000 | 2.10% | -4.66% / 1.84% / 9.59% | -7.51% / -3.23% / -1.28% | 7.50% / 14.05% |
| 120 | sticky_inflation | 20,000 | 4.24% | -6.45% / 3.73% / 16.63% | -10.34% / -4.85% / -2.04% | 7.88% / 13.18% |
| 240 | sticky_inflation | 20,000 | 7.62% | -8.54% / 6.63% / 27.26% | -14.64% / -6.92% / -3.34% | 8.23% / 11.94% |
| 5 | policy_tightening | 20,000 | 0.40% | -2.24% / 0.28% / 3.40% | -3.13% / -0.86% / 0.00% | 8.96% / 24.11% |
| 20 | policy_tightening | 20,000 | 1.42% | -4.30% / 1.02% / 8.26% | -6.97% / -2.53% / -0.84% | 11.31% / 24.52% |
| 60 | policy_tightening | 20,000 | 3.52% | -7.55% / 2.68% / 17.42% | -12.03% / -5.38% / -2.11% | 12.43% / 22.86% |
| 120 | policy_tightening | 20,000 | 7.07% | -10.66% / 5.28% / 31.35% | -16.24% / -8.07% / -3.37% | 13.09% / 23.20% |
| 240 | policy_tightening | 20,000 | 12.83% | -14.80% / 9.17% / 53.74% | -22.65% / -11.82% / -5.39% | 13.65% / 22.30% |
| 5 | disinflation | 20,000 | 0.02% | -2.11% / -0.01% / 2.27% | -2.65% / -0.62% / 0.00% | 5.64% / 16.71% |
| 20 | disinflation | 20,000 | 0.17% | -4.93% / -0.01% / 5.92% | -6.28% / -2.10% / -0.48% | 7.39% / 16.44% |
| 60 | disinflation | 20,000 | 0.71% | -9.57% / 0.21% / 12.52% | -12.68% / -4.39% / -1.42% | 8.33% / 14.60% |
| 120 | disinflation | 20,000 | 1.75% | -14.28% / 0.62% / 21.07% | -18.57% / -6.93% / -2.42% | 8.80% / 15.58% |
| 240 | disinflation | 20,000 | 3.75% | -19.23% / 1.66% / 33.70% | -24.45% / -10.60% / -3.76% | 9.15% / 20.26% |
| 5 | export_revenue_shock | 20,000 | 0.40% | -2.14% / 0.28% / 3.33% | -3.01% / -0.83% / 0.00% | 8.72% / 23.82% |
| 20 | export_revenue_shock | 20,000 | 1.43% | -4.12% / 1.04% / 8.17% | -6.85% / -2.46% / -0.81% | 11.02% / 24.60% |
| 60 | export_revenue_shock | 20,000 | 3.53% | -7.19% / 2.68% / 17.19% | -11.77% / -5.25% / -2.03% | 12.17% / 22.95% |
| 120 | export_revenue_shock | 20,000 | 7.11% | -10.20% / 5.30% / 31.45% | -15.86% / -7.89% / -3.27% | 12.85% / 23.54% |
| 240 | export_revenue_shock | 20,000 | 12.89% | -14.15% / 9.17% / 53.96% | -22.11% / -11.58% / -5.27% | 13.45% / 22.46% |
| 5 | geopolitical_shock | 20,000 | 0.43% | -2.49% / 0.30% / 3.64% | -3.38% / -0.94% / 0.00% | 9.68% / 26.02% |
| 20 | geopolitical_shock | 20,000 | 1.51% | -4.79% / 1.06% / 8.88% | -7.47% / -2.75% / -0.91% | 12.20% / 25.96% |
| 60 | geopolitical_shock | 20,000 | 3.73% | -8.35% / 2.79% / 18.84% | -12.87% / -5.82% / -2.27% | 13.42% / 24.02% |
| 120 | geopolitical_shock | 20,000 | 7.52% | -11.96% / 5.47% / 34.20% | -17.46% / -8.72% / -3.63% | 14.08% / 25.63% |
| 240 | geopolitical_shock | 20,000 | 13.68% | -16.83% / 9.44% / 59.65% | -24.35% / -12.80% / -5.76% | 14.63% / 24.56% |
| 5 | baseline_25 | 20,000 | 0.20% | -1.71% / 0.13% / 2.30% | -2.47% / -0.61% / 0.00% | 6.37% / 18.07% |
| 20 | baseline_25 | 20,000 | 0.78% | -3.76% / 0.71% / 5.49% | -5.56% / -1.88% / -0.57% | 7.92% / 17.22% |
| 60 | baseline_25 | 20,000 | 2.05% | -6.50% / 1.86% / 11.32% | -9.42% / -4.07% / -1.48% | 8.84% / 15.29% |
| 120 | baseline_25 | 20,000 | 4.17% | -9.10% / 3.77% / 18.91% | -13.16% / -6.02% / -2.46% | 9.28% / 14.94% |
| 240 | baseline_25 | 20,000 | 7.70% | -11.98% / 6.73% / 30.36% | -18.13% / -8.56% / -4.04% | 9.59% / 13.53% |

## Scenario-conditioned portfolio distributions
Each row is conditional on paths assigned to that scenario. Scenario probability is shown for context; quantiles are conditional, not probability-weighted across scenarios. MDD quantiles are signed, so a more negative q05 indicates a worse drawdown tail.

| Horizon | Scenario | Prob. | Portfolio | Paths | EV | Return q05 / q50 / q95 | MDD q05 / q50 / q95 |
|---:|---|---:|---|---:|---:|---:|---:|
| 5 | sticky_inflation | 50.0% | sticky_inflation | 10,000 | 0.15% | -1.16% / 0.10% / 1.55% | -1.89% / -0.52% / -0.04% |
| 5 | policy_tightening | 10.0% | sticky_inflation | 2,000 | 0.40% | -1.51% / 0.34% / 2.42% | -2.17% / -0.45% / 0.00% |
| 5 | disinflation | 15.0% | sticky_inflation | 3,000 | 0.04% | -1.53% / 0.01% / 1.60% | -2.10% / -0.56% / -0.06% |
| 5 | export_revenue_shock | 15.0% | sticky_inflation | 3,000 | 0.40% | -1.54% / 0.33% / 2.48% | -2.08% / -0.47% / 0.00% |
| 5 | geopolitical_shock | 10.0% | sticky_inflation | 2,000 | 0.40% | -1.54% / 0.36% / 2.57% | -2.09% / -0.45% / 0.00% |
| 20 | sticky_inflation | 50.0% | sticky_inflation | 10,000 | 0.72% | -2.47% / 0.66% / 4.20% | -4.39% / -1.50% / -0.54% |
| 20 | policy_tightening | 10.0% | sticky_inflation | 2,000 | 1.18% | -3.07% / 1.16% / 5.72% | -4.78% / -1.45% / -0.42% |
| 20 | disinflation | 15.0% | sticky_inflation | 3,000 | 0.33% | -2.90% / 0.28% / 3.75% | -4.51% / -1.65% / -0.57% |
| 20 | export_revenue_shock | 15.0% | sticky_inflation | 3,000 | 1.20% | -3.02% / 1.11% / 5.77% | -4.54% / -1.48% / -0.44% |
| 20 | geopolitical_shock | 10.0% | sticky_inflation | 2,000 | 1.17% | -3.25% / 0.98% / 5.52% | -4.86% / -1.47% / -0.47% |
| 60 | sticky_inflation | 50.0% | sticky_inflation | 10,000 | 2.01% | -4.14% / 1.81% / 8.71% | -7.14% / -3.18% / -1.29% |
| 60 | policy_tightening | 10.0% | sticky_inflation | 2,000 | 2.67% | -5.30% / 2.30% / 10.98% | -8.23% / -3.22% / -1.19% |
| 60 | disinflation | 15.0% | sticky_inflation | 3,000 | 1.08% | -4.51% / 0.91% / 7.26% | -7.28% / -3.43% / -1.47% |
| 60 | export_revenue_shock | 15.0% | sticky_inflation | 3,000 | 2.67% | -5.62% / 2.38% / 11.31% | -8.15% / -3.15% / -1.19% |
| 60 | geopolitical_shock | 10.0% | sticky_inflation | 2,000 | 2.65% | -5.76% / 2.36% / 11.15% | -8.25% / -3.21% / -1.22% |
| 120 | sticky_inflation | 50.0% | sticky_inflation | 10,000 | 4.01% | -5.58% / 3.64% / 14.78% | -9.71% / -4.77% / -2.06% |
| 120 | policy_tightening | 10.0% | sticky_inflation | 2,000 | 5.27% | -7.83% / 4.86% / 19.27% | -11.44% / -4.86% / -1.94% |
| 120 | disinflation | 15.0% | sticky_inflation | 3,000 | 2.56% | -6.06% / 2.20% / 12.61% | -9.91% / -5.00% / -2.26% |
| 120 | export_revenue_shock | 15.0% | sticky_inflation | 3,000 | 5.33% | -7.92% / 4.73% / 19.29% | -11.59% / -4.86% / -1.96% |
| 120 | geopolitical_shock | 10.0% | sticky_inflation | 2,000 | 5.26% | -8.31% / 4.68% / 20.07% | -11.80% / -4.96% / -1.91% |
| 240 | sticky_inflation | 50.0% | sticky_inflation | 10,000 | 7.32% | -7.29% / 6.68% / 24.06% | -13.48% / -6.78% / -3.35% |
| 240 | policy_tightening | 10.0% | sticky_inflation | 2,000 | 9.20% | -11.33% / 7.82% / 33.01% | -16.33% / -7.24% / -3.23% |
| 240 | disinflation | 15.0% | sticky_inflation | 3,000 | 4.82% | -7.64% / 3.94% / 19.94% | -13.42% / -7.04% / -3.65% |
| 240 | export_revenue_shock | 15.0% | sticky_inflation | 3,000 | 9.17% | -10.94% / 8.00% / 31.96% | -16.18% / -7.09% / -3.24% |
| 240 | geopolitical_shock | 10.0% | sticky_inflation | 2,000 | 9.36% | -11.25% / 8.42% / 32.27% | -16.55% / -7.07% / -3.21% |
| 5 | sticky_inflation | 50.0% | policy_tightening | 10,000 | 0.20% | -1.96% / 0.12% / 2.64% | -2.84% / -0.91% / -0.08% |
| 5 | policy_tightening | 10.0% | policy_tightening | 2,000 | 0.94% | -2.54% / 0.87% / 4.52% | -3.29% / -0.63% / 0.00% |
| 5 | disinflation | 15.0% | policy_tightening | 3,000 | -0.21% | -2.84% / -0.25% / 2.62% | -3.47% / -1.08% / -0.16% |
| 5 | export_revenue_shock | 15.0% | policy_tightening | 3,000 | 0.94% | -2.51% / 0.89% / 4.60% | -3.17% / -0.68% / 0.00% |
| 5 | geopolitical_shock | 10.0% | policy_tightening | 2,000 | 0.95% | -2.50% / 0.85% / 4.65% | -3.22% / -0.64% / 0.00% |
| 20 | sticky_inflation | 50.0% | policy_tightening | 10,000 | 0.86% | -3.85% / 0.50% / 6.67% | -6.75% / -2.59% / -0.96% |
| 20 | policy_tightening | 10.0% | policy_tightening | 2,000 | 2.98% | -4.19% / 2.77% / 10.77% | -6.72% / -2.16% / -0.66% |
| 20 | disinflation | 15.0% | policy_tightening | 3,000 | -0.41% | -5.81% / -0.49% / 5.37% | -7.67% / -3.20% / -1.14% |
| 20 | export_revenue_shock | 15.0% | policy_tightening | 3,000 | 3.02% | -4.19% / 2.64% / 10.97% | -6.73% / -2.18% / -0.68% |
| 20 | geopolitical_shock | 10.0% | policy_tightening | 2,000 | 2.98% | -4.28% / 2.68% / 10.69% | -6.96% / -2.17% / -0.69% |
| 60 | sticky_inflation | 50.0% | policy_tightening | 10,000 | 2.31% | -6.93% / 1.57% / 14.37% | -11.74% / -5.52% / -2.28% |
| 60 | policy_tightening | 10.0% | policy_tightening | 2,000 | 7.14% | -6.73% / 6.25% / 23.28% | -11.97% / -4.70% / -1.80% |
| 60 | disinflation | 15.0% | policy_tightening | 3,000 | -0.92% | -9.46% / -1.45% / 9.54% | -12.88% / -6.71% / -2.90% |
| 60 | export_revenue_shock | 15.0% | policy_tightening | 3,000 | 7.15% | -6.99% / 6.46% / 23.55% | -12.06% / -4.60% / -1.81% |
| 60 | geopolitical_shock | 10.0% | policy_tightening | 2,000 | 7.12% | -6.88% / 6.46% / 22.74% | -11.99% / -4.59% / -1.80% |
| 120 | sticky_inflation | 50.0% | policy_tightening | 10,000 | 4.64% | -9.80% / 3.21% / 24.75% | -15.64% / -8.26% / -3.68% |
| 120 | policy_tightening | 10.0% | policy_tightening | 2,000 | 14.11% | -9.33% / 12.64% / 42.73% | -16.14% / -6.82% / -2.86% |
| 120 | disinflation | 15.0% | policy_tightening | 3,000 | -1.26% | -13.00% / -2.78% / 15.33% | -17.52% / -10.20% / -4.51% |
| 120 | export_revenue_shock | 15.0% | policy_tightening | 3,000 | 14.17% | -9.11% / 12.32% / 43.03% | -16.14% / -6.82% / -2.80% |
| 120 | geopolitical_shock | 10.0% | policy_tightening | 2,000 | 14.05% | -9.30% / 12.32% / 42.68% | -16.67% / -7.03% / -2.79% |
| 240 | sticky_inflation | 50.0% | policy_tightening | 10,000 | 8.60% | -13.71% / 6.15% / 40.57% | -21.85% / -11.97% / -5.74% |
| 240 | policy_tightening | 10.0% | policy_tightening | 2,000 | 24.96% | -12.54% / 20.84% / 76.61% | -22.25% / -10.43% / -4.81% |
| 240 | disinflation | 15.0% | policy_tightening | 3,000 | -1.43% | -17.67% / -4.23% / 24.37% | -23.92% / -14.71% / -7.31% |
| 240 | export_revenue_shock | 15.0% | policy_tightening | 3,000 | 24.89% | -12.79% / 20.75% / 76.98% | -22.82% / -10.22% / -4.57% |
| 240 | geopolitical_shock | 10.0% | policy_tightening | 2,000 | 25.14% | -12.31% / 21.10% / 76.45% | -22.73% / -10.41% / -4.84% |
| 5 | sticky_inflation | 50.0% | disinflation | 10,000 | 0.12% | -1.87% / 0.09% / 2.32% | -2.50% / -0.57% / 0.00% |
| 5 | policy_tightening | 10.0% | disinflation | 2,000 | -0.32% | -2.37% / -0.38% / 2.01% | -2.89% / -0.82% / -0.06% |
| 5 | disinflation | 15.0% | disinflation | 3,000 | 0.45% | -1.79% / 0.45% / 2.74% | -2.46% / -0.41% / 0.00% |
| 5 | export_revenue_shock | 15.0% | disinflation | 3,000 | -0.32% | -2.46% / -0.37% / 2.00% | -2.89% / -0.83% / -0.07% |
| 5 | geopolitical_shock | 10.0% | disinflation | 2,000 | -0.31% | -2.53% / -0.39% / 2.00% | -2.93% / -0.78% / -0.03% |
| 20 | sticky_inflation | 50.0% | disinflation | 10,000 | 0.67% | -4.28% / 0.37% / 6.38% | -5.73% / -1.92% / -0.43% |
| 20 | policy_tightening | 10.0% | disinflation | 2,000 | -1.12% | -6.18% / -1.21% / 4.07% | -7.19% / -2.66% / -0.69% |
| 20 | disinflation | 15.0% | disinflation | 3,000 | 1.54% | -3.40% / 1.48% / 6.74% | -5.13% / -1.56% / -0.37% |
| 20 | export_revenue_shock | 15.0% | disinflation | 3,000 | -1.13% | -6.27% / -1.27% / 4.17% | -7.18% / -2.65% / -0.68% |
| 20 | geopolitical_shock | 10.0% | disinflation | 2,000 | -1.12% | -6.41% / -1.18% / 4.27% | -7.20% / -2.66% / -0.75% |
| 60 | sticky_inflation | 50.0% | disinflation | 10,000 | 2.13% | -7.04% / 1.49% / 13.41% | -10.79% / -3.91% / -1.33% |
| 60 | policy_tightening | 10.0% | disinflation | 2,000 | -2.91% | -11.85% / -3.31% / 7.82% | -13.96% / -6.08% / -2.00% |
| 60 | disinflation | 15.0% | disinflation | 3,000 | 4.42% | -5.49% / 4.19% / 14.51% | -9.71% / -3.25% / -1.18% |
| 60 | export_revenue_shock | 15.0% | disinflation | 3,000 | -2.90% | -11.99% / -3.27% / 7.71% | -14.47% / -5.94% / -1.88% |
| 60 | geopolitical_shock | 10.0% | disinflation | 2,000 | -2.91% | -12.23% / -3.31% / 8.06% | -14.16% / -6.08% / -1.95% |
| 120 | sticky_inflation | 50.0% | disinflation | 10,000 | 4.20% | -9.82% / 3.21% / 21.66% | -16.24% / -6.08% / -2.31% |
| 120 | policy_tightening | 10.0% | disinflation | 2,000 | -5.13% | -16.72% / -6.53% / 11.71% | -20.56% / -10.19% / -3.41% |
| 120 | disinflation | 15.0% | disinflation | 3,000 | 9.46% | -7.37% / 9.22% / 27.06% | -15.52% / -4.61% / -1.96% |
| 120 | export_revenue_shock | 15.0% | disinflation | 3,000 | -5.02% | -16.90% / -6.20% / 12.03% | -20.44% / -10.03% / -3.46% |
| 120 | geopolitical_shock | 10.0% | disinflation | 2,000 | -5.07% | -17.06% / -6.47% / 12.26% | -20.08% / -9.99% / -3.27% |
| 240 | sticky_inflation | 50.0% | disinflation | 10,000 | 7.57% | -13.20% / 6.17% / 34.15% | -21.62% / -9.03% / -3.65% |
| 240 | policy_tightening | 10.0% | disinflation | 2,000 | -7.47% | -22.38% / -10.02% / 17.46% | -27.06% / -15.46% / -5.51% |
| 240 | disinflation | 15.0% | disinflation | 3,000 | 16.96% | -9.95% / 16.73% / 44.55% | -20.61% / -6.83% / -3.12% |
| 240 | export_revenue_shock | 15.0% | disinflation | 3,000 | -7.39% | -22.41% / -9.76% / 17.00% | -26.56% / -15.30% / -5.62% |
| 240 | geopolitical_shock | 10.0% | disinflation | 2,000 | -7.22% | -22.64% / -10.02% / 18.65% | -26.86% / -15.53% / -5.34% |
| 5 | sticky_inflation | 50.0% | export_revenue_shock | 10,000 | 0.20% | -1.86% / 0.16% / 2.54% | -2.76% / -0.87% / -0.09% |
| 5 | policy_tightening | 10.0% | export_revenue_shock | 2,000 | 0.96% | -2.47% / 0.92% / 4.55% | -3.19% / -0.61% / 0.00% |
| 5 | disinflation | 15.0% | export_revenue_shock | 3,000 | -0.21% | -2.76% / -0.25% / 2.50% | -3.35% / -1.04% / -0.16% |
| 5 | export_revenue_shock | 15.0% | export_revenue_shock | 3,000 | 0.96% | -2.47% / 0.93% / 4.59% | -3.07% / -0.65% / 0.00% |
| 5 | geopolitical_shock | 10.0% | export_revenue_shock | 2,000 | 0.97% | -2.41% / 0.90% / 4.63% | -3.03% / -0.63% / 0.00% |
| 20 | sticky_inflation | 50.0% | export_revenue_shock | 10,000 | 0.84% | -3.67% / 0.53% / 6.34% | -6.68% / -2.53% / -0.94% |
| 20 | policy_tightening | 10.0% | export_revenue_shock | 2,000 | 3.04% | -4.16% / 2.84% / 10.81% | -6.70% / -2.07% / -0.64% |
| 20 | disinflation | 15.0% | export_revenue_shock | 3,000 | -0.41% | -5.50% / -0.51% / 5.13% | -7.49% / -3.11% / -1.13% |
| 20 | export_revenue_shock | 15.0% | export_revenue_shock | 3,000 | 3.08% | -4.15% / 2.74% / 10.99% | -6.71% / -2.11% / -0.65% |
| 20 | geopolitical_shock | 10.0% | export_revenue_shock | 2,000 | 3.04% | -4.14% / 2.79% / 10.71% | -6.83% / -2.11% / -0.65% |
| 60 | sticky_inflation | 50.0% | export_revenue_shock | 10,000 | 2.24% | -6.60% / 1.61% / 13.61% | -11.51% / -5.36% / -2.26% |
| 60 | policy_tightening | 10.0% | export_revenue_shock | 2,000 | 7.31% | -6.53% / 6.57% / 23.23% | -11.70% / -4.51% / -1.78% |
| 60 | disinflation | 15.0% | export_revenue_shock | 3,000 | -0.95% | -9.00% / -1.47% / 8.91% | -12.54% / -6.55% / -2.86% |
| 60 | export_revenue_shock | 15.0% | export_revenue_shock | 3,000 | 7.31% | -6.84% / 6.74% / 23.39% | -11.83% / -4.45% / -1.73% |
| 60 | geopolitical_shock | 10.0% | export_revenue_shock | 2,000 | 7.28% | -6.72% / 6.78% / 22.71% | -11.87% / -4.47% / -1.73% |
| 120 | sticky_inflation | 50.0% | export_revenue_shock | 10,000 | 4.52% | -9.31% / 3.29% / 23.45% | -15.27% / -8.04% / -3.62% |
| 120 | policy_tightening | 10.0% | export_revenue_shock | 2,000 | 14.43% | -8.96% / 13.11% / 42.45% | -16.06% / -6.67% / -2.79% |
| 120 | disinflation | 15.0% | export_revenue_shock | 3,000 | -1.36% | -12.53% / -2.74% / 14.62% | -17.07% / -9.95% / -4.51% |
| 120 | export_revenue_shock | 15.0% | export_revenue_shock | 3,000 | 14.51% | -8.95% / 12.98% / 42.97% | -15.89% / -6.65% / -2.70% |
| 120 | geopolitical_shock | 10.0% | export_revenue_shock | 2,000 | 14.38% | -9.17% / 12.84% / 42.45% | -16.48% / -6.84% / -2.69% |
| 240 | sticky_inflation | 50.0% | export_revenue_shock | 10,000 | 8.40% | -12.99% / 6.23% / 38.56% | -21.27% / -11.71% / -5.72% |
| 240 | policy_tightening | 10.0% | export_revenue_shock | 2,000 | 25.51% | -12.63% / 21.47% / 76.64% | -21.98% / -10.23% / -4.61% |
| 240 | disinflation | 15.0% | export_revenue_shock | 3,000 | -1.65% | -17.09% / -4.28% / 23.24% | -23.38% / -14.41% / -7.31% |
| 240 | export_revenue_shock | 15.0% | export_revenue_shock | 3,000 | 25.44% | -12.49% / 21.73% / 77.13% | -22.60% / -10.03% / -4.48% |
| 240 | geopolitical_shock | 10.0% | export_revenue_shock | 2,000 | 25.68% | -12.00% / 22.15% / 75.93% | -22.49% / -10.21% / -4.72% |
| 5 | sticky_inflation | 50.0% | geopolitical_shock | 10,000 | 0.21% | -2.18% / 0.15% / 2.86% | -3.12% / -1.00% / -0.09% |
| 5 | policy_tightening | 10.0% | geopolitical_shock | 2,000 | 1.04% | -2.73% / 1.02% / 4.82% | -3.49% / -0.69% / 0.00% |
| 5 | disinflation | 15.0% | geopolitical_shock | 3,000 | -0.29% | -3.22% / -0.35% / 2.75% | -3.81% / -1.21% / -0.18% |
| 5 | export_revenue_shock | 15.0% | geopolitical_shock | 3,000 | 1.04% | -2.72% / 1.03% / 4.95% | -3.41% / -0.72% / 0.00% |
| 5 | geopolitical_shock | 10.0% | geopolitical_shock | 2,000 | 1.05% | -2.74% / 0.94% / 4.93% | -3.48% / -0.67% / 0.00% |
| 20 | sticky_inflation | 50.0% | geopolitical_shock | 10,000 | 0.87% | -4.33% / 0.48% / 7.22% | -7.31% / -2.85% / -1.05% |
| 20 | policy_tightening | 10.0% | geopolitical_shock | 2,000 | 3.32% | -4.43% / 3.01% / 11.84% | -7.00% / -2.33% / -0.71% |
| 20 | disinflation | 15.0% | geopolitical_shock | 3,000 | -0.62% | -6.47% / -0.75% / 5.69% | -8.40% / -3.55% / -1.24% |
| 20 | export_revenue_shock | 15.0% | geopolitical_shock | 3,000 | 3.36% | -4.37% / 2.92% / 11.99% | -7.09% / -2.33% / -0.74% |
| 20 | geopolitical_shock | 10.0% | geopolitical_shock | 2,000 | 3.31% | -4.49% / 2.94% / 11.73% | -7.29% / -2.32% / -0.73% |
| 60 | sticky_inflation | 50.0% | geopolitical_shock | 10,000 | 2.30% | -7.91% / 1.46% / 15.48% | -12.59% / -5.98% / -2.48% |
| 60 | policy_tightening | 10.0% | geopolitical_shock | 2,000 | 8.01% | -6.86% / 6.93% / 25.71% | -12.68% / -4.93% / -1.93% |
| 60 | disinflation | 15.0% | geopolitical_shock | 3,000 | -1.46% | -10.79% / -2.12% / 10.15% | -14.09% / -7.40% / -3.23% |
| 60 | export_revenue_shock | 15.0% | geopolitical_shock | 3,000 | 8.01% | -7.29% / 7.11% / 25.85% | -12.38% / -4.88% / -1.97% |
| 60 | geopolitical_shock | 10.0% | geopolitical_shock | 2,000 | 7.98% | -7.04% / 7.13% / 24.88% | -12.59% / -4.88% / -1.90% |
| 120 | sticky_inflation | 50.0% | geopolitical_shock | 10,000 | 4.64% | -11.22% / 3.00% / 26.83% | -16.92% / -8.99% / -4.03% |
| 120 | policy_tightening | 10.0% | geopolitical_shock | 2,000 | 15.86% | -9.22% / 13.79% / 47.86% | -16.94% / -7.18% / -3.11% |
| 120 | disinflation | 15.0% | geopolitical_shock | 3,000 | -2.30% | -15.27% / -3.94% / 15.95% | -19.30% / -11.35% / -5.09% |
| 120 | export_revenue_shock | 15.0% | geopolitical_shock | 3,000 | 15.89% | -9.19% / 13.86% / 47.70% | -16.69% / -7.19% / -3.02% |
| 120 | geopolitical_shock | 10.0% | geopolitical_shock | 2,000 | 15.78% | -9.20% / 13.75% / 46.98% | -17.17% / -7.40% / -2.99% |
| 240 | sticky_inflation | 50.0% | geopolitical_shock | 10,000 | 8.66% | -15.90% / 5.85% / 44.10% | -23.64% / -13.05% / -6.29% |
| 240 | policy_tightening | 10.0% | geopolitical_shock | 2,000 | 28.05% | -12.91% / 23.30% / 86.39% | -23.48% / -11.00% / -4.99% |
| 240 | disinflation | 15.0% | geopolitical_shock | 3,000 | -3.13% | -20.71% / -6.39% / 25.33% | -26.53% / -16.58% / -8.09% |
| 240 | export_revenue_shock | 15.0% | geopolitical_shock | 3,000 | 27.95% | -12.36% / 23.04% / 86.66% | -23.63% / -10.72% / -4.84% |
| 240 | geopolitical_shock | 10.0% | geopolitical_shock | 2,000 | 28.21% | -12.56% / 23.14% / 85.44% | -23.70% / -10.92% / -5.10% |
| 5 | sticky_inflation | 50.0% | baseline_25 | 10,000 | 0.18% | -1.53% / 0.11% / 2.06% | -2.32% / -0.61% / -0.01% |
| 5 | policy_tightening | 10.0% | baseline_25 | 2,000 | 0.26% | -1.94% / 0.20% / 2.65% | -2.66% / -0.58% / 0.00% |
| 5 | disinflation | 15.0% | baseline_25 | 3,000 | 0.16% | -1.80% / 0.08% / 2.15% | -2.54% / -0.61% / 0.00% |
| 5 | export_revenue_shock | 15.0% | baseline_25 | 3,000 | 0.26% | -1.87% / 0.19% / 2.64% | -2.57% / -0.63% / 0.00% |
| 5 | geopolitical_shock | 10.0% | baseline_25 | 2,000 | 0.27% | -1.98% / 0.23% / 2.78% | -2.62% / -0.62% / 0.00% |
| 20 | sticky_inflation | 50.0% | baseline_25 | 10,000 | 0.81% | -3.56% / 0.74% / 5.38% | -5.41% / -1.84% / -0.58% |
| 20 | policy_tightening | 10.0% | baseline_25 | 2,000 | 0.76% | -4.22% / 0.74% / 5.90% | -5.92% / -1.93% / -0.54% |
| 20 | disinflation | 15.0% | baseline_25 | 3,000 | 0.68% | -3.48% / 0.66% / 4.95% | -5.35% / -1.87% / -0.58% |
| 20 | export_revenue_shock | 15.0% | baseline_25 | 3,000 | 0.78% | -4.12% / 0.68% / 5.82% | -5.71% / -1.96% / -0.56% |
| 20 | geopolitical_shock | 10.0% | baseline_25 | 2,000 | 0.76% | -4.49% / 0.72% / 5.87% | -6.09% / -1.93% / -0.58% |
| 60 | sticky_inflation | 50.0% | baseline_25 | 10,000 | 2.37% | -5.82% / 2.21% / 11.41% | -8.90% / -3.96% / -1.46% |
| 60 | policy_tightening | 10.0% | baseline_25 | 2,000 | 1.58% | -7.47% / 1.27% / 11.22% | -10.35% / -4.28% / -1.53% |
| 60 | disinflation | 15.0% | baseline_25 | 3,000 | 2.08% | -5.54% / 1.94% / 10.18% | -8.86% / -3.96% / -1.50% |
| 60 | export_revenue_shock | 15.0% | baseline_25 | 3,000 | 1.61% | -7.81% / 1.36% / 11.71% | -10.28% / -4.28% / -1.50% |
| 60 | geopolitical_shock | 10.0% | baseline_25 | 2,000 | 1.59% | -8.00% / 1.41% / 11.95% | -10.53% / -4.25% / -1.57% |
| 120 | sticky_inflation | 50.0% | baseline_25 | 10,000 | 4.63% | -8.03% / 4.23% / 18.85% | -12.37% / -5.87% / -2.44% |
| 120 | policy_tightening | 10.0% | baseline_25 | 2,000 | 3.24% | -10.89% / 2.59% / 19.03% | -14.52% / -6.44% / -2.60% |
| 120 | disinflation | 15.0% | baseline_25 | 3,000 | 4.72% | -7.66% / 4.43% / 18.17% | -11.95% / -5.65% / -2.40% |
| 120 | export_revenue_shock | 15.0% | baseline_25 | 3,000 | 3.35% | -11.00% / 2.68% / 19.19% | -14.55% / -6.38% / -2.51% |
| 120 | geopolitical_shock | 10.0% | baseline_25 | 2,000 | 3.26% | -11.11% / 2.58% / 20.16% | -14.85% / -6.50% / -2.50% |
| 240 | sticky_inflation | 50.0% | baseline_25 | 10,000 | 8.38% | -10.60% / 7.71% / 30.31% | -17.17% / -8.32% / -4.02% |
| 240 | policy_tightening | 10.0% | baseline_25 | 2,000 | 6.23% | -14.75% / 4.37% / 31.80% | -20.11% / -9.38% / -4.07% |
| 240 | disinflation | 15.0% | baseline_25 | 3,000 | 8.70% | -9.47% / 7.63% / 29.29% | -16.24% / -7.93% / -3.89% |
| 240 | export_revenue_shock | 15.0% | baseline_25 | 3,000 | 6.23% | -14.57% / 4.82% / 30.46% | -19.79% / -9.31% / -4.31% |
| 240 | geopolitical_shock | 10.0% | baseline_25 | 2,000 | 6.45% | -14.85% / 4.75% / 30.60% | -20.17% / -9.31% / -4.07% |

## Generated asset distributions
Cumulative returns across generated paths: EV and q05/q50/q95.

| Horizon | Instrument | EV | q05 | q50 | q95 |
|---:|---|---:|---:|---:|---:|
| 5 | mcftr (scenario-bridged) | -0.12% | -4.88% | -0.28% | 5.17% |
| 5 | rgb_itr (scenario-bridged) | -0.04% | -1.49% | -0.02% | 1.51% |
| 5 | cny_rub (scenario-bridged) | 0.52% | -2.15% | 0.30% | 4.00% |
| 5 | gold_rub (scenario-bridged) | 0.43% | -3.92% | 0.14% | 5.13% |
| 5 | imoex (historical bootstrap only) | 0.13% | -4.74% | 0.32% | 4.79% |
| 5 | rgbi (historical bootstrap only) | -0.02% | -1.57% | -0.02% | 1.67% |
| 20 | mcftr (scenario-bridged) | -0.21% | -11.31% | -0.93% | 14.23% |
| 20 | rgb_itr (scenario-bridged) | 0.00% | -3.04% | -0.05% | 3.62% |
| 20 | cny_rub (scenario-bridged) | 1.77% | -3.95% | 1.15% | 10.72% |
| 20 | gold_rub (scenario-bridged) | 1.57% | -7.69% | 0.80% | 12.75% |
| 20 | imoex (historical bootstrap only) | 0.39% | -10.29% | 0.67% | 10.56% |
| 20 | rgbi (historical bootstrap only) | -0.13% | -3.52% | -0.11% | 3.53% |
| 60 | mcftr (scenario-bridged) | 0.35% | -22.70% | -1.82% | 31.05% |
| 60 | rgb_itr (scenario-bridged) | 0.15% | -6.52% | -0.09% | 7.65% |
| 60 | cny_rub (scenario-bridged) | 4.30% | -6.82% | 2.72% | 23.11% |
| 60 | gold_rub (scenario-bridged) | 4.00% | -13.18% | 2.46% | 28.40% |
| 60 | imoex (historical bootstrap only) | 0.98% | -18.63% | 1.10% | 19.86% |
| 60 | rgbi (historical bootstrap only) | -0.40% | -7.31% | -0.35% | 6.71% |
| 120 | mcftr (scenario-bridged) | 1.68% | -32.40% | -3.57% | 53.52% |
| 120 | rgb_itr (scenario-bridged) | 0.64% | -10.85% | 0.39% | 13.29% |
| 120 | cny_rub (scenario-bridged) | 8.85% | -10.70% | 5.56% | 44.87% |
| 120 | gold_rub (scenario-bridged) | 8.08% | -18.91% | 5.32% | 49.18% |
| 120 | imoex (historical bootstrap only) | 1.97% | -24.89% | 1.59% | 30.47% |
| 120 | rgbi (historical bootstrap only) | -0.73% | -11.31% | -0.63% | 9.23% |
| 240 | mcftr (scenario-bridged) | 5.22% | -41.83% | -4.97% | 88.31% |
| 240 | rgb_itr (scenario-bridged) | 1.44% | -17.06% | 1.21% | 21.15% |
| 240 | cny_rub (scenario-bridged) | 16.16% | -15.76% | 9.99% | 80.02% |
| 240 | gold_rub (scenario-bridged) | 15.14% | -26.07% | 9.50% | 82.21% |
| 240 | imoex (historical bootstrap only) | 3.79% | -34.38% | 2.19% | 47.52% |
| 240 | rgbi (historical bootstrap only) | -1.39% | -16.41% | -1.36% | 13.13% |

## Scenario-conditioned instrument distributions
Per-instrument generated cumulative-return distributions conditional on each scenario. Only series with explicit scenario quantile targets appear here; IMOEX and RGBI are historical diagnostics only.

| Horizon | Scenario | Prob. | Instrument | Paths | EV | q05 | q25 | q50 | q75 | q95 |
|---:|---|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 5 | sticky_inflation | 50.0% | cny_rub | 10,000 | 0.15% | -1.98% | -0.80% | 0.10% | 1.01% | 2.53% |
| 5 | sticky_inflation | 50.0% | gold_rub | 10,000 | 0.30% | -3.92% | -1.49% | 0.00% | 2.02% | 5.13% |
| 5 | sticky_inflation | 50.0% | mcftr | 10,000 | 0.17% | -4.88% | -1.98% | -0.00% | 2.02% | 6.18% |
| 5 | sticky_inflation | 50.0% | rgb_itr | 10,000 | 0.05% | -1.49% | -0.50% | 0.10% | 0.60% | 1.51% |
| 20 | sticky_inflation | 50.0% | cny_rub | 10,000 | 0.67% | -3.92% | -1.49% | 0.50% | 2.53% | 6.18% |
| 20 | sticky_inflation | 50.0% | gold_rub | 10,000 | 1.13% | -7.69% | -2.96% | 0.00% | 5.13% | 12.75% |
| 20 | sticky_inflation | 50.0% | mcftr | 10,000 | 0.92% | -11.31% | -5.82% | -0.30% | 7.25% | 16.18% |
| 20 | sticky_inflation | 50.0% | rgb_itr | 10,000 | 0.44% | -2.96% | -1.00% | 0.40% | 1.82% | 4.08% |
| 60 | sticky_inflation | 50.0% | cny_rub | 10,000 | 1.64% | -6.76% | -2.96% | 1.51% | 5.13% | 12.75% |
| 60 | sticky_inflation | 50.0% | gold_rub | 10,000 | 3.16% | -13.93% | -5.82% | 1.01% | 10.52% | 28.40% |
| 60 | sticky_inflation | 50.0% | mcftr | 10,000 | 3.45% | -19.75% | -9.52% | 0.50% | 15.03% | 34.98% |
| 60 | sticky_inflation | 50.0% | rgb_itr | 10,000 | 1.30% | -4.88% | -1.98% | 1.31% | 4.08% | 8.33% |
| 120 | sticky_inflation | 50.0% | cny_rub | 10,000 | 3.60% | -9.52% | -4.88% | 3.56% | 9.42% | 22.14% |
| 120 | sticky_inflation | 50.0% | gold_rub | 10,000 | 6.18% | -19.75% | -8.61% | 2.02% | 17.35% | 49.18% |
| 120 | sticky_inflation | 50.0% | mcftr | 10,000 | 6.80% | -27.38% | -13.93% | 2.02% | 24.61% | 56.83% |
| 120 | sticky_inflation | 50.0% | rgb_itr | 10,000 | 2.72% | -6.76% | -2.96% | 2.84% | 7.25% | 13.88% |
| 240 | sticky_inflation | 50.0% | cny_rub | 10,000 | 6.95% | -13.93% | -6.76% | 7.25% | 16.18% | 37.71% |
| 240 | sticky_inflation | 50.0% | gold_rub | 10,000 | 11.55% | -27.38% | -12.19% | 4.08% | 27.12% | 82.20% |
| 240 | sticky_inflation | 50.0% | mcftr | 10,000 | 12.46% | -36.24% | -19.75% | 5.13% | 37.71% | 91.55% |
| 240 | sticky_inflation | 50.0% | rgb_itr | 10,000 | 4.95% | -9.52% | -3.92% | 5.65% | 11.63% | 22.14% |
| 5 | policy_tightening | 10.0% | cny_rub | 2,000 | 1.41% | -2.96% | -0.50% | 1.51% | 3.05% | 6.18% |
| 5 | policy_tightening | 10.0% | gold_rub | 2,000 | 0.96% | -4.87% | -1.00% | 0.50% | 3.05% | 7.25% |
| 5 | policy_tightening | 10.0% | mcftr | 2,000 | -1.04% | -6.76% | -2.96% | -1.49% | 1.00% | 5.12% |
| 5 | policy_tightening | 10.0% | rgb_itr | 2,000 | -0.28% | -1.98% | -0.80% | -0.30% | 0.20% | 1.51% |
| 20 | policy_tightening | 10.0% | cny_rub | 2,000 | 4.44% | -5.82% | 1.00% | 4.08% | 8.33% | 15.03% |
| 20 | policy_tightening | 10.0% | gold_rub | 2,000 | 3.18% | -7.69% | -0.00% | 1.52% | 7.25% | 16.18% |
| 20 | policy_tightening | 10.0% | mcftr | 2,000 | -3.32% | -16.47% | -8.61% | -3.92% | 2.02% | 10.51% |
| 20 | policy_tightening | 10.0% | rgb_itr | 2,000 | -1.04% | -4.88% | -1.98% | -1.19% | 0.00% | 3.04% |
| 60 | policy_tightening | 10.0% | cny_rub | 2,000 | 10.96% | -9.52% | 4.08% | 10.52% | 18.53% | 32.30% |
| 60 | policy_tightening | 10.0% | gold_rub | 2,000 | 7.60% | -13.05% | 1.00% | 4.08% | 15.03% | 34.97% |
| 60 | policy_tightening | 10.0% | mcftr | 2,000 | -8.15% | -29.53% | -18.12% | -9.52% | 0.00% | 19.72% |
| 60 | policy_tightening | 10.0% | rgb_itr | 2,000 | -2.59% | -9.51% | -4.88% | -2.96% | -0.99% | 6.18% |
| 120 | policy_tightening | 10.0% | cny_rub | 2,000 | 21.90% | -13.92% | 9.42% | 20.93% | 34.99% | 61.60% |
| 120 | policy_tightening | 10.0% | gold_rub | 2,000 | 15.25% | -18.13% | 4.08% | 8.35% | 25.86% | 64.85% |
| 120 | policy_tightening | 10.0% | mcftr | 2,000 | -14.34% | -39.34% | -28.11% | -18.13% | -4.88% | 28.40% |
| 120 | policy_tightening | 10.0% | rgb_itr | 2,000 | -4.57% | -14.78% | -8.61% | -5.82% | -1.98% | 10.51% |
| 240 | policy_tightening | 10.0% | cny_rub | 2,000 | 39.09% | -18.13% | 16.18% | 34.99% | 61.61% | 111.68% |
| 240 | policy_tightening | 10.0% | gold_rub | 2,000 | 27.77% | -24.40% | 8.32% | 12.75% | 43.33% | 122.55% |
| 240 | policy_tightening | 10.0% | mcftr | 2,000 | -20.48% | -47.80% | -38.12% | -27.38% | -11.30% | 41.90% |
| 240 | policy_tightening | 10.0% | rgb_itr | 2,000 | -7.42% | -22.12% | -13.93% | -9.52% | -3.92% | 17.35% |
| 5 | disinflation | 15.0% | cny_rub | 3,000 | -0.31% | -2.96% | -1.49% | -0.30% | 0.50% | 3.04% |
| 5 | disinflation | 15.0% | gold_rub | 3,000 | -0.40% | -5.82% | -1.98% | -0.50% | 1.01% | 5.13% |
| 5 | disinflation | 15.0% | mcftr | 3,000 | 1.06% | -4.88% | -1.00% | 1.01% | 3.05% | 7.25% |
| 5 | disinflation | 15.0% | rgb_itr | 3,000 | 0.26% | -1.49% | -0.20% | 0.20% | 0.80% | 2.02% |
| 20 | disinflation | 15.0% | cny_rub | 3,000 | -0.84% | -5.82% | -2.96% | -1.00% | 1.01% | 5.12% |
| 20 | disinflation | 15.0% | gold_rub | 3,000 | -0.78% | -11.31% | -4.88% | -1.00% | 3.05% | 10.52% |
| 20 | disinflation | 15.0% | mcftr | 3,000 | 3.35% | -9.52% | -1.98% | 3.05% | 8.33% | 17.35% |
| 20 | disinflation | 15.0% | rgb_itr | 3,000 | 0.98% | -2.96% | -0.00% | 0.80% | 2.02% | 5.13% |
| 60 | disinflation | 15.0% | cny_rub | 3,000 | -2.30% | -9.52% | -5.82% | -2.96% | 0.00% | 8.33% |
| 60 | disinflation | 15.0% | gold_rub | 3,000 | -1.60% | -18.13% | -9.52% | -2.96% | 5.13% | 19.72% |
| 60 | disinflation | 15.0% | mcftr | 3,000 | 9.70% | -16.47% | -0.00% | 8.33% | 19.72% | 37.71% |
| 60 | disinflation | 15.0% | rgb_itr | 3,000 | 2.83% | -4.88% | 1.00% | 2.53% | 5.13% | 10.52% |
| 120 | disinflation | 15.0% | cny_rub | 3,000 | -4.28% | -13.93% | -9.52% | -5.82% | -0.99% | 12.75% |
| 120 | disinflation | 15.0% | gold_rub | 3,000 | -2.08% | -24.42% | -14.78% | -5.82% | 8.33% | 32.30% |
| 120 | disinflation | 15.0% | mcftr | 3,000 | 21.46% | -22.12% | 4.08% | 19.72% | 37.71% | 73.32% |
| 120 | disinflation | 15.0% | rgb_itr | 3,000 | 5.92% | -6.76% | 3.04% | 5.13% | 9.42% | 18.53% |
| 240 | disinflation | 15.0% | cny_rub | 3,000 | -6.79% | -19.75% | -14.79% | -9.52% | -2.95% | 19.72% |
| 240 | disinflation | 15.0% | gold_rub | 3,000 | -2.16% | -31.61% | -21.34% | -9.51% | 12.75% | 52.19% |
| 240 | disinflation | 15.0% | mcftr | 3,000 | 40.31% | -29.52% | 10.51% | 34.99% | 64.88% | 133.96% |
| 240 | disinflation | 15.0% | rgb_itr | 3,000 | 10.34% | -9.51% | 6.18% | 9.42% | 16.18% | 28.40% |
| 5 | export_revenue_shock | 15.0% | cny_rub | 3,000 | 1.41% | -2.95% | -0.50% | 1.51% | 3.05% | 6.18% |
| 5 | export_revenue_shock | 15.0% | gold_rub | 3,000 | 0.96% | -4.88% | -1.00% | 0.50% | 3.04% | 7.25% |
| 5 | export_revenue_shock | 15.0% | mcftr | 3,000 | -1.04% | -6.76% | -2.96% | -1.49% | 1.00% | 5.13% |
| 5 | export_revenue_shock | 15.0% | rgb_itr | 3,000 | -0.29% | -1.98% | -0.80% | -0.30% | 0.20% | 1.51% |
| 20 | export_revenue_shock | 15.0% | cny_rub | 3,000 | 4.44% | -5.82% | 1.00% | 4.08% | 8.33% | 15.03% |
| 20 | export_revenue_shock | 15.0% | gold_rub | 3,000 | 3.28% | -7.69% | -0.00% | 1.51% | 7.25% | 16.18% |
| 20 | export_revenue_shock | 15.0% | mcftr | 3,000 | -3.39% | -16.47% | -8.61% | -3.92% | 2.02% | 10.52% |
| 20 | export_revenue_shock | 15.0% | rgb_itr | 3,000 | -1.03% | -4.88% | -1.98% | -1.19% | 0.00% | 3.04% |
| 60 | export_revenue_shock | 15.0% | cny_rub | 3,000 | 10.96% | -9.52% | 4.08% | 10.52% | 18.53% | 32.31% |
| 60 | export_revenue_shock | 15.0% | gold_rub | 3,000 | 7.60% | -13.06% | 1.00% | 4.08% | 15.03% | 34.99% |
| 60 | export_revenue_shock | 15.0% | mcftr | 3,000 | -8.07% | -29.53% | -18.13% | -9.52% | 0.00% | 19.71% |
| 60 | export_revenue_shock | 15.0% | rgb_itr | 3,000 | -2.66% | -9.52% | -4.88% | -2.96% | -0.99% | 6.18% |
| 120 | export_revenue_shock | 15.0% | cny_rub | 3,000 | 22.11% | -13.93% | 9.42% | 20.93% | 34.99% | 61.59% |
| 120 | export_revenue_shock | 15.0% | gold_rub | 3,000 | 15.12% | -18.11% | 4.08% | 8.33% | 25.86% | 64.87% |
| 120 | export_revenue_shock | 15.0% | mcftr | 3,000 | -13.99% | -39.34% | -28.11% | -18.13% | -4.88% | 28.40% |
| 120 | export_revenue_shock | 15.0% | rgb_itr | 3,000 | -4.63% | -14.78% | -8.61% | -5.82% | -1.98% | 10.52% |
| 240 | export_revenue_shock | 15.0% | cny_rub | 3,000 | 39.05% | -18.12% | 16.18% | 34.99% | 61.61% | 111.69% |
| 240 | export_revenue_shock | 15.0% | gold_rub | 3,000 | 27.52% | -24.42% | 8.33% | 12.76% | 43.34% | 122.55% |
| 240 | export_revenue_shock | 15.0% | mcftr | 3,000 | -20.18% | -47.79% | -38.12% | -27.38% | -11.31% | 41.90% |
| 240 | export_revenue_shock | 15.0% | rgb_itr | 3,000 | -7.40% | -22.12% | -13.93% | -9.52% | -3.92% | 17.35% |
| 5 | geopolitical_shock | 10.0% | cny_rub | 2,000 | 1.39% | -2.95% | -0.50% | 1.51% | 3.05% | 6.18% |
| 5 | geopolitical_shock | 10.0% | gold_rub | 2,000 | 1.00% | -4.88% | -1.00% | 0.50% | 3.05% | 7.25% |
| 5 | geopolitical_shock | 10.0% | mcftr | 2,000 | -1.02% | -6.76% | -2.96% | -1.49% | 1.01% | 5.12% |
| 5 | geopolitical_shock | 10.0% | rgb_itr | 2,000 | -0.29% | -1.98% | -0.80% | -0.30% | 0.20% | 1.51% |
| 20 | geopolitical_shock | 10.0% | cny_rub | 2,000 | 4.48% | -5.82% | 1.00% | 4.08% | 8.33% | 15.03% |
| 20 | geopolitical_shock | 10.0% | gold_rub | 2,000 | 3.13% | -7.69% | -0.00% | 1.52% | 7.25% | 16.18% |
| 20 | geopolitical_shock | 10.0% | mcftr | 2,000 | -3.31% | -16.47% | -8.61% | -3.92% | 2.02% | 10.51% |
| 20 | geopolitical_shock | 10.0% | rgb_itr | 2,000 | -1.07% | -4.88% | -1.98% | -1.19% | 0.00% | 3.04% |
| 60 | geopolitical_shock | 10.0% | cny_rub | 2,000 | 10.89% | -9.52% | 4.08% | 10.52% | 18.53% | 32.31% |
| 60 | geopolitical_shock | 10.0% | gold_rub | 2,000 | 7.62% | -13.06% | 1.00% | 4.08% | 15.03% | 34.98% |
| 60 | geopolitical_shock | 10.0% | mcftr | 2,000 | -8.10% | -29.53% | -18.13% | -9.52% | 0.00% | 19.71% |
| 60 | geopolitical_shock | 10.0% | rgb_itr | 2,000 | -2.62% | -9.52% | -4.88% | -2.96% | -0.99% | 6.18% |
| 120 | geopolitical_shock | 10.0% | cny_rub | 2,000 | 21.89% | -13.93% | 9.42% | 20.93% | 34.99% | 61.60% |
| 120 | geopolitical_shock | 10.0% | gold_rub | 2,000 | 15.13% | -18.11% | 4.07% | 8.33% | 25.86% | 64.87% |
| 120 | geopolitical_shock | 10.0% | mcftr | 2,000 | -14.13% | -39.34% | -28.11% | -18.13% | -4.88% | 28.40% |
| 120 | geopolitical_shock | 10.0% | rgb_itr | 2,000 | -4.58% | -14.79% | -8.61% | -5.82% | -1.98% | 10.51% |
| 240 | geopolitical_shock | 10.0% | cny_rub | 2,000 | 39.33% | -18.12% | 16.18% | 34.99% | 61.61% | 111.67% |
| 240 | geopolitical_shock | 10.0% | gold_rub | 2,000 | 27.87% | -24.42% | 8.33% | 12.76% | 43.34% | 122.55% |
| 240 | geopolitical_shock | 10.0% | mcftr | 2,000 | -19.86% | -47.79% | -38.12% | -27.38% | -11.31% | 41.89% |
| 240 | geopolitical_shock | 10.0% | rgb_itr | 2,000 | -7.32% | -22.12% | -13.93% | -9.52% | -3.92% | 17.34% |

## Historical instrument diagnostics
Rolling historical cumulative-return distributions on the genuine six-series aligned panel. These are empirical backward-looking windows, not forecasts. Annualized volatility is full-sample daily volatility.

| Horizon | Instrument | Windows | EV | q05 | q25 | q50 | q75 | q95 | Ann. vol |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 5 | mcftr | 2462 | 0.22% | -4.63% | -1.33% | 0.40% | 1.97% | 4.84% | 25.62% |
| 20 | mcftr | 2447 | 0.86% | -9.57% | -2.20% | 1.42% | 4.68% | 10.02% | 25.62% |
| 60 | mcftr | 2407 | 2.71% | -16.29% | -3.62% | 4.66% | 9.71% | 19.02% | 25.62% |
| 120 | mcftr | 2347 | 5.70% | -27.52% | -3.19% | 7.75% | 16.53% | 30.05% | 25.62% |
| 240 | mcftr | 2227 | 12.86% | -37.44% | -2.07% | 13.40% | 28.99% | 54.51% | 25.62% |
| 5 | rgb_itr | 2462 | 0.14% | -1.39% | -0.29% | 0.14% | 0.58% | 1.77% | 7.92% |
| 20 | rgb_itr | 2447 | 0.56% | -3.21% | -0.63% | 0.56% | 1.64% | 4.55% | 7.92% |
| 60 | rgb_itr | 2407 | 1.67% | -4.79% | -1.28% | 1.63% | 4.04% | 9.53% | 7.92% |
| 120 | rgb_itr | 2347 | 3.33% | -7.23% | -1.11% | 3.02% | 7.84% | 13.78% | 7.92% |
| 240 | rgb_itr | 2227 | 6.77% | -8.12% | -0.13% | 4.77% | 14.47% | 24.53% | 7.92% |
| 5 | cny_rub | 2462 | 0.09% | -3.18% | -1.05% | 0.01% | 1.14% | 3.55% | 18.74% |
| 20 | cny_rub | 2447 | 0.37% | -6.45% | -2.00% | 0.09% | 2.60% | 7.78% | 18.74% |
| 60 | cny_rub | 2407 | 1.27% | -12.39% | -3.03% | 0.31% | 5.70% | 17.23% | 18.74% |
| 120 | cny_rub | 2347 | 2.64% | -20.60% | -3.20% | 1.83% | 10.27% | 22.31% | 18.74% |
| 240 | cny_rub | 2227 | 4.58% | -22.61% | -6.71% | 4.84% | 12.10% | 36.50% | 18.74% |
| 5 | gold_rub | 2462 | 0.32% | -4.38% | -1.34% | 0.33% | 1.87% | 4.86% | 21.49% |
| 20 | gold_rub | 2447 | 1.36% | -7.62% | -2.21% | 1.08% | 4.52% | 12.48% | 21.49% |
| 60 | gold_rub | 2407 | 4.49% | -13.78% | -2.49% | 3.18% | 11.53% | 25.06% | 21.49% |
| 120 | gold_rub | 2347 | 9.48% | -16.20% | -0.43% | 6.87% | 18.65% | 38.41% | 21.49% |
| 240 | gold_rub | 2227 | 20.53% | -18.69% | 5.02% | 18.23% | 36.19% | 61.95% | 21.49% |
| 5 | imoex | 2462 | 0.07% | -4.78% | -1.51% | 0.26% | 1.83% | 4.73% | 25.55% |
| 20 | imoex | 2447 | 0.25% | -10.11% | -2.91% | 0.95% | 4.12% | 9.17% | 25.55% |
| 60 | imoex | 2407 | 0.87% | -18.11% | -5.30% | 2.53% | 7.83% | 17.19% | 25.55% |
| 120 | imoex | 2347 | 1.93% | -29.27% | -7.25% | 3.92% | 12.69% | 24.84% | 25.55% |
| 240 | imoex | 2227 | 5.08% | -41.86% | -9.61% | 6.49% | 20.89% | 43.77% | 25.55% |
| 5 | rgbi | 2462 | -0.03% | -1.62% | -0.46% | -0.03% | 0.42% | 1.62% | 8.11% |
| 20 | rgbi | 2447 | -0.12% | -3.97% | -1.31% | -0.08% | 0.97% | 3.88% | 8.11% |
| 60 | rgbi | 2407 | -0.38% | -6.83% | -3.47% | -0.23% | 2.01% | 7.21% | 8.11% |
| 120 | rgbi | 2347 | -0.78% | -11.26% | -5.13% | -1.00% | 3.59% | 8.83% | 8.11% |
| 240 | rgbi | 2227 | -1.49% | -15.63% | -7.29% | -3.65% | 5.98% | 13.16% | 8.11% |

## Joint dependence
All pairwise correlations of cumulative generated returns. Pearson is sensitive to extreme values; Spearman summarizes rank dependence.

| Horizon | Pair | Pearson | Spearman |
|---:|---|---:|---:|
| 5 | mcftr / rgb_itr | 0.420 | 0.389 |
| 5 | mcftr / cny_rub | -0.180 | -0.165 |
| 5 | mcftr / gold_rub | -0.099 | -0.094 |
| 5 | mcftr / imoex | 0.856 | 0.956 |
| 5 | mcftr / rgbi | 0.357 | 0.339 |
| 5 | rgb_itr / cny_rub | -0.284 | -0.284 |
| 5 | rgb_itr / gold_rub | -0.197 | -0.199 |
| 5 | rgb_itr / imoex | 0.395 | 0.337 |
| 5 | rgb_itr / rgbi | 0.786 | 0.957 |
| 5 | cny_rub / gold_rub | 0.599 | 0.591 |
| 5 | cny_rub / imoex | -0.132 | -0.094 |
| 5 | cny_rub / rgbi | -0.205 | -0.212 |
| 5 | gold_rub / imoex | -0.087 | -0.068 |
| 5 | gold_rub / rgbi | -0.154 | -0.168 |
| 5 | imoex / rgbi | 0.579 | 0.348 |
| 20 | mcftr / rgb_itr | 0.516 | 0.492 |
| 20 | mcftr / cny_rub | -0.258 | -0.236 |
| 20 | mcftr / gold_rub | -0.155 | -0.141 |
| 20 | mcftr / imoex | 0.878 | 0.939 |
| 20 | mcftr / rgbi | 0.437 | 0.413 |
| 20 | rgb_itr / cny_rub | -0.365 | -0.350 |
| 20 | rgb_itr / gold_rub | -0.223 | -0.214 |
| 20 | rgb_itr / imoex | 0.439 | 0.391 |
| 20 | rgb_itr / rgbi | 0.822 | 0.905 |
| 20 | cny_rub / gold_rub | 0.621 | 0.625 |
| 20 | cny_rub / imoex | -0.161 | -0.117 |
| 20 | cny_rub / rgbi | -0.232 | -0.199 |
| 20 | gold_rub / imoex | -0.127 | -0.085 |
| 20 | gold_rub / rgbi | -0.183 | -0.146 |
| 20 | imoex / rgbi | 0.593 | 0.432 |
| 60 | mcftr / rgb_itr | 0.606 | 0.600 |
| 60 | mcftr / cny_rub | -0.355 | -0.342 |
| 60 | mcftr / gold_rub | -0.195 | -0.186 |
| 60 | mcftr / imoex | 0.864 | 0.893 |
| 60 | mcftr / rgbi | 0.481 | 0.461 |
| 60 | rgb_itr / cny_rub | -0.458 | -0.442 |
| 60 | rgb_itr / gold_rub | -0.262 | -0.253 |
| 60 | rgb_itr / imoex | 0.466 | 0.432 |
| 60 | rgb_itr / rgbi | 0.820 | 0.854 |
| 60 | cny_rub / gold_rub | 0.626 | 0.635 |
| 60 | cny_rub / imoex | -0.179 | -0.146 |
| 60 | cny_rub / rgbi | -0.246 | -0.218 |
| 60 | gold_rub / imoex | -0.132 | -0.097 |
| 60 | gold_rub / rgbi | -0.194 | -0.154 |
| 60 | imoex / rgbi | 0.606 | 0.504 |
| 120 | mcftr / rgb_itr | 0.644 | 0.655 |
| 120 | mcftr / cny_rub | -0.410 | -0.417 |
| 120 | mcftr / gold_rub | -0.229 | -0.230 |
| 120 | mcftr / imoex | 0.825 | 0.843 |
| 120 | mcftr / rgbi | 0.464 | 0.461 |
| 120 | rgb_itr / cny_rub | -0.505 | -0.497 |
| 120 | rgb_itr / gold_rub | -0.292 | -0.289 |
| 120 | rgb_itr / imoex | 0.454 | 0.430 |
| 120 | rgb_itr / rgbi | 0.795 | 0.813 |
| 120 | cny_rub / gold_rub | 0.633 | 0.650 |
| 120 | cny_rub / imoex | -0.176 | -0.156 |
| 120 | cny_rub / rgbi | -0.242 | -0.226 |
| 120 | gold_rub / imoex | -0.126 | -0.099 |
| 120 | gold_rub / rgbi | -0.189 | -0.157 |
| 120 | imoex / rgbi | 0.596 | 0.532 |
| 240 | mcftr / rgb_itr | 0.661 | 0.692 |
| 240 | mcftr / cny_rub | -0.429 | -0.466 |
| 240 | mcftr / gold_rub | -0.252 | -0.267 |
| 240 | mcftr / imoex | 0.800 | 0.817 |
| 240 | mcftr / rgbi | 0.455 | 0.470 |
| 240 | rgb_itr / cny_rub | -0.537 | -0.529 |
| 240 | rgb_itr / gold_rub | -0.311 | -0.308 |
| 240 | rgb_itr / imoex | 0.457 | 0.442 |
| 240 | rgb_itr / rgbi | 0.785 | 0.786 |
| 240 | cny_rub / gold_rub | 0.645 | 0.662 |
| 240 | cny_rub / imoex | -0.187 | -0.180 |
| 240 | cny_rub / rgbi | -0.253 | -0.243 |
| 240 | gold_rub / imoex | -0.135 | -0.123 |
| 240 | gold_rub / rgbi | -0.190 | -0.170 |
| 240 | imoex / rgbi | 0.591 | 0.561 |

## Scenario mixture

| Scenario | Probability | Generated paths |
|---|---:|---:|
| sticky_inflation | 50.00% | 10,000 |
| policy_tightening | 10.00% | 2,000 |
| disinflation | 15.00% | 3,000 |
| export_revenue_shock | 15.00% | 3,000 |
| geopolitical_shock | 10.00% | 2,000 |

## Support and limitations

- Joint historical support: 2467 aligned observations; last common date 2026-12-28 (0 calendar days before as_of 2026-12-28).
- Scenario-conditioned multivariate moving-block bootstrap with marginal quantile bridge is an engineering baseline, not a validated model of future dynamics.
- Quantile bridge uses scenario-wide source knots and clips observations outside source q05/q95 to target q05/q95; this avoids unbounded linear tail extrapolation but creates winsorized tail mass. See bridge diagnostics in run_log.json.
- The same historical rank dependence is still used in every scenario; this is not scenario-specific dependence estimation and may contradict regime-dependent empirical correlations.
- Portfolio quantiles and drawdowns are calculated pathwise from the generated joint paths under the interim daily-rebalanced accounting convention.
- Scenario-conditioned statistics describe the generated conditional ensembles; they do not establish that scenario probabilities or conditional distributions are calibrated.
- Input limitation: EDA is descriptive context, not a forecast or trading signal; its historical percentiles are not forward probabilities.
- Input limitation: MCFTR latest observation is 2026-12-25 while RGBITR, CNY/RUB and RUB gold are current through 2026-12-28; the generator uses only the genuine inner intersection of observed dates, with no interpolation or forward fill.
- Input limitation: No signed momentum effect is used as a scenario premise; prior multiple-testing evidence did not establish a robust signed momentum result, and Stage 4 Pass A remains unresolved.
- Input limitation: All scenario-conditioned marginal quantiles are explicit expert assumptions for this run and require later forecast calibration against realized outcomes.
- Input limitation: The generator uses a scenario-conditioned multivariate moving-block bootstrap with marginal quantile bridge; it does not estimate separate scenario-specific correlation or tail-dependence structures.
- Input limitation: Portfolio candidates are evaluated under the interim daily-rebalanced accounting convention. The generator evaluates supplied weights and does not optimize or select them.
- Input limitation: The fixed baseline 25/25/25/25 is appended automatically by the v1 runner and must not be repeated in portfolio_variants.
- Input limitation: MCFTR is used as the broad equity proxy; no individual equity tickers are included.
- Input limitation: The 2026-12-29 scenario probabilities are owner-approved subjective priors: sticky inflation 50%, policy tightening 10%, disinflation 15%, export revenue shock 15%, geopolitical shock 10%. They are not statistically calibrated frequencies.
- Input limitation: Conditional marginal quantile targets are inherited unchanged from the 2026-12-28 v2 forecast: BASE maps to sticky inflation, BULL maps to disinflation, and BEAR maps to policy tightening, export revenue shock and geopolitical shock. The three downside scenarios therefore do not have separately calibrated conditional marginals in this vintage.
- Input limitation: No new quantile assumptions, geopolitical tail uplift or export-specific FX uplift were introduced while preparing this contract. Scenario distinctions among the three BEAR-derived cases are therefore incomplete at the conditional-distribution level.
- Input limitation: The current generator uses the same historical rank dependence in every scenario; this is not scenario-specific dependence estimation.
- Input limitation: IMOEX and RGBI are included in the six-series research universe as diagnostic price indices but have no scenario quantile paths and are not eligible constituents of the five generator-evaluated portfolios.
- Input limitation: The generator evaluates supplied portfolio weights and does not optimize or select allocations. Portfolio weights are the owner-approved scenario model portfolios.

This report is decision evidence, not an automatic allocation recommendation.
