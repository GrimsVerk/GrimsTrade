# R99 `bank-safe-share` on Canada (r99-1; card research/cards/r99-1.md)

Code `research/lib/r99.py`, one real run. Inputs under `<cache>/r99-1/` (Bank of Canada Valet, FRED publisher B bill, French international countries; downloaded 2026-12-07/08) and the cached US French daily factors (cell 4). No Yahoo file.

## Dry run (as pushed before the real run)

- C3 x months 1959-01 .. 2020-09 (741); credit-denominator x 1981-11 .. 2020-09 (467); local Mkt 1977-01 .. 2025-12 (588); bill publisher B 1950-01 .. 2017-04, BoC V122531 2005-01 .. 2026-11
- gate rows with a dose: 1977-11 .. 2008-12 (374); all rows with a dose: 1977-11 .. 2020-09 (515)
- gate (rows <= 2008-12, dose to 2008-12):
- dose 1969-01 .. 2008-12: 480 periods, gaps > 1 0; SD 0.3271; on gate rows mean -0.1411, SD 0.3547
- lag-1 acf 0.982; |end - start| / SD 0.22; surrogate family phase; gating True
- gate rows 374 (1977-11 .. 2008-12); rows with all 40 shifted doses defined 374
- corr(dose, c12) +0.059, corr(dose, rv) -0.192 on gate rows
- rho_k: 25: +0.67, 27: +0.64, 29: +0.61, 31: +0.58, 33: +0.55, 35: +0.52, 37: +0.48, 39: +0.44, 41: +0.41, 43: +0.38, 45: +0.35, 47: +0.32, 49: +0.29, 51: +0.27, 53: +0.24, 55: +0.22, 57: +0.20, 59: +0.18, 61: +0.16, 63: +0.14, 65: +0.12, 67: +0.10, 69: +0.08, 71: +0.06, 73: +0.04, 75: +0.02, 77: +0.01, 79: +0.00, 81: -0.00, 83: -0.01, 85: -0.02, 87: -0.03, 89: -0.04, 91: -0.05, 93: -0.07, 95: -0.08, 97: -0.09, 99: -0.11, 101: -0.13, 103: -0.14
- regime, cut 1993-06-30: R99 regime check: dose from-1993-06-30 shift +0.55 SD, outcome +0.05 SD, r_break +0.006; favours b > 0, predicted b > 0: no flag.
- smoothing screen (bank-safe-share (Canada)): n 479, acf1 -0.14, acf2 -0.02, VR(6) 0.74, zero share 0.00, class raw (-)
- all rows (dose to 2025-08; shown):
- dose 1969-01 .. 2020-09: 621 periods, gaps > 1 0; SD 0.3128; on gate rows mean -0.1821, SD 0.3329
- lag-1 acf 0.972; |end - start| / SD 0.04; surrogate family phase; gating True
- gate rows 515 (1977-11 .. 2020-09); rows with all 40 shifted doses defined 515
- corr(dose, c12) +0.027, corr(dose, rv) -0.002 on gate rows
- rho_k: 25: +0.59, 27: +0.56, 29: +0.53, 31: +0.51, 33: +0.48, 35: +0.45, 37: +0.42, 39: +0.39, 41: +0.35, 43: +0.33, 45: +0.29, 47: +0.26, 49: +0.24, 51: +0.21, 53: +0.18, 55: +0.16, 57: +0.14, 59: +0.12, 61: +0.10, 63: +0.09, 65: +0.08, 67: +0.07, 69: +0.06, 71: +0.04, 73: +0.04, 75: +0.03, 77: +0.03, 79: +0.04, 81: +0.04, 83: +0.04, 85: +0.04, 87: +0.03, 89: +0.03, 91: +0.03, 93: +0.02, 95: +0.01, 97: +0.00, 99: -0.01, 101: -0.03, 103: -0.05
- regime, cut 2009-01-01: R99 regime check: dose from-2009-01-01 shift -0.44 SD, outcome +0.08 SD, r_break -0.007; favours b < 0, predicted b > 0: no flag.
- smoothing screen (bank-safe-share (Canada)): n 620, acf1 -0.19, acf2 -0.04, VR(6) 0.62, zero share 0.00, class raw (-)

## Gate (rows <= 2008-12)

- b +0.36359 per dose unit (+0.12896 per SD 0.3547), NW t +0.60, n 374
- rank of t among 41 earlier-dose calendars (most positive = 1): 21 (median +0.58, SD 0.42, 5-95% -0.08 .. +1.28)
- rank among 41 phase surrogates (gating): 14 (median +0.15, SD 0.82)
- rank among 41 iaaft surrogates (shown): 12 (median +0.09, SD 0.90)
- **FAIL**

## Shown cells (not gating)

- 1. horizon 12 months, NW 12: b +6.4985, t +0.87, n 374
- 2. Government of Canada securities / (C$ securities + loans), gate rows where its dose exists: b +0.6574, t +0.96, n 206
- 3. no controls: b +0.4047, t +0.60, n 374
- 4. rv from the US French daily Mkt-RF: b +0.2811, t +0.41, n 374
- 5. rows 2009-01 .. last (post-2008): b +3.3893, t +2.84, n 141, rank of t 1 of 41 earlier-dose calendars (most positive = 1); all rows: b +0.7536, t +1.39, n 515
- 6. dose lagged one more month, D(m-1): b +0.3855, t +0.63, n 374
- 7. level ln x(m): b +1.3231, t +1.86, n 374

Earlier-dose t's: 25: +0.91, 27: +0.65, 29: +0.60, 31: +0.62, 33: +0.62, 35: +0.56, 37: +0.51, 39: +0.83, 41: +0.84, 43: +0.81, 45: +1.01, 47: +0.98, 49: +0.70, 51: +0.54, 53: +0.51, 55: +0.65, 57: +0.24, 59: +0.18, 61: +0.54, 63: +0.57, 65: +0.40, 67: +0.24, 69: +0.20, 71: -0.08, 73: +0.05, 75: +0.06, 77: -0.11, 79: +0.03, 81: -0.05, 83: -0.16, 85: +0.14, 87: +0.56, 89: +0.71, 91: +1.07, 93: +1.37, 95: +1.35, 97: +1.27, 99: +0.93, 101: +1.03, 103: +1.18

Post-2008 earlier-dose t's: 25: -2.80, 27: -2.99, 29: -2.04, 31: -1.67, 33: -1.64, 35: -1.57, 37: -1.68, 39: -0.32, 41: +0.76, 43: +1.55, 45: +2.14, 47: +1.33, 49: +1.80, 51: +1.55, 53: +1.26, 55: +1.12, 57: +1.15, 59: -0.17, 61: +0.15, 63: -0.21, 65: -0.57, 67: -0.54, 69: -0.56, 71: -1.14, 73: -0.58, 75: -0.74, 77: -0.63, 79: -0.15, 81: +1.46, 83: +2.04, 85: +2.52, 87: +2.45, 89: +1.77, 91: +2.12, 93: +2.09, 95: +2.02, 97: +1.23, 99: +0.48, 101: +0.26, 103: -0.40
