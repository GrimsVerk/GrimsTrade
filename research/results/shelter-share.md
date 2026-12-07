# W97 `shelter-share` (wide-59; card research/cards/wide-59.md)

Code `research/lib/wide59.py`, one real run. Inputs under `<cache>/wide-59/` (downloaded 2026-12-07) and cached French factors (no Yahoo file).

## Dry run (as pushed before the real run)

- FRED annual housing / PCE years 1929 .. 2025 (97); French Mkt-RF to 2025-10
- dose 1930-06 .. 2025-08: 1143 periods, gaps > 1 0; SD 0.1206; on gate rows mean -1.9506, SD 0.1128
- lag-1 acf 0.996; |end - start| / SD 0.61; surrogate family phase; gating True
- gate rows 944 (1947-01 .. 2025-08); rows with all 40 shifted doses defined 944
- corr(dose, c12) -0.011, corr(dose, rv) +0.247 on gate rows
- rho_k: 25: +0.94, 27: +0.93, 29: +0.92, 31: +0.92, 33: +0.91, 35: +0.90, 37: +0.89, 39: +0.88, 41: +0.87, 43: +0.86, 45: +0.85, 47: +0.84, 49: +0.83, 51: +0.82, 53: +0.80, 55: +0.79, 57: +0.78, 59: +0.77, 61: +0.75, 63: +0.74, 65: +0.73, 67: +0.71, 69: +0.70, 71: +0.68, 73: +0.67, 75: +0.66, 77: +0.64, 79: +0.63, 81: +0.62, 83: +0.60, 85: +0.59, 87: +0.57, 89: +0.56, 91: +0.55, 93: +0.54, 95: +0.53, 97: +0.52, 99: +0.51, 101: +0.51, 103: +0.50
- regime, cut 1986-05-01: W97 regime check: dose from-1986-05-01 shift +1.27 SD, outcome +0.02 SD, r_break +0.006; favours b > 0, predicted b < 0: no flag.
- regime, cut 2009-01-01 (shown): W97 regime check: dose from-2009-01-01 shift +1.01 SD, outcome +0.16 SD, r_break +0.027; favours b > 0, predicted b < 0: no flag.
- smoothing screen (shelter-share): n 1142, acf1 -0.00, acf2 -0.00, VR(6) 1.01, zero share 0.92, class stale (2)

## Gate

- b -1.41955 per dose unit (-0.16014 per SD 0.1128), NW t -1.42, n 944
- rank of t among 41 earlier-dose calendars (most negative = 1): 41 (median -2.27, SD 0.30, 5-95% -2.67 .. -1.82)
- rank among 41 phase surrogates (gating): 4 (median +0.51, SD 1.47)
- rank among 41 iaaft surrogates (shown): 8 (median -0.06, SD 1.29)
- **FAIL**

## Shown cells (not gating)

- 1. horizon 12 months, NW 12: b -17.2500, t -1.66, n 933
- 2. detrended (minus the previous ten years): b +1.7000, t +1.02, n 944
- 3. no controls: b -0.6956, t -0.66, n 944
- 4. quarterly housing-and-utilities share (1959 on): b +11.0763, t +2.27, n 796
- 5. rows 1947-01 .. 2001-12: b -1.6935, t -1.46, n 660; rows 2002-01 .. 2025-08: b +4.9070, t +0.39, n 284
- 6. annual housing-and-utilities share: b -1.4106, t -1.43, n 944
- 7. without 2008-09 .. 2009-06: b -1.5236, t -1.51, n 934

Earlier-dose t's: 25: -1.92, 27: -1.70, 29: -1.92, 31: -2.04, 33: -2.13, 35: -2.14, 37: -2.03, 39: -1.91, 41: -2.11, 43: -2.34, 45: -2.35, 47: -2.49, 49: -2.43, 51: -2.39, 53: -2.52, 55: -2.66, 57: -2.70, 59: -2.83, 61: -2.67, 63: -2.51, 65: -2.45, 67: -2.49, 69: -2.61, 71: -2.62, 73: -2.65, 75: -2.32, 77: -2.35, 79: -2.18, 81: -2.31, 83: -2.29, 85: -2.24, 87: -2.01, 89: -2.04, 91: -2.08, 93: -2.01, 95: -1.87, 97: -1.99, 99: -1.90, 101: -1.83, 103: -1.76
