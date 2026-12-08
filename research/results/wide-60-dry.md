# wide-60 dry run (doses, nulls, regime lines, screens; no dose-outcome fit)

## W99 `bank-safe-share`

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

## W100 `noncore-funding`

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
