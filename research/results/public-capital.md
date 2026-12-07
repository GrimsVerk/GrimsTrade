# W102 `public-capital` (wide-61; card research/cards/wide-61.md)

Code `research/lib/wide61.py`, one real run. Inputs under `<cache>/wide-61/` (downloaded 2026-12-07) and cached French factors (no Yahoo file).

## Dry run (as pushed before the real run)

- FRED government investment quarters 319, stock years 1925 .. 2024; dose rows 1947-10 .. 2025-08
- dose 1947-10 .. 2025-08: 935 periods, gaps > 1 0; SD 0.2440; on gate rows mean -9.5985, SD 0.2110
- lag-1 acf 0.995; |end - start| / SD 2.29; surrogate family iaaft; gating True
- gate rows 832 (1956-05 .. 2025-08); rows with all 40 shifted doses defined 832
- corr(dose, c12) -0.093, corr(dose, rv) -0.366 on gate rows
- rho_k: 25: +0.93, 27: +0.92, 29: +0.92, 31: +0.91, 33: +0.90, 35: +0.89, 37: +0.89, 39: +0.88, 41: +0.87, 43: +0.87, 45: +0.86, 47: +0.86, 49: +0.85, 51: +0.84, 53: +0.84, 55: +0.83, 57: +0.82, 59: +0.81, 61: +0.80, 63: +0.79, 65: +0.77, 67: +0.76, 69: +0.74, 71: +0.72, 73: +0.71, 75: +0.69, 77: +0.68, 79: +0.66, 81: +0.64, 83: +0.62, 85: +0.60, 87: +0.57, 89: +0.55, 91: +0.52, 93: +0.49, 95: +0.46, 97: +0.44, 99: +0.41, 101: +0.38, 103: +0.35
- regime, cut 1991-01-01: W102 regime check: dose from-1991-01-01 shift -1.31 SD, outcome +0.08 SD, r_break -0.027; favours b < 0, predicted b > 0: no flag.
- regime, cut 2009-01-01 (shown): W102 regime check: dose from-2009-01-01 shift -1.67 SD, outcome +0.18 SD, r_break -0.056; favours b < 0, predicted b > 0: no flag.
- smoothing screen (public-capital): n 934, acf1 -0.00, acf2 -0.00, VR(6) 1.12, zero share 0.83, class stale (2)

## Gate

- b -0.03646 per dose unit (-0.00769 per SD 0.2110), NW t -0.05, n 832
- rank of t among 41 earlier-dose calendars (most positive = 1): 4 (median -0.47, SD 0.22, 5-95% -0.74 .. -0.03)
- rank among 41 iaaft surrogates (gating): 18 (median -0.36, SD 0.85)
- rank among 41 phase surrogates (shown): 24 (median +0.20, SD 0.87)
- **FAIL**

## Shown cells (not gating)

- 1. horizon 12 months, NW 12: b -7.6264, t -1.31, n 821
- 2. detrended (minus the previous 40 quarters): b +1.2808, t +0.93, n 815
- 3. no controls: b -0.6673, t -1.05, n 832
- 4. rows 1956-05 .. 2010-12: b +0.8574, t +0.86, n 656; rows 2011-01 .. 2025-08: b -9.6463, t -1.60, n 176
- 5. rows 1996-01 .. 2025-08: b -2.8272, t -1.81, n 356
- 6. without 2008-09 .. 2009-06: b +0.0567, t +0.08, n 822
- 7. ln(government investment / GDP): b +0.3983, t +0.57, n 832
- 8. W101's rows 1974-05 .. 2025-08: b -0.9340, t -0.77, n 616

Earlier-dose t's: 25: -0.68, 27: -0.76, 29: -0.62, 31: -0.70, 33: -0.72, 35: -0.82, 37: -0.68, 39: -0.43, 41: -0.30, 43: -0.20, 45: -0.36, 47: -0.51, 49: -0.38, 51: -0.33, 53: -0.47, 55: -0.39, 57: -0.47, 59: -0.46, 61: -0.48, 63: -0.26, 65: -0.31, 67: -0.15, 69: -0.10, 71: -0.01, 73: +0.03, 75: -0.03, 77: -0.08, 79: -0.28, 81: -0.31, 83: -0.59, 85: -0.64, 87: -0.73, 89: -0.73, 91: -0.61, 93: -0.61, 95: -0.63, 97: -0.47, 99: -0.49, 101: -0.47, 103: -0.45
