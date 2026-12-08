# ec-industry-rep-1: dry run (R117)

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
