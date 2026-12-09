# W90 `hoard-cost` (wide-55; card research/cards/wide-55.md)

## Dry run (as pushed before the real run)

- dose 1972-01 .. 2025-08: 644 periods, gaps > 1 0; SD 2.7616; on gate rows mean +2.0832, SD 2.7259
- lag-1 acf 0.983; |end - start| / SD 0.45; surrogate family phase; gating True
- gate rows 608 (1975-01 .. 2025-08); rows with all 40 shifted doses defined 541
- corr(dose, c12) -0.375, corr(dose, v12) -0.082 on gate rows
- rho_k: 25: +0.48, 27: +0.46, 29: +0.43, 31: +0.41, 33: +0.39, 35: +0.38, 37: +0.36, 39: +0.34, 41: +0.33, 43: +0.32, 45: +0.31, 47: +0.30, 49: +0.30, 51: +0.30, 53: +0.31, 55: +0.31, 57: +0.31, 59: +0.31, 61: +0.31, 63: +0.31, 65: +0.31, 67: +0.29, 69: +0.27, 71: +0.24, 73: +0.21, 75: +0.17, 77: +0.14, 79: +0.12, 81: +0.10, 83: +0.08, 85: +0.06, 87: +0.04, 89: +0.03, 91: +0.02, 93: +0.01, 95: -0.00, 97: -0.01, 99: -0.02, 101: -0.02, 103: -0.03
- regime, cut 2000-01-01: W90 regime check: dose from-2000-01-01 shift -1.01 SD, outcome +0.15 SD, r_break -0.038; favours b < 0, predicted b > 0: no flag.
- regime, cut 2009-01-01 (shown): W90 regime check: dose from-2009-01-01 shift -1.02 SD, outcome +0.07 SD, r_break -0.016; favours b < 0, predicted b > 0: no flag.
- smoothing screen (hoard-cost): n 643, acf1 +0.24, acf2 -0.01, VR(6) 1.39, zero share 0.00, class mild (3a)

## Gate

- b -0.00045 per dose unit (-0.00124 per SD 2.7259), NW t -0.61, n 608
- rank of t among 41 earlier-dose calendars (most positive = 1): 6 (median -1.88, SD 0.81, 5-95% -2.70 .. -0.22)
- rank among 41 phase surrogates (gating): 34 (median +0.05, SD 1.14)
- rank among 41 iaaft surrogates (shown): 28 (median -0.20, SD 1.24)
- **FAIL**

## Shown cells (not gating)

- 1. horizon 3 months, NW 4: b -0.0009, t -0.44, n 606
- 2. no controls: b -0.0012, t -1.42, n 608
- 3. H.15 RIFLGFCY10_N.B alone as dose: b -0.0004, t -0.51, n 608
- 4. inflation alone as dose (predicted b < 0): b -0.0001, t -0.11, n 608
- 5. rows 1975-1999: b -0.0014, t -1.00, n 300; rows 2000-2025: b +0.0023, t +1.98, n 308
- 6. without 1979-01 .. 1982-12: b -0.0003, t -0.49, n 560
- 7. GLD 2005-12 .. 2025-09 (NW 1): b +0.0028, t +2.08, n 237
- 8. BTC-USD 2015-12 .. 2025-09 (NW 1): b +0.0117, t +1.12, n 117
- 9. 12-month change of R as dose: b -0.0004, t -0.43, n 608

Earlier-dose t's: -2.30, -2.93, -2.97, -2.69, -2.08, -2.34, -2.36, -1.98, -1.94, -2.09, -2.20, -2.06, -2.16, -2.67, -2.41, -2.27, -2.51, -2.08, -1.80, -1.70, -1.90, -2.14, -1.18, -1.27, -0.88, -0.21, -0.27, -0.22, -0.02, -0.48, -0.81, -0.87, -1.12, -1.35, -1.86, -1.14, -0.76, -0.72, -0.99, -1.01
