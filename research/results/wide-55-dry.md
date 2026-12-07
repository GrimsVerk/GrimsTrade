# wide-55 dry run (doses, nulls, regime lines, screens; no dose-outcome fit)

## W90 `hoard-cost`

- dose 1972-01 .. 2025-08: 644 periods, gaps > 1 0; SD 2.7616; on gate rows mean +2.0832, SD 2.7259
- lag-1 acf 0.983; |end - start| / SD 0.45; surrogate family phase; gating True
- gate rows 608 (1975-01 .. 2025-08); rows with all 40 shifted doses defined 541
- corr(dose, c12) -0.375, corr(dose, v12) -0.082 on gate rows
- rho_k: 25: +0.48, 27: +0.46, 29: +0.43, 31: +0.41, 33: +0.39, 35: +0.38, 37: +0.36, 39: +0.34, 41: +0.33, 43: +0.32, 45: +0.31, 47: +0.30, 49: +0.30, 51: +0.30, 53: +0.31, 55: +0.31, 57: +0.31, 59: +0.31, 61: +0.31, 63: +0.31, 65: +0.31, 67: +0.29, 69: +0.27, 71: +0.24, 73: +0.21, 75: +0.17, 77: +0.14, 79: +0.12, 81: +0.10, 83: +0.08, 85: +0.06, 87: +0.04, 89: +0.03, 91: +0.02, 93: +0.01, 95: -0.00, 97: -0.01, 99: -0.02, 101: -0.02, 103: -0.03
- regime, cut 2000-01-01: W90 regime check: dose from-2000-01-01 shift -1.01 SD, outcome +0.15 SD, r_break -0.038; favours b < 0, predicted b > 0: no flag.
- regime, cut 2009-01-01 (shown): W90 regime check: dose from-2009-01-01 shift -1.02 SD, outcome +0.07 SD, r_break -0.016; favours b < 0, predicted b > 0: no flag.
- smoothing screen (hoard-cost): n 643, acf1 +0.24, acf2 -0.01, VR(6) 1.39, zero share 0.00, class mild (3a)

## W91 `duration-sink`

- dose 2002-12-18 .. 2025-10-29: 1194 periods, gaps > 1 0; SD 1.5675; on gate rows mean +3.8879, SD 1.5629
- lag-1 acf 1.000; |end - start| / SD 1.82; surrogate family iaaft; gating True
- gate rows 1084 (2004-12-22 .. 2025-09-24); rows with all 40 shifted doses defined 1084
- corr(dose, c52) -0.401, corr(dose, rv4) +0.187 on gate rows
- rho_k: 27: +0.98, 29: +0.98, 31: +0.97, 33: +0.97, 35: +0.97, 37: +0.96, 39: +0.96, 41: +0.96, 43: +0.96, 45: +0.95, 47: +0.95, 49: +0.95, 51: +0.94, 53: +0.94, 55: +0.93, 57: +0.93, 59: +0.93, 61: +0.92, 63: +0.92, 65: +0.91, 67: +0.91, 69: +0.90, 71: +0.90, 73: +0.89, 75: +0.89, 77: +0.88, 79: +0.88, 81: +0.87, 83: +0.87, 85: +0.86, 87: +0.86, 89: +0.85, 91: +0.85, 93: +0.84, 95: +0.84, 97: +0.83, 99: +0.82, 101: +0.82, 103: +0.81, 105: +0.81
- regime, cut 2015-01-01: W91 regime check: dose from-2015-01-01 shift +1.56 SD, outcome -0.18 SD, r_break -0.072; favours b < 0, predicted b < 0: FLAG (easy side).
- regime, cut 2009-01-01 (shown): W91 regime check: dose from-2009-01-01 shift +1.56 SD, outcome -0.16 SD, r_break -0.040; favours b < 0, predicted b < 0: FLAG (easy side).
- smoothing screen (duration-sink): n 1193, acf1 +0.09, acf2 +0.16, VR(6) 1.58, zero share 0.00, class raw (-)
