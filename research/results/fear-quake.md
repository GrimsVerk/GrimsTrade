# W93 `fear-quake`: results

Card: `research/cards/wide-57.md`. Code: `research/lib/wide57.py (helpers of wide53.py)`. One real run. Inputs:
desktop cache (US equity implied-volatility index (P10 a) and implied-volatility-of-volatility index (P10 b) histories cached 2026-11-12; Yahoo daily files cached
2026-11-12, read as cached, no new Yahoo request), read to 2025-10-31.

- US equity implied-volatility index (P10 a) bars 9049 (1990-01-02 .. 2025-10-31); implied-volatility-of-volatility index (P10 b) bars 4887 (2006-03-06 .. 2025-10-31); SPY bars 8247 (1993-01-29 .. 2025-10-31)
- corr(D, ln US equity implied-volatility index (P10 a) at T) -0.020 (1652 rows); corr(D, ln implied-volatility-of-volatility index (P10 b) at T) +0.318 (1015 rows)
- smoothing screen (weekly Hill index of US equity implied-volatility index (P10 a) rises, first differences): n 1817, acf1 -0.06, acf2 -0.02, VR(6) 0.82, zero share 0.37, class stale (2)
- dose 1991-01-04 .. 2025-10-31: 1818 weeks, gaps > 1 week 0; SD 0.1077; on gate rows mean +0.4442, SD 0.1087
- lag-1 acf 0.972; |end - start| / SD 0.44; surrogate family phase; gating True
- gate rows 1652 (1994-02-04 .. 2025-09-26); rows with all 40 shifted doses defined 1652
- corr(dose, c52) +0.226, corr(dose, rv4) -0.075 on gate rows
- rho_k: 27: +0.52, 29: +0.48, 31: +0.45, 33: +0.43, 35: +0.41, 37: +0.38, 39: +0.36, 41: +0.33, 43: +0.31, 45: +0.28, 47: +0.26, 49: +0.23, 51: +0.21, 53: +0.19, 55: +0.19, 57: +0.18, 59: +0.17, 61: +0.16, 63: +0.15, 65: +0.14, 67: +0.14, 69: +0.13, 71: +0.13, 73: +0.13, 75: +0.13, 77: +0.14, 79: +0.14, 81: +0.14, 83: +0.14, 85: +0.13, 87: +0.12, 89: +0.12, 91: +0.12, 93: +0.12, 95: +0.11, 97: +0.11, 99: +0.11, 101: +0.11, 103: +0.10, 105: +0.10
- regime, cut 2009-01-01: W93 regime check: dose from-2009-01-01 shift +0.83 SD, outcome +0.14 SD, r_break +0.028; favours b > 0, predicted b > 0: FLAG (easy side).
- regime, cut 2017-01-01 (shown): W93 regime check: dose from-2017-01-01 shift +0.86 SD, outcome +0.09 SD, r_break +0.015; favours b > 0, predicted b > 0: no flag.
- **Gate: b +0.0177 log return per unit of the dose (+0.0019 per SD 0.1087 on the gate rows), NW t +1.21 (predicted b > 0), 1652 rows; rank of t 1 of 41 (shifted), 8 of 41 (phase surrogates, gating: True). Pass: False.**
- Shown, not gating: rank of t among 40 `iaaft` surrogates: 12 of 41.
- Replication: not run (the gate failed)

## Nulls

| Family | SD | share abs t >= 2 | 5% | median | 95% | min | max |
|---|---:|---:|---:|---:|---:|---:|---:|
| shifted | 0.78 | 0.00 | -1.47 | -0.63 | +0.68 | -1.63 | +0.86 |
| phase | 1.36 | 0.10 | -2.14 | -0.11 | +1.95 | -2.76 | +2.27 |
| iaaft | 1.56 | 0.28 | -2.29 | +0.20 | +2.58 | -2.73 | +3.38 |

Shifted t_k: 27: +0.26, 29: +0.04, 31: -0.12, 33: +0.16, 35: +0.40, 37: +0.43, 39: +0.36, 41: +0.59, 43: +0.83, 45: +0.67, 47: +0.50, 49: +0.16, 51: -0.46, 53: -0.97, 55: -1.38, 57: -1.46, 59: -1.24, 61: -1.22, 63: -1.39, 65: -1.28, 67: -1.24, 69: -1.28, 71: -1.15, 73: -1.36, 75: -1.63, 77: -1.61, 79: -1.47, 81: -1.22, 83: -0.91, 85: -0.65, 87: -0.61, 89: -0.84, 91: -0.87, 93: -0.68, 95: -0.61, 97: -0.57, 99: -0.52, 101: -0.08, 103: +0.55, 105: +0.86

## Shown cells (not gating)

| Cell | b | t | rows |
|---|---:|---:|---:|
| 1. Horizon 1 week (bars T+1 .. T+8; NW 0) | +0.0062 | +1.17 | 1652 |
| 2. Horizon 13 weeks (T+1 .. T+92; NW 12) | +0.0474 | +1.24 | 1643 |
| 3. No rv52 | +0.0195 | +1.36 | 1652 |
| 4. No controls | +0.0221 | +1.52 | 1652 |
| 5. ln US equity implied-volatility index (P10 a) at T added as a control | +0.0170 | +1.17 | 1652 |
| 6. ln implied-volatility-of-volatility index (P10 b) at T added as a control (rows from 2007-03) | +0.0114 | +0.56 | 970 |
| 7. k = 13 | +0.0303 | +2.02 | 1652 |
| 8. k = 50 | +0.0227 | +1.28 | 1652 |
| 9. A10: skewness of 252 daily US equity implied-volatility index (P10 a) log changes as the dose | -0.0008 | -0.24 | 1652 |
| 10. Price-tail twin: Hill (k 25) of 252 daily SPY log losses as the dose | +0.0259 | +1.51 | 1652 |
| 11a. Rows 1994-02 .. 2009-12 | +0.0096 | +0.33 | 831 |
| 11b. Rows 2010-01 .. 2025-09 | +0.0088 | +0.45 | 821 |
| 12. Without rows 2008-09 .. 2009-06 | +0.0221 | +1.57 | 1609 |
| 13. Without rows 2020-02 .. 2020-06 | +0.0178 | +1.29 | 1631 |
| 14. Variance cell: ln RV of SPY (no predicted sign; ln-variance units) | -0.5323 | -2.05 | 1652 |
