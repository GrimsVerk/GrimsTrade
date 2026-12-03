# W72 `storage-premium`: results

Card: `research/cards/wide-44.md`. Code: `research/lib/wide44.py`. One real run.

- returns 1985-02 .. 2024-04: 471; dose 1987-08 .. 2026-11: 472, contiguous True
- gate rows 333 (1996-03 .. 2023-11); all 40 shifts defined True
- F1 month-end on or after the 25th: 99.8% of months
- dose mean +0.024, SD 0.096; lag-1 acf 0.962; |end - start| / SD 0.10
- surrogate family: phase; gating: True
- rho_k: 25: +0.17, 27: +0.15, 29: +0.14, 31: +0.14, 33: +0.15, 35: +0.16, 37: +0.19, 39: +0.22, 41: +0.23, 43: +0.25, 45: +0.26, 47: +0.23, 49: +0.20, 51: +0.17, 53: +0.13, 55: +0.10, 57: +0.06, 59: +0.02, 61: +0.00, 63: -0.00, 65: -0.02, 67: -0.05, 69: -0.08, 71: -0.08, 73: -0.07, 75: -0.06, 77: -0.04, 79: -0.02, 81: +0.02, 83: +0.06, 85: +0.08, 87: +0.11, 89: +0.14, 91: +0.17, 93: +0.18, 95: +0.19, 97: +0.18, 99: +0.16, 101: +0.12, 103: +0.10
- cut 2009-01-01: W72 regime check: dose post-2008 shift +0.82 SD, outcome -0.12 SD, r_break -0.026; favours b < 0, predicted b < 0: FLAG (easy side).
- cut 2014-07-01: W72 regime check: dose from 2014-07-01 shift +0.68 SD, outcome -0.17 SD, r_break -0.026; favours b < 0, predicted b < 0: FLAG (easy side).
- **Gate: b -4.194 % over three months per unit of D (-0.403 % per SD of 0.096), NW t -0.28 (predicted b < 0); rank of -t 25 of 41 (shifted), 13 of 41 (phase surrogates, gating: True). Pass: False.**
- Shown, not gating: rank among 40 `iaaft` surrogates: 21 of 41.
- Channel check: corr(D(m), basis at the end of m+1) +0.46 (333 rows). Review fix (2026-12-03): the first run used the basis of the end of m (one month early), +0.57; regenerated with the card's timing.

Smoothing screen (`smoothscreen1`, monthly ln stock levels):

| Period | Changes | acf1 | acf2 | VR6 | Class | Flags |
|---|---:|---:|---:|---:|---|---|
| crude 1982-1995 | 160 | +0.10 | -0.15 | 0.73 | raw | - |
| crude 1996-2009 | 167 | +0.13 | -0.01 | 1.04 | raw | - |
| crude 2010-2026 | 202 | +0.31 | -0.09 | 1.15 | mild | 3a |

| Cell | b, % | t | Rows |
|---|---:|---:|---:|
| Gate | -4.194 | -0.28 | 333 |
| Horizon 1 month (NW 1) | -1.244 | -0.18 | 333 |
| Horizon 6 months (NW 6) | -3.697 | -0.14 | 331 |
| Horizon 12 months (NW 12) | -4.053 | -0.07 | 325 |
| No controls | -2.895 | -0.21 | 333 |
| With basis q at entry (ln F2 - ln F1, end of m+1); review fix 2026-12-03, first run +1.147 / +0.07 used the end-of-m basis | -8.914 | -0.56 | 333 |
| Rows 1996-03 .. 2009-12 | -1.660 | -0.06 | 166 |
| Rows 2010-01 .. 2023-11 | +3.492 | +0.17 | 167 |
| Without rows 2014-06 .. 2017-12 | -2.387 | -0.11 | 290 |
| Without rows 2019-10 .. 2020-12 | +0.340 | +0.02 | 318 |
| Dose minus its own mean over m-60 .. m-1 | +15.931 | +0.75 | 333 |

| Null | SD | share \|t\|>=2 | 5% | 50% | 95% | min | max |
|---|---:|---:|---:|---:|---:|---:|---:|
| Shifted (k 25..103) | 1.00 | 0.05 | -1.95 | -0.71 | +1.01 | -2.22 | +1.08 |
| Surrogates (phase) | 1.30 | 0.17 | -2.09 | +0.08 | +2.04 | -2.30 | +2.59 |
| Surrogates (iaaft, shown) | 1.37 | 0.15 | -1.75 | -0.31 | +2.35 | -2.24 | +3.46 |

Shifted t by k: 25: -1.58, 27: -1.38, 29: -1.41, 31: -1.85, 33: -1.79, 35: -1.82, 37: -1.94, 39: -2.22, 41: -2.14, 43: -1.40, 45: -1.29, 47: -1.09, 49: -0.70, 51: -0.52, 53: -0.23, 55: -0.17, 57: -0.22, 59: +0.46, 61: +0.95, 63: +1.08, 65: +1.05, 67: +0.76, 69: +1.00, 71: +0.76, 73: -0.15, 75: -0.57, 77: -1.33, 79: -1.34, 81: -0.71, 83: -1.18, 85: -1.59, 87: -1.48, 89: -1.26, 91: -1.32, 93: -0.40, 95: -0.10, 97: -0.11, 99: +0.27, 101: +0.68, 103: +0.55

R72: not run (the gate failed)

## Review notes (2026-12-03, after the one real run; gate numbers unchanged)

1. Basis cell and channel check regenerated with the basis at entry (end of m+1), as the card
   defines it; the first run read the end-of-m basis (`lag(q, 1)` instead of `lag(q, -1)`):
   cell t +0.07 -> -0.56, corr +0.57 -> +0.46. Gate and other cells reproduce exactly.
2. Month ends: the code takes each series' own last quote of the month; the card says the last
   day with both quoted. They differ in 8 months (1996-03, 1997-07, 1997-11, 2000-02, 2000-06,
   2002-09, 2006-06, 2011-05; 14 monthly returns change). With the card's rule
   (`wide44.py review`, post-review check, not re-gated): b -5.069, t -0.345, 333 rows, ranks 25
   and 13 of 41 (phase): the same verdict.
3. The 6- and 12-month cells use outcome months up to 2024-04, a partial month (the EIA futures
   series end 2024-04-05); the gate (3 months, outcomes to 2024-03) does not.
4. Counted under W22's mechanism (lead's decision): see `research/wide-44.md`.

