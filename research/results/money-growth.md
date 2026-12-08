# W106 `money-growth` (money-growth-1; card research/cards/money-growth-1.md)

Code `research/lib/moneygrowth1.py`, one real run. Input: Philadelphia Fed Real-Time Data Set, M2 (`<cache>/money-growth-1/phil/2026-12-08/`; the Board's H.6 numbers as known), cached French factors (no Yahoo file, no FRED / ALFRED file).

## Dry run (as pushed before the real run)

- RTDSM M2 vintages 1971Q2 .. 2026Q4 (223); real-time dose rows 1973-01 .. 2025-08
- dose 1973-01 .. 2025-08: 632 periods, gaps > 1 0; SD 3.6342; on gate rows mean -0.4120, SD 3.9310
- lag-1 acf 0.971; |end - start| / SD 1.13; surrogate family iaaft; gating True
- gate rows 529 (1981-08 .. 2025-08); rows with all 40 shifted doses defined 529
- corr(dose, c12) +0.057, corr(dose, rv) +0.302 on gate rows
- rho_k: 25: -0.10, 27: -0.16, 29: -0.20, 31: -0.23, 33: -0.23, 35: -0.22, 37: -0.19, 39: -0.16, 41: -0.12, 43: -0.08, 45: -0.05, 47: -0.02, 49: +0.01, 51: +0.03, 53: +0.04, 55: +0.05, 57: +0.06, 59: +0.06, 61: +0.06, 63: +0.06, 65: +0.05, 67: +0.02, 69: +0.00, 71: -0.03, 73: -0.06, 75: -0.09, 77: -0.11, 79: -0.13, 81: -0.13, 83: -0.13, 85: -0.13, 87: -0.12, 89: -0.12, 91: -0.11, 93: -0.11, 95: -0.11, 97: -0.10, 99: -0.09, 101: -0.07, 103: -0.06
- regime, cut 2004-01-01: W106 regime check: dose from-2004-01-01 shift +0.09 SD, outcome +0.03 SD, r_break +0.001; favours b > 0, predicted b > 0: no flag.
- regime, cut 2009-01-01 (shown): W106 regime check: dose from-2009-01-01 shift +0.17 SD, outcome +0.16 SD, r_break +0.006; favours b > 0, predicted b > 0: no flag.
- smoothing screen (money-growth): n 631, acf1 -0.00, acf2 -0.00, VR(6) 1.30, zero share 0.67, class stale (2)

## Gate

- b +0.00393 per dose unit (+0.01545 per SD 3.9310), NW t +0.08, n 529
- rank of t among 41 earlier-dose calendars (most positive = 1): 10 (median -0.43, SD 0.75, 5-95% -1.85 .. +0.88)
- rank among 41 iaaft surrogates (gating): 25 (median +0.21, SD 0.72)
- rank among 41 phase surrogates (shown): 20 (median -0.07, SD 0.91)
- **FAIL**
- dose SD on gate rows 3.931 percentage points of 12-month growth

## Shown cells (not gating)

- 1. horizon 12 months, NW 12: b -0.1744, t -0.37, n 518
- 2. no controls: b +0.0196, t +0.42, n 529
- 3. rows 1981-08 .. 1993-12: b +0.0032, t +0.02, n 149; rows 1994-01 .. 2025-08: b +0.0032, t +0.06, n 380
- 4. today's vintage (2026Q4): rows 1970-01 .. 1993-12 b -0.0143, t -0.17, n 288; gate rows b +0.0152, t +0.28, n 529
- 5. without 2020-03 .. 2021-12: b -0.0719, t -1.11, n 507
- 6. without 2008-09 .. 2009-06: b -0.0138, t -0.26, n 519
- 7. raw g(L), not demeaned: b +0.0102, t +0.21, n 529

Earlier-dose t's: 25: -0.92, 27: -0.83, 29: -0.74, 31: -0.37, 33: -0.14, 35: -0.31, 37: -0.42, 39: -0.14, 41: -0.12, 43: -0.73, 45: -0.84, 47: -0.48, 49: -0.44, 51: -0.53, 53: -0.09, 55: -0.27, 57: -0.36, 59: -0.51, 61: -0.81, 63: -0.57, 65: -1.03, 67: -0.56, 69: -0.38, 71: -1.29, 73: -1.48, 75: -2.12, 77: -1.90, 79: -1.84, 81: -1.24, 83: -0.72, 85: -0.15, 87: +0.43, 89: +0.17, 91: +0.30, 93: +0.33, 95: +0.66, 97: +1.02, 99: +0.88, 101: +0.78, 103: +0.95
