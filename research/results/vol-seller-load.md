# W86 `vol-seller-load`: results

Card: `research/cards/wide-53.md`. Code: `research/lib/wide53.py`. One real run. Inputs:
desktop cache (CFTC TFF zips; Yahoo daily files cached 2026-11-12, read as cached, no new
Yahoo request; US equity implied-volatility index (P10 a) history cached 2026-11-12), read to 2025-10-31.

- TFF US equity implied-volatility index (P10 a) reports 950 (2006-08-29 .. 2025-09-23); SPY bars 8247 (1993-01-29 .. 2025-10-31)
- share of gate rows with leveraged funds net short 0.92
- smoothing screen (US equity implied-volatility index (P10 a) futures lev net / OI, weekly, first differences): n 949, acf1 +0.01, acf2 -0.08, VR(6) 0.84, zero share 0.00, class raw (-)
- dose 2006-09-01 .. 2025-09-26: 950 weeks, gaps > 1 week 7; SD 0.1607; on gate rows mean -0.1642, SD 0.1148
- lag-1 acf 0.966; |end - start| / SD 2.25; surrogate family iaaft; gating True
- gate rows 848 (2008-09-05 .. 2025-09-26); rows with all 40 shifted doses defined 557
- corr(dose, c52) -0.123, corr(dose, rv4) +0.245 on gate rows
- rho_k: 27: +0.13, 29: +0.11, 31: +0.13, 33: +0.14, 35: +0.15, 37: +0.13, 39: +0.17, 41: +0.16, 43: +0.19, 45: +0.21, 47: +0.21, 49: +0.20, 51: +0.17, 53: +0.15, 55: +0.12, 57: +0.09, 59: +0.06, 61: +0.05, 63: +0.04, 65: +0.05, 67: +0.04, 69: +0.03, 71: +0.03, 73: +0.03, 75: +0.02, 77: +0.04, 79: +0.07, 81: +0.07, 83: +0.07, 85: +0.05, 87: +0.05, 89: +0.02, 91: +0.02, 93: +0.01, 95: +0.00, 97: -0.01, 99: -0.03, 101: -0.05, 103: -0.06, 105: -0.07
- regime, cut 2017-01-01: W86 regime check: dose from-2017-01-01 shift +0.18 SD, outcome +0.08 SD, r_break +0.003; favours b > 0, predicted b > 0: no flag.
- regime, cut 2009-01-01 (shown): W86 regime check: n/a (13 rows before 2009-01-01, 835 from it; needs 24 a side).
- **Gate: b -0.0255 log return per unit of the dose (-0.0029 per SD 0.1148 on the gate rows), NW t -0.78 (predicted b > 0), 848 rows; rank of t 6 of 41 (shifted), 29 of 41 (iaaft surrogates, gating: True). Pass: False.**
- Shown, not gating: rank of t among 40 `phase` surrogates: 34 of 41.
- Replication: not run (the gate failed)

## Nulls

| Family | SD | share abs t >= 2 | 5% | median | 95% | min | max |
|---|---:|---:|---:|---:|---:|---:|---:|
| shifted | 0.52 | 0.15 | -2.20 | -1.28 | -0.72 | -2.29 | -0.69 |
| iaaft | 1.37 | 0.12 | -1.86 | -0.18 | +2.91 | -2.25 | +3.56 |
| phase | 1.10 | 0.07 | -2.09 | +0.06 | +1.43 | -3.37 | +1.80 |

Shifted t_k: 27: -1.96, 29: -2.29, 31: -2.07, 33: -2.04, 35: -2.20, 37: -2.24, 39: -1.92, 41: -1.79, 43: -1.87, 45: -2.16, 47: -1.94, 49: -1.71, 51: -1.41, 53: -1.02, 55: -1.05, 57: -1.28, 59: -1.37, 61: -1.40, 63: -1.09, 65: -0.87, 67: -0.81, 69: -0.70, 71: -0.81, 73: -0.94, 75: -0.69, 77: -0.72, 79: -0.74, 81: -0.85, 83: -1.34, 85: -1.86, 87: -1.77, 89: -1.27, 91: -1.01, 93: -1.01, 95: -1.07, 97: -1.28, 99: -1.24, 101: -1.02, 103: -0.79, 105: -0.78

## Shown cells (not gating)

| Cell | b | t | rows |
|---|---:|---:|---:|
| 1. Horizon 1 week (bars T+7 .. T+14; NW 0) | -0.0032 | -0.45 | 848 |
| 2. Horizon 13 weeks (NW 12) | -0.0556 | -0.89 | 839 |
| 3. No rv52 | -0.0391 | -1.31 | 848 |
| 4. No controls | -0.0347 | -1.13 | 848 |
| 5. Dealers' net / OI as the dose (predicted b < 0) | +0.0063 | +0.18 | 848 |
| 6a. Rows 2008-09 .. 2017-03 | -0.0335 | -0.75 | 416 |
| 6b. Rows 2017-04 .. 2025-09 | +0.0197 | +0.50 | 432 |
| 7a. Without rows 2017-12 .. 2018-03 | -0.0255 | -0.78 | 831 |
| 7b. Without rows 2020-01 .. 2020-04 | -0.0256 | -0.79 | 831 |
| 8. ln US equity implied-volatility index (P10 a) added as a control | -0.0254 | -0.78 | 848 |
| 9. Variance cell: ln RV of SPY (predicted b < 0) | +0.9045 | +1.87 | 848 |
| 10. QQQ return in place of SPY | -0.0342 | -0.82 | 848 |
