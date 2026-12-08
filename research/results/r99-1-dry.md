# r99-1 dry run (R99 doses, nulls, regime lines, screens; no dose-outcome fit)

- C3 x months 1959-01 .. 2020-09 (741); credit-denominator x 1981-11 .. 2020-09 (467); local Mkt 1977-01 .. 2025-12 (588); bill publisher B 1950-01 .. 2017-04, BoC V122531 2005-01 .. 2026-11
- gate rows with a dose: 1977-11 .. 2008-12 (374); all rows with a dose: 1977-11 .. 2020-09 (515)
- gate (rows <= 2008-12, dose to 2008-12):
- dose 1969-01 .. 2008-12: 480 periods, gaps > 1 0; SD 0.3271; on gate rows mean -0.1411, SD 0.3547
- lag-1 acf 0.982; |end - start| / SD 0.22; surrogate family phase; gating True
- gate rows 374 (1977-11 .. 2008-12); rows with all 40 shifted doses defined 374
- corr(dose, c12) +0.059, corr(dose, rv) -0.192 on gate rows
- rho_k: 25: +0.67, 27: +0.64, 29: +0.61, 31: +0.58, 33: +0.55, 35: +0.52, 37: +0.48, 39: +0.44, 41: +0.41, 43: +0.38, 45: +0.35, 47: +0.32, 49: +0.29, 51: +0.27, 53: +0.24, 55: +0.22, 57: +0.20, 59: +0.18, 61: +0.16, 63: +0.14, 65: +0.12, 67: +0.10, 69: +0.08, 71: +0.06, 73: +0.04, 75: +0.02, 77: +0.01, 79: +0.00, 81: -0.00, 83: -0.01, 85: -0.02, 87: -0.03, 89: -0.04, 91: -0.05, 93: -0.07, 95: -0.08, 97: -0.09, 99: -0.11, 101: -0.13, 103: -0.14
- regime, cut 1993-06-30: R99 regime check: dose from-1993-06-30 shift +0.55 SD, outcome +0.05 SD, r_break +0.006; favours b > 0, predicted b > 0: no flag.
- smoothing screen (bank-safe-share (Canada)): n 479, acf1 -0.14, acf2 -0.02, VR(6) 0.74, zero share 0.00, class raw (-)
- all rows (dose to 2025-08; shown):
- dose 1969-01 .. 2020-09: 621 periods, gaps > 1 0; SD 0.3128; on gate rows mean -0.1821, SD 0.3329
- lag-1 acf 0.972; |end - start| / SD 0.04; surrogate family phase; gating True
- gate rows 515 (1977-11 .. 2020-09); rows with all 40 shifted doses defined 515
- corr(dose, c12) +0.027, corr(dose, rv) -0.002 on gate rows
- rho_k: 25: +0.59, 27: +0.56, 29: +0.53, 31: +0.51, 33: +0.48, 35: +0.45, 37: +0.42, 39: +0.39, 41: +0.35, 43: +0.33, 45: +0.29, 47: +0.26, 49: +0.24, 51: +0.21, 53: +0.18, 55: +0.16, 57: +0.14, 59: +0.12, 61: +0.10, 63: +0.09, 65: +0.08, 67: +0.07, 69: +0.06, 71: +0.04, 73: +0.04, 75: +0.03, 77: +0.03, 79: +0.04, 81: +0.04, 83: +0.04, 85: +0.04, 87: +0.03, 89: +0.03, 91: +0.03, 93: +0.02, 95: +0.01, 97: +0.00, 99: -0.01, 101: -0.03, 103: -0.05
- regime, cut 2009-01-01: R99 regime check: dose from-2009-01-01 shift -0.44 SD, outcome +0.08 SD, r_break -0.007; favours b < 0, predicted b > 0: no flag.
- smoothing screen (bank-safe-share (Canada)): n 620, acf1 -0.19, acf2 -0.04, VR(6) 0.62, zero share 0.00, class raw (-)
