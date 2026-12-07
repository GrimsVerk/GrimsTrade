# wide-52 dry run (W84, W85): no outcome statistic

## W84
funding payments read 6393 (2020-01-01 .. 2025-10-31); payments per 28-day window min 86, max 87
share of payments at the 0.01% default rate 0.38; share negative 0.13; largest F +0.958 (annual rate) in the window to 2021-02-26
smoothing screen (BTCUSDT 8-hourly funding rate, first differences): n 6392, acf1 -0.35, acf2 -0.04, VR(6) 0.29, zero share 0.29, class stale (2)
dose 2020-01-31 .. 2025-10-03: 297 weeks, gaps > 1 week 0; SD 0.1652; on gate rows mean +0.1254, SD 0.1643
lag-1 acf 0.953; |end - start| / SD 1.08; surrogate family iaaft; gating True
gate rows 249 (2021-01-01 .. 2025-10-03); rows with all 40 shifted doses defined 249
corr(dose, c52) +0.575, corr(dose, rv4) +0.392 on gate rows
rho_k: 9: +0.47, 10: +0.41, 11: +0.37, 12: +0.32, 13: +0.26, 14: +0.19, 15: +0.13, 16: +0.08, 17: +0.05, 18: +0.03, 19: +0.02, 20: +0.02, 21: +0.02, 22: +0.02, 23: +0.03, 24: +0.04, 25: +0.06, 26: +0.09, 27: +0.11, 28: +0.13, 29: +0.14, 30: +0.13, 31: +0.13, 32: +0.13, 33: +0.14, 34: +0.16, 35: +0.17, 36: +0.18, 37: +0.16, 38: +0.14, 39: +0.10, 40: +0.06, 41: +0.02, 42: -0.01, 43: -0.03, 44: -0.03, 45: -0.02, 46: -0.00, 47: +0.02, 48: +0.04
regime, cut 2023-01-01: W84 regime check: dose from-2023-01-01 shift -0.56 SD, outcome -1.10 SD, r_break +0.151; favours b > 0, predicted b > 0: FLAG (easy side).
regime, cut 2009-01-01 (shown): W84 regime check: n/a (0 rows before 2009-01-01, 249 from it; needs 24 a side).

## W85
COT gold reports 1867 (1986-01-15 .. 2025-09-23); weekly gaps > 1 week in the full dose series 165 (pre-1992 twice-monthly reports and shutdown windows)
GLD bars 5272 (2004-11-18 .. 2025-10-31); share of gate rows with non-commercials net long 0.99
smoothing screen (gold |NC net| / OI, weekly, first differences): n 1864, acf1 +0.05, acf2 -0.10, VR(6) 0.78, zero share 0.00, class raw (-)
dose 1986-01-17 .. 2025-09-26: 1865 weeks, gaps > 1 week 165; SD 0.1394; on gate rows mean +0.3416, SD 0.1164
lag-1 acf 0.941; |end - start| / SD 3.09; surrogate family iaaft; gating True
gate rows 1020 (2005-11-25 .. 2025-09-26); rows with all 40 shifted doses defined 848
corr(dose, c52) +0.630, corr(dose, rv4) +0.128 on gate rows
rho_k: 27: +0.37, 29: +0.32, 31: +0.28, 33: +0.24, 35: +0.22, 37: +0.20, 39: +0.18, 41: +0.15, 43: +0.12, 45: +0.09, 47: +0.05, 49: +0.04, 51: +0.03, 53: +0.03, 55: +0.03, 57: +0.04, 59: +0.06, 61: +0.08, 63: +0.08, 65: +0.08, 67: +0.07, 69: +0.08, 71: +0.06, 73: +0.03, 75: +0.02, 77: +0.01, 79: +0.01, 81: -0.00, 83: +0.00, 85: +0.02, 87: +0.02, 89: -0.01, 91: -0.04, 93: -0.04, 95: -0.03, 97: -0.05, 99: -0.07, 101: -0.07, 103: -0.06, 105: -0.06
regime, cut 2009-01-01: W85 regime check: dose from-2009-01-01 shift +0.16 SD, outcome -1.13 SD, r_break -0.024; favours b < 0, predicted b > 0: no flag.
regime, cut 2016-01-01 (shown): W85 regime check: dose from-2016-01-01 shift +0.43 SD, outcome -0.76 SD, r_break -0.082; favours b < 0, predicted b > 0: no flag.
