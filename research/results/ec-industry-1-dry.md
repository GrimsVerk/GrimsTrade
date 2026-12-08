# ec-industry-1: dry run (EI1)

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
