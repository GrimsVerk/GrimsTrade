# news-uncertainty-1 dry run (dose, nulls, regime lines; no dose-outcome fit at shift 0)

## W111 `news-uncertainty`

- EPU `Main News Index` 1900-01 .. 2025-08 (1508 months, non-positive values 0); legacy news index 1985-01 .. 2025-08; EMV 1985-01 .. 2025-08; SF Fed sentiment months 1980-01 .. 2025-08
- source check, 1985-01 .. 2025-08 (main against legacy news index): 488 common months; corr(ln main, ln legacy) 1.0000; log ratio mean +0.0000, max abs 0.0000
- dose 1905-01 .. 2025-08: 1448 periods, gaps > 1 0; SD 0.3111; on gate rows mean +0.0298, SD 0.3160
- lag-1 acf 0.674; |end - start| / SD 2.20; surrogate family iaaft; gating False
- gate rows 1180 (1927-05 .. 2025-08); rows with all 40 shifted doses defined 1180
- corr(dose, c12) -0.253, corr(dose, rv) +0.392 on gate rows
- rho_k: 25: +0.14, 27: +0.11, 29: +0.11, 31: +0.06, 33: +0.05, 35: +0.05, 37: -0.00, 39: -0.03, 41: -0.08, 43: -0.08, 45: -0.09, 47: -0.08, 49: -0.10, 51: -0.11, 53: -0.06, 55: -0.05, 57: -0.05, 59: -0.03, 61: -0.02, 63: -0.02, 65: -0.03, 67: -0.03, 69: -0.06, 71: -0.00, 73: -0.01, 75: -0.03, 77: -0.02, 79: -0.00, 81: +0.01, 83: +0.06, 85: +0.06, 87: +0.08, 89: +0.11, 91: +0.12, 93: +0.12, 95: +0.15, 97: +0.15, 99: +0.13, 101: +0.15, 103: +0.13
- regime, cut 1976-07-01: W111 regime check: dose from-1976-07-01 shift +0.08 SD, outcome +0.01 SD, r_break +0.000; favours b > 0, predicted b > 0: no flag. Pre-window check (descriptive): dose gap -0.45 SD against the gate rows (103 values in the 103 periods before the window); shifted median t -0.30, window-rotation median t -0.37 (40 rotations); shifted median against the side the regime shifts favour.
- regime, cut 2009-01-01 (shown): W111 regime check: dose from-2009-01-01 shift +0.34 SD, outcome +0.12 SD, r_break +0.006; favours b > 0, predicted b > 0: FLAG (easy side).
- regime, cut 1985-01-01 (shown): W111 regime check: dose from-1985-01-01 shift +0.06 SD, outcome +0.03 SD, r_break +0.000; favours b > 0, predicted b > 0: no flag.
- smoothing screen (news-uncertainty): n 1447, acf1 -0.31, acf2 -0.06, VR(6) 0.31, zero share 0.00, class raw (-)
