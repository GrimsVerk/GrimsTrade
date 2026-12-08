# wide-53 dry run (W86, W87): no outcome statistic

## W86
TFF US equity implied-volatility index (P10 a) reports 950 (2006-08-29 .. 2025-09-23); SPY bars 8247 (1993-01-29 .. 2025-10-31)
share of gate rows with leveraged funds net short 0.92
smoothing screen (US equity implied-volatility index (P10 a) futures lev net / OI, weekly, first differences): n 949, acf1 +0.01, acf2 -0.08, VR(6) 0.84, zero share 0.00, class raw (-)
dose 2006-09-01 .. 2025-09-26: 950 weeks, gaps > 1 week 7; SD 0.1607; on gate rows mean -0.1642, SD 0.1148
lag-1 acf 0.966; |end - start| / SD 2.25; surrogate family iaaft; gating True
gate rows 848 (2008-09-05 .. 2025-09-26); rows with all 40 shifted doses defined 557
corr(dose, c52) -0.123, corr(dose, rv4) +0.245 on gate rows
rho_k: 27: +0.13, 29: +0.11, 31: +0.13, 33: +0.14, 35: +0.15, 37: +0.13, 39: +0.17, 41: +0.16, 43: +0.19, 45: +0.21, 47: +0.21, 49: +0.20, 51: +0.17, 53: +0.15, 55: +0.12, 57: +0.09, 59: +0.06, 61: +0.05, 63: +0.04, 65: +0.05, 67: +0.04, 69: +0.03, 71: +0.03, 73: +0.03, 75: +0.02, 77: +0.04, 79: +0.07, 81: +0.07, 83: +0.07, 85: +0.05, 87: +0.05, 89: +0.02, 91: +0.02, 93: +0.01, 95: +0.00, 97: -0.01, 99: -0.03, 101: -0.05, 103: -0.06, 105: -0.07
regime, cut 2017-01-01: W86 regime check: dose from-2017-01-01 shift +0.18 SD, outcome +0.08 SD, r_break +0.003; favours b > 0, predicted b > 0: no flag.
regime, cut 2009-01-01 (shown): W86 regime check: n/a (13 rows before 2009-01-01, 835 from it; needs 24 a side).

## W87
TFF Treasury reports: 042601 991 (2006-06-13 ..), 044601 991 (2006-06-13 ..), 043602 991 (2006-06-13 ..), 020601 991 (2006-06-13 ..), 020604 797 (2010-03-02 ..), 043607 486 (2016-03-08 ..)
TLT bars 5854 (2002-07-30 .. 2025-10-31); share of gate rows with B > 0 (net short) 0.70
smoothing screen (Treasury lev net short / OI, weekly, first differences): n 990, acf1 -0.08, acf2 +0.04, VR(6) 0.90, zero share 0.00, class raw (-)
dose 2006-06-16 .. 2025-09-26: 991 weeks, gaps > 1 week 2; SD 0.1438; on gate rows mean +0.1018, SD 0.1437
lag-1 acf 0.995; |end - start| / SD 2.63; surrogate family iaaft; gating True
gate rows 886 (2008-06-20 .. 2025-09-26); rows with all 40 shifted doses defined 714
corr(dose, c52) -0.177, corr(dose, rv4) -0.022 on gate rows
rho_k: 27: +0.89, 29: +0.88, 31: +0.88, 33: +0.87, 35: +0.86, 37: +0.85, 39: +0.85, 41: +0.84, 43: +0.83, 45: +0.82, 47: +0.82, 49: +0.81, 51: +0.80, 53: +0.79, 55: +0.77, 57: +0.76, 59: +0.76, 61: +0.75, 63: +0.74, 65: +0.73, 67: +0.72, 69: +0.71, 71: +0.70, 73: +0.69, 75: +0.68, 77: +0.67, 79: +0.66, 81: +0.64, 83: +0.63, 85: +0.62, 87: +0.62, 89: +0.61, 91: +0.60, 93: +0.59, 95: +0.59, 97: +0.58, 99: +0.57, 101: +0.57, 103: +0.56, 105: +0.56
regime, cut 2017-01-01: W87 regime check: dose from-2017-01-01 shift +1.53 SD, outcome -0.23 SD, r_break -0.087; favours b < 0, predicted b > 0: no flag.
regime, cut 2009-01-01 (shown): W87 regime check: dose from-2009-01-01 shift +1.08 SD, outcome -0.87 SD, r_break -0.029; favours b < 0, predicted b > 0: no flag.
