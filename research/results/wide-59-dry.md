# wide-59 dry run (doses, nulls, regime lines, screens; no dose-outcome fit)

## W97 `shelter-share`

- FRED annual housing / PCE years 1929 .. 2025 (97); French Mkt-RF to 2025-10
- dose 1930-06 .. 2025-08: 1143 periods, gaps > 1 0; SD 0.1206; on gate rows mean -1.9506, SD 0.1128
- lag-1 acf 0.996; |end - start| / SD 0.61; surrogate family phase; gating True
- gate rows 944 (1947-01 .. 2025-08); rows with all 40 shifted doses defined 944
- corr(dose, c12) -0.011, corr(dose, rv) +0.247 on gate rows
- rho_k: 25: +0.94, 27: +0.93, 29: +0.92, 31: +0.92, 33: +0.91, 35: +0.90, 37: +0.89, 39: +0.88, 41: +0.87, 43: +0.86, 45: +0.85, 47: +0.84, 49: +0.83, 51: +0.82, 53: +0.80, 55: +0.79, 57: +0.78, 59: +0.77, 61: +0.75, 63: +0.74, 65: +0.73, 67: +0.71, 69: +0.70, 71: +0.68, 73: +0.67, 75: +0.66, 77: +0.64, 79: +0.63, 81: +0.62, 83: +0.60, 85: +0.59, 87: +0.57, 89: +0.56, 91: +0.55, 93: +0.54, 95: +0.53, 97: +0.52, 99: +0.51, 101: +0.51, 103: +0.50
- regime, cut 1986-05-01: W97 regime check: dose from-1986-05-01 shift +1.27 SD, outcome +0.02 SD, r_break +0.006; favours b > 0, predicted b < 0: no flag.
- regime, cut 2009-01-01 (shown): W97 regime check: dose from-2009-01-01 shift +1.01 SD, outcome +0.16 SD, r_break +0.027; favours b > 0, predicted b < 0: no flag.
- smoothing screen (shelter-share): n 1142, acf1 -0.00, acf2 -0.00, VR(6) 1.01, zero share 0.92, class stale (2)

## W98 `starts-gap`

- RTDSM starts vintages 1968-02 .. 2026-11 (706); real-time dose rows 1973-01 .. 2025-08
- dose 1973-01 .. 2025-08: 632 periods, gaps > 1 0; SD 0.3240; on gate rows mean -0.0124, SD 0.3370
- lag-1 acf 0.991; |end - start| / SD 1.30; surrogate family iaaft; gating True
- gate rows 529 (1981-08 .. 2025-08); rows with all 40 shifted doses defined 529
- corr(dose, c12) +0.218, corr(dose, rv) -0.190 on gate rows
- rho_k: 25: +0.56, 27: +0.51, 29: +0.46, 31: +0.41, 33: +0.36, 35: +0.30, 37: +0.25, 39: +0.20, 41: +0.15, 43: +0.11, 45: +0.07, 47: +0.03, 49: -0.01, 51: -0.04, 53: -0.08, 55: -0.11, 57: -0.14, 59: -0.17, 61: -0.19, 63: -0.21, 65: -0.22, 67: -0.24, 69: -0.26, 71: -0.28, 73: -0.29, 75: -0.30, 77: -0.31, 79: -0.32, 81: -0.33, 83: -0.34, 85: -0.36, 87: -0.37, 89: -0.39, 91: -0.41, 93: -0.42, 95: -0.44, 97: -0.45, 99: -0.46, 101: -0.47, 103: -0.48
- regime, cut 2003-08-01: W98 regime check: dose from-2003-08-01 shift -0.12 SD, outcome +0.04 SD, r_break -0.001; favours b < 0, predicted b < 0: no flag.
- regime, cut 2009-01-01 (shown): W98 regime check: dose from-2009-01-01 shift -0.11 SD, outcome +0.16 SD, r_break -0.004; favours b < 0, predicted b < 0: no flag.
- smoothing screen (starts-gap): n 631, acf1 +0.42, acf2 +0.25, VR(6) 1.98, zero share 0.01, class smoothed (1b 3a)
