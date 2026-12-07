# W91 `duration-sink` (wide-55; card research/cards/wide-55.md)

## Dry run (as pushed before the real run)

- dose 2002-12-18 .. 2025-10-29: 1194 periods, gaps > 1 0; SD 1.5675; on gate rows mean +3.8879, SD 1.5629
- lag-1 acf 1.000; |end - start| / SD 1.82; surrogate family iaaft; gating True
- gate rows 1084 (2004-12-22 .. 2025-09-24); rows with all 40 shifted doses defined 1084
- corr(dose, c52) -0.401, corr(dose, rv4) +0.187 on gate rows
- rho_k: 27: +0.98, 29: +0.98, 31: +0.97, 33: +0.97, 35: +0.97, 37: +0.96, 39: +0.96, 41: +0.96, 43: +0.96, 45: +0.95, 47: +0.95, 49: +0.95, 51: +0.94, 53: +0.94, 55: +0.93, 57: +0.93, 59: +0.93, 61: +0.92, 63: +0.92, 65: +0.91, 67: +0.91, 69: +0.90, 71: +0.90, 73: +0.89, 75: +0.89, 77: +0.88, 79: +0.88, 81: +0.87, 83: +0.87, 85: +0.86, 87: +0.86, 89: +0.85, 91: +0.85, 93: +0.84, 95: +0.84, 97: +0.83, 99: +0.82, 101: +0.82, 103: +0.81, 105: +0.81
- regime, cut 2015-01-01: W91 regime check: dose from-2015-01-01 shift +1.56 SD, outcome -0.18 SD, r_break -0.072; favours b < 0, predicted b < 0: FLAG (easy side).
- regime, cut 2009-01-01 (shown): W91 regime check: dose from-2009-01-01 shift +1.56 SD, outcome -0.16 SD, r_break -0.040; favours b < 0, predicted b < 0: FLAG (easy side).
- smoothing screen (duration-sink): n 1193, acf1 +0.09, acf2 +0.16, VR(6) 1.58, zero share 0.00, class raw (-)

## Gate

- b -0.00293 per dose unit (-0.00457 per SD 1.5629), NW t -1.88, n 1084
- rank of t among 41 earlier-dose calendars (most negative = 1): 10 (median -1.53, SD 0.31, 5-95% -2.06 .. -1.16)
- rank among 41 iaaft surrogates (gating): 2 (median +0.12, SD 1.37)
- rank among 41 phase surrogates (shown): 3 (median +0.63, SD 1.34)
- **FAIL**

## Shown cells (not gating)

- 1. horizon 13 weeks, NW 12: b -0.0092, t -1.94, n 1075
- 2. no controls: b -0.0026, t -1.88, n 1084
- 3. all Treasuries held / marketable as dose: b -0.0012, t -1.92, n 1084
- 4. 5-10-year bucket as dose: b +0.0005, t +0.42, n 1084
- 5. rows to 2014-12: b +0.0010, t +0.47, n 523; rows from 2015-01: b -0.0255, t -4.13, n 561
- 6. without 2008-09 .. 2009-06: b -0.0032, t -2.18, n 1040
- 7. IEF in place of TLT: b -0.0018, t -2.67, n 1084
- 8. 52-week change of D as dose: b -0.0029, t -0.83, n 1084

Earlier-dose t's: -2.01, -2.06, -2.08, -2.06, -2.01, -1.98, -1.96, -1.96, -1.91, -1.83, -1.73, -1.66, -1.64, -1.63, -1.62, -1.60, -1.57, -1.54, -1.54, -1.54, -1.52, -1.49, -1.46, -1.40, -1.35, -1.31, -1.29, -1.30, -1.30, -1.29, -1.26, -1.24, -1.23, -1.22, -1.21, -1.22, -1.20, -1.17, -1.13, -1.10
