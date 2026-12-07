# wide-61 dry run (doses, nulls, regime lines, screens; no dose-outcome fit)

## W101 `invest-rate`

- RTDSM vintages 1965Q4 .. 2026Q4 (245); real-time dose rows 1965-10 .. 2025-08
- dose 1965-10 .. 2025-08: 719 periods, gaps > 1 0; SD 0.0805; on gate rows mean +0.0569, SD 0.0852
- lag-1 acf 0.984; |end - start| / SD 0.26; surrogate family phase; gating True
- gate rows 616 (1974-05 .. 2025-08); rows with all 40 shifted doses defined 616
- corr(dose, c12) -0.055, corr(dose, rv) +0.174 on gate rows
- rho_k: 25: +0.41, 27: +0.38, 29: +0.35, 31: +0.32, 33: +0.31, 35: +0.28, 37: +0.26, 39: +0.25, 41: +0.23, 43: +0.22, 45: +0.21, 47: +0.19, 49: +0.17, 51: +0.15, 53: +0.14, 55: +0.12, 57: +0.10, 59: +0.09, 61: +0.07, 63: +0.05, 65: +0.03, 67: +0.00, 69: -0.02, 71: -0.05, 73: -0.08, 75: -0.11, 77: -0.14, 79: -0.17, 81: -0.20, 83: -0.23, 85: -0.26, 87: -0.29, 89: -0.32, 91: -0.36, 93: -0.39, 95: -0.41, 97: -0.43, 99: -0.45, 101: -0.46, 103: -0.46
- regime, cut 2000-01-01: W101 regime check: dose from-2000-01-01 shift +0.09 SD, outcome -0.03 SD, r_break -0.001; favours b < 0, predicted b < 0: no flag.
- regime, cut 2009-01-01 (shown): W101 regime check: dose from-2009-01-01 shift -0.27 SD, outcome +0.16 SD, r_break -0.010; favours b < 0, predicted b < 0: FLAG (easy side).
- smoothing screen (invest-rate): n 718, acf1 -0.00, acf2 -0.00, VR(6) 1.10, zero share 0.67, class stale (2)

## W102 `public-capital`

- FRED government investment quarters 319, stock years 1925 .. 2024; dose rows 1947-10 .. 2025-08
- dose 1947-10 .. 2025-08: 935 periods, gaps > 1 0; SD 0.2440; on gate rows mean -9.5985, SD 0.2110
- lag-1 acf 0.995; |end - start| / SD 2.29; surrogate family iaaft; gating True
- gate rows 832 (1956-05 .. 2025-08); rows with all 40 shifted doses defined 832
- corr(dose, c12) -0.093, corr(dose, rv) -0.366 on gate rows
- rho_k: 25: +0.93, 27: +0.92, 29: +0.92, 31: +0.91, 33: +0.90, 35: +0.89, 37: +0.89, 39: +0.88, 41: +0.87, 43: +0.87, 45: +0.86, 47: +0.86, 49: +0.85, 51: +0.84, 53: +0.84, 55: +0.83, 57: +0.82, 59: +0.81, 61: +0.80, 63: +0.79, 65: +0.77, 67: +0.76, 69: +0.74, 71: +0.72, 73: +0.71, 75: +0.69, 77: +0.68, 79: +0.66, 81: +0.64, 83: +0.62, 85: +0.60, 87: +0.57, 89: +0.55, 91: +0.52, 93: +0.49, 95: +0.46, 97: +0.44, 99: +0.41, 101: +0.38, 103: +0.35
- regime, cut 1991-01-01: W102 regime check: dose from-1991-01-01 shift -1.31 SD, outcome +0.08 SD, r_break -0.027; favours b < 0, predicted b > 0: no flag.
- regime, cut 2009-01-01 (shown): W102 regime check: dose from-2009-01-01 shift -1.67 SD, outcome +0.18 SD, r_break -0.056; favours b < 0, predicted b > 0: no flag.
- smoothing screen (public-capital): n 934, acf1 -0.00, acf2 -0.00, VR(6) 1.12, zero share 0.83, class stale (2)
