# W83 `slow-variance-load`: results

Card: `research/cards/wide-51.md`. Code: `research/lib/wide51.py`. One real run. Inputs:
desktop cache (P8 vintages cached 2026-11-12, French factors cached 2026-11-12).

- G.17 IP.B50001.S vintages from 1927-01-26; first-vintage months 0; lag counts {0: 1175, 1: 10}
- corr(G, rv12) on gate rows -0.202
- smoothing screen (G.17 IP.B50001.S latest vintage 1919-2025, log changes): n 1281, acf1 +0.49, acf2 +0.19, VR(6) 2.14, zero share 0.02, class smoothed (1c 3a)
- dose 1927-01 .. 2025-09: 1185 months, contiguous True; SD 9.917; on gate rows mean +2.547, SD 7.349
- lag-1 acf 0.953; |end - start| / SD 0.09; surrogate family phase; gating True
- gate rows 1020 (1940-07 .. 2025-06); all 40 shifts defined True
- rho_k: 25: -0.01, 27: -0.02, 29: -0.05, 31: -0.09, 33: -0.12, 35: -0.14, 37: -0.15, 39: -0.14, 41: -0.11, 43: -0.08, 45: -0.04, 47: -0.03, 49: -0.03, 51: -0.06, 53: -0.09, 55: -0.12, 57: -0.14, 59: -0.15, 61: -0.17, 63: -0.16, 65: -0.13, 67: -0.09, 69: -0.08, 71: -0.05, 73: -0.02, 75: +0.02, 77: +0.03, 79: +0.01, 81: +0.00, 83: +0.01, 85: +0.06, 87: +0.11, 89: +0.17, 91: +0.24, 93: +0.30, 95: +0.31, 97: +0.25, 99: +0.16, 101: +0.07, 103: -0.03
- regime, cut 2009-01-01: W83 regime check: dose post-2008 shift -0.23 SD, outcome +0.58 SD, r_break -0.021; favours b < 0, predicted b < 0: no flag.
- regime, cut 1984-01-01: W83 regime check: dose from 1984-01-01 shift -0.14 SD, outcome +0.71 SD, r_break -0.024; favours b < 0, predicted b < 0: no flag. (shown)
- **Gate: b -0.0058 ln-variance units per unit of the dose (-0.0428 per SD 7.349 on the gate rows), NW t -1.54 (predicted b < 0), 1020 rows; rank of -t 1 of 41 (shifted), 3 of 41 (phase surrogates, gating: True). Pass: False.**
- Shown, not gating: rank of -t among 40 `iaaft` surrogates: 5 of 41.
- Replication: not run (the gate failed)

## Nulls

| Family | SD | share abs t >= 2 | 5% | median | 95% | min | max |
|---|---:|---:|---:|---:|---:|---:|---:|
| shifted | 0.97 | 0.03 | -1.07 | -0.36 | +1.74 | -1.23 | +2.25 |
| phase | 1.10 | 0.10 | -1.56 | +0.40 | +1.76 | -2.02 | +2.11 |
| iaaft | 1.34 | 0.12 | -1.71 | +0.00 | +2.40 | -2.36 | +3.44 |

Shifted t_k: 25: -0.68, 27: -0.68, 29: +0.13, 31: +1.11, 33: +1.73, 35: +1.68, 37: +1.34, 39: +0.85, 41: +0.44, 43: +0.13, 45: -0.54, 47: -0.73, 49: -0.46, 51: -0.38, 53: -0.67, 55: -0.85, 57: -0.89, 59: -0.67, 61: -0.35, 63: +0.10, 65: +0.15, 67: +0.31, 69: +1.42, 71: +2.25, 73: +2.00, 75: +1.35, 77: +1.21, 79: +0.83, 81: +0.29, 83: -0.44, 85: -1.05, 87: -1.23, 89: -0.69, 91: -0.61, 93: -1.20, 95: -1.06, 97: -0.44, 99: -0.50, 101: -0.86, 103: -0.11

## Shown cells (not gating)

| Cell | b | t | rows |
|---|---:|---:|---:|
| 1. Horizon 1 month (NW 0) | -0.0051 | -1.82 | 1020 |
| 2. Horizon 6 months (NW 6) | -0.0079 | -1.92 | 1017 |
| 3. No rv12 | -0.0078 | -2.08 | 1020 |
| 4. No controls | -0.0163 | -3.16 | 1020 |
| 5a. Rows 1940-07 .. 1982-12 | -0.0062 | -1.44 | 510 |
| 5b. Rows 1983-01 .. 2025-06 | -0.0077 | -0.76 | 510 |
| 6. Post-sample rows 2011-01 .. 2025-06 | +0.0026 | +0.12 | 174 |
| 7. Today's revised series as the dose (L = m) | -0.0076 | -2.03 | 1020 |
| 8. Without rows 2008-01 .. 2009-12 | -0.0055 | -1.42 | 996 |
| 9. Without rows 2020-01 .. 2020-12 | -0.0062 | -1.63 | 1008 |
| 10. W82's unemployment gap U as the dose (1960 on; predicted b > 0) | -0.0305 | -0.86 | 785 |
| 11. Level outcome RV (sum of squares, not log) | -0.8036 | -2.24 | 1020 |
| 12. Return cell: Mkt-RF m+2 .. m+4 on G, controls c12, c1, rv (descriptive) | -0.1109 | -1.69 | 1020 |
