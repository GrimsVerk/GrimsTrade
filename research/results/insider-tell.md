# W107 `insider-tell` (insider-tell-1; card research/cards/insider-tell-1.md)

Code `research/lib/insidertell1.py`, one real run. Inputs: SEC insider transactions data sets (quarterly zips 2006q1 .. 2025q3 under `<cache>/sec/insider-tell-1/`, downloaded 2026-12-08; source: U.S. Securities and Exchange Commission) and cached French factors (no Yahoo file).

## Dry run (as pushed before the real run)

- SEC insider data sets: 79 quarterly zips; 3785060 original Form 4 filings filed 2006-01 .. 2025-08 (236 filing months; months per year 8 .. 12); French Mkt-RF to 2025-10; malformed lines skipped 0
- dose 2006-03 .. 2025-08: 234 periods, gaps > 1 0; SD 0.1828; on gate rows mean -0.3991, SD 0.1386
- lag-1 acf 0.910; |end - start| / SD 0.02; surrogate family phase; gating True
- gate rows 182 (2010-07 .. 2025-08); rows with all 40 shifted doses defined 182
- corr(dose, c12) -0.572, corr(dose, rv) +0.509 on gate rows
- rho_k: 13: -0.05, 14: -0.01, 15: +0.04, 16: +0.03, 17: -0.03, 18: -0.11, 19: -0.15, 20: -0.16, 21: -0.16, 22: -0.16, 23: -0.17, 24: -0.17, 25: -0.18, 26: -0.18, 27: -0.16, 28: -0.11, 29: -0.04, 30: +0.04, 31: +0.12, 32: +0.18, 33: +0.24, 34: +0.26, 35: +0.26, 36: +0.27, 37: +0.27, 38: +0.28, 39: +0.26, 40: +0.25, 41: +0.25, 42: +0.25, 43: +0.25, 44: +0.23, 45: +0.20, 46: +0.17, 47: +0.17, 48: +0.17, 49: +0.13, 50: +0.07, 51: +0.02, 52: -0.03
- regime, cut 2018-02-01: W107 regime check: dose from-2018-02-01 shift -0.17 SD, outcome -0.06 SD, r_break +0.003; favours b > 0, predicted b > 0: no flag.
- smoothing screen (insider-tell): n 233, acf1 +0.35, acf2 +0.00, VR(6) 1.17, zero share 0.00, class mild (3a)

## Gate

- b +2.34888 per dose unit (+0.32566 per SD 0.1386), NW t +0.86, n 182
- rank of t among 41 earlier-dose calendars (most positive = 1): 17 (median -0.18, SD 2.01, 5-95% -1.89 .. +4.81)
- rank among 41 phase surrogates (gating): 14 (median +0.09, SD 1.17)
- rank among 41 iaaft surrogates (shown): 9 (median -0.09, SD 1.15)
- **FAIL**

## Shown cells (not gating)

- 1. horizon 12 months, NW 12: b +7.2974, t +0.75, n 171
- 2. value-weighted ratio: b -0.8328, t -2.45, n 182
- 3. one filing month: b +3.7074, t +1.37, n 182
- 4. minus its trailing 24 months (m-26 .. m-3): b -3.6060, t -1.51, n 182
- 5. no controls: b +3.2320, t +1.82, n 182
- 6. all dose rows 2006-03 .. 2025-08: b +0.0680, t +0.02, n 234
- 7. without 2020-02 .. 2020-06: b +3.3796, t +1.19, n 177
- 8. protocol family k 25..103 on rows 2014-10 .. 2025-08: b +1.4674, t +0.45, n 131; rank 16 of 41 (most positive = 1; shifted median -0.28)

Earlier-dose t's: 13: +0.98, 14: +2.34, 15: +5.04, 16: +5.38, 17: +4.80, 18: +3.15, 19: +2.84, 20: +2.93, 21: +2.03, 22: +1.78, 23: +0.91, 24: +1.01, 25: -0.16, 26: -0.64, 27: -1.21, 28: -1.14, 29: -1.40, 30: -1.88, 31: -1.52, 32: -0.87, 33: -0.51, 34: -0.87, 35: -1.07, 36: -1.35, 37: -1.80, 38: -2.16, 39: -2.06, 40: -1.86, 41: -1.49, 42: -0.61, 43: -0.20, 44: -0.14, 45: -0.59, 46: -0.29, 47: +0.45, 48: +1.21, 49: +0.70, 50: +1.05, 51: +1.43, 52: +2.16
