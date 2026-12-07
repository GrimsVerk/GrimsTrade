# wide-54 dry run (W88): no outcome statistic

## W88
TFF E-mini S&P 500 reports 991 (2006-06-13 .. 2025-09-23); SPY bars 8247 (1993-01-29 .. 2025-10-31)
share of gate rows with dealers net long 0.12
smoothing screen (E-mini dealers' net / OI, weekly, first differences): n 990, acf1 +0.01, acf2 -0.08, VR(6) 0.90, zero share 0.00, class raw (-)
dose 2006-06-16 .. 2025-09-26: 991 weeks, gaps > 1 week 2; SD 0.1137; on gate rows mean -0.1532, SD 0.1140
lag-1 acf 0.969; |end - start| / SD 0.96; surrogate family phase; gating True
gate rows 886 (2008-06-20 .. 2025-09-26); rows with all 40 shifted doses defined 714
corr(dose, c52) -0.203, corr(dose, rv4) +0.090 on gate rows
rho_k: 27: +0.50, 29: +0.48, 31: +0.45, 33: +0.43, 35: +0.41, 37: +0.39, 39: +0.37, 41: +0.32, 43: +0.28, 45: +0.25, 47: +0.21, 49: +0.18, 51: +0.15, 53: +0.12, 55: +0.08, 57: +0.04, 59: -0.00, 61: -0.04, 63: -0.07, 65: -0.10, 67: -0.14, 69: -0.17, 71: -0.20, 73: -0.22, 75: -0.24, 77: -0.25, 79: -0.25, 81: -0.26, 83: -0.25, 85: -0.25, 87: -0.24, 89: -0.23, 91: -0.22, 93: -0.23, 95: -0.22, 97: -0.21, 99: -0.20, 101: -0.18, 103: -0.17, 105: -0.16
regime, cut 2017-01-01: W88 regime check: dose from-2017-01-01 shift -0.19 SD, outcome +0.08 SD, r_break -0.004; favours b < 0, predicted b > 0: no flag.
regime, cut 2009-01-01 (shown): W88 regime check: dose from-2009-01-01 shift +1.01 SD, outcome +1.39 SD, r_break +0.043; favours b > 0, predicted b > 0: FLAG (easy side).
