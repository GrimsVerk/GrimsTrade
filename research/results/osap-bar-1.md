# osap-bar-1 results (statistics only)

Generated 2026-12-08 01:14 UTC by `research/lib/osapbar1_run.py` (card `research/cards/osap-bar-1.md`).
Source: Open Source Asset Pricing, Chen and Zimmermann (2022, Critical Finance Review),
release 2026.10 (Hugging Face `OpenSourceAP/CrossSection`, CC BY 4.0); Ken French monthly
factors. Long-short portfolios `port == LS` (original-paper construction), months to 2025-10.
No return row is reproduced here.

Yardstick: `tsmom12` on the US market above bills, 1927-07..2025-10, annual Sharpe 0.57.

## Calibration table (difference form, z = d / SE; counts at z >= 1.645 / 3.27 / 4.72)

| Set, window, costs | Scored | z >= 1.645 | z >= 3.27 | z >= 4.72 | z quantiles p50 / p90 / p95 / p99 / max |
|---|---:|---:|---:|---:|---|
| Predictors, post-publication, gross | 208 | 5 (2.4%) | 0 (0.0%) | 0 (0.0%) | -1.27 / -0.05 / +0.28 / +1.88 / +3.23 |
| Predictors, post-publication, net | 208 | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | -2.10 / -0.73 / -0.40 / +0.09 / +0.99 |
| Predictors, post-publication, 2x net | 208 | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | -2.79 / -1.24 / -0.81 / -0.15 / -0.04 |
| Predictors, post-publication, net, ALPHA form | 208 | 40 (19.2%) | 3 (1.4%) | 2 (1.0%) | +0.27 / +2.17 / +2.70 / +3.64 / +7.74 |
| Predictors, full sample, gross | 212 | 26 (12.3%) | 8 (3.8%) | 4 (1.9%) | -0.67 / +2.10 / +2.93 / +4.82 / +5.58 |
| Predictors, full sample, net | 212 | 7 (3.3%) | 0 (0.0%) | 0 (0.0%) | -1.96 / +0.39 / +1.12 / +2.38 / +3.11 |
| Predictors, full sample, 2x net | 212 | 1 (0.5%) | 0 (0.0%) | 0 (0.0%) | -2.99 / -0.98 / +0.04 / +0.85 / +1.72 |
| Predictors, full sample, net, ALPHA form | 212 | 119 (56.1%) | 63 (29.7%) | 25 (11.8%) | +1.94 / +4.91 / +5.89 / +7.27 / +8.05 |
| Placebos, post-publication, gross | 113 | 1 (0.9%) | 0 (0.0%) | 0 (0.0%) | -1.89 / -0.20 / +0.00 / +0.45 / +2.78 |
| Placebos, post-publication, net | 113 | 1 (0.9%) | 0 (0.0%) | 0 (0.0%) | -2.90 / -0.71 / -0.56 / -0.26 / +1.99 |
| Placebos, post-publication, 2x net | 113 | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | -3.69 / -1.32 / -0.97 / -0.61 / +0.37 |
| Placebos, post-publication, net, ALPHA form | 113 | 10 (8.8%) | 2 (1.8%) | 1 (0.9%) | -0.97 / +1.57 / +1.90 / +3.56 / +5.16 |
| Placebos, full sample, gross | 114 | 5 (4.4%) | 1 (0.9%) | 0 (0.0%) | -2.31 / +0.89 / +1.29 / +2.61 / +4.36 |
| Placebos, full sample, net | 114 | 1 (0.9%) | 0 (0.0%) | 0 (0.0%) | -4.05 / -0.48 / +0.14 / +1.01 / +3.01 |
| Placebos, full sample, 2x net | 114 | 1 (0.9%) | 0 (0.0%) | 0 (0.0%) | -5.38 / -1.58 / -1.01 / -0.29 / +2.00 |
| Placebos, full sample, net, ALPHA form | 114 | 26 (22.8%) | 15 (13.2%) | 5 (4.4%) | -0.99 / +3.71 / +4.18 / +5.33 / +7.09 |

- pred post: 212 signals with a series, 4 not scored (< 60 months); median months 226.
- pred full: 212 signals with a series, 0 not scored (< 60 months); median months 862.
- plac post: 114 signals with a series, 1 not scored (< 60 months); median months 238.
- plac full: 114 signals with a series, 0 not scored (< 60 months); median months 760.
- Signals in SignalDoc: 212 predictors, 114 placebos; with an LS series: 212 and 114.

Predictors whose post-publication net z exceeds the placebos' post-publication net 95th percentile (-0.56): 16 of 208 (one-sided 5% each, not deflated).

## Post-publication predictors: means and decay

- Mean monthly gross return, post-publication 0.314% vs full sample 0.502% (ratio 0.63); net post-publication 0.050%.
- Median annual Sharpe post-publication: gross 0.27, net -0.02; median yardstick Sharpe over the same months 0.69; median d net -0.69.
- Positive net mean: 101 of 208.

| Split (post-publication, net) | Scored | z >= 1.645 | z >= 3.27 | z >= 4.72 | median z |
|---|---:|---:|---:|---:|---:|
| cost class low | 92 | 0 | 0 | 0 | -1.78 |
| cost class mid | 68 | 0 | 0 | 0 | -2.03 |
| cost class high | 48 | 0 | 0 | 0 | -2.69 |
| published <= 2005 | 99 | 0 | 0 | 0 | -2.14 |
| published > 2005 | 109 | 0 | 0 | 0 | -1.98 |
| OSAP 1_clear | 162 | 0 | 0 | 0 | -2.04 |
| OSAP 2_likely | 46 | 0 | 0 | 0 | -2.41 |

Top 10 predictors by post-publication net z (difference form decides; bootstrap SE used when JK z >= 3):

| Signal | Class | Published | Months | SR net | d net | z net | z gross | z alpha (net) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| DivYieldST | mid | 1979 | 550 | 0.86 | +0.24 | +0.99 | +3.23 | +7.74 |
| VolumeTrend | low | 1996 | 346 | 0.79 | +0.13 | +0.42 | +0.88 | +5.05 |
| XFIN | low | 2006 | 226 | 0.71 | +0.03 | +0.09 | +0.28 | +2.91 |
| GP | low | 2013 | 142 | 0.63 | +0.01 | +0.04 | +0.22 | +2.41 |
| EarningsStreak | mid | 2012 | 154 | 0.77 | +0.01 | +0.02 | +1.13 | +2.46 |
| IO_ShortInterest | mid | 2005 | 238 | 0.66 | -0.03 | -0.10 | -0.00 | +2.82 |
| ShareIss5Y | low | 2006 | 226 | 0.63 | -0.05 | -0.13 | +0.11 | +3.00 |
| roaq | mid | 2010 | 178 | 0.63 | -0.10 | -0.24 | +0.13 | +2.96 |
| NetEquityFinance | low | 2006 | 226 | 0.54 | -0.13 | -0.37 | -0.18 | +2.57 |
| cfp | low | 2004 | 250 | 0.56 | -0.12 | -0.39 | -0.17 | +2.10 |

Top 5 placebos by post-publication net z:

| Placebo | Class | Published | Months | SR net | d net | z net | z alpha (net) |
|---|---|---:|---:|---:|---:|---:|---:|
| EPq | mid | 1977 | 574 | 1.04 | +0.43 | +1.99 | +5.16 |
| BMq | mid | 1985 | 478 | 0.56 | -0.06 | -0.26 | +3.74 |
| OperProfRDLagAT_q | mid | 2016 | 106 | 0.53 | -0.17 | -0.33 | +1.64 |
| GPlag_q | mid | 2013 | 142 | 0.42 | -0.19 | -0.44 | +1.60 |
| AssetLiquidityMarketQuart | mid | 2014 | 130 | 0.37 | -0.21 | -0.52 | +0.85 |

## Fixed combinations (post-publication entry)

C1 starts 1994-01 with 22 active predictors; 195 active in 2025-10; 382 months; halves split at 2009-12.

| Combination | Months | SR | Yardstick SR | d | SE (JK / boot) | z (decides) | z alpha | mix gain |
|---|---:|---:|---:|---:|---|---:|---:|---:|
| C1-net | 382 | 0.47 | 0.69 | -0.22 | 0.291 / - | -0.75 | +3.44 | +0.33 |
| C2-net | 382 | 0.35 | 0.69 | -0.34 | 0.284 / - | -1.19 | +2.74 | +0.20 |
| C1-gross | 382 | 1.35 | 0.69 | +0.66 | 0.295 / - | +2.23 | +7.74 | +1.13 |
| C2-gross | 382 | 1.30 | 0.69 | +0.61 | 0.287 / - | +2.11 | +7.58 | +1.00 |
| C1-net2x | 382 | -0.41 | 0.69 | -1.10 | 0.292 / - | -3.76 | -0.83 | +0.00 |
| C2-net2x | 382 | -0.59 | 0.69 | -1.28 | 0.285 / - | -4.51 | -2.07 | +0.00 |
| C1-net vs six-asset `tsmom12` | 380 | 0.45 | 0.82 | -0.37 | 0.272 / - | -1.35 | +2.81 | +0.19 |

- C1-net halves: first d +0.05 (z +0.11), second d -0.58 (z -1.39).
- C2-net halves: first d -0.25 (z -0.63), second d -0.42 (z -1.03).

- Bar after adding N = 210 (208 predictors + 2 combinations), measured rho 0.55 (A.3): N 630, z >= 4.77.
- Bar after adding N = 210 (208 predictors + 2 combinations), independent: N 1399, z >= 4.99.
