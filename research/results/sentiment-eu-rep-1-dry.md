# sentiment-eu-rep-1: dry run (R114)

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
