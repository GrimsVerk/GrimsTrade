# W96 `wage-cover` (wide-58; card research/cards/wide-58.md)

Code `research/lib/wide58.py`, one real run. Inputs under `<cache>/wide-58/` (downloaded 2026-12-07) and cached datahub gold, French factors, Yahoo GLD (no new Yahoo request).

## Dry run (as pushed before the real run)

- P8 BEA A576RC / BEA DPCERC monthly months 1959-01 .. 2025-08 (800); French Mkt-RF to 2025-10
- dose 1969-01 .. 2025-08: 680 periods, gaps > 1 0; SD 0.0280; on gate rows mean -0.0257, SD 0.0264
- lag-1 acf 0.960; |end - start| / SD 2.02; surrogate family iaaft; gating True
- gate rows 577 (1977-08 .. 2025-08); rows with all 40 shifted doses defined 577
- corr(dose, c12) +0.030, corr(dose, rv) +0.244 on gate rows
- rho_k: 25: +0.55, 27: +0.52, 29: +0.49, 31: +0.45, 33: +0.41, 35: +0.37, 37: +0.34, 39: +0.30, 41: +0.27, 43: +0.23, 45: +0.20, 47: +0.17, 49: +0.14, 51: +0.12, 53: +0.10, 55: +0.07, 57: +0.05, 59: +0.04, 61: +0.03, 63: +0.01, 65: -0.00, 67: -0.01, 69: -0.02, 71: -0.02, 73: -0.02, 75: -0.04, 77: -0.06, 79: -0.06, 81: -0.07, 83: -0.07, 85: -0.09, 87: -0.11, 89: -0.11, 91: -0.12, 93: -0.13, 95: -0.14, 97: -0.15, 99: -0.18, 101: -0.20, 103: -0.22
- regime, cut 2001-08-01: W96 regime check: dose from-2001-08-01 shift +0.35 SD, outcome +0.02 SD, r_break +0.002; favours b > 0, predicted b > 0: no flag.
- regime, cut 2009-01-01 (shown): W96 regime check: dose from-2009-01-01 shift +0.79 SD, outcome +0.17 SD, r_break +0.030; favours b > 0, predicted b > 0: FLAG (easy side).
- smoothing screen (wage-cover): n 679, acf1 -0.13, acf2 -0.11, VR(6) 0.53, zero share 0.00, class raw (-)

## Gate

- b -0.01296 per dose unit (-0.00034 per SD 0.0264), NW t -0.00, n 577
- rank of t among 41 earlier-dose calendars (most positive = 1): 20 (median -0.20, SD 0.75, 5-95% -1.38 .. +0.80)
- rank among 41 iaaft surrogates (gating): 24 (median +0.26, SD 1.15)
- rank among 41 phase surrogates (shown): 17 (median -0.16, SD 0.90)
- **FAIL**

## Shown cells (not gating)

- 1. horizon 12 months, NW 12: b +20.1212, t +0.26, n 566
- 2. level ln s(m-1) as dose: b -1.4656, t -0.57, n 577
- 3. no controls: b +2.2917, t +0.31, n 577
- 4. BLS labour share, 40-quarter detrend: b -5.8957, t -0.61, n 577
- 5. rows 1977-08 .. 2001-07: b -22.2210, t -1.57, n 288; rows 2001-08 .. 2025-08: b +8.1440, t +0.94, n 289
- 6. without 2008-09 .. 2009-06: b +0.5651, t +0.07, n 567
- 7. trailing 60-month mean: b +0.2226, t +0.03, n 577
- 8. 12-month change of ln s as dose: b +8.4563, t +0.87, n 577

Earlier-dose t's: 25: -0.76, 27: -0.73, 29: -1.01, 31: -0.89, 33: -0.59, 35: -0.24, 37: -0.34, 39: -0.31, 41: +0.19, 43: +0.22, 45: +0.08, 47: +0.39, 49: +0.30, 51: +0.64, 53: +0.36, 55: +0.91, 57: +0.71, 59: +0.79, 61: +0.34, 63: +1.14, 65: +0.38, 67: +0.74, 69: -0.15, 71: +0.27, 73: +0.26, 75: +0.43, 77: -0.26, 79: +0.07, 81: +0.20, 83: -1.38, 85: -1.31, 87: -1.39, 89: -1.48, 91: -1.37, 93: -1.06, 95: -1.24, 97: -0.60, 99: -1.04, 101: -0.92, 103: -0.64
