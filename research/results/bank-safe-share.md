# W99 `bank-safe-share` (wide-60; card research/cards/wide-60.md)

Code `research/lib/wide60.py`, one real run. Inputs under `<cache>/wide-60/` (downloaded 2026-12-07) and cached French factors (no Yahoo file).

## Dry run (as pushed before the real run)

- P8 H.8 x months 1947-01 .. 2026-10 (958); P8 vintages 2000-01 .. 2025-09 (309); French Mkt-RF to 2025-10
- dose 1957-01 .. 2025-08: 824 periods, gaps > 1 0; SD 0.2004; on gate rows mean -0.0171, SD 0.1915
- lag-1 acf 0.998; |end - start| / SD 1.89; surrogate family iaaft; gating True
- gate rows 721 (1965-08 .. 2025-08); rows with all 40 shifted doses defined 721
- corr(dose, c12) +0.380, corr(dose, rv) -0.057 on gate rows
- rho_k: 25: +0.73, 27: +0.71, 29: +0.69, 31: +0.67, 33: +0.66, 35: +0.64, 37: +0.63, 39: +0.62, 41: +0.60, 43: +0.59, 45: +0.58, 47: +0.58, 49: +0.57, 51: +0.57, 53: +0.56, 55: +0.55, 57: +0.55, 59: +0.55, 61: +0.54, 63: +0.54, 65: +0.53, 67: +0.52, 69: +0.52, 71: +0.51, 73: +0.51, 75: +0.50, 77: +0.49, 79: +0.48, 81: +0.47, 83: +0.47, 85: +0.46, 87: +0.45, 89: +0.44, 91: +0.43, 93: +0.43, 95: +0.42, 97: +0.41, 99: +0.41, 101: +0.40, 103: +0.39
- regime, cut 1995-08-01: W99 regime check: dose from-1995-08-01 shift +0.49 SD, outcome +0.08 SD, r_break +0.010; favours b > 0, predicted b > 0: no flag.
- regime, cut 2009-01-01 (shown): W99 regime check: dose from-2009-01-01 shift +0.98 SD, outcome +0.19 SD, r_break +0.038; favours b > 0, predicted b > 0: FLAG (easy side).
- smoothing screen (bank-safe-share): n 823, acf1 +0.52, acf2 +0.36, VR(6) 2.91, zero share 0.00, class smoothed (1a 1b 1c 3a)
- as-known dose (P8 vintage, vintage of m+1): rows 2000-01 .. 2025-08 (308); corr with today's dose +0.997 on 308 shared months

## Gate

- b +2.31120 per dose unit (+0.44250 per SD 0.1915), NW t +2.71, n 721
- rank of t among 41 earlier-dose calendars (most positive = 1): 1 (median +0.56, SD 0.78, 5-95% +0.02 .. +2.29)
- rank among 41 iaaft surrogates (gating): 1 (median -0.18, SD 1.11)
- rank among 41 phase surrogates (shown): 1 (median -0.43, SD 1.04)
- **PASS (kill-only)**

## Shown cells (not gating)

- 1. horizon 12 months, NW 12: b +30.1359, t +2.99, n 710
- 2. as known (P8 vintages), rows 2000-01 on: b +5.8947, t +2.87, n 308; 2b. today's dose, same rows: b +6.1902, t +2.80, n 308
- 3. all securities / bank credit: b +2.9958, t +1.82, n 721
- 4. no controls: b +2.2767, t +2.49, n 721
- 5. rows 1965-08 .. 1995-07: b +1.3723, t +1.54, n 360; rows 1995-08 .. 2025-08: b +5.5792, t +2.60, n 361
- 6. without 2008-09 .. 2009-06: b +2.2415, t +2.61, n 711
- 7. level ln x(m): b +1.9352, t +1.92, n 721

Earlier-dose t's: 25: +2.41, 27: +2.29, 29: +2.24, 31: +2.23, 33: +2.35, 35: +2.21, 37: +2.07, 39: +1.81, 41: +1.78, 43: +1.71, 45: +1.66, 47: +1.53, 49: +1.25, 51: +0.99, 53: +0.77, 55: +0.81, 57: +0.76, 59: +0.67, 61: +0.49, 63: +0.44, 65: +0.35, 67: +0.31, 69: +0.41, 71: +0.41, 73: +0.53, 75: +0.56, 77: +0.50, 79: +0.47, 81: +0.56, 83: +0.51, 85: +0.56, 87: +0.56, 89: +0.54, 91: +0.35, 93: +0.25, 95: +0.08, 97: -0.03, 99: -0.08, 101: +0.02, 103: +0.16
