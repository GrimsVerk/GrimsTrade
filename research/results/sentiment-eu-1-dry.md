# sentiment-eu-1: dry run (before the one real run)

Printed by `DRY=1 uv run python -I research/lib/sentimenteu1.py`; statistics only.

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
