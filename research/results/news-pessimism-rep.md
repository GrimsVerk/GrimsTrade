# R123 (replication of W123 `news-pessimism-day`): result

Card: `research/cards/news-pessimism-rep-1.md`. Script: `research/lib/newspessrep1.py` (W123's `newspess1` code path). Data: W123's daily word counts of American Stories (Dell et al. 2023, CC BY 4.0); negative words from private dataset P20, a published general-purpose negative-word dictionary (2,005 words; not committed); US market from Ken French's daily file. Floor: at least 2 financial articles and 200 financial tokens a session (W123: 20 and 2,000). b in basis points of next-session return per unit z.

**Gate R123 (7238 rows, sessions 1936-05-19 .. 1963-12-30):** b = +0.07 bp per unit z (z SD 1.028 on the rows; acf1 +0.117), Newey-West t +0.07; rank 24 of 41 (most negative = 1). **FAIL; W123 dead.**

40 earlier-dose calendars (rows 7028-7097): placebo t SD 1.12, share |t| >= 2 8%; quantiles 5% -1.61, 50% -0.19, 95% +1.44; smallest -2.90, largest +3.09.

| k (sessions; earlier dose) | t |
|---:|---:|
| 25 | +1.43 |
| 27 | +1.08 |
| 29 | +0.28 |
| 31 | -0.31 |
| 33 | -0.35 |
| 35 | -0.05 |
| 37 | -1.56 |
| 39 | -2.90 |
| 41 | -0.34 |
| 43 | -0.95 |
| 45 | +1.05 |
| 47 | -0.30 |
| 49 | +3.09 |
| 51 | -0.61 |
| 53 | +0.76 |
| 55 | +0.76 |
| 57 | -1.06 |
| 59 | -0.00 |
| 61 | +0.47 |
| 63 | -1.33 |
| 65 | +0.56 |
| 67 | -1.47 |
| 69 | +0.84 |
| 71 | +0.46 |
| 73 | -0.52 |
| 75 | -1.41 |
| 77 | +1.73 |
| 79 | +0.32 |
| 81 | +0.72 |
| 83 | +0.19 |
| 85 | -0.80 |
| 87 | +0.23 |
| 89 | -0.13 |
| 91 | -0.87 |
| 93 | -0.96 |
| 95 | +0.34 |
| 97 | -2.46 |
| 99 | -0.40 |
| 101 | -0.95 |
| 103 | -0.25 |

## Shown (not gating)

| Cell | b (bp per unit z) | t | rows |
|---|---:|---:|---:|
| 1 no controls | -1.87 | -1.93 | 7238 |
| 2 reversal R(t+2..t+5) | -1.78 | -0.74 | 7238 |
| 3 dose from all articles | +1.73 | +1.59 | 7238 |
| 4 rows 1936-05-19 .. 1945-12-31 | -1.20 | -0.67 | 2872 |
| 4 rows 1946-01-01 .. 1963-12-30 | +1.07 | +1.05 | 4366 |
| 5 z x recession (t+1 in an NBER recession month) | -0.99 | -0.36 | 7238 |
| 5 z x other months | +0.34 | +0.36 | 7238 |
| 7 same session R(t) on z(t), no controls | -12.57 | -11.81 | 7238 |
| 8 W123's floor (20 / 2,000) on the R123 span | +nan | +nan | 0 |
| 9 weekly pools, W123's floor, NW 5 weeks (rank 17 of 21) | +2.14 | +0.85 | 1372 |
| 10 bridge: W123's span with the R123 floor (2 / 200) | -8.67 | -2.38 | 2689 |
| 10 check: W123's span with W123's floor (W123's gate) | -8.15 | -2.11 | 2525 |

6 feedback, z(t) on R(t) .. R(t-4) (7238 rows): R(t-0) -0.162 (t -11.80), R(t-1) -0.118 (t -8.89), R(t-2) -0.054 (t -3.93), R(t-3) -0.044 (t -3.34), R(t-4) -0.049 (t -3.42) (z units per % of return).

9 weekly earlier-dose calendars k = 5..43 weeks: t +1.07, +0.19, +2.24, -0.24, +0.74, -0.62, +1.79, +0.50, -1.37, +0.31, -1.19, -0.82, -0.02, -0.86, -0.64, +0.24, -0.13, +1.42, -1.38, -0.20.
