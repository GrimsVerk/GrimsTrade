# W84 `leverage-load`: results

Card: `research/cards/wide-52.md`. Code: `research/lib/wide52.py`. One real run. Inputs:
desktop cache (Yahoo daily files cached 2026-11-12, Binance funding files, CFTC legacy
COT zips), read to 2025-10-31.

- funding payments read 6393 (2020-01-01 .. 2025-10-31); payments per 28-day window min 86, max 87
- share of payments at the 0.01% default rate 0.38; share negative 0.13; largest F +0.958 (annual rate) in the window to 2021-02-26
- smoothing screen (BTCUSDT 8-hourly funding rate, first differences): n 6392, acf1 -0.35, acf2 -0.04, VR(6) 0.29, zero share 0.29, class stale (2)
- dose 2020-01-31 .. 2025-10-03: 297 weeks, gaps > 1 week 0; SD 0.1652; on gate rows mean +0.1254, SD 0.1643
- lag-1 acf 0.953; |end - start| / SD 1.08; surrogate family iaaft; gating True
- gate rows 249 (2021-01-01 .. 2025-10-03); rows with all 40 shifted doses defined 249
- corr(dose, c52) +0.575, corr(dose, rv4) +0.392 on gate rows
- rho_k: 9: +0.47, 10: +0.41, 11: +0.37, 12: +0.32, 13: +0.26, 14: +0.19, 15: +0.13, 16: +0.08, 17: +0.05, 18: +0.03, 19: +0.02, 20: +0.02, 21: +0.02, 22: +0.02, 23: +0.03, 24: +0.04, 25: +0.06, 26: +0.09, 27: +0.11, 28: +0.13, 29: +0.14, 30: +0.13, 31: +0.13, 32: +0.13, 33: +0.14, 34: +0.16, 35: +0.17, 36: +0.18, 37: +0.16, 38: +0.14, 39: +0.10, 40: +0.06, 41: +0.02, 42: -0.01, 43: -0.03, 44: -0.03, 45: -0.02, 46: -0.00, 47: +0.02, 48: +0.04
- regime, cut 2023-01-01: W84 regime check: dose from-2023-01-01 shift -0.56 SD, outcome -1.10 SD, r_break +0.151; favours b > 0, predicted b > 0: FLAG (easy side).
- regime, cut 2009-01-01 (shown): W84 regime check: n/a (0 rows before 2009-01-01, 249 from it; needs 24 a side).
- **Gate: b +1.2152 ln-variance units per unit of the dose (+0.1997 per SD 0.1643 on the gate rows), NW t +2.46 (predicted b > 0), 249 rows; rank of t 4 of 41 (shifted), 2 of 41 (iaaft surrogates, gating: True). Pass: False.**
- Shown, not gating: rank of t among 40 `phase` surrogates: 2 of 41.
- Replication: not run (the gate failed)

## Nulls

| Family | SD | share abs t >= 2 | 5% | median | 95% | min | max |
|---|---:|---:|---:|---:|---:|---:|---:|
| shifted | 1.36 | 0.12 | -1.38 | -0.73 | +2.73 | -1.56 | +2.93 |
| iaaft | 1.27 | 0.10 | -1.81 | -0.26 | +1.73 | -2.46 | +4.17 |
| phase | 1.47 | 0.10 | -2.43 | +0.05 | +1.86 | -3.23 | +2.67 |

Shifted t_k: 9: +1.29, 10: +1.60, 11: +2.15, 12: +2.73, 13: +2.93, 14: +2.77, 15: +2.34, 16: +1.84, 17: +1.39, 18: +1.12, 19: +1.01, 20: +0.83, 21: +0.35, 22: -0.44, 23: -1.11, 24: -1.47, 25: -1.56, 26: -1.38, 27: -1.19, 28: -1.13, 29: -1.14, 30: -1.14, 31: -1.03, 32: -0.85, 33: -0.77, 34: -0.81, 35: -0.89, 36: -0.92, 37: -0.80, 38: -0.74, 39: -0.72, 40: -0.75, 41: -0.80, 42: -0.83, 43: -0.84, 44: -0.72, 45: -0.44, 46: +0.05, 47: +0.79, 48: +1.55

## Shown cells (not gating)

| Cell | b | t | rows |
|---|---:|---:|---:|
| 1. Horizon 1 week (NW 0) | +0.9920 | +2.68 | 249 |
| 2. Horizon 13 weeks (NW 12) | +0.8986 | +2.83 | 240 |
| 3. No rv52 | +1.5918 | +2.88 | 249 |
| 4. No controls | +1.9975 | +4.28 | 249 |
| 5. Mean absolute funding as the dose | +1.2565 | +2.29 | 249 |
| 6a. Rows 2021-01 .. 2023-06 | +1.0927 | +2.30 | 131 |
| 6b. Rows 2023-07 .. 2025-10 | +1.5422 | +1.80 | 118 |
| 7. Without rows 2022-04 .. 2022-12 | +1.0830 | +2.31 | 209 |
| 8. Level outcome RV (not log) | +0.0483 | +2.45 | 249 |
| 9. Downside cell: ln sum of squared negative daily returns | +1.2492 | +1.54 | 249 |
| 10. Return cell: ln(close f+28 / close f), controls c4, c52, rv4 (log return) | -0.0983 | -0.51 | 249 |
