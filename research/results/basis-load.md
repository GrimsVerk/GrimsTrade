# W87 `basis-load`: results

Card: `research/cards/wide-53.md`. Code: `research/lib/wide53.py`. One real run. Inputs:
desktop cache (CFTC TFF zips; Yahoo daily files cached 2026-11-12, read as cached, no new
Yahoo request; US equity implied-volatility index (P10 a) history cached 2026-11-12), read to 2025-10-31.

- TFF Treasury reports: 042601 991 (2006-06-13 ..), 044601 991 (2006-06-13 ..), 043602 991 (2006-06-13 ..), 020601 991 (2006-06-13 ..), 020604 797 (2010-03-02 ..), 043607 486 (2016-03-08 ..)
- TLT bars 5854 (2002-07-30 .. 2025-10-31); share of gate rows with B > 0 (net short) 0.70
- smoothing screen (Treasury lev net short / OI, weekly, first differences): n 990, acf1 -0.08, acf2 +0.04, VR(6) 0.90, zero share 0.00, class raw (-)
- dose 2006-06-16 .. 2025-09-26: 991 weeks, gaps > 1 week 2; SD 0.1438; on gate rows mean +0.1018, SD 0.1437
- lag-1 acf 0.995; |end - start| / SD 2.63; surrogate family iaaft; gating True
- gate rows 886 (2008-06-20 .. 2025-09-26); rows with all 40 shifted doses defined 714
- corr(dose, c52) -0.177, corr(dose, rv4) -0.022 on gate rows
- rho_k: 27: +0.89, 29: +0.88, 31: +0.88, 33: +0.87, 35: +0.86, 37: +0.85, 39: +0.85, 41: +0.84, 43: +0.83, 45: +0.82, 47: +0.82, 49: +0.81, 51: +0.80, 53: +0.79, 55: +0.77, 57: +0.76, 59: +0.76, 61: +0.75, 63: +0.74, 65: +0.73, 67: +0.72, 69: +0.71, 71: +0.70, 73: +0.69, 75: +0.68, 77: +0.67, 79: +0.66, 81: +0.64, 83: +0.63, 85: +0.62, 87: +0.62, 89: +0.61, 91: +0.60, 93: +0.59, 95: +0.59, 97: +0.58, 99: +0.57, 101: +0.57, 103: +0.56, 105: +0.56
- regime, cut 2017-01-01: W87 regime check: dose from-2017-01-01 shift +1.53 SD, outcome -0.23 SD, r_break -0.087; favours b < 0, predicted b > 0: no flag.
- regime, cut 2009-01-01 (shown): W87 regime check: dose from-2009-01-01 shift +1.08 SD, outcome -0.87 SD, r_break -0.029; favours b < 0, predicted b > 0: no flag.
- **Gate: b -0.1804 ln-variance units per unit of the dose (-0.0259 per SD 0.1437 on the gate rows), NW t -0.77 (predicted b > 0), 886 rows; rank of t 23 of 41 (shifted), 27 of 41 (iaaft surrogates, gating: True). Pass: False.**
- Shown, not gating: rank of t among 40 `phase` surrogates: 27 of 41.
- Replication: not run (the gate failed)

## Nulls

| Family | SD | share abs t >= 2 | 5% | median | 95% | min | max |
|---|---:|---:|---:|---:|---:|---:|---:|
| shifted | 0.59 | 0.07 | -2.06 | -0.68 | -0.26 | -2.40 | -0.13 |
| iaaft | 1.93 | 0.35 | -3.42 | +0.16 | +2.48 | -3.76 | +3.28 |
| phase | 1.74 | 0.20 | -2.56 | +0.09 | +3.50 | -4.18 | +3.89 |

Shifted t_k: 27: -1.54, 29: -1.38, 31: -1.27, 33: -1.27, 35: -1.26, 37: -1.29, 39: -1.28, 41: -1.24, 43: -1.24, 45: -1.16, 47: -1.10, 49: -1.46, 51: -2.15, 53: -2.40, 55: -2.06, 57: -1.68, 59: -1.37, 61: -0.97, 63: -0.57, 65: -0.45, 67: -0.39, 69: -0.30, 71: -0.27, 73: -0.30, 75: -0.34, 77: -0.29, 79: -0.13, 81: -0.13, 83: -0.28, 85: -0.46, 87: -0.62, 89: -0.75, 91: -0.61, 93: -0.53, 95: -0.45, 97: -0.37, 99: -0.39, 101: -0.59, 103: -0.74, 105: -0.55

## Shown cells (not gating)

| Cell | b | t | rows |
|---|---:|---:|---:|
| 1. Horizon 1 week (bars T+7 .. T+14; NW 0) | -0.2873 | -1.45 | 886 |
| 2. Horizon 13 weeks (NW 12) | -0.1600 | -0.45 | 877 |
| 3. No rv52 | -0.1569 | -0.69 | 886 |
| 4. No controls | -0.2288 | -0.81 | 886 |
| 5. 10-year note only as the dose | +0.0246 | +0.14 | 886 |
| 6a. Rows 2008-06 .. 2017-01 | -0.3943 | -0.67 | 446 |
| 6b. Rows 2017-02 .. 2025-09 | -0.0113 | -0.03 | 440 |
| 7. Without rows 2020-01 .. 2020-04 | -0.2851 | -1.35 | 869 |
| 8. Level outcome RV (not log) | +0.0001 | +0.07 | 886 |
| 9. Downside cell: ln sum of squared negative daily returns | -0.1865 | -0.64 | 886 |
| 10. Return cell: ln(exit / entry), controls c4, c52, rv4 | -0.0115 | -0.74 | 886 |
