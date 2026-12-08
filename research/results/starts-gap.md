# W98 `starts-gap` (wide-59; card research/cards/wide-59.md)

Code `research/lib/wide59.py`, one real run. Inputs under `<cache>/wide-59/` (downloaded 2026-12-07) and cached French factors (no Yahoo file).

## Dry run (as pushed before the real run)

- RTDSM starts vintages 1968-02 .. 2026-11 (706); real-time dose rows 1973-01 .. 2025-08
- dose 1973-01 .. 2025-08: 632 periods, gaps > 1 0; SD 0.3240; on gate rows mean -0.0124, SD 0.3370
- lag-1 acf 0.991; |end - start| / SD 1.30; surrogate family iaaft; gating True
- gate rows 529 (1981-08 .. 2025-08); rows with all 40 shifted doses defined 529
- corr(dose, c12) +0.218, corr(dose, rv) -0.190 on gate rows
- rho_k: 25: +0.56, 27: +0.51, 29: +0.46, 31: +0.41, 33: +0.36, 35: +0.30, 37: +0.25, 39: +0.20, 41: +0.15, 43: +0.11, 45: +0.07, 47: +0.03, 49: -0.01, 51: -0.04, 53: -0.08, 55: -0.11, 57: -0.14, 59: -0.17, 61: -0.19, 63: -0.21, 65: -0.22, 67: -0.24, 69: -0.26, 71: -0.28, 73: -0.29, 75: -0.30, 77: -0.31, 79: -0.32, 81: -0.33, 83: -0.34, 85: -0.36, 87: -0.37, 89: -0.39, 91: -0.41, 93: -0.42, 95: -0.44, 97: -0.45, 99: -0.46, 101: -0.47, 103: -0.48
- regime, cut 2003-08-01: W98 regime check: dose from-2003-08-01 shift -0.12 SD, outcome +0.04 SD, r_break -0.001; favours b < 0, predicted b < 0: no flag.
- regime, cut 2009-01-01 (shown): W98 regime check: dose from-2009-01-01 shift -0.11 SD, outcome +0.16 SD, r_break -0.004; favours b < 0, predicted b < 0: no flag.
- smoothing screen (starts-gap): n 631, acf1 +0.42, acf2 +0.25, VR(6) 1.98, zero share 0.01, class smoothed (1b 3a)

## Gate

- b -0.11214 per dose unit (-0.03779 per SD 0.3370), NW t -0.17, n 529
- rank of t among 41 earlier-dose calendars (most negative = 1): 36 (median -0.94, SD 0.76, 5-95% -2.20 .. +0.20)
- rank among 41 iaaft surrogates (gating): 15 (median +0.28, SD 1.00)
- rank among 41 phase surrogates (shown): 20 (median -0.03, SD 1.09)
- **FAIL**

## Shown cells (not gating)

- 1. horizon 12 months, NW 12: b -2.6434, t -0.50, n 518
- 2. today's P8 Census NRC starts total SAAR: b -0.0643, t -0.10, n 529
- 3. today's P8 Census NRC permits total SAAR: b -0.0169, t -0.03, n 529
- 4. no controls: b -0.1566, t -0.22, n 529
- 5. rows 1981-08 .. 2003-07: b -0.5750, t -0.37, n 264; rows 2003-08 .. 2025-08: b +0.1049, t +0.14, n 265
- 6. without 2008-09 .. 2009-06: b +0.0817, t +0.12, n 519
- 7. as-known 12-month change: b +1.2419, t +0.95, n 529
- 8. today's Census NRC starts total SAAR, rows 1977-10 .. 2025-08: b +0.0044, t +0.01, n 575

Earlier-dose t's: 25: -1.02, 27: -1.46, 29: -1.63, 31: -1.83, 33: -1.77, 35: -1.71, 37: -1.44, 39: -1.80, 41: -2.24, 43: -1.73, 45: -1.77, 47: -2.20, 49: -2.27, 51: -2.06, 53: -2.08, 55: -1.45, 57: -1.02, 59: -1.06, 61: -0.98, 63: -0.79, 65: -0.74, 67: -0.64, 69: -0.27, 71: -0.52, 73: -0.60, 75: -1.00, 77: -0.84, 79: -0.90, 81: -0.66, 83: -0.24, 85: +0.12, 87: +0.20, 89: -0.29, 91: -0.52, 93: -0.47, 95: -0.25, 97: +0.21, 99: +0.25, 101: +0.06, 103: -0.20
