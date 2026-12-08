# wide-62 dry run (doses, nulls, regime lines, screens; no dose-outcome fit)

## W103 `profit-disagreement`

- SPF surveys 1968Q4 .. 2026Q4 (233); French Mkt-RF to 2025-10
- dose 1968-12 .. 2025-08: 681 periods, gaps > 1 0; SD 0.5112; on gate rows mean +2.3217, SD 0.5290
- lag-1 acf 0.834; |end - start| / SD 0.19; surrogate family phase; gating True
- gate rows 578 (1977-07 .. 2025-08); rows with all 40 shifted doses defined 578
- corr(dose, c12) -0.122, corr(dose, rv) +0.020 on gate rows
- rho_k: 25: +0.27, 27: +0.30, 29: +0.29, 31: +0.28, 33: +0.28, 35: +0.26, 37: +0.24, 39: +0.21, 41: +0.15, 43: +0.10, 45: +0.09, 47: +0.13, 49: +0.14, 51: +0.14, 53: +0.15, 55: +0.19, 57: +0.25, 59: +0.23, 61: +0.22, 63: +0.22, 65: +0.23, 67: +0.22, 69: +0.18, 71: +0.15, 73: +0.14, 75: +0.14, 77: +0.11, 79: +0.11, 81: +0.13, 83: +0.13, 85: +0.13, 87: +0.14, 89: +0.16, 91: +0.16, 93: +0.12, 95: +0.14, 97: +0.13, 99: +0.11, 101: +0.14, 103: +0.12
- regime, cut 2001-07-01: W103 regime check: dose from-2001-07-01 shift -0.61 SD, outcome +0.01 SD, r_break -0.001; favours b < 0, predicted b > 0: no flag.
- regime, cut 2009-01-01 (shown): W103 regime check: dose from-2009-01-01 shift -0.74 SD, outcome +0.17 SD, r_break -0.028; favours b < 0, predicted b > 0: no flag.
- smoothing screen (profit-disagreement): n 680, acf1 -0.00, acf2 -0.00, VR(6) 0.57, zero share 0.67, class stale (2)

## W104 `anxious-index`

- SPF RECESS2 surveys 1968Q4 .. 2026Q4 (233)
- dose 1968-12 .. 2025-08: 681 periods, gaps > 1 0; SD 15.5301; on gate rows mean +19.1369, SD 14.9110
- lag-1 acf 0.926; |end - start| / SD 1.18; surrogate family iaaft; gating True
- gate rows 578 (1977-07 .. 2025-08); rows with all 40 shifted doses defined 578
- corr(dose, c12) -0.363, corr(dose, rv) +0.284 on gate rows
- rho_k: 25: -0.01, 27: -0.05, 29: -0.07, 31: -0.09, 33: -0.11, 35: -0.13, 37: -0.16, 39: -0.22, 41: -0.24, 43: -0.26, 45: -0.24, 47: -0.21, 49: -0.19, 51: -0.17, 53: -0.14, 55: -0.10, 57: -0.06, 59: -0.01, 61: +0.02, 63: +0.03, 65: +0.04, 67: +0.05, 69: +0.07, 71: +0.07, 73: +0.06, 75: +0.05, 77: +0.02, 79: +0.01, 81: +0.01, 83: +0.04, 85: +0.04, 87: +0.01, 89: -0.01, 91: -0.02, 93: -0.00, 95: -0.01, 97: -0.04, 99: -0.09, 101: -0.13, 103: -0.14
- regime, cut 2001-07-01: W104 regime check: dose from-2001-07-01 shift -0.07 SD, outcome +0.01 SD, r_break -0.000; favours b < 0, predicted b > 0: no flag.
- regime, cut 2009-01-01 (shown): W104 regime check: dose from-2009-01-01 shift +0.02 SD, outcome +0.17 SD, r_break +0.001; favours b > 0, predicted b > 0: no flag.
- smoothing screen (anxious-index): n 680, acf1 -0.00, acf2 -0.00, VR(6) 1.07, zero share 0.67, class stale (2)
- corr(W103 dose, W104 dose) on gate rows +0.405
