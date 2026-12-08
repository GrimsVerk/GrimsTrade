# W82 `serial-test-exit`: results

Card: `research/cards/wide-51.md`. Code: `research/lib/wide51.py`. One real run. Inputs:
desktop cache (P8 vintages cached 2026-11-12, French factors cached 2026-11-12).

- French months 1926-07 .. 2025-10; BLS LNS14000000 vintages from 1960-03-15
- trend-negative months in 1960-02 .. 2025-06: 176 in 24 spells; share of all months 0.22
- dose months from the first vintage (placebo shifts only): 133; lag m - L on as-known months: {0: 787, 1: 1}
- corr(U, c12) on gate rows -0.474
- smoothing screen (BLS LNS14000000 latest vintage 1948-2025, first differences): n 932, acf1 +0.04, acf2 -0.04, VR(6) 1.01, zero share 0.24, class stale (2)
- dose 1949-01 .. 2025-09: 921 months, contiguous True; SD 0.778; on gate rows mean +0.231, SD 0.681
- lag-1 acf 0.862; |end - start| / SD 0.48; surrogate family phase; gating True
- gate rows 176 (1960-03 .. 2023-02); all 40 shifts defined True
- rho_k: 25: -0.21, 27: -0.19, 29: -0.18, 31: -0.17, 33: -0.14, 35: -0.17, 37: -0.12, 39: -0.09, 41: -0.10, 43: -0.15, 45: -0.15, 47: -0.16, 49: -0.09, 51: -0.01, 53: +0.03, 55: +0.04, 57: +0.06, 59: +0.05, 61: -0.02, 63: -0.04, 65: -0.08, 67: -0.14, 69: -0.18, 71: -0.18, 73: -0.14, 75: -0.06, 77: +0.03, 79: +0.13, 81: +0.20, 83: +0.31, 85: +0.34, 87: +0.37, 89: +0.30, 91: +0.20, 93: +0.10, 95: +0.01, 97: -0.06, 99: -0.12, 101: -0.18, 103: -0.18
- regime, cut 2009-01-01: W82 regime check: dose post-2008 shift +0.06 SD, outcome +0.66 SD, r_break +0.006; favours b > 0, predicted b < 0: no flag.
- regime, cut 1984-01-01: W82 regime check: dose from 1984-01-01 shift -0.10 SD, outcome -0.00 SD, r_break +0.000; favours b > 0, predicted b < 0: no flag. (shown)
- **Gate: b +0.7265 % over three months per unit of the dose (+0.4947 per SD 0.681 on the gate rows), NW t +0.43 (predicted b < 0), 176 rows; rank of -t 18 of 41 (shifted), 27 of 41 (phase surrogates, gating: True). Pass: False.**
- Shown, not gating: rank of -t among 40 `iaaft` surrogates: 28 of 41.
- Replication: not run (the gate failed)

## Nulls

| Family | SD | share abs t >= 2 | 5% | median | 95% | min | max |
|---|---:|---:|---:|---:|---:|---:|---:|
| shifted | 1.23 | 0.12 | -1.49 | +0.58 | +2.17 | -1.79 | +2.39 |
| phase | 1.02 | 0.05 | -1.61 | +0.13 | +1.85 | -1.69 | +2.85 |
| iaaft | 1.52 | 0.15 | -2.13 | -0.22 | +2.37 | -3.08 | +4.53 |

Shifted t_k: 25: -0.06, 27: +0.78, 29: +0.55, 31: +1.29, 33: +1.14, 35: +0.44, 37: -0.45, 39: -1.78, 41: -1.79, 43: -1.11, 45: -0.48, 47: +0.55, 49: +0.86, 51: +1.28, 53: +1.88, 55: +1.27, 57: +0.78, 59: -0.40, 61: -0.75, 63: -0.80, 65: +0.28, 67: +1.35, 69: +1.00, 71: +0.60, 73: +0.29, 75: -1.06, 77: -1.06, 79: -1.44, 81: -1.47, 83: -1.24, 85: +0.26, 87: +0.94, 89: +1.61, 91: +1.72, 93: +2.17, 95: +2.39, 97: +2.29, 99: +2.11, 101: +2.15, 103: +1.58

## Shown cells (not gating)

| Cell | b | t | rows |
|---|---:|---:|---:|
| 1. Horizon 1 month (NW 0) | -0.2042 | -0.27 | 176 |
| 2. Horizon 6 months (NW 6) | -0.8420 | -0.28 | 176 |
| 3. No controls | +1.2095 | +0.74 | 176 |
| 4. Binary dose 1{U > 0} (Livermore's rule) | -3.5310 | -1.58 | 176 |
| 5a. Rows 1960-02 .. 1992-12 | +2.2745 | +1.17 | 101 |
| 5b. Rows 1993-01 .. 2025-06 | -0.6688 | -0.21 | 75 |
| 6. Post-sample rows 2017-01 .. 2025-06 | +12.6354 | +6.04 | 16 |
| 7. All months (unconditional slope) | +1.1942 | +2.65 | 785 |
| 8. Trend-positive months only | +1.1786 | +2.35 | 609 |
| 9. Today's revised series as the dose (L = m) | +1.1100 | +0.61 | 176 |
| 10. Without rows 2008-01 .. 2009-12 | +0.8997 | +0.47 | 156 |
| 11. Without rows 2020-01 .. 2020-12 | +0.4672 | +0.27 | 174 |
| 12. Crash cell (pp of a 15% fall within 6 months; predicted b > 0) | +5.7257 | +0.81 | 176 |
| 13. Production form: minus the gap of 100 ln G.17 IP.B50001.S to its 12-month mean | +0.3006 | +0.83 | 176 |
