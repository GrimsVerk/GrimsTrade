# W81 `capacity-drop`: results

Card: `research/cards/wide-50.md`. Code: `research/lib/wide50.py`. One real run. Inputs
fetched in the cloud on 2026-12-07.

- French Mkt-RF months 1926-07 .. 2025-10 (read up to 2025-10)
- vintages 568 (1979-08 .. 2026-11); gap rows 1958-01 .. 2024-09: 801; gate months without a dose 0
- lag m - L counts on the gate rows: {0: 543}
- dose series 1970-12 .. 2024-09: 646, contiguous True
- gate rows 543 (1979-07 .. 2024-09); all 40 shifts defined True
- gap G on gate rows: mean -0.42, SD 3.82, min -13.54, max +5.68 (percentage points)
- hinge H > 0 in 0.61 of gate rows, 6 separate spells; by decade: 1970s 1.00, 1980s 0.60, 1990s 0.57, 2000s 0.33, 2010s 0.87, 2020s 0.75
- hinge H (dose series) mean 1.137, SD 1.370; on gate rows mean 1.187, SD 1.340; lag-1 acf 0.958; abs(end - start) / SD 0.00
- surrogate family: phase; gating: True
- corr(H, G) on gate rows +0.725; corr(H, rv) -0.215
- mean abs difference between the as-known and the current-vintage gap: 1.14 points (543 rows)
- rho_k: 25: -0.17, 27: -0.20, 29: -0.21, 31: -0.21, 33: -0.20, 35: -0.19, 37: -0.18, 39: -0.16, 41: -0.14, 43: -0.12, 45: -0.10, 47: -0.07, 49: -0.03, 51: +0.02, 53: +0.07, 55: +0.11, 57: +0.14, 59: +0.17, 61: +0.19, 63: +0.20, 65: +0.22, 67: +0.23, 69: +0.23, 71: +0.21, 73: +0.18, 75: +0.14, 77: +0.08, 79: +0.02, 81: -0.03, 83: -0.06, 85: -0.09, 87: -0.12, 89: -0.15, 91: -0.17, 93: -0.18, 95: -0.18, 97: -0.16, 99: -0.14, 101: -0.11, 103: -0.09
- cut 2009-01-01: W81 regime check: dose post-2008 shift +0.23 SD, outcome +0.48 SD, r_break +0.025; favours b > 0, predicted b < 0: no flag.
- cut 1995-01-01: W81 regime check: dose from 1995-01-01 shift -0.34 SD, outcome +0.05 SD, r_break -0.004; favours b < 0, predicted b < 0: no flag. (shown)
- **Gate: b_H +1.686 % over twelve months per point of utilisation above the norm (+2.311 % per SD of 1.370), NW t +1.00 (predicted b_H < 0), 543 rows; rank of -t 28 of 41 (shifted), 27 of 41 (phase surrogates, gating: True). Pass: False.**
- Shown, not gating: rank among 40 `iaaft` surrogates: 30 of 41; among the 40 pair-shifted calendars (H and G both at m - k): 17 of 41.
- Cell 11's hinge is above zero in 42 of 526 rows, 7 separate spells.

## Nulls

| Family | SD | share abs t >= 2 | 5% | median | 95% | min | max |
|---|---:|---:|---:|---:|---:|---:|---:|
| shifted | 0.51 | 0.00 | +0.02 | +0.80 | +1.60 | -0.01 | +1.77 |
| phase | 1.45 | 0.20 | -1.65 | -0.10 | +2.26 | -2.47 | +3.28 |
| iaaft | 1.37 | 0.12 | -1.71 | -0.06 | +2.43 | -2.11 | +4.09 |
| pair-shifted (shown) | 1.35 | 0.15 | -1.65 | +1.43 | +2.27 | -2.04 | +2.61 |

Shifted t_k beside rho_k: 25: +0.31 (-0.17), 27: +0.46 (-0.20), 29: +0.48 (-0.21), 31: +0.47 (-0.21), 33: +0.61 (-0.20), 35: +0.69 (-0.19), 37: +0.86 (-0.18), 39: +0.75 (-0.16), 41: +0.72 (-0.14), 43: +0.70 (-0.12), 45: +0.59 (-0.10), 47: +0.54 (-0.07), 49: +0.20 (-0.03), 51: +0.01 (+0.02), 53: +0.02 (+0.07), 55: +0.03 (+0.11), 57: -0.01 (+0.14), 59: +0.12 (+0.17), 61: +0.44 (+0.19), 63: +0.66 (+0.20), 65: +0.74 (+0.22), 67: +0.95 (+0.23), 69: +1.29 (+0.23), 71: +1.49 (+0.21), 73: +1.54 (+0.18), 75: +1.56 (+0.14), 77: +1.63 (+0.08), 79: +1.49 (+0.02), 81: +1.19 (-0.03), 83: +0.92 (-0.06), 85: +0.84 (-0.09), 87: +0.86 (-0.12), 89: +0.84 (-0.15), 91: +0.97 (-0.17), 93: +1.20 (-0.18), 95: +1.32 (-0.18), 97: +1.43 (-0.16), 99: +1.51 (-0.14), 101: +1.60 (-0.11), 103: +1.77 (-0.09)

## Shown cells (not gating)

| Cell | b | t | rows |
|---|---:|---:|---:|
| 1. Horizon 3 months (NW 3) | +0.924 | +1.58 | 543 |
| 2. Horizon 6 months (NW 6) | +1.986 | +1.77 | 543 |
| 3. Linear gap alone (b_G; predicted < 0) | -0.270 | -0.55 | 543 |
| 4. Hinge without the linear gap | +0.217 | +0.19 | 543 |
| 5. No market controls (H and G only) | +2.250 | +1.43 | 543 |
| 6a. Rows 1979-07 .. 2001-12 | +1.214 | +0.55 | 270 |
| 6b. Rows 2002-01 .. 2024-09 | +0.598 | +0.26 | 273 |
| 7. Post-sample rows 2009-01 .. 2024-09 | -3.116 | -1.53 | 189 |
| 8. Long sample 1966-08 .. 2024-09 (early rows from the 1985-07 vintage) | +1.929 | +1.77 | 698 |
| 9. Current-vintage dose (P8 G.17 CAPUTL.B00004.S 2026-12-07, L = m) | +0.083 | +0.06 | 543 |
| 10. Total industry (P8 G.17 CAPUTL.B50001.S, current vintage) | +0.333 | +0.22 | 543 |
| 11. wide-49's threshold: hinge above the past 90th percentile of G, beside G | +0.742 | +0.21 | 526 |
| 12. Knot at the past median of G | +1.169 | +0.81 | 526 |
| 13. 60-month norm | +2.571 | +1.79 | 543 |
| 14a. Without rows 2008-01 .. 2009-12 | +0.813 | +0.47 | 519 |
| 14b. Without rows 2019-10 .. 2021-12 | +1.584 | +0.92 | 516 |
| 15. Growth of utilisation over twelve months added as a control | +1.519 | +0.88 | 543 |
| 16. Crash cell (pp per point of H; predicted b_H > 0) | -5.197 | -1.74 | 543 |
