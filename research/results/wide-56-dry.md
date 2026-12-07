# wide-56 dry run (W89): no outcome statistic beyond the regime line

## W89
- TIC S Grand Total flow months 1977-01 .. 2023-01 (553); French Mkt-RF months 1926-07 .. 2025-10
- dose 1977-05 .. 2023-03: 551 months; SD 0.0351; on gate rows mean +0.0095, SD 0.0256; share of gate rows with D > 0 0.70
- lag-1 acf 0.915; |end - start| / SD 2.21; surrogate family iaaft; gating True
- gate rows 448 (1985-12 .. 2023-03); rows with all 40 shifted doses defined 448
- corr(D, c12) +0.217, corr(D, rv) +0.033 on gate rows
- rho_k: 25: +0.08, 27: +0.06, 29: +0.03, 31: -0.03, 33: +0.02, 35: +0.04, 37: +0.06, 39: +0.08, 41: +0.11, 43: +0.11, 45: +0.13, 47: +0.27, 49: +0.32, 51: +0.27, 53: +0.15, 55: +0.08, 57: +0.06, 59: +0.11, 61: +0.19, 63: +0.20, 65: +0.15, 67: +0.17, 69: +0.22, 71: +0.26, 73: +0.25, 75: +0.23, 77: +0.15, 79: +0.05, 81: +0.05, 83: +0.10, 85: +0.11, 87: +0.09, 89: +0.07, 91: +0.09, 93: +0.10, 95: +0.19, 97: +0.31, 99: +0.30, 101: +0.20, 103: +0.08
- regime, cut 2005-01-01: W89 regime check: dose from-2005-01-01 shift -0.48 SD, outcome +0.02 SD, r_break -0.003; favours b < 0, predicted b > 0: no flag.
- regime, cut 2009-01-01 (shown): W89 regime check: dose from-2009-01-01 shift -0.49 SD, outcome +0.16 SD, r_break -0.019; favours b < 0, predicted b > 0: no flag.
- smoothing screen (D, monthly, first differences): n 550, acf1 +0.36, acf2 -0.01, VR(6) 1.18, zero share 0.00, class mild (3a)
