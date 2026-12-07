# W89 `foreign-tide`: results

Card: `research/cards/wide-56.md`. Code: `research/lib/wide56.py`. One real run. Inputs:
Treasury TIC S file `s1_globl.txt` (downloaded 2026-12-07); French factors monthly and
daily cached 2026-11-12, read to 2025-10.

- TIC S Grand Total flow months 1977-01 .. 2023-01 (553); French Mkt-RF months 1926-07 .. 2025-10
- dose 1977-05 .. 2023-03: 551 months; SD 0.0351; on gate rows mean +0.0095, SD 0.0256; share of gate rows with D > 0 0.70
- lag-1 acf 0.915; |end - start| / SD 2.21; surrogate family iaaft; gating True
- gate rows 448 (1985-12 .. 2023-03); rows with all 40 shifted doses defined 448
- corr(D, c12) +0.217, corr(D, rv) +0.033 on gate rows
- rho_k: 25: +0.08, 27: +0.06, 29: +0.03, 31: -0.03, 33: +0.02, 35: +0.04, 37: +0.06, 39: +0.08, 41: +0.11, 43: +0.11, 45: +0.13, 47: +0.27, 49: +0.32, 51: +0.27, 53: +0.15, 55: +0.08, 57: +0.06, 59: +0.11, 61: +0.19, 63: +0.20, 65: +0.15, 67: +0.17, 69: +0.22, 71: +0.26, 73: +0.25, 75: +0.23, 77: +0.15, 79: +0.05, 81: +0.05, 83: +0.10, 85: +0.11, 87: +0.09, 89: +0.07, 91: +0.09, 93: +0.10, 95: +0.19, 97: +0.31, 99: +0.30, 101: +0.20, 103: +0.08
- regime, cut 2005-01-01: W89 regime check: dose from-2005-01-01 shift -0.48 SD, outcome +0.02 SD, r_break -0.003; favours b < 0, predicted b > 0: no flag.
- regime, cut 2009-01-01 (shown): W89 regime check: dose from-2009-01-01 shift -0.49 SD, outcome +0.16 SD, r_break -0.019; favours b < 0, predicted b > 0: no flag.
- smoothing screen (D, monthly, first differences): n 550, acf1 +0.36, acf2 -0.01, VR(6) 1.18, zero share 0.00, class mild (3a)
- **Gate: b -10.639 % of Mkt-RF per unit of D (-0.273 % per SD 0.0256 on the gate rows), NW t -1.11 (predicted b > 0), 448 rows; rank of t 38 of 41 (shifted), 36 of 41 (iaaft surrogates, gating: True). Pass: False.**
- Shown, not gating: rank of t among 40 `phase` surrogates: 33 of 41.
- R89: not run (W89 failed).

## Nulls

| Family | SD | share abs t >= 2 | 5% | median | 95% | min | max |
|---|---:|---:|---:|---:|---:|---:|---:|
| shifted | 0.81 | 0.00 | -1.14 | -0.30 | +1.61 | -1.75 | +1.82 |
| iaaft | 1.10 | 0.07 | -1.41 | +0.06 | +2.05 | -1.93 | +2.91 |
| phase | 1.16 | 0.03 | -1.84 | +0.26 | +1.49 | -2.87 | +1.83 |

Shifted t_k: 25: -0.73, 27: -0.30, 29: +0.04, 31: -0.25, 33: -0.33, 35: +0.27, 37: -0.31, 39: -0.28, 41: +1.82, 43: +0.15, 45: -0.72, 47: -1.17, 49: -1.03, 51: -1.08, 53: -0.62, 55: +0.51, 57: -0.19, 59: -0.13, 61: -0.45, 63: +0.79, 65: +1.62, 67: +1.61, 69: +0.99, 71: -0.49, 73: -1.10, 75: -0.91, 77: -0.88, 79: -0.65, 81: -1.75, 83: -0.55, 85: -1.14, 87: -0.86, 89: +0.33, 91: +0.62, 93: +0.59, 95: -0.00, 97: -0.95, 99: -0.65, 101: +0.26, 103: +0.01

## Shown cells (not gating)

| Cell | b, % | t | rows |
|---|---:|---:|---:|
| 1. Horizon 3 months (m+2 .. m+4), NW 3 | -37.950 | -1.50 | 448 |
| 2. One-month dose N(m-2) / G(m-2) | -7.883 | -1.17 | 448 |
| 3. No controls | -8.849 | -0.90 | 448 |
| 4. One month less delay (flow months m-3 .. m-1) | -10.652 | -1.22 | 447 |
| 5a. Rows 1985-12 .. 2004-07 | -11.758 | -1.21 | 224 |
| 5b. Rows 2004-08 .. 2023-03 | +25.575 | +0.78 | 224 |
| 6. Without rows 2008-09 .. 2009-06 | -12.023 | -1.25 | 438 |
| 7. Treasury bonds and notes net / gross as the dose (no predicted sign) | +26.809 | +1.63 | 448 |
| 8. N scaled by the 12-month mean of G | -9.293 | -1.17 | 448 |
| 9. All rows where D is defined | -3.373 | -0.57 | 551 |
| 10. Total Europe (19992) alone | -7.796 | -1.28 | 448 |
