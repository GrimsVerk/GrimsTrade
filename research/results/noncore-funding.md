# W100 `noncore-funding` (wide-60; card research/cards/wide-60.md)

Code `research/lib/wide60.py`, one real run. Inputs under `<cache>/wide-60/` (downloaded 2026-12-07) and cached French factors (no Yahoo file).

## Dry run (as pushed before the real run)

- P8 H.8 x months 1973-01 .. 2026-10 (646)
- dose 1983-01 .. 2025-08: 512 periods, gaps > 1 0; SD 0.2064; on gate rows mean -0.0692, SD 0.2118
- lag-1 acf 0.998; |end - start| / SD 1.76; surrogate family iaaft; gating True
- gate rows 409 (1991-08 .. 2025-08); rows with all 40 shifted doses defined 409
- corr(dose, c12) -0.251, corr(dose, rv) +0.177 on gate rows
- rho_k: 25: +0.67, 27: +0.64, 29: +0.61, 31: +0.58, 33: +0.56, 35: +0.54, 37: +0.52, 39: +0.51, 41: +0.50, 43: +0.49, 45: +0.48, 47: +0.47, 49: +0.46, 51: +0.45, 53: +0.44, 55: +0.43, 57: +0.41, 59: +0.40, 61: +0.39, 63: +0.38, 65: +0.36, 67: +0.34, 69: +0.33, 71: +0.31, 73: +0.30, 75: +0.28, 77: +0.27, 79: +0.26, 81: +0.24, 83: +0.23, 85: +0.22, 87: +0.21, 89: +0.20, 91: +0.19, 93: +0.19, 95: +0.18, 97: +0.17, 99: +0.16, 101: +0.14, 103: +0.13
- regime, cut 2008-08-01: W100 regime check: dose from-2008-08-01 shift -1.48 SD, outcome +0.10 SD, r_break -0.038; favours b < 0, predicted b < 0: FLAG (easy side).
- regime, cut 2009-01-01 (shown): W100 regime check: dose from-2009-01-01 shift -1.52 SD, outcome +0.20 SD, r_break -0.076; favours b < 0, predicted b < 0: FLAG (easy side).
- smoothing screen (noncore-funding): n 511, acf1 +0.54, acf2 +0.37, VR(6) 3.13, zero share 0.00, class smoothed (1a 1b 1c 3a)
- as-known dose (P8 vintage, vintage of m+1): rows 2019-07 .. 2025-08 (74); corr with today's dose +0.999 on 74 shared months
- large time deposits / deposits as-known dose (P8 vintage, vintage of m+1): rows 2012-07 .. 2025-08 (158); corr with today's dose +0.998 on 158 shared months

## Gate

- b -1.47985 per dose unit (-0.31342 per SD 0.2118), NW t -1.44, n 409
- rank of t among 41 earlier-dose calendars (most negative = 1): 16 (median -0.90, SD 0.75, 5-95% -2.06 .. -0.05)
- rank among 41 iaaft surrogates (gating): 5 (median -0.34, SD 1.19)
- rank among 41 phase surrogates (shown): 8 (median -0.14, SD 1.10)
- **FAIL**

## Shown cells (not gating)

- 1. horizon 12 months, NW 12: b -18.2029, t -1.53, n 398
- 2. as known (P8 vintages), rows 2019-07 on: b +5.1201, t +2.02, n 74; 2b. today's dose, same rows: b +4.9261, t +1.93, n 74
- 2c. large time deposits / deposits as known (P8 vintages), rows 2012-07 on: b +1.1459, t +0.62, n 158; today's large time deposits / deposits, same rows: b +1.1318, t +0.60, n 158
- 3. large time deposits / deposits: b -1.8511, t -2.08, n 409
- 4. no controls: b -1.5181, t -1.44, n 409
- 5. rows 1991-08 .. 2008-07: b -4.4773, t -1.36, n 204; rows 2008-08 .. 2025-08: b -0.8467, t -0.35, n 205
- 6. without 2008-09 .. 2009-06: b -1.4139, t -1.36, n 399
- 7. level ln x(m): b -1.1216, t -1.48, n 409

Earlier-dose t's: 25: -2.07, 27: -2.15, 29: -2.02, 31: -2.00, 33: -2.05, 35: -1.99, 37: -1.89, 39: -1.99, 41: -1.97, 43: -1.87, 45: -1.85, 47: -1.82, 49: -1.73, 51: -1.62, 53: -1.58, 55: -1.41, 57: -1.31, 59: -1.20, 61: -1.10, 63: -0.93, 65: -0.88, 67: -0.88, 69: -0.82, 71: -0.71, 73: -0.65, 75: -0.50, 77: -0.40, 79: -0.40, 81: -0.40, 83: -0.44, 85: -0.39, 87: -0.46, 89: -0.38, 91: -0.25, 93: -0.17, 95: -0.11, 97: -0.07, 99: +0.01, 101: +0.04, 103: -0.06
