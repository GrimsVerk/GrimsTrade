# wide-51 dry run (W82, W83): no outcome statistic

## W82
French months 1926-07 .. 2025-10; BLS LNS14000000 vintages from 1960-03-15
trend-negative months in 1960-02 .. 2025-06: 176 in 24 spells; share of all months 0.22
dose months from the first vintage (placebo shifts only): 133; lag m - L on as-known months: {0: 787, 1: 1}
corr(U, c12) on gate rows -0.474
smoothing screen (BLS LNS14000000 latest vintage 1948-2025, first differences): n 932, acf1 +0.04, acf2 -0.04, VR(6) 1.01, zero share 0.24, class stale (2)
dose 1949-01 .. 2025-09: 921 months, contiguous True; SD 0.778; on gate rows mean +0.231, SD 0.681
lag-1 acf 0.862; |end - start| / SD 0.48; surrogate family phase; gating True
gate rows 176 (1960-03 .. 2023-02); all 40 shifts defined True
rho_k: 25: -0.21, 27: -0.19, 29: -0.18, 31: -0.17, 33: -0.14, 35: -0.17, 37: -0.12, 39: -0.09, 41: -0.10, 43: -0.15, 45: -0.15, 47: -0.16, 49: -0.09, 51: -0.01, 53: +0.03, 55: +0.04, 57: +0.06, 59: +0.05, 61: -0.02, 63: -0.04, 65: -0.08, 67: -0.14, 69: -0.18, 71: -0.18, 73: -0.14, 75: -0.06, 77: +0.03, 79: +0.13, 81: +0.20, 83: +0.31, 85: +0.34, 87: +0.37, 89: +0.30, 91: +0.20, 93: +0.10, 95: +0.01, 97: -0.06, 99: -0.12, 101: -0.18, 103: -0.18
regime, cut 2009-01-01: W82 regime check: dose post-2008 shift +0.06 SD, outcome +0.66 SD, r_break +0.006; favours b > 0, predicted b < 0: no flag.
regime, cut 1984-01-01: W82 regime check: dose from 1984-01-01 shift -0.10 SD, outcome -0.00 SD, r_break +0.000; favours b > 0, predicted b < 0: no flag. (shown)

## W83
G.17 IP.B50001.S vintages from 1927-01-26; first-vintage months 0; lag counts {0: 1175, 1: 10}
corr(G, rv12) on gate rows -0.202
smoothing screen (G.17 IP.B50001.S latest vintage 1919-2025, log changes): n 1281, acf1 +0.49, acf2 +0.19, VR(6) 2.14, zero share 0.02, class smoothed (1c 3a)
dose 1927-01 .. 2025-09: 1185 months, contiguous True; SD 9.917; on gate rows mean +2.547, SD 7.349
lag-1 acf 0.953; |end - start| / SD 0.09; surrogate family phase; gating True
gate rows 1020 (1940-07 .. 2025-06); all 40 shifts defined True
rho_k: 25: -0.01, 27: -0.02, 29: -0.05, 31: -0.09, 33: -0.12, 35: -0.14, 37: -0.15, 39: -0.14, 41: -0.11, 43: -0.08, 45: -0.04, 47: -0.03, 49: -0.03, 51: -0.06, 53: -0.09, 55: -0.12, 57: -0.14, 59: -0.15, 61: -0.17, 63: -0.16, 65: -0.13, 67: -0.09, 69: -0.08, 71: -0.05, 73: -0.02, 75: +0.02, 77: +0.03, 79: +0.01, 81: +0.00, 83: +0.01, 85: +0.06, 87: +0.11, 89: +0.17, 91: +0.24, 93: +0.30, 95: +0.31, 97: +0.25, 99: +0.16, 101: +0.07, 103: -0.03
regime, cut 2009-01-01: W83 regime check: dose post-2008 shift -0.23 SD, outcome +0.58 SD, r_break -0.021; favours b < 0, predicted b < 0: no flag.
regime, cut 1984-01-01: W83 regime check: dose from 1984-01-01 shift -0.14 SD, outcome +0.71 SD, r_break -0.024; favours b < 0, predicted b < 0: no flag. (shown)
