# ec-industry-1: results (EI1, EC industry confidence in W114's design)

Card: `research/cards/ec-industry-1.md`. Code: `research/lib/ecindustry1.py`. Statistics only; no data rows.

## Dry run (no fit of y on the dose)

Definition check on the unadjusted file, gate months 2006-01..2024-12: (Q2 - Q4 + Q5) / 3 against the published unadjusted confidence; and corr of the published unadjusted with the published adjusted indicator; filled IE months present in the SA file

| Country | months | max abs (rebuilt - published NSA) | corr NSA vs SA | SA months in IE fill window |
|---|---:|---:|---:|---:|
| AT | 228 | 0.067 | 0.974 | - |
| BE | 228 | 0.067 | 0.978 | - |
| DK | 228 | 0.033 | 0.979 | - |
| FI | 228 | 0.033 | 0.964 | - |
| FR | 228 | 0.067 | 0.973 | - |
| DE | 228 | 0.033 | 0.984 | - |
| IE | 228 | 0.067 | 0.982 | 18 |
| IT | 227 | 0.067 | 0.984 | - |
| NL | 228 | 0.067 | 0.974 | - |
| ES | 228 | 0.067 | 0.984 | - |
| SE | 228 | 0.067 | 0.978 | - |
| UK | 180 | 0.033 | 0.992 | - |

Primary rows (k = 12): 2489; months 2006-01 .. 2024-12

| Country | rows | dose acf1 (gate rows) | dose SD | corr(z industry, z consumer) |
|---|---:|---:|---:|---:|
| AT | 228 | 0.958 | 11.08 | +0.693 |
| BE | 228 | 0.922 | 8.43 | +0.711 |
| DK | 228 | 0.872 | 8.32 | +0.468 |
| FI | 228 | 0.960 | 13.19 | +0.727 |
| FR | 228 | 0.907 | 8.64 | +0.762 |
| DE | 228 | 0.977 | 13.06 | +0.693 |
| IE | 210 | 0.808 | 10.42 | +0.589 |
| IT | 227 | 0.971 | 8.21 | +0.542 |
| NL | 228 | 0.933 | 7.20 | +0.754 |
| ES | 228 | 0.936 | 9.22 | +0.774 |
| SE | 228 | 0.941 | 12.61 | +0.422 |

Pooled corr of the within-country z industry dose and z consumer (W114) dose on the 2486 rows where both exist: **+0.649**.

Participation ratio (effective countries): outcome y_12 1.44, dose 1.50 (of 11); non-overlapping 12-month windows 19.0; **effective N about 19 x 1.4 = 27 country-years**; n_eff of the mean dose (months) 16.0; acf1 of the mean dose 0.959
corr(z dose, z control) on gate rows: infl +0.09, ipg +0.59, term -0.10, dp -0.32, str +0.48

Rule (b) on the cross-country means (sq_both unknown in the dry run): Regime-step check (rule (b), DECISIONS.md 2026-12-08): monthly rows, 12-month outcome, 228 rows (36 before / 192 from 2009-01-01), dose acf1 0.958: in scope; STEP no (Delta_x -0.50 SD, dose break 2015-03-01, +74 months from the cut, window +-24); FLAG yes (Delta_y +1.12 SD, favours b < 0, predicted b < 0); verdict: (b) does not act.

## The run

Primary (k = 12, 11 countries, five controls, dummies, DK 12 lags): **b -0.654 % a month per SD (2-SD units -1.309), t -4.91, 2489 rows**.
Earlier-dose calendars s = 25..103 on the primary rows (row counts [2488, 2489]): rank of t 1 of 41 (most negative = 1); median +0.05, 5% -3.73, 95% +2.78.
Shared-phase joint S null (1,000, seed 8112): percentile of t 0.1%; 5% quantile -3.15; 95% |t| 3.50; P(|t| >= 2) 0.369; median -0.15; SD 1.96.
Regime-step check (rule (b), DECISIONS.md 2026-12-08): monthly rows, 12-month outcome, 228 rows (36 before / 192 from 2009-01-01), dose acf1 0.958: in scope; STEP no (Delta_x -0.50 SD, dose break 2015-03-01, +74 months from the cut, window +-24); FLAG yes (Delta_y +1.12 SD, favours b < 0, predicted b < 0); verdict: (b) does not act.

Conditions: 1 b < 0 True; 2 t <= -2 True; 3 rank <= 2 True; 4 S null True; 5 rule (b) not killing True.
**Verdict EI1: PASS (kill-only).**

### Shown cells (not gating)

| Cell | b per SD | b per 2 SD | DK t | rows |
|---|---:|---:|---:|---:|
| 1: k = 1 | -0.41 | -0.83 | -1.41 | 2610 |
| 1: k = 6 | -0.58 | -1.16 | -3.46 | 2555 |
| 1: k = 24 | -0.44 | -0.89 | -3.57 | 2364 |
| 2: no controls, 12 countries | -0.69 | -1.39 | -5.80 | 2669 |
| 3: dividend yield only, 12 countries | -0.78 | -1.55 | -5.89 | 2669 |
| 4: industry, alone on the both-dose rows | -0.66 | -1.32 | -4.94 | 2486 |
| 4: consumer (W114 dose), alone on the both-dose rows | -0.44 | -0.88 | -4.67 | 2486 |
| 4: industry, both in one regression | -0.55 | -1.10 | -2.93 | 2486 |
| 4: consumer, both in one regression | -0.17 | -0.33 | -1.31 | 2486 |
| 5: filled IE months kept | -0.65 | -1.31 | -4.94 | 2507 |
| 6a: 1985-2005, no controls, 12 countries, k = 1 | -0.22 | -0.43 | -0.96 | 2615 |
| 6a: 1985-2005, no controls, 12 countries, k = 6 | -0.18 | -0.36 | -0.86 | 2555 |
| 6a: 1985-2005, no controls, 12 countries, k = 12 | -0.24 | -0.47 | -1.10 | 2483 |
| 6a: 1985-2005, no controls, 12 countries, k = 24 | -0.25 | -0.49 | -1.42 | 2339 |
| 6b: 1985-2005, all controls, k = 1 | -0.37 | -0.74 | -0.67 | 767 |
| 6b: 1985-2005, all controls, k = 6 | -0.16 | -0.31 | -0.60 | 712 |
| 6b: 1985-2005, all controls, k = 12 | +0.14 | +0.29 | +1.01 | 646 |
| 6b: 1985-2005, all controls, k = 24 | -0.07 | -0.14 | -1.04 | 514 |
| 7: dose rebuilt from unadjusted balances | -0.61 | -1.23 | -4.89 | 2489 |
| 9: without 2008-01..2009-12 | -0.57 | -1.13 | -5.56 | 2225 |
| 9: without 2020-01..2021-12 | -0.51 | -1.02 | -3.11 | 2226 |
| 10: dollar returns | -0.80 | -1.60 | -4.83 | 2489 |
| 11: rows from 2009-01 | -0.53 | -1.06 | -5.87 | 2093 |
| 12: past 12-month and 1-month local return added (F2) | -0.67 | -1.35 | -4.19 | 2489 |

Cell 8, each country alone (k = 12, controls, constant, NW 12 lags):

| Country | b per SD | t | rows | STEP | FLAG |
|---|---:|---:|---:|---|---|
| AT | -0.81 | -2.44 | 228 | yes | yes |
| BE | -0.60 | -2.69 | 228 | no | yes |
| DK | -0.83 | -4.48 | 228 | no | no |
| FI | -0.86 | -3.45 | 228 | yes | yes |
| FR | -0.82 | -3.42 | 228 | no | yes |
| DE | -1.16 | -6.72 | 228 | no | yes |
| IE | -0.74 | -2.76 | 210 | no | no |
| IT | -0.90 | -4.11 | 227 | no | yes |
| NL | -0.71 | -4.66 | 228 | no | yes |
| ES | -0.18 | -0.81 | 228 | no | no |
| SE | -0.75 | -4.12 | 228 | no | no |

Countries with b < 0: 11 of 11.
