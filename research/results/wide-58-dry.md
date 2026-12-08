# wide-58 dry run (doses, nulls, regime lines, screens; no dose-outcome fit)

## W95 `vault-flow`

- publisher B gold holdings World months 1957-01 .. 2025-08 (824); countries-only (GX010) 824
- dose 1958-04 .. 2025-08: 809 periods, gaps > 1 0; SD 0.0129; on gate rows mean -0.0003, SD 0.0109
- lag-1 acf 0.968; |end - start| / SD 0.78; surrogate family phase; gating True
- gate rows 608 (1975-01 .. 2025-08); rows with all 40 shifted doses defined 608
- corr(dose, c12) -0.120, corr(dose, v12) -0.076 on gate rows
- rho_k: 25: +0.52, 27: +0.54, 29: +0.56, 31: +0.56, 33: +0.56, 35: +0.56, 37: +0.55, 39: +0.54, 41: +0.52, 43: +0.51, 45: +0.49, 47: +0.46, 49: +0.43, 51: +0.40, 53: +0.37, 55: +0.36, 57: +0.34, 59: +0.33, 61: +0.32, 63: +0.31, 65: +0.29, 67: +0.26, 69: +0.24, 71: +0.21, 73: +0.18, 75: +0.16, 77: +0.15, 79: +0.16, 81: +0.16, 83: +0.17, 85: +0.18, 87: +0.19, 89: +0.19, 91: +0.18, 93: +0.16, 95: +0.15, 97: +0.13, 99: +0.11, 101: +0.09, 103: +0.08
- regime, cut 2000-01-01: W95 regime check: dose from-2000-01-01 shift +0.57 SD, outcome +0.15 SD, r_break +0.021; favours b > 0, predicted b > 0: FLAG (easy side).
- regime, cut 2009-01-01 (shown): W95 regime check: dose from-2009-01-01 shift +1.57 SD, outcome +0.07 SD, r_break +0.025; favours b > 0, predicted b > 0: no flag.
- smoothing screen (vault-flow): n 808, acf1 +0.08, acf2 +0.04, VR(6) 1.41, zero share 0.00, class raw (-)

## W96 `wage-cover`

- P8 BEA A576RC / BEA DPCERC monthly months 1959-01 .. 2025-08 (800); French Mkt-RF to 2025-10
- dose 1969-01 .. 2025-08: 680 periods, gaps > 1 0; SD 0.0280; on gate rows mean -0.0257, SD 0.0264
- lag-1 acf 0.960; |end - start| / SD 2.02; surrogate family iaaft; gating True
- gate rows 577 (1977-08 .. 2025-08); rows with all 40 shifted doses defined 577
- corr(dose, c12) +0.030, corr(dose, rv) +0.244 on gate rows
- rho_k: 25: +0.55, 27: +0.52, 29: +0.49, 31: +0.45, 33: +0.41, 35: +0.37, 37: +0.34, 39: +0.30, 41: +0.27, 43: +0.23, 45: +0.20, 47: +0.17, 49: +0.14, 51: +0.12, 53: +0.10, 55: +0.07, 57: +0.05, 59: +0.04, 61: +0.03, 63: +0.01, 65: -0.00, 67: -0.01, 69: -0.02, 71: -0.02, 73: -0.02, 75: -0.04, 77: -0.06, 79: -0.06, 81: -0.07, 83: -0.07, 85: -0.09, 87: -0.11, 89: -0.11, 91: -0.12, 93: -0.13, 95: -0.14, 97: -0.15, 99: -0.18, 101: -0.20, 103: -0.22
- regime, cut 2001-08-01: W96 regime check: dose from-2001-08-01 shift +0.35 SD, outcome +0.02 SD, r_break +0.002; favours b > 0, predicted b > 0: no flag.
- regime, cut 2009-01-01 (shown): W96 regime check: dose from-2009-01-01 shift +0.79 SD, outcome +0.17 SD, r_break +0.030; favours b > 0, predicted b > 0: FLAG (easy side).
- smoothing screen (wage-cover): n 679, acf1 -0.13, acf2 -0.11, VR(6) 0.53, zero share 0.00, class raw (-)
