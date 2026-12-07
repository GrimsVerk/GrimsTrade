# W85 `crowding-load`: results

Card: `research/cards/wide-52.md`. Code: `research/lib/wide52.py`. One real run. Inputs:
desktop cache (Yahoo daily files cached 2026-11-12, Binance funding files, CFTC legacy
COT zips), read to 2025-10-31.

- COT gold reports 1867 (1986-01-15 .. 2025-09-23); weekly gaps > 1 week in the full dose series 165 (pre-1992 twice-monthly reports and shutdown windows)
- GLD bars 5272 (2004-11-18 .. 2025-10-31); share of gate rows with non-commercials net long 0.99
- smoothing screen (gold |NC net| / OI, weekly, first differences): n 1864, acf1 +0.05, acf2 -0.10, VR(6) 0.78, zero share 0.00, class raw (-)
- dose 1986-01-17 .. 2025-09-26: 1865 weeks, gaps > 1 week 165; SD 0.1394; on gate rows mean +0.3416, SD 0.1164
- lag-1 acf 0.941; |end - start| / SD 3.09; surrogate family iaaft; gating True
- gate rows 1020 (2005-11-25 .. 2025-09-26); rows with all 40 shifted doses defined 848
- corr(dose, c52) +0.630, corr(dose, rv4) +0.128 on gate rows
- rho_k: 27: +0.37, 29: +0.32, 31: +0.28, 33: +0.24, 35: +0.22, 37: +0.20, 39: +0.18, 41: +0.15, 43: +0.12, 45: +0.09, 47: +0.05, 49: +0.04, 51: +0.03, 53: +0.03, 55: +0.03, 57: +0.04, 59: +0.06, 61: +0.08, 63: +0.08, 65: +0.08, 67: +0.07, 69: +0.08, 71: +0.06, 73: +0.03, 75: +0.02, 77: +0.01, 79: +0.01, 81: -0.00, 83: +0.00, 85: +0.02, 87: +0.02, 89: -0.01, 91: -0.04, 93: -0.04, 95: -0.03, 97: -0.05, 99: -0.07, 101: -0.07, 103: -0.06, 105: -0.06
- regime, cut 2009-01-01: W85 regime check: dose from-2009-01-01 shift +0.16 SD, outcome -1.13 SD, r_break -0.024; favours b < 0, predicted b > 0: no flag.
- regime, cut 2016-01-01 (shown): W85 regime check: dose from-2016-01-01 shift +0.43 SD, outcome -0.76 SD, r_break -0.082; favours b < 0, predicted b > 0: no flag.
- **Gate: b -0.7152 ln-variance units per unit of the dose (-0.0832 per SD 0.1164 on the gate rows), NW t -2.13 (predicted b > 0), 1020 rows; rank of t 41 of 41 (shifted), 41 of 41 (iaaft surrogates, gating: True). Pass: False.**
- Shown, not gating: rank of t among 40 `phase` surrogates: 36 of 41.
- Replication: not run (the gate failed)

## Nulls

| Family | SD | share abs t >= 2 | 5% | median | 95% | min | max |
|---|---:|---:|---:|---:|---:|---:|---:|
| shifted | 1.00 | 0.03 | -1.90 | -0.71 | +0.83 | -2.08 | +1.12 |
| iaaft | 1.23 | 0.15 | -1.17 | +0.38 | +2.47 | -1.80 | +2.99 |
| phase | 1.36 | 0.17 | -2.67 | -0.08 | +1.64 | -2.86 | +2.83 |

Shifted t_k: 27: +0.60, 29: +0.68, 31: +0.75, 33: +0.59, 35: -0.07, 37: -0.82, 39: -1.22, 41: -1.66, 43: -1.97, 45: -1.89, 47: -1.27, 49: -0.62, 51: +0.04, 53: +0.11, 55: -0.18, 57: -0.08, 59: -0.56, 61: -1.57, 63: -2.08, 65: -1.83, 67: -1.35, 69: -1.18, 71: -1.36, 73: -1.61, 75: -1.67, 77: -1.40, 79: -1.46, 81: -1.83, 83: -1.86, 85: -1.29, 87: -0.80, 89: -0.02, 91: +0.83, 93: +1.12, 95: +0.88, 97: +0.57, 99: +0.41, 101: +0.14, 103: -0.05, 105: +0.45

## Shown cells (not gating)

| Cell | b | t | rows |
|---|---:|---:|---:|
| 1. Horizon 1 week (bars T+7 .. T+14; NW 0) | -0.6628 | -2.17 | 1020 |
| 2. Horizon 13 weeks (NW 12) | -0.9023 | -2.04 | 1011 |
| 3. No rv52 | -0.5555 | -1.65 | 1020 |
| 4. No controls | +0.8231 | +2.26 | 1020 |
| 5. Signed net / OI as the dose | -0.6833 | -2.07 | 1020 |
| 6a. Rows 2005-11 .. 2015-09 | -0.5191 | -1.03 | 510 |
| 6b. Rows 2015-10 .. 2025-09 | -0.0826 | -0.17 | 510 |
| 7a. Without rows 2008-07 .. 2009-03 | -0.6689 | -2.03 | 980 |
| 7b. Without rows 2013-03 .. 2013-07 | -0.7238 | -2.14 | 998 |
| 8. Level outcome RV (not log) | -0.0036 | -2.57 | 1020 |
| 9. Downside cell: ln sum of squared negative daily returns | -0.2199 | -0.48 | 1020 |
| 10. Return cell: ln(exit / entry), controls c4, c52, rv4 | -0.0030 | -0.12 | 1020 |
| 11. Skewness cell (13 weeks, signed net as dose; predicted b < 0; controls c4, c52, sk52; NW 12) | -1.1674 | -2.69 | 1011 |
