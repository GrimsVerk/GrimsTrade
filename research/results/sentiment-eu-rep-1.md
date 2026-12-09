# sentiment-eu-rep-1: results (R114, replication of W114 on new EC countries)

Card: `research/cards/sentiment-eu-rep-1.md`. Code: `research/lib/sentimenteurep1.py`. Statistics only; no data rows.

## Dry run (no fit of y on the dose)

Primary rows (k = 12): 2864; months 2006-01 .. 2024-12; countries 16

| Country | rows | first | last | dose acf1 (gate rows) | dose SD |
|---|---:|---|---|---:|---:|
| BG | 141 | 2006-10 | 2018-06 | 0.934 | 7.83 |
| CY | 198 | 2008-07 | 2024-12 | 0.947 | 16.09 |
| CZ | 228 | 2006-01 | 2024-12 | 0.933 | 11.51 |
| EE | 55 | 2020-06 | 2024-12 | 0.948 | 12.30 |
| EL | 215 | 2006-01 | 2024-12 | 0.948 | 16.95 |
| HR | 186 | 2006-01 | 2024-12 | 0.979 | 12.82 |
| HU | 163 | 2006-01 | 2024-12 | 0.919 | 12.91 |
| LT | 114 | 2015-07 | 2024-12 | 0.828 | 6.31 |
| LU | 228 | 2006-01 | 2024-12 | 0.911 | 8.59 |
| LV | 126 | 2014-07 | 2024-12 | 0.744 | 7.64 |
| MT | 198 | 2008-07 | 2024-12 | 0.964 | 18.92 |
| PL | 228 | 2006-01 | 2024-12 | 0.909 | 10.69 |
| PT | 228 | 2006-01 | 2024-12 | 0.950 | 15.21 |
| RO | 191 | 2006-01 | 2024-12 | 0.971 | 12.32 |
| SI | 210 | 2007-07 | 2024-12 | 0.928 | 10.83 |
| SK | 155 | 2009-07 | 2024-06 | 0.920 | 11.06 |

Participation ratio (effective countries): outcome y_12 2.69, dose 2.55 (of 16); non-overlapping 12-month windows 19.0; **effective N about 19 x 2.7 = 51 country-years** (W114: 27); n_eff of the mean dose (months) 7.4; acf1 of the mean dose 0.949
corr(z dose, z control) on gate rows: infl -0.26, ipg +0.30, term -0.26, str +0.06
Rows per earlier-dose calendar (s = 25..103): min 2567, median 2813, max 2852
SD of y_12 on gate rows (% a month): 2.36

Rule (b) on the cross-country means (sq_both unknown in the dry run): Regime-step check (rule (b), DECISIONS.md 2026-12-08): monthly rows, 12-month outcome, 228 rows (36 before / 192 from 2009-01-01), dose acf1 0.948: in scope; STEP no (Delta_x -0.58 SD, dose break 2014-05-01, +64 months from the cut, window +-24); FLAG yes (Delta_y +0.49 SD, favours b < 0, predicted b < 0); verdict: (b) does not act.

## The run

Primary (k = 12, 16 countries, four controls, dummies, DK 12 lags): **b -0.357 % a month per SD (2-SD units -0.714; W114 -0.440 per SD), t -2.10, 2864 rows**.
Earlier-dose calendars s = 25..103: rank of t 1 of 41 (most negative = 1); median -0.43, 5% -1.67, 95% +1.47.
Shared-phase joint S null (1,000, seed 8114): percentile of t 5.8%; 5% quantile -2.15; 95% |t| 2.42; P(|t| >= 2) 0.139; median -0.15.
Regime-step check (rule (b), DECISIONS.md 2026-12-08): monthly rows, 12-month outcome, 228 rows (36 before / 192 from 2009-01-01), dose acf1 0.948: in scope; STEP no (Delta_x -0.58 SD, dose break 2014-05-01, +64 months from the cut, window +-24); FLAG yes (Delta_y +0.49 SD, favours b < 0, predicted b < 0); verdict: (b) does not act.

Conditions: 1 b < 0 True; 2 t <= -2 True; 3 rank <= 2 True; 4 S null False; 5 rule (b) not killing True.
**Verdict R114: FAIL: W114 killed.**

### Shown cells (not gating)

| Cell | b per SD | b per 2 SD | DK t | rows |
|---|---:|---:|---:|---:|
| 1: k = 1 | -0.38 | -0.76 | -1.31 | 3066 |
| 1: k = 6 | -0.42 | -0.83 | -1.92 | 2972 |
| 1: k = 24 | -0.14 | -0.27 | -1.14 | 2660 |
| 2: no controls, all 18 countries | -0.33 | -0.65 | -1.86 | 3910 |
| 3: published CONS (post-2019 definition) | -0.27 | -0.54 | -1.43 | 2864 |
| 4: filled months kept (RO) | -0.36 | -0.72 | -2.07 | 2901 |
| 5a: earlier years (m + k <= 2005-12), no controls, 18 countries, k = 1 | +0.01 | +0.03 | +0.05 | 1404 |
| 5a: earlier years (m + k <= 2005-12), no controls, 18 countries, k = 6 | +0.10 | +0.21 | +0.42 | 1329 |
| 5a: earlier years (m + k <= 2005-12), no controls, 18 countries, k = 12 | +0.21 | +0.41 | +0.92 | 1243 |
| 5a: earlier years (m + k <= 2005-12), no controls, 18 countries, k = 24 | +0.11 | +0.22 | +0.61 | 1075 |
| 5b: earlier years, all four controls where present, k = 1 | -0.83 | -1.66 | -1.97 | 314 |
| 5b: earlier years, all four controls where present, k = 6 | -0.85 | -1.71 | -3.04 | 284 |
| 5b: earlier years, all four controls where present, k = 12 | -0.74 | -1.48 | -4.71 | 251 |
| 5b: earlier years, all four controls where present, k = 24 | -0.29 | -0.58 | -6.31 | 188 |
| 7: without 2008-01..2009-12 | -0.23 | -0.46 | -1.46 | 2600 |
| 7: without 2020-01..2021-12 | -0.29 | -0.59 | -1.52 | 2561 |
| 8: rows from 2009-01 | -0.26 | -0.53 | -1.71 | 2550 |
| 9: larger markets only (BG, CY, EL, HR, HU, PL, PT, RO) | -0.36 | -0.73 | -1.64 | 1550 |
| 10: no minimum stock count | -0.35 | -0.69 | -2.04 | 2895 |
| 11a: bridge, W114's rows, French local, W114's five controls (W114's primary) | -0.44 | -0.88 | -4.67 | 2486 |
| 11b: bridge, W114's rows, French local, four controls (no dividend yield) | -0.41 | -0.82 | -4.22 | 2486 |
| 11c: bridge, W114's countries, JKP USD, four controls | -0.57 | -1.15 | -4.24 | 2486 |

Cell 6, each country alone (k = 12, four controls, constant, NW 12 lags):

| Country | b per SD | t | rows | STEP | FLAG |
|---|---:|---:|---:|---|---|
| BG | +0.48 | +0.62 | 141 | no | yes |
| CY | -0.73 | -1.46 | 198 | no | no |
| CZ | -0.21 | -0.51 | 228 | no | yes |
| EE | -0.99 | -5.93 | 55 | no | no |
| EL | -0.28 | -0.62 | 215 | no | yes |
| HR | +0.19 | +0.49 | 186 | no | yes |
| HU | -0.02 | -0.04 | 163 | no | no |
| LT | -0.40 | -2.66 | 114 | no | no |
| LU | -0.77 | -3.87 | 228 | no | no |
| LV | -0.31 | -1.02 | 126 | no | no |
| MT | -0.17 | -0.87 | 198 | no | no |
| PL | -0.87 | -2.50 | 228 | no | yes |
| PT | +0.02 | +0.05 | 228 | no | no |
| RO | -0.74 | -1.73 | 191 | no | yes |
| SI | -0.44 | -1.04 | 210 | no | no |
| SK | -0.35 | -1.31 | 155 | no | no |

Countries with b < 0: 13 of 16 (countries with >= 36 rows).
