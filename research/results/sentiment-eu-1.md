# sentiment-eu-1: results (SE1, Schmeling 2009 out of sample)

Card: `research/cards/sentiment-eu-1.md`. Code: `research/lib/sentimenteu1.py`. Statistics only; no data rows.

## Dry run (no fit of y on the dose)

Primary rows (k = 12): 2486; months 2006-01 .. 2024-12

| Country | rows | first | last | dose acf1 (gate rows) | dose SD |
|---|---:|---|---|---:|---:|
| AT | 228 | 2006-01 | 2024-12 | 0.925 | 9.29 |
| BE | 228 | 2006-01 | 2024-12 | 0.875 | 7.23 |
| DK | 228 | 2006-01 | 2024-12 | 0.897 | 6.84 |
| FI | 228 | 2006-01 | 2024-12 | 0.918 | 7.36 |
| FR | 228 | 2006-01 | 2024-12 | 0.901 | 8.13 |
| DE | 228 | 2006-01 | 2024-12 | 0.964 | 7.80 |
| IE | 210 | 2006-01 | 2024-12 | 0.963 | 18.20 |
| IT | 227 | 2006-01 | 2024-12 | 0.922 | 8.72 |
| NL | 228 | 2006-01 | 2024-12 | 0.938 | 12.44 |
| ES | 225 | 2006-01 | 2024-09 | 0.932 | 11.64 |
| SE | 228 | 2006-01 | 2024-12 | 0.938 | 8.55 |

Paper's Table 1 against the rebuilt inputs on the paper's months (start as Table 1, end 2005-12): market mean / SD (% a month), confidence mean / SD / acf1

| Country | Mkt here | Mkt paper | conf here | conf paper |
|---|---|---|---|---|
| AT | 1.40 / 4.67 | 1.40 / 4.67 | -1.37 / 6.57 / 0.90 | -1.36 / 6.41 / 0.91 |
| BE | 1.29 / 5.09 | 1.29 / 5.09 | -7.03 / 9.45 / 0.94 | -7.00 / 9.53 / 0.95 |
| DK | 1.07 / 5.14 | 1.06 / 5.13 | 5.37 / 8.30 / 0.94 | 5.38 / 8.36 / 0.95 |
| FI | 1.87 / 9.87 | 1.46 / 8.97 | 9.69 / 3.81 / 0.86 | 14.90 / 3.84 / 0.89 |
| FR | 1.23 / 5.89 | 1.23 / 5.89 | -18.64 / 8.38 / 0.93 | -18.60 / 8.49 / 0.94 |
| DE | 0.80 / 6.16 | 0.79 / 6.16 | -12.48 / 8.30 / 0.98 | -8.98 / 8.79 / 0.97 |
| IE | 1.33 / 5.26 | 1.33 / 5.26 | 0.63 / 13.43 / 0.96 | -3.87 / 13.52 / 0.97 |
| IT | 1.29 / 7.10 | 1.29 / 7.09 | -12.52 / 6.87 / 0.92 | -12.78 / 7.06 / 0.93 |
| NL | 1.12 / 5.06 | 1.11 / 5.07 | 2.28 / 9.97 / 0.95 | 4.02 / 11.68 / 0.97 |
| ES | 1.20 / 5.75 | 1.20 / 5.75 | -0.35 / 8.90 / 0.95 | -10.34 / 8.96 / 0.95 |
| SE | 1.34 / 6.71 | 1.29 / 6.69 | 4.98 / 7.24 / 0.92 | 7.39 / 7.21 / 0.94 |
| UK | 1.07 / 4.64 | 1.07 / 4.64 | -8.24 / 7.80 / 0.92 | -8.25 / 7.81 / 0.93 |

Participation ratio (effective countries): outcome y_12 1.44, dose 2.31 (of 11); non-overlapping 12-month windows 19.0; **effective N about 19 x 1.4 = 27 country-years**; n_eff of the mean dose (months) 16.5; pooled dose acf1 (mean series) 0.945
corr(z dose, z control) on gate rows: infl -0.25, ipg +0.37, term -0.13, dp -0.22, str +0.20

Rule (b) on the cross-country means (sq_both unknown in the dry run): Regime-step check (rule (b), DECISIONS.md 2026-12-08): monthly rows, 12-month outcome, 228 rows (36 before / 192 from 2009-01-01), dose acf1 0.944: in scope; STEP no (Delta_x -0.25 SD, dose break 2013-12-01, +59 months from the cut, window +-24); FLAG no (Delta_y +1.12 SD, favours b < 0, predicted b < 0); verdict: (b) does not act.

## The run

Primary (k = 12, 11 countries, five controls, dummies, DK 12 lags): **b -0.440 % a month per SD (paper's 2-SD units -0.879; paper -0.26), t -4.67, 2486 rows**.
Earlier-dose calendars s = 25..103: rank of t 1 of 41 (most negative = 1); median -0.14, 5% -1.66, 95% +3.20.
Shared-phase joint S null (1,000, seed 8112): percentile of t 0.4%; 5% quantile -3.07; 95% |t| 3.38; P(|t| >= 2) 0.283; median -0.08.
Regime-step check (rule (b), DECISIONS.md 2026-12-08): monthly rows, 12-month outcome, 228 rows (36 before / 192 from 2009-01-01), dose acf1 0.944: in scope; STEP no (Delta_x -0.25 SD, dose break 2013-12-01, +59 months from the cut, window +-24); FLAG no (Delta_y +1.12 SD, favours b < 0, predicted b < 0); verdict: (b) does not act.

Conditions: 1 b < 0 True; 2 t <= -2 True; 3 rank <= 2 True; 4 S null True; 5 rule (b) not killing True.
**Verdict SE1: PASS (kill-only).**

### Shown cells (not gating)

| Cell | b per SD | b per 2 SD | DK t | rows |
|---|---:|---:|---:|---:|
| 1: k = 1 | -0.34 | -0.67 | -1.39 | 2603 |
| 1: k = 6 | -0.32 | -0.64 | -1.82 | 2548 |
| 1: k = 24 | -0.36 | -0.71 | -4.69 | 2364 |
| 2: no controls, 12 countries | -0.56 | -1.12 | -5.42 | 2666 |
| 3: dividend yield only, 12 countries | -0.59 | -1.18 | -5.22 | 2666 |
| 4: published CONS (post-2019 definition) | -0.40 | -0.81 | -3.64 | 2486 |
| 5: filled months kept | -0.42 | -0.84 | -4.22 | 2507 |
| 6a: paper years, no controls, 12 countries, k = 1 | -0.53 | -1.06 | -2.36 | 2490 |
| 6a: paper years, no controls, 12 countries, k = 6 | -0.46 | -0.93 | -2.51 | 2430 |
| 6a: paper years, no controls, 12 countries, k = 12 | -0.47 | -0.94 | -2.67 | 2358 |
| 6a: paper years, no controls, 12 countries, k = 24 | -0.41 | -0.83 | -1.88 | 2214 |
| 6b: paper years, all controls, k = 1 | -0.99 | -1.99 | -3.07 | 767 |
| 6b: paper years, all controls, k = 6 | -0.89 | -1.79 | -3.08 | 712 |
| 6b: paper years, all controls, k = 12 | -0.70 | -1.39 | -3.80 | 646 |
| 6b: paper years, all controls, k = 24 | -0.51 | -1.02 | -3.97 | 514 |
| 9: without 2008-01..2009-12 | -0.48 | -0.96 | -5.85 | 2222 |
| 9: without 2020-01..2021-12 | -0.30 | -0.60 | -3.90 | 2223 |
| 10: dollar returns | -0.52 | -1.05 | -4.07 | 2486 |
| 11: rows from 2009-01 | -0.46 | -0.92 | -4.83 | 2090 |

Cell 8, each country alone (k = 12, controls, constant, NW 12 lags):

| Country | b per SD | t | rows | STEP | FLAG |
|---|---:|---:|---:|---|---|
| AT | -0.94 | -2.93 | 228 | no | yes |
| BE | -0.38 | -2.52 | 228 | no | yes |
| DK | -0.57 | -2.36 | 228 | no | no |
| FI | -0.68 | -3.24 | 228 | no | yes |
| FR | -0.47 | -3.58 | 228 | no | yes |
| DE | -0.67 | -4.05 | 228 | no | no |
| IE | -0.26 | -0.55 | 210 | no | no |
| IT | +0.15 | +0.37 | 227 | no | no |
| NL | -0.53 | -4.31 | 228 | yes | yes |
| ES | -0.32 | -1.33 | 225 | no | no |
| SE | -1.01 | -5.64 | 228 | no | no |

Countries with b < 0: 10 of 11.
