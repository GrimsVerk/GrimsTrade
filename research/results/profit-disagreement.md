# W103 `profit-disagreement` (wide-62; card research/cards/wide-62.md)

Code `research/lib/wide62.py`, one real run. Inputs: SPF files under `<cache>/philly-spf/2026-11-19/` and `<cache>/wide-62/` (downloaded 2026-12-07), cached French factors (no Yahoo file).

## Dry run (as pushed before the real run)

- SPF surveys 1968Q4 .. 2026Q4 (233); French Mkt-RF to 2025-10
- dose 1968-12 .. 2025-08: 681 periods, gaps > 1 0; SD 0.5112; on gate rows mean +2.3217, SD 0.5290
- lag-1 acf 0.834; |end - start| / SD 0.19; surrogate family phase; gating True
- gate rows 578 (1977-07 .. 2025-08); rows with all 40 shifted doses defined 578
- corr(dose, c12) -0.122, corr(dose, rv) +0.020 on gate rows
- rho_k: 25: +0.27, 27: +0.30, 29: +0.29, 31: +0.28, 33: +0.28, 35: +0.26, 37: +0.24, 39: +0.21, 41: +0.15, 43: +0.10, 45: +0.09, 47: +0.13, 49: +0.14, 51: +0.14, 53: +0.15, 55: +0.19, 57: +0.25, 59: +0.23, 61: +0.22, 63: +0.22, 65: +0.23, 67: +0.22, 69: +0.18, 71: +0.15, 73: +0.14, 75: +0.14, 77: +0.11, 79: +0.11, 81: +0.13, 83: +0.13, 85: +0.13, 87: +0.14, 89: +0.16, 91: +0.16, 93: +0.12, 95: +0.14, 97: +0.13, 99: +0.11, 101: +0.14, 103: +0.12
- regime, cut 2001-07-01: W103 regime check: dose from-2001-07-01 shift -0.61 SD, outcome +0.01 SD, r_break -0.001; favours b < 0, predicted b > 0: no flag.
- regime, cut 2009-01-01 (shown): W103 regime check: dose from-2009-01-01 shift -0.74 SD, outcome +0.17 SD, r_break -0.028; favours b < 0, predicted b > 0: no flag.
- smoothing screen (profit-disagreement): n 680, acf1 -0.00, acf2 -0.00, VR(6) 0.57, zero share 0.67, class stale (2)

## Gate

- b -0.04196 per dose unit (-0.02220 per SD 0.5290), NW t -0.13, n 578
- rank of t among 41 earlier-dose calendars (most positive = 1): 33 (median +0.39, SD 0.93, 5-95% -1.55 .. +1.68)
- rank among 41 phase surrogates (gating): 24 (median +0.03, SD 0.90)
- rank among 41 iaaft surrogates (shown): 19 (median -0.23, SD 0.84)
- **FAIL**

## Shown cells (not gating)

- 1. horizon 12 months, NW 12: b -1.4536, t -0.56, n 567
- 2. ln RGDP_D2(T+1): b -0.1766, t -0.58, n 578
- 3. ln mean CPROF_D2(T+1 .. T+3): b -0.0981, t -0.28, n 578
- 4. no controls: b -0.0467, t -0.14, n 578
- 5. rows 1977-07 .. 1990-06: b +1.5118, t +0.99, n 156; rows 1990-07 .. 2025-08: b -0.1465, t -0.41, n 422
- 6. without 2008-09 .. 2009-06: b -0.0587, t -0.18, n 568
- 7. detrended (minus the previous 40 surveys): b -0.0841, t -0.22, n 561
- 8. + W104's dose as a control: b -0.0837, t -0.25, n 578

Earlier-dose t's: 25: +1.03, 27: +0.34, 29: +0.92, 31: +0.97, 33: +0.20, 35: +1.22, 37: +0.43, 39: +1.11, 41: +1.68, 43: -0.13, 45: +0.10, 47: -0.37, 49: +0.33, 51: +0.74, 53: +0.28, 55: +0.46, 57: +1.10, 59: +0.96, 61: +0.64, 63: +0.29, 65: +1.75, 67: +0.04, 69: +0.27, 71: +0.08, 73: -0.23, 75: -0.62, 77: -2.56, 79: -1.55, 81: -1.55, 83: -1.59, 85: +0.13, 87: +0.13, 89: +0.86, 91: +1.27, 93: +1.70, 95: +0.87, 97: +1.32, 99: +0.85, 101: +0.77, 103: +0.21
