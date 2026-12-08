# ec-industry-rep-1: results (R117, replication of W117 on new EC countries)

Card: `research/cards/ec-industry-rep-1.md`. Code: `research/lib/ecindustryrep1.py`. Statistics only; no data rows.

## Dry run (no fit of y on the dose)

Definition check on the unadjusted file, gate months: (Q2 - Q4 + Q5) / 3 against the published unadjusted confidence, and corr of published unadjusted with published adjusted

| Country | months | max abs (rebuilt - published NSA) | corr NSA vs SA |
|---|---:|---:|---:|
| BG | 228 | 0.033 | 0.961 |
| CY | 228 | 0.067 | 0.984 |
| CZ | 228 | 0.033 | 0.987 |
| EE | 228 | 0.067 | 0.939 |
| EL | 228 | 0.067 | 0.984 |
| HR | 200 | 0.067 | 0.961 |
| HU | 228 | 0.033 | 0.986 |
| LT | 228 | 0.067 | 0.941 |
| LU | 228 | 0.067 | 0.989 |
| LV | 228 | 0.067 | 0.940 |
| MT | 228 | 0.067 | 1.000 |
| PL | 228 | 0.033 | 0.945 |
| PT | 228 | 0.067 | 0.993 |
| RO | 228 | 0.067 | 0.930 |
| RS | 140 | 0.067 | 0.723 |
| SI | 228 | 0.067 | 0.943 |
| SK | 228 | 0.033 | 0.857 |
| TR | 216 | 0.033 | 0.900 |

Primary rows (k = 12): 2873; months 2006-01 .. 2024-12; countries 16

| Country | rows | first | last | dose acf1 (gate rows) | dose SD | corr(z industry, z consumer) |
|---|---:|---|---|---:|---:|---:|
| BG | 141 | 2006-10 | 2018-06 | 0.961 | 7.08 | +0.770 |
| CY | 198 | 2008-07 | 2024-12 | 0.870 | 11.56 | +0.767 |
| CZ | 228 | 2006-01 | 2024-12 | 0.915 | 9.80 | +0.475 |
| EE | 55 | 2020-06 | 2024-12 | 0.978 | 14.57 | +0.794 |
| EL | 215 | 2006-01 | 2024-12 | 0.944 | 11.06 | +0.626 |
| HR | 158 | 2008-05 | 2024-12 | 0.954 | 10.95 | +0.853 |
| HU | 163 | 2006-01 | 2024-12 | 0.880 | 8.57 | +0.693 |
| LT | 114 | 2015-07 | 2024-12 | 0.867 | 5.76 | +0.202 |
| LU | 228 | 2006-01 | 2024-12 | 0.868 | 15.17 | +0.598 |
| LV | 126 | 2014-07 | 2024-12 | 0.822 | 4.15 | +0.436 |
| MT | 198 | 2008-07 | 2024-12 | 0.619 | 12.91 | +0.285 |
| PL | 228 | 2006-01 | 2024-12 | 0.923 | 6.16 | +0.774 |
| PT | 228 | 2006-01 | 2024-12 | 0.925 | 8.05 | +0.707 |
| RO | 228 | 2006-01 | 2024-12 | 0.859 | 4.91 | +0.707 |
| SI | 210 | 2007-07 | 2024-12 | 0.938 | 10.24 | +0.684 |
| SK | 155 | 2009-07 | 2024-06 | 0.495 | 7.64 | +0.423 |

Pooled corr of the within-country z industry dose and z consumer (R114) dose on the 2836 rows where both exist: **+0.616**.

Participation ratio (effective countries): outcome y_12 2.68, dose 2.74 (of 16); non-overlapping 12-month windows 19.0; **effective N about 19 x 2.7 = 51 country-years** (W117: 27; R114: 51); n_eff of the mean dose (months) 15.6; acf1 of the mean dose 0.926
corr(z dose, z control) on gate rows: infl -0.05, ipg +0.52, term -0.07, str +0.25
Rows per earlier-dose calendar (s = 25..103): min 2711, median 2809, max 2848
Cell 16 common rows (primary rows where the s = 103 dose exists): 2711
SD of y_12 on gate rows (% a month): 2.31

Rule (b) on the cross-country means (sq_both unknown in the dry run): Regime-step check (rule (b), DECISIONS.md 2026-12-08): monthly rows, 12-month outcome, 228 rows (36 before / 192 from 2009-01-01), dose acf1 0.924: in scope; STEP yes (Delta_x -1.13 SD, dose break 2008-12-01, -1 months from the cut, window +-24); FLAG yes (Delta_y +0.52 SD, favours b < 0, predicted b < 0); verdict: (b) kills if the gate passes SQ-both.

## The run

Primary (k = 12, 16 countries, four controls, dummies, DK 12 lags): **b -0.450 % a month per SD (2-SD units -0.900; W117 -0.654 per SD), t -2.02, 2873 rows**.
Earlier-dose calendars s = 25..103 (rows where each shifted dose exists): rank of t 15 of 41 (most negative = 1); median -0.80, 5% -4.62, 95% +2.49.
Shared-phase joint S null (1,000, seed 8114): percentile of t 15.9%; 5% quantile -3.27; 95% |t| 3.95; P(|t| >= 2) 0.309; median -0.04; SD 2.01.
Regime-step check (rule (b), DECISIONS.md 2026-12-08): monthly rows, 12-month outcome, 228 rows (36 before / 192 from 2009-01-01), dose acf1 0.924: in scope; STEP yes (Delta_x -1.13 SD, dose break 2008-12-01, -1 months from the cut, window +-24); FLAG yes (Delta_y +0.52 SD, favours b < 0, predicted b < 0); verdict: (b) does not act.

Conditions: 1 b < 0 True; 2 t <= -2 True; 3 rank <= 2 False; 4 S null False; 5 rule (b) not killing True.
**Verdict R117: FAIL: W117 killed.**

### Shown cells (not gating)

| Cell | b per SD | b per 2 SD | DK t | rows |
|---|---:|---:|---:|---:|
| 1: k = 1 | -0.42 | -0.84 | -1.47 | 3075 |
| 1: k = 6 | -0.51 | -1.03 | -1.96 | 2981 |
| 1: k = 24 | -0.29 | -0.58 | -2.00 | 2669 |
| 2: no controls, all 18 candidates | -0.58 | -1.15 | -2.35 | 3923 |
| 4: industry, alone on the both-dose rows | -0.45 | -0.90 | -1.97 | 2836 |
| 4: consumer (R114 dose), alone on the both-dose rows | -0.36 | -0.72 | -2.13 | 2836 |
| 4: industry, both in one regression | -0.35 | -0.71 | -1.48 | 2836 |
| 4: consumer, both in one regression | -0.17 | -0.33 | -1.21 | 2836 |
| 6a: earlier years (m + k <= 2005-12), no controls, 18 candidates, k = 1 | +0.20 | +0.39 | +0.72 | 1713 |
| 6a: earlier years (m + k <= 2005-12), no controls, 18 candidates, k = 6 | +0.13 | +0.26 | +0.47 | 1643 |
| 6a: earlier years (m + k <= 2005-12), no controls, 18 candidates, k = 12 | +0.14 | +0.29 | +0.55 | 1559 |
| 6a: earlier years (m + k <= 2005-12), no controls, 18 candidates, k = 24 | +0.16 | +0.33 | +1.01 | 1391 |
| 6b: earlier years, four controls where present, k = 1 | -0.19 | -0.38 | -0.43 | 326 |
| 6b: earlier years, four controls where present, k = 6 | -0.32 | -0.64 | -1.26 | 296 |
| 6b: earlier years, four controls where present, k = 12 | -0.25 | -0.50 | -1.24 | 263 |
| 6b: earlier years, four controls where present, k = 24 | -0.08 | -0.16 | -2.00 | 200 |
| 7: dose rebuilt from unadjusted balances | -0.43 | -0.86 | -2.06 | 2873 |
| 9: without 2008-01..2009-12 | -0.26 | -0.52 | -1.68 | 2613 |
| 9: without 2020-01..2021-12 | -0.38 | -0.75 | -1.34 | 2549 |
| 11: rows from 2009-01 | -0.26 | -0.51 | -1.95 | 2587 |
| 12: past 12-month and 1-month JKP return added (F2) | -0.39 | -0.78 | -1.88 | 2837 |
| 13: larger markets only (BG, CY, EL, HR, HU, PL, PT, RO) | -0.59 | -1.17 | -2.03 | 1559 |
| 14: no minimum stock count | -0.43 | -0.86 | -1.92 | 2904 |
| 15a: bridge, W117's primary (French local, five controls) | -0.65 | -1.31 | -4.91 | 2489 |
| 15b: bridge, W117's rows, four controls (no dividend yield) | -0.56 | -1.12 | -4.67 | 2489 |
| 15c: bridge, W117's 11 countries, JKP USD, four controls | -0.79 | -1.58 | -4.87 | 2489 |
| 16: common rows (s = 103 dose exists), true fit | -0.47 | -0.93 | -2.04 | 2711 |

Cell 16 calendars on the same 2711 rows: rank of t 15 of 41; median -0.70, 5% -4.52.

Cell 8, each country alone (k = 12, four controls, constant, NW 12 lags):

| Country | b per SD | t | rows | STEP | FLAG |
|---|---:|---:|---:|---|---|
| BG | +0.05 | +0.04 | 141 | yes | yes |
| CY | -0.39 | -1.06 | 198 | no | no |
| CZ | -0.42 | -0.84 | 228 | yes | yes |
| EE | -1.75 | -6.53 | 55 | no | no |
| EL | +0.31 | +0.47 | 215 | no | yes |
| HR | -0.33 | -1.49 | 158 | no | no |
| HU | -0.43 | -1.73 | 163 | no | no |
| LT | -0.41 | -1.54 | 114 | no | no |
| LU | -0.35 | -1.61 | 228 | yes | no |
| LV | -0.79 | -2.52 | 126 | no | no |
| MT | -0.05 | -0.52 | 198 | no | no |
| PL | -1.21 | -2.44 | 228 | yes | yes |
| PT | -0.72 | -1.84 | 228 | no | yes |
| RO | -0.85 | -2.07 | 228 | no | yes |
| SI | -1.29 | -2.50 | 210 | no | no |
| SK | +0.06 | +0.29 | 155 | no | no |

Countries with b < 0: 13 of 16 (countries with >= 36 rows).
