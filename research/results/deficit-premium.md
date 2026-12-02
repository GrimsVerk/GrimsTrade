# W57 `deficit-premium` (wide-33, card A), run 2026-12-02 17:03 UTC

## Counts (dry run)

| Market | CA years | dose years | rows | first-last row t |
|---|---:|---:|---:|---|
| AU | 37 | 32 | 30 | 1994-2023 |
| AT | 21 | 16 | 14 | 2010-2023 |
| BE | 24 | 19 | 17 | 2007-2023 |
| CA | 66 | 61 | 45 | 1979-2023 |
| DK | 51 | 46 | 33 | 1991-2023 |
| FI | 51 | 46 | 34 | 1990-2023 |
| FR | 51 | 46 | 44 | 1980-2023 |
| DE | 55 | 50 | 47 | 1977-2023 |
| HK | 28 | 23 | 21 | 2003-2023 |
| IE | 21 | 16 | 14 | 2010-2023 |
| IT | 56 | 51 | 47 | 1977-2023 |
| JP | 30 | 25 | 23 | 2001-2023 |
| MY | 52 | 47 | 4 | 1996-1999 |
| NL | 59 | 54 | 47 | 1977-2023 |
| NZ | 26 | 21 | 19 | 2005-2023 |
| NO | 51 | 46 | 44 | 1980-2023 |
| SG | 54 | 49 | 47 | 1977-2023 |
| ES | 51 | 46 | 44 | 1980-2023 |
| SE | 56 | 51 | 47 | 1977-2023 |
| CH | 49 | 44 | 42 | 1982-2023 |
| GB | 56 | 51 | 47 | 1977-2023 |

Rows 710 (signal years 1977 .. 2023, outcomes 1978-07 .. 2025-06); SD of D over rows 3.01 pp; pooled acf of D lag 1 +0.538, lag 2 +0.162.

Rows per earlier-dose shift k: k 2: 685, k 3: 669, k 4: 653, k 5: 637, k 6: 620, k 7: 603, k 8: 586, k 9: 569, k 10: 552, k 11: 534, k 12: 515, k 13: 496, k 14: 477, k 15: 459, k 16: 441, k 17: 423, k 18: 405, k 19: 387, k 20: 370, k 21: 353.

## Revision check (WEO April 2005 vintage against today's World Bank values)

CA (% of GDP), country-years <= 2004: n 390, median |diff| 0.21 pp, largest 6.79 pp, corr 0.987. Dose x before demeaning: n 297, median |diff| 0.18 pp, largest 4.26 pp, corr 0.975.

## Gate

**b +0.385% over twelve months per pp of D (+1.156% per SD of D, SD 3.01 pp), DK t +1.91, rows 710; -t rank 21 of 21 earlier-dose calendars, rank 40 of 41 IAAFT surrogates; gate FAIL.**

Earlier-dose null (k = 2..21 years): SD 1.01, share |t| >= 2 0%, 5/50/95% -1.61 / +0.17 / +1.33, extremes -1.79 / +1.78.
IAAFT surrogate null (seed 5757): SD 1.00, share |t| >= 2 2%, 5/50/95% -1.26 / +0.12 / +1.63, extremes -1.77 / +2.93.

| k (years) | b | t | rows |
|---:|---:|---:|---:|
| 2 | +0.337 | +1.19 | 685 |
| 3 | +0.407 | +1.30 | 669 |
| 4 | -0.141 | -0.58 | 653 |
| 5 | +0.002 | +0.01 | 637 |
| 6 | -0.494 | -1.60 | 620 |
| 7 | -0.424 | -0.92 | 603 |
| 8 | -0.123 | -0.25 | 586 |
| 9 | -0.162 | -0.47 | 569 |
| 10 | +0.084 | +0.33 | 552 |
| 11 | +0.190 | +0.73 | 534 |
| 12 | +0.163 | +0.66 | 515 |
| 13 | +0.074 | +0.23 | 496 |
| 14 | +0.389 | +0.89 | 477 |
| 15 | +0.010 | +0.02 | 459 |
| 16 | -0.571 | -1.55 | 441 |
| 17 | -0.925 | -1.79 | 423 |
| 18 | +0.049 | +0.24 | 405 |
| 19 | +0.445 | +1.26 | 387 |
| 20 | +0.547 | +1.78 | 370 |
| 21 | +0.033 | +0.12 | 353 |

## Shown cells (not gating)

| Cell | b | t | rows |
|---|---:|---:|---:|
| Gate | +0.385 | +1.91 | 710 |
| Usable from 1 January t+2 (Jan-Dec t+2) | +0.249 | +1.33 | 693 |
| Level: CA demeaned by year | +0.316 | +1.38 | 759 |
| Three-year change, demeaned | +0.145 | +1.10 | 732 |
| No controls | +0.326 | +1.66 | 710 |
| No country dummies | +0.170 | +1.13 | 710 |
| Signal years 1977-1999 | +0.862 | +1.48 | 266 |
| Signal years 2000-2023 | +0.215 | +1.96 | 444 |
| Local-currency returns | +0.214 | +1.29 | 710 |
| Fama-MacBeth (yearly slope; n = years) | +0.389 | +0.88 | 47 |

