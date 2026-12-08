# W95 `vault-flow` (wide-58; card research/cards/wide-58.md)

Code `research/lib/wide58.py`, one real run. Inputs under `<cache>/wide-58/` (downloaded 2026-12-07) and cached datahub gold, French factors, Yahoo GLD (no new Yahoo request).

## Dry run (as pushed before the real run)

- publisher B gold holdings World months 1957-01 .. 2025-08 (824); countries-only (GX010) 824
- dose 1958-04 .. 2025-08: 809 periods, gaps > 1 0; SD 0.0129; on gate rows mean -0.0003, SD 0.0109
- lag-1 acf 0.968; |end - start| / SD 0.78; surrogate family phase; gating True
- gate rows 608 (1975-01 .. 2025-08); rows with all 40 shifted doses defined 608
- corr(dose, c12) -0.120, corr(dose, v12) -0.076 on gate rows
- rho_k: 25: +0.52, 27: +0.54, 29: +0.56, 31: +0.56, 33: +0.56, 35: +0.56, 37: +0.55, 39: +0.54, 41: +0.52, 43: +0.51, 45: +0.49, 47: +0.46, 49: +0.43, 51: +0.40, 53: +0.37, 55: +0.36, 57: +0.34, 59: +0.33, 61: +0.32, 63: +0.31, 65: +0.29, 67: +0.26, 69: +0.24, 71: +0.21, 73: +0.18, 75: +0.16, 77: +0.15, 79: +0.16, 81: +0.16, 83: +0.17, 85: +0.18, 87: +0.19, 89: +0.19, 91: +0.18, 93: +0.16, 95: +0.15, 97: +0.13, 99: +0.11, 101: +0.09, 103: +0.08
- regime, cut 2000-01-01: W95 regime check: dose from-2000-01-01 shift +0.57 SD, outcome +0.15 SD, r_break +0.021; favours b > 0, predicted b > 0: FLAG (easy side).
- regime, cut 2009-01-01 (shown): W95 regime check: dose from-2009-01-01 shift +1.57 SD, outcome +0.07 SD, r_break +0.025; favours b > 0, predicted b > 0: no flag.
- smoothing screen (vault-flow): n 808, acf1 +0.08, acf2 +0.04, VR(6) 1.41, zero share 0.00, class raw (-)

## Gate

- b -0.17312 per dose unit (-0.00189 per SD 0.0109), NW t -1.05, n 608
- rank of t among 41 earlier-dose calendars (most positive = 1): 36 (median +0.22, SD 1.22, 5-95% -1.60 .. +2.44)
- rank among 41 phase surrogates (gating): 29 (median -0.14, SD 1.28)
- rank among 41 iaaft surrogates (shown): 35 (median -0.22, SD 1.32)
- **FAIL**

## Shown cells (not gating)

- 1. horizon 3 months, NW 4: b -0.4310, t -0.99, n 606
- 2. no controls: b -0.2065, t -1.15, n 608
- 3. GX010 (countries only) as H: b -0.1893, t -1.14, n 608
- 4. 3-month change as dose: b -0.4322, t -0.92, n 608
- 5. rows 1975-1999: b -0.3554, t -0.81, n 300; rows 2000-2025: b -0.2637, t -1.61, n 308
- 6. GLD 2005-12 .. 2025-09 (NW 1): b -0.2507, t -0.92, n 237
- 7. one month less delay, ln(H(m-2)/H(m-14)): b -0.1494, t -0.87, n 608

Earlier-dose t's: 25: -1.31, 27: -1.78, 29: -1.64, 31: -1.60, 33: -1.16, 35: -0.94, 37: -1.01, 39: -0.29, 41: +0.03, 43: +0.76, 45: +1.05, 47: +1.11, 49: +0.71, 51: +0.09, 53: -0.37, 55: -0.66, 57: -0.68, 59: -0.35, 61: +0.09, 63: +0.19, 65: +0.25, 67: +0.33, 69: +0.24, 71: +0.85, 73: +0.63, 75: +1.56, 77: +1.96, 79: +2.43, 81: +2.64, 83: +2.00, 85: +2.69, 87: +2.29, 89: +2.15, 91: +1.11, 93: +0.57, 95: +0.31, 97: -0.41, 99: -0.41, 101: -0.32, 103: -0.38
