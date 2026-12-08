# insider-tell-1 dry run (dose, nulls, regime line, screen; no dose-outcome fit)

## W107 `insider-tell`

- SEC insider data sets: 79 quarterly zips; 3785060 original Form 4 filings filed 2006-01 .. 2025-08 (236 filing months; months per year 8 .. 12); French Mkt-RF to 2025-10; malformed lines skipped 0
- dose 2006-03 .. 2025-08: 234 periods, gaps > 1 0; SD 0.1828; on gate rows mean -0.3991, SD 0.1386
- lag-1 acf 0.910; |end - start| / SD 0.02; surrogate family phase; gating True
- gate rows 182 (2010-07 .. 2025-08); rows with all 40 shifted doses defined 182
- corr(dose, c12) -0.572, corr(dose, rv) +0.509 on gate rows
- rho_k: 13: -0.05, 14: -0.01, 15: +0.04, 16: +0.03, 17: -0.03, 18: -0.11, 19: -0.15, 20: -0.16, 21: -0.16, 22: -0.16, 23: -0.17, 24: -0.17, 25: -0.18, 26: -0.18, 27: -0.16, 28: -0.11, 29: -0.04, 30: +0.04, 31: +0.12, 32: +0.18, 33: +0.24, 34: +0.26, 35: +0.26, 36: +0.27, 37: +0.27, 38: +0.28, 39: +0.26, 40: +0.25, 41: +0.25, 42: +0.25, 43: +0.25, 44: +0.23, 45: +0.20, 46: +0.17, 47: +0.17, 48: +0.17, 49: +0.13, 50: +0.07, 51: +0.02, 52: -0.03
- regime, cut 2018-02-01: W107 regime check: dose from-2018-02-01 shift -0.17 SD, outcome -0.06 SD, r_break +0.003; favours b > 0, predicted b > 0: no flag.
- smoothing screen (insider-tell): n 233, acf1 +0.35, acf2 +0.00, VR(6) 1.17, zero share 0.00, class mild (3a)
