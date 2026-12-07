# W80 `output-variability`: results

Card: `research/cards/wide-49.md`. Code: `research/lib/wide49.py`. One real run. Inputs
fetched in the cloud on 2026-12-07.

- French Mkt-RF months 1926-07 .. 2025-10 (read up to 2025-10)
- vintages 1174 (1927-01-31 .. 2024-10-31); V rows 1926-12 .. 2024-09: 1174; rows without V 0
- lag m - L counts: {0: 1165, 1: 9}
- V max 9.90 at 1934-01; mean by decade: 1920s 2.34, 1930s 4.60, 1940s 2.45, 1950s 1.82, 1960s 0.91, 1970s 0.71, 1980s 0.67, 1990s 0.47, 2000s 0.57, 2010s 0.49, 2020s 1.65
- share of zero latest monthly changes by decade (rounding): 1920s 0.16, 1930s 0.10, 1940s 0.11, 1950s 0.20, 1960s 0.04, 1970s 0.02, 1980s 0.06, 1990s 0.03, 2000s 0.00, 2010s 0.00, 2020s 0.00
- dose 1931-12 .. 2024-09: 1114, contiguous True
- gate rows 1011 (1940-07 .. 2024-09); all 40 shifts defined True
- dose (full) mean -0.035, SD 0.525; on gate rows mean -0.052, SD 0.533; lag-1 acf 0.959; |end - start| / SD 1.23
- surrogate family: iaaft; gating: True
- corr(D, G) on gate rows -0.462; corr(D, rv) +0.231
- rho_k: 25: -0.09, 27: -0.12, 29: -0.14, 31: -0.15, 33: -0.15, 35: -0.15, 37: -0.14, 39: -0.13, 41: -0.12, 43: -0.13, 45: -0.14, 47: -0.15, 49: -0.18, 51: -0.20, 53: -0.22, 55: -0.22, 57: -0.20, 59: -0.16, 61: -0.11, 63: -0.07, 65: -0.05, 67: -0.03, 69: -0.04, 71: -0.04, 73: -0.03, 75: -0.02, 77: -0.00, 79: +0.01, 81: +0.03, 83: +0.03, 85: +0.01, 87: -0.02, 89: -0.06, 91: -0.08, 93: -0.11, 95: -0.14, 97: -0.15, 99: -0.15, 101: -0.14, 103: -0.14
- cut 2009-01-01: W80 regime check: dose post-2008 shift +0.28 SD, outcome +0.39 SD, r_break +0.016; favours b > 0, predicted b > 0: FLAG (easy side).
- cut 1984-01-01: W80 regime check: dose from 1984-01-01 shift +0.15 SD, outcome +0.07 SD, r_break +0.003; favours b > 0, predicted b > 0: no flag. (shown)
- **Gate: b -3.356 % over twelve months per unit of D (-1.763 % per SD of 0.525), NW t -1.20 (predicted b > 0), 1011 rows; rank of t 41 of 41 (shifted), 39 of 41 (iaaft surrogates, gating: True). Pass: False.**
- Shown, not gating: rank among 40 `phase` surrogates: 33 of 41.

## Nulls

| Family | SD | share abs t >= 2 | 5% | median | 95% | min | max |
|---|---:|---:|---:|---:|---:|---:|---:|
| shifted | 1.32 | 0.23 | -0.82 | +0.74 | +3.20 | -0.98 | +3.30 |
| iaaft | 0.94 | 0.03 | -1.20 | +0.37 | +1.51 | -2.35 | +1.92 |
| phase | 1.19 | 0.05 | -1.59 | +0.17 | +1.88 | -2.00 | +3.12 |

Shifted t_k beside rho_k: 25: -0.71 (-0.09), 27: -0.34 (-0.12), 29: +0.05 (-0.14), 31: +0.37 (-0.15), 33: +0.73 (-0.15), 35: +1.27 (-0.15), 37: +1.86 (-0.14), 39: +2.32 (-0.13), 41: +2.56 (-0.12), 43: +2.79 (-0.13), 45: +3.06 (-0.14), 47: +3.20 (-0.15), 49: +3.30 (-0.18), 51: +3.23 (-0.20), 53: +3.05 (-0.22), 55: +2.45 (-0.22), 57: +1.71 (-0.20), 59: +1.04 (-0.16), 61: +0.55 (-0.11), 63: -0.07 (-0.07), 65: -0.50 (-0.05), 67: -0.80 (-0.03), 69: -0.92 (-0.04), 71: -0.98 (-0.04), 73: -0.82 (-0.03), 75: -0.51 (-0.02), 77: -0.11 (-0.00), 79: +0.22 (+0.01), 81: +0.38 (+0.03), 83: +0.58 (+0.03), 85: +0.75 (+0.01), 87: +1.05 (-0.02), 89: +1.21 (-0.06), 91: +1.38 (-0.08), 93: +1.39 (-0.11), 95: +1.20 (-0.14), 97: +0.83 (-0.15), 99: +0.27 (-0.15), 101: -0.34 (-0.14), 103: -0.73 (-0.14)

## Shown cells (not gating)

| Cell | b | t | rows |
|---|---:|---:|---:|
| 1. Horizon 3 months (NW 3) | -1.436 | -1.92 | 1011 |
| 2. Horizon 6 months (NW 6) | -2.419 | -1.51 | 1011 |
| 3. No cycle control (c12, c1, rv) | -1.201 | -0.44 | 1011 |
| 4. No controls | -0.858 | -0.31 | 1011 |
| 5a. Rows 1940-07 .. 1982-12 | -9.401 | -2.63 | 510 |
| 5b. Rows 1983-01 .. 2024-09 | +3.375 | +0.96 | 501 |
| 6. Post-sample rows 2009-01 .. 2024-09 | -4.435 | -1.90 | 189 |
| 7. Current-vintage dose (FRED 2026-12-07, L = m) | -1.952 | -0.73 | 1011 |
| 8. Without rows 2019-10 .. 2021-12 | -5.185 | -1.80 | 984 |
| 9. Without rows 2008-01 .. 2009-12 | -4.215 | -1.51 | 987 |
| 10. Level dose ln V (no detrending) | +2.961 | +1.42 | 1011 |
| 11. 24-month window for V | -5.811 | -2.10 | 1011 |
| 12. Crash cell (pp per unit of D; predicted b < 0) | -2.688 | -0.64 | 1011 |
