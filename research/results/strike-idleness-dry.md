# strike-idleness-1 dry run (dose, nulls, regime lines, screen; no fit)

## W108 `strike-idleness`

- BLS WSU001 monthly 1981-01 .. 2026-10 (550), annual 1947 .. 2025 (79); French Mkt-RF to 2025-10
- dose 1982-01 .. 2025-08: 524 periods, gaps > 1 0; SD 0.9776; on gate rows mean -0.1516, SD 1.0543
- lag-1 acf 0.975; |end - start| / SD 1.05; surrogate family iaaft; gating True
- gate rows 421 (1990-08 .. 2025-08); rows with all 40 shifted doses defined 421
- corr(dose, c12) -0.046, corr(dose, rv) +0.040 on gate rows
- rho_k: 25: +0.11, 27: +0.11, 29: +0.12, 31: +0.15, 33: +0.19, 35: +0.25, 37: +0.31, 39: +0.36, 41: +0.39, 43: +0.39, 45: +0.38, 47: +0.36, 49: +0.34, 51: +0.31, 53: +0.29, 55: +0.29, 57: +0.28, 59: +0.24, 61: +0.20, 63: +0.17, 65: +0.13, 67: +0.10, 69: +0.06, 71: +0.04, 73: +0.05, 75: +0.07, 77: +0.08, 79: +0.08, 81: +0.10, 83: +0.11, 85: +0.12, 87: +0.14, 89: +0.14, 91: +0.15, 93: +0.13, 95: +0.11, 97: +0.07, 99: -0.00, 101: -0.08, 103: -0.16
- regime, cut 2008-02-01: W108 regime check: dose from-2008-02-01 shift +0.44 SD, outcome +0.07 SD, r_break +0.007; favours b > 0, predicted b > 0: no flag.
- regime, cut 2009-01-01 (shown): W108 regime check: dose from-2009-01-01 shift +0.47 SD, outcome +0.18 SD, r_break +0.021; favours b > 0, predicted b > 0: FLAG (easy side).
- smoothing screen (strike-idleness): n 523, acf1 +0.34, acf2 +0.21, VR(6) 2.08, zero share 0.01, class smoothed (1b 1c 3a)
