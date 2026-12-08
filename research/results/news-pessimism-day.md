# Gate W-new `news-pessimism-day`: result

Card: `research/cards/news-pessimism-day-1.md`. Script: `research/lib/newspess1.py`. Data: American Stories (Dell et al. 2023, CC BY 4.0) daily word counts (`news-pessimism-day-counts.csv`); negative words from private dataset P20, a published general-purpose negative-word dictionary (2,005 words; not committed); US market from Ken French's daily file. b in basis points of next-session return per SD of z.

**Gate (2525 rows, sessions 1927-05-03 .. 1936-05-18):** b = -8.15 bp per unit z (z SD 1.029 on the rows; acf1 +0.297), Newey-West t -2.11; rank 2 of 41 (most negative = 1). **PASS (kill-only).**

40 earlier-dose calendars: placebo t SD 0.97, share |t| >= 2 2%; quantiles 5% -1.74, 50% -0.12, 95% +1.25; smallest -2.54, largest +1.75.

| k (sessions; earlier dose) | t |
|---:|---:|
| 25 | +0.12 |
| 27 | -0.89 |
| 29 | -0.22 |
| 31 | -1.49 |
| 33 | -1.88 |
| 35 | -1.17 |
| 37 | +0.88 |
| 39 | +1.27 |
| 41 | -0.17 |
| 43 | -0.03 |
| 45 | -0.28 |
| 47 | +1.17 |
| 49 | -0.37 |
| 51 | -0.50 |
| 53 | +0.89 |
| 55 | -0.75 |
| 57 | +1.23 |
| 59 | +1.25 |
| 61 | +0.68 |
| 63 | -0.66 |
| 65 | -1.73 |
| 67 | +1.75 |
| 69 | +0.92 |
| 71 | +0.14 |
| 73 | +0.44 |
| 75 | -0.22 |
| 77 | -0.85 |
| 79 | +0.70 |
| 81 | -0.69 |
| 83 | -0.44 |
| 85 | +0.13 |
| 87 | -1.04 |
| 89 | +0.78 |
| 91 | -2.54 |
| 93 | -0.57 |
| 95 | -1.15 |
| 97 | -0.07 |
| 99 | +0.14 |
| 101 | +0.06 |
| 103 | +0.72 |

## Shown (not gating)

| Cell | b (bp per unit z) | t | rows |
|---|---:|---:|---:|
| 1 no controls | -10.37 | -2.86 | 2525 |
| 2 reversal R(t+2..t+5) | -15.15 | -1.67 | 2525 |
| 3 dose from all articles | +1.22 | +0.31 | 2525 |
| 4 rows 1927-05-03 .. 1945-12-31 | -8.15 | -2.11 | 2525 |
| 4 rows 1946-01-01 .. 1936-05-18 | +nan | +nan | 0 |
| 5 z x recession (t+1 in an NBER recession month) | -12.35 | -1.85 | 2525 |
| 5 z x other months | -3.78 | -0.97 | 2525 |
| 7 same session R(t) on z(t), no controls | -38.94 | -10.73 | 2525 |

6 feedback, z(t) on R(t) .. R(t-4) (2525 rows): R(t-0) -0.120 (t -11.17), R(t-1) -0.116 (t -10.14), R(t-2) -0.057 (t -5.37), R(t-3) -0.057 (t -5.78), R(t-4) -0.056 (t -5.77) (z units per % of return).
