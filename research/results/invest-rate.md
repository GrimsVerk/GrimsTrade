# W101 `invest-rate` (wide-61; card research/cards/wide-61.md)

Code `research/lib/wide61.py`, one real run. Inputs under `<cache>/wide-61/` (downloaded 2026-12-07) and cached French factors (no Yahoo file).

## Dry run (as pushed before the real run)

- RTDSM vintages 1965Q4 .. 2026Q4 (245); real-time dose rows 1965-10 .. 2025-08
- dose 1965-10 .. 2025-08: 719 periods, gaps > 1 0; SD 0.0805; on gate rows mean +0.0569, SD 0.0852
- lag-1 acf 0.984; |end - start| / SD 0.26; surrogate family phase; gating True
- gate rows 616 (1974-05 .. 2025-08); rows with all 40 shifted doses defined 616
- corr(dose, c12) -0.055, corr(dose, rv) +0.174 on gate rows
- rho_k: 25: +0.41, 27: +0.38, 29: +0.35, 31: +0.32, 33: +0.31, 35: +0.28, 37: +0.26, 39: +0.25, 41: +0.23, 43: +0.22, 45: +0.21, 47: +0.19, 49: +0.17, 51: +0.15, 53: +0.14, 55: +0.12, 57: +0.10, 59: +0.09, 61: +0.07, 63: +0.05, 65: +0.03, 67: +0.00, 69: -0.02, 71: -0.05, 73: -0.08, 75: -0.11, 77: -0.14, 79: -0.17, 81: -0.20, 83: -0.23, 85: -0.26, 87: -0.29, 89: -0.32, 91: -0.36, 93: -0.39, 95: -0.41, 97: -0.43, 99: -0.45, 101: -0.46, 103: -0.46
- regime, cut 2000-01-01: W101 regime check: dose from-2000-01-01 shift +0.09 SD, outcome -0.03 SD, r_break -0.001; favours b < 0, predicted b < 0: no flag.
- regime, cut 2009-01-01 (shown): W101 regime check: dose from-2009-01-01 shift -0.27 SD, outcome +0.16 SD, r_break -0.010; favours b < 0, predicted b < 0: FLAG (easy side).
- smoothing screen (invest-rate): n 718, acf1 -0.00, acf2 -0.00, VR(6) 1.10, zero share 0.67, class stale (2)

## Gate

- b -1.23268 per dose unit (-0.10507 per SD 0.0852), NW t -0.54, n 616
- rank of t among 41 earlier-dose calendars (most negative = 1): 31 (median -1.30, SD 0.73, 5-95% -2.43 .. -0.21)
- rank among 41 phase surrogates (gating): 17 (median -0.28, SD 1.18)
- rank among 41 iaaft surrogates (shown): 13 (median +0.06, SD 0.76)
- **FAIL**

## Shown cells (not gating)

- 1. horizon 12 months, NW 12: b -14.0843, t -0.54, n 605
- 2. Cochrane's level ln(BEA A008RC quarterly / private nonresidential stock of the year before), today's: b -3.2399, t -1.42, n 616
- 3. today's nominal ln(BEA A008RC quarterly / BEA A191RC quarterly) minus its previous 40 quarters: b -1.1300, t -0.50, n 616
- 4. no controls: b -0.7192, t -0.32, n 616
- 5. rows 1974-05 .. 1999-12: b +5.0312, t +1.88, n 308; rows 2000-01 .. 2025-08: b -9.7257, t -2.84, n 308
- 6. without 2008-09 .. 2009-06: b -0.8829, t -0.38, n 606
- 7. as-known four-quarter investment growth: b -0.7125, t -0.25, n 616
- 8. newest vintage (today's real series): b -2.1227, t -0.83, n 616

Earlier-dose t's: 25: -1.42, 27: -1.55, 29: -1.61, 31: -1.77, 33: -1.66, 35: -1.76, 37: -1.78, 39: -1.74, 41: -1.80, 43: -1.86, 45: -1.52, 47: -1.11, 49: -0.84, 51: -0.92, 53: -0.92, 55: -0.47, 57: -0.23, 59: -0.57, 61: -0.93, 63: -0.48, 65: -0.21, 67: -0.16, 69: -0.41, 71: -0.80, 73: -0.88, 75: -1.64, 77: -1.73, 79: -2.32, 81: -2.34, 83: -2.50, 85: -2.50, 87: -2.42, 89: -2.04, 91: -1.53, 93: -1.19, 95: -0.72, 97: -0.36, 99: -0.49, 101: -0.23, 103: -0.07
