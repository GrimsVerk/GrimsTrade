# W108 `strike-idleness` (strike-idleness-1; card research/cards/strike-idleness-1.md)

Code `research/lib/strike1.py`, one real run. Inputs: BLS work stoppages flat files under `<cache>/strike-idleness-1/` (retrieved 2026-12-08; source U.S. Bureau of Labor Statistics; BLS.gov cannot vouch for the data or analyses derived from these data after the data have been retrieved from BLS.gov), cached French factors and P8 BLS LNS14000000 (no Yahoo file).

## Dry run (as pushed before the real run)

- BLS WSU001 monthly 1981-01 .. 2026-10 (550), annual 1947 .. 2025 (79); French Mkt-RF to 2025-10
- dose 1982-01 .. 2025-08: 524 periods, gaps > 1 0; SD 0.9776; on gate rows mean -0.1516, SD 1.0543
- lag-1 acf 0.975; |end - start| / SD 1.05; surrogate family iaaft; gating True
- gate rows 421 (1990-08 .. 2025-08); rows with all 40 shifted doses defined 421
- corr(dose, c12) -0.046, corr(dose, rv) +0.040 on gate rows
- rho_k: 25: +0.11, 27: +0.11, 29: +0.12, 31: +0.15, 33: +0.19, 35: +0.25, 37: +0.31, 39: +0.36, 41: +0.39, 43: +0.39, 45: +0.38, 47: +0.36, 49: +0.34, 51: +0.31, 53: +0.29, 55: +0.29, 57: +0.28, 59: +0.24, 61: +0.20, 63: +0.17, 65: +0.13, 67: +0.10, 69: +0.06, 71: +0.04, 73: +0.05, 75: +0.07, 77: +0.08, 79: +0.08, 81: +0.10, 83: +0.11, 85: +0.12, 87: +0.14, 89: +0.14, 91: +0.15, 93: +0.13, 95: +0.11, 97: +0.07, 99: -0.00, 101: -0.08, 103: -0.16
- regime, cut 2008-02-01: W108 regime check: dose from-2008-02-01 shift +0.44 SD, outcome +0.07 SD, r_break +0.007; favours b > 0, predicted b > 0: no flag.
- regime, cut 2009-01-01 (shown): W108 regime check: dose from-2009-01-01 shift +0.47 SD, outcome +0.18 SD, r_break +0.021; favours b > 0, predicted b > 0: FLAG (easy side).
- smoothing screen (strike-idleness): n 523, acf1 +0.34, acf2 +0.21, VR(6) 2.08, zero share 0.01, class smoothed (1b 1c 3a)

## Gate

- b +0.00498 per dose unit (+0.00525 per SD 1.0543), NW t +0.02, n 421
- rank of t among 41 earlier-dose calendars (most positive = 1): 18 (median -0.17, SD 1.02, 5-95% -1.50 .. +1.49)
- rank among 41 iaaft surrogates (gating): 21 (median +0.04, SD 1.12)
- rank among 41 phase surrogates (shown): 22 (median +0.11, SD 1.27)
- **FAIL**

## Shown cells (not gating)

- 1. horizon 12 months, NW 12: b +1.2963, t +0.79, n 410
- 2. workers involved (WSU010): b +0.0194, t +0.08, n 421
- 3. no controls: b +0.0037, t +0.02, n 421
- 4. newest month m: b -0.0112, t -0.06, n 421
- 5. rows 1990-08 .. 2008-01: b -0.4129, t -0.89, n 210; rows 2008-02 .. 2025-08: b +0.1218, t +0.55, n 211
- 6. without 2008-09 .. 2009-06: b +0.0222, t +0.11, n 411
- 7. annual step dose, rows 1966-09 .. 2025-08: b +0.1532, t +0.86, n 708
- 8. residual on the unemployment gap: b +0.1246, t +0.58, n 421

Earlier-dose t's: 25: -0.24, 27: +0.24, 29: +0.13, 31: -0.35, 33: -1.33, 35: -1.79, 37: -1.14, 39: -1.25, 41: -1.07, 43: -1.31, 45: -0.95, 47: -0.47, 49: -0.08, 51: +0.43, 53: +0.50, 55: +0.83, 57: +1.24, 59: +1.74, 61: +1.41, 63: +1.48, 65: +0.71, 67: +0.26, 69: -0.31, 71: -0.09, 73: -0.70, 75: -1.48, 77: -0.92, 79: -0.76, 81: -0.78, 83: -1.56, 85: -1.49, 87: -1.13, 89: -0.63, 91: -0.08, 93: +0.13, 95: +0.39, 97: +0.74, 99: +1.33, 101: +1.44, 103: +1.65
