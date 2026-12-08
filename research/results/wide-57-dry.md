# wide-57 dry run (W93): no outcome statistic

## W93
US equity implied-volatility index (P10 a) bars 9049 (1990-01-02 .. 2025-10-31); implied-volatility-of-volatility index (P10 b) bars 4887 (2006-03-06 .. 2025-10-31); SPY bars 8247 (1993-01-29 .. 2025-10-31)
corr(D, ln US equity implied-volatility index (P10 a) at T) -0.020 (1652 rows); corr(D, ln implied-volatility-of-volatility index (P10 b) at T) +0.318 (1015 rows)
smoothing screen (weekly Hill index of US equity implied-volatility index (P10 a) rises, first differences): n 1817, acf1 -0.06, acf2 -0.02, VR(6) 0.82, zero share 0.37, class stale (2)
dose 1991-01-04 .. 2025-10-31: 1818 weeks, gaps > 1 week 0; SD 0.1077; on gate rows mean +0.4442, SD 0.1087
lag-1 acf 0.972; |end - start| / SD 0.44; surrogate family phase; gating True
gate rows 1652 (1994-02-04 .. 2025-09-26); rows with all 40 shifted doses defined 1652
corr(dose, c52) +0.226, corr(dose, rv4) -0.075 on gate rows
rho_k: 27: +0.52, 29: +0.48, 31: +0.45, 33: +0.43, 35: +0.41, 37: +0.38, 39: +0.36, 41: +0.33, 43: +0.31, 45: +0.28, 47: +0.26, 49: +0.23, 51: +0.21, 53: +0.19, 55: +0.19, 57: +0.18, 59: +0.17, 61: +0.16, 63: +0.15, 65: +0.14, 67: +0.14, 69: +0.13, 71: +0.13, 73: +0.13, 75: +0.13, 77: +0.14, 79: +0.14, 81: +0.14, 83: +0.14, 85: +0.13, 87: +0.12, 89: +0.12, 91: +0.12, 93: +0.12, 95: +0.11, 97: +0.11, 99: +0.11, 101: +0.11, 103: +0.10, 105: +0.10
regime, cut 2009-01-01: W93 regime check: dose from-2009-01-01 shift +0.83 SD, outcome +0.14 SD, r_break +0.028; favours b > 0, predicted b > 0: FLAG (easy side).
regime, cut 2017-01-01 (shown): W93 regime check: dose from-2017-01-01 shift +0.86 SD, outcome +0.09 SD, r_break +0.015; favours b > 0, predicted b > 0: no flag.
