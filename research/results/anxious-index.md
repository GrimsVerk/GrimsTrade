# W104 `anxious-index` (wide-62; card research/cards/wide-62.md)

Code `research/lib/wide62.py`, one real run. Inputs: SPF files under `<cache>/philly-spf/2026-11-19/` and `<cache>/wide-62/` (downloaded 2026-12-07), cached French factors (no Yahoo file).

## Dry run (as pushed before the real run)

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

## Gate

- b +0.00275 per dose unit (+0.04106 per SD 14.9110), NW t +0.20, n 578
- rank of t among 41 earlier-dose calendars (most positive = 1): 29 (median +0.61, SD 0.94, 5-95% -0.70 .. +2.25)
- rank among 41 iaaft surrogates (gating): 19 (median -0.05, SD 1.18)
- rank among 41 phase surrogates (shown): 19 (median +0.08, SD 1.15)
- **FAIL**

## Shown cells (not gating)

- 1. horizon 12 months, NW 12: b +0.0458, t +0.45, n 567
- 2. RECESS1: b -0.0049, t -0.50, n 578
- 3. mean RECESS2 .. RECESS4: b +0.0116, t +0.59, n 578
- 4. no controls: b +0.0054, t +0.38, n 578
- 5. rows 1977-07 .. 1990-06: b -0.0047, t -0.21, n 156; rows 1990-07 .. 2025-08: b +0.0126, t +0.69, n 422
- 6. without 2008-09 .. 2009-06: b -0.0014, t -0.10, n 568
- 7. detrended (minus the previous 40 surveys): b -0.0018, t -0.13, n 561
- 8. logit of RECESS2 / 100: b +0.0658, t +0.30, n 578

Earlier-dose t's: 25: -0.29, 27: -0.23, 29: +0.53, 31: +1.02, 33: +1.64, 35: +1.20, 37: +1.41, 39: +0.85, 41: +0.91, 43: +0.59, 45: +2.25, 47: +2.26, 49: +2.55, 51: +1.73, 53: +1.57, 55: +1.07, 57: +2.16, 59: +1.73, 61: +1.91, 63: +1.11, 65: +0.47, 67: -0.04, 69: +0.46, 71: -0.06, 73: +0.05, 75: -0.22, 77: -0.59, 79: -1.44, 81: -0.82, 83: -0.69, 85: -0.50, 87: -0.09, 89: +0.50, 91: +0.44, 93: +0.96, 95: +0.63, 97: +1.24, 99: +0.57, 101: +0.80, 103: +0.40
