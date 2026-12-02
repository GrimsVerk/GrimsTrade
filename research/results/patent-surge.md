# W50 `patent-surge` (patent-gate-1), run 2026-12-02 12:25 UTC

## Counts (dry run)

| Market | count years | dose years (P(t-1) >= 100) | rows | first-last row t |
|---|---:|---:|---:|---|
| AU | 29 | 28 | 28 | 1993-2020 |
| AT | 29 | 28 | 28 | 1993-2020 |
| BE | 29 | 28 | 28 | 1993-2020 |
| CA | 29 | 28 | 28 | 1993-2020 |
| DK | 29 | 28 | 28 | 1993-2020 |
| FI | 29 | 28 | 28 | 1993-2020 |
| FR | 29 | 28 | 28 | 1993-2020 |
| DE | 29 | 28 | 28 | 1993-2020 |
| HK | 29 | 22 | 22 | 1999-2020 |
| IE | 29 | 20 | 20 | 2001-2020 |
| IT | 29 | 28 | 28 | 1993-2020 |
| JP | 29 | 28 | 28 | 1993-2020 |
| MY | 29 | 14 | 0 | - |
| NL | 29 | 28 | 28 | 1993-2020 |
| NZ | 29 | 22 | 22 | 1999-2020 |
| NO | 29 | 28 | 28 | 1993-2020 |
| SG | 29 | 22 | 22 | 1999-2020 |
| ES | 29 | 28 | 28 | 1993-2020 |
| SE | 29 | 28 | 28 | 1993-2020 |
| CH | 29 | 28 | 28 | 1993-2020 |
| GB | 29 | 28 | 28 | 1993-2020 |

Rows 534 (signal years 1993 .. 2020, outcomes 1994-07 .. 2022-06); SD of D over rows 0.076; pooled acf of D lag 1 -0.123, lag 2 +0.085.

Rows per earlier-dose shift k: k 2: 494, k 3: 474, k 4: 454, k 5: 434, k 6: 414, k 7: 394, k 8: 374, k 9: 354, k 10: 334, k 11: 314, k 12: 294, k 13: 274.

## Gate

**b +2.437% over twelve months per unit of D (+0.185% per SD of D, SD 0.076), DK t +0.39, rows 534; rank 4 of 13 earlier-dose calendars, rank 12 of 41 IAAFT surrogates; gate FAIL.**

Earlier-dose null (k = 2..13 years): SD 1.47, share |t| >= 2 17%, 5/50/95% -1.86 / +0.19 / +2.23, extremes -2.78 / +3.41.
IAAFT surrogate null (seed 5050): SD 1.28, share |t| >= 2 12%, 5/50/95% -2.11 / -0.17 / +1.54, extremes -4.21 / +2.19.

| k (years) | b | t | rows |
|---:|---:|---:|---:|
| 2 | -0.080 | -0.01 | 494 |
| 3 | +1.109 | +0.18 | 474 |
| 4 | -4.805 | -0.78 | 454 |
| 5 | +2.554 | +0.29 | 434 |
| 6 | +6.166 | +1.27 | 414 |
| 7 | +6.266 | +1.00 | 394 |
| 8 | -8.149 | -1.11 | 374 |
| 9 | +14.807 | +3.41 | 354 |
| 10 | +0.850 | +0.21 | 334 |
| 11 | -10.629 | -2.78 | 314 |
| 12 | +2.081 | +0.32 | 294 |
| 13 | -0.834 | -0.15 | 274 |

## Shown cells (not gating)

| Cell | b | t | rows |
|---|---:|---:|---:|
| Gate | +2.437 | +0.39 | 534 |
| Usable from 1 January t+2 (Jan-Dec t+2) | -2.416 | -0.31 | 534 |
| Three-year growth, t 1995-2020 | +1.881 | +0.54 | 494 |
| No controls | +2.060 | +0.35 | 534 |
| No country dummies (constant) | +1.909 | +0.36 | 534 |
| Signal years 1993-2006 | -2.470 | -0.34 | 254 |
| Signal years 2007-2020 | +12.683 | +1.35 | 280 |
| Local-currency returns | +6.179 | +1.29 | 534 |
| Fama-MacBeth (yearly slope, constant only; n = years) | +3.507 | +0.45 | 28 |

