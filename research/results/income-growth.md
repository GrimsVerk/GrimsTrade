# W59 `income-growth` (wide-34), run 2026-12-02 17:52 UTC

## Counts (dry run)

Releases 59 (hp1102 .. hp2504); first as-known decision quarter 2013Q4; lag d - L: 2 quarters: 846, 3 quarters: 18.

| Market | dose quarters | rows | first-last row d |
|---|---:|---:|---|
| AU | 190 | 181 | 1978Q1-2024Q3 |
| BE | 190 | 181 | 1978Q1-2024Q3 |
| CA | 190 | 174 | 1979Q4-2024Q3 |
| DK | 190 | 126 | 1991Q4-2024Q3 |
| FI | 190 | 130 | 1990Q4-2024Q3 |
| FR | 190 | 181 | 1978Q1-2024Q3 |
| DE | 190 | 181 | 1978Q1-2024Q3 |
| IE | 190 | 118 | 1993Q4-2024Q3 |
| IT | 190 | 181 | 1978Q1-2024Q3 |
| JP | 190 | 181 | 1978Q1-2024Q3 |
| NL | 190 | 181 | 1978Q1-2024Q3 |
| NZ | 190 | 130 | 1990Q4-2024Q3 |
| NO | 190 | 181 | 1978Q1-2024Q3 |
| ES | 190 | 181 | 1978Q1-2024Q3 |
| SE | 190 | 181 | 1978Q1-2024Q3 |
| CH | 190 | 181 | 1978Q1-2024Q3 |
| GB | 189 | 180 | 1978Q1-2024Q3 |
| US | 190 | 181 | 1978Q1-2024Q3 |

Rows 3030 (d 1978Q1 .. 2024Q3; 792 as-known, 2238 from hp1102 lagged); SD of D over rows 2.090 pp; pooled acf of D lag 1 +0.721, lag 4 +0.035, lag 8 +0.035; corr with W55's dose on 2103 common rows +0.17.

Rows per earlier-dose shift k: k 13: 2816, k 14: 2802, k 15: 2788, k 16: 2774, k 17: 2760, k 18: 2746, k 19: 2732, k 20: 2718, k 21: 2704, k 22: 2690, k 23: 2676, k 24: 2662, k 25: 2648, k 26: 2634, k 27: 2620, k 28: 2606, k 29: 2592, k 30: 2578, k 31: 2564, k 32: 2550, k 33: 2536, k 34: 2522, k 35: 2508, k 36: 2494, k 37: 2480, k 38: 2466, k 39: 2452, k 40: 2438, k 41: 2424, k 42: 2410, k 43: 2396, k 44: 2382, k 45: 2386, k 46: 2390, k 47: 2394, k 48: 2398, k 49: 2402, k 50: 2406, k 51: 2393, k 52: 2379.

## Gate

**b -0.056% over twelve months per pp of D (-0.116% per SD of D, SD 2.09 pp), DK t -0.23, rows 3030; -t rank 23 of 41 earlier-dose calendars, rank 14 of 41 IAAFT surrogates; smoothing-safe D_s b -0.098, t -0.38, rows 3062; gate FAIL.**

Earlier-dose null (k = 13..52 quarters): SD 1.07, share |t| >= 2 10%, 5/50/95% -1.18 / -0.44 / +2.21, extremes -1.41 / +2.66; true t is +0.19 null SDs from the shifted median.
IAAFT surrogate null (seed 5959): SD 1.09, share |t| >= 2 5%, 5/50/95% -1.89 / +0.34 / +1.81, extremes -2.18 / +1.98; true t is -0.52 null SDs from the surrogate median.
Echo diagnostics (descriptive): corr(t_k, rho_k pooled) +0.40, within +0.37.

| k (quarters) | b | t | rows | rho_k pooled | rho_k within |
|---:|---:|---:|---:|---:|---:|
| 13 | -0.185 | -0.81 | 2816 | +0.02 | -0.02 |
| 14 | -0.069 | -0.29 | 2802 | +0.03 | -0.01 |
| 15 | +0.045 | +0.17 | 2788 | +0.05 | +0.02 |
| 16 | +0.120 | +0.40 | 2774 | +0.05 | +0.02 |
| 17 | -0.007 | -0.03 | 2760 | +0.03 | -0.01 |
| 18 | -0.045 | -0.17 | 2746 | +0.02 | -0.02 |
| 19 | -0.160 | -0.68 | 2732 | +0.02 | -0.02 |
| 20 | -0.172 | -0.66 | 2718 | +0.03 | -0.01 |
| 21 | +0.073 | +0.26 | 2704 | +0.05 | +0.01 |
| 22 | +0.135 | +0.52 | 2690 | +0.05 | +0.01 |
| 23 | +0.338 | +1.48 | 2676 | +0.07 | +0.03 |
| 24 | +0.512 | +2.21 | 2662 | +0.05 | +0.01 |
| 25 | +0.524 | +2.24 | 2648 | +0.02 | -0.02 |
| 26 | +0.561 | +2.66 | 2634 | +0.00 | -0.03 |
| 27 | +0.428 | +2.21 | 2620 | +0.01 | -0.02 |
| 28 | +0.269 | +1.37 | 2606 | +0.03 | -0.01 |
| 29 | +0.103 | +0.56 | 2592 | +0.04 | +0.01 |
| 30 | -0.024 | -0.13 | 2578 | +0.05 | +0.02 |
| 31 | -0.118 | -0.60 | 2564 | +0.06 | +0.03 |
| 32 | -0.200 | -0.91 | 2550 | +0.05 | +0.02 |
| 33 | -0.264 | -1.09 | 2536 | +0.02 | -0.02 |
| 34 | -0.259 | -1.02 | 2522 | +0.00 | -0.04 |
| 35 | -0.222 | -0.96 | 2508 | +0.00 | -0.03 |
| 36 | -0.173 | -0.88 | 2494 | +0.01 | -0.03 |
| 37 | -0.174 | -0.90 | 2480 | +0.03 | -0.01 |
| 38 | -0.107 | -0.51 | 2466 | +0.05 | +0.02 |
| 39 | +0.024 | +0.09 | 2452 | +0.07 | +0.03 |
| 40 | +0.062 | +0.21 | 2438 | +0.06 | +0.03 |
| 41 | -0.024 | -0.09 | 2424 | +0.03 | -0.00 |
| 42 | -0.169 | -0.72 | 2410 | -0.00 | -0.04 |
| 43 | -0.223 | -1.10 | 2396 | -0.04 | -0.07 |
| 44 | -0.273 | -1.41 | 2382 | -0.05 | -0.09 |
| 45 | -0.243 | -1.19 | 2386 | -0.05 | -0.09 |
| 46 | -0.189 | -0.87 | 2390 | -0.05 | -0.08 |
| 47 | -0.268 | -1.18 | 2394 | -0.02 | -0.05 |
| 48 | -0.247 | -1.06 | 2398 | -0.01 | -0.04 |
| 49 | -0.250 | -1.04 | 2402 | -0.00 | -0.03 |
| 50 | -0.261 | -1.09 | 2406 | -0.01 | -0.04 |
| 51 | -0.083 | -0.37 | 2393 | -0.04 | -0.07 |
| 52 | +0.019 | +0.09 | 2379 | -0.06 | -0.09 |

## Panel diagnostics (descriptive; never change the verdict)

- Gate (3030 rows): t -0.23, shifted median -0.44, SD 1.07, lean -0.41, rank 23 of 41.
- Drop Japan 1990-98 (2991 rows): b -0.053: t -0.22, shifted median -0.16, SD 1.15, lean -0.14, rank 19 of 41.
- Without 2008-2010 (all markets, outcome overlapping 2008-01 .. 2010-12; 2760 rows): b -0.122, t -0.46 (change -0.23); 200 pseudo-episodes (all markets, three whole years, start 1979-2022, seed 5961): t change median -0.01, 5/95% -0.30/+0.63; the real change at percentile 15.

## Shown cells (not gating)

| Cell | b | t | rows |
|---|---:|---:|---:|
| Gate | -0.056 | -0.23 | 3030 |
| Smoothing-safe D_s (condition 4; ranks 17/41 shifted, 14/41 IAAFT) | -0.098 | -0.38 | 3062 |
| Raw-only markets (10, not flagged in hp1102) | -0.129 | -0.45 | 1751 |
| As-known rows only (d 2013Q4-2024Q3) | -0.287 | -0.99 | 792 |
| Latest release dated by the cut (hp2502), L = d - 2 | -0.208 | -0.82 | 3139 |
| Two-year growth | +0.099 | +0.60 | 3030 |
| Growth minus own trailing five-year mean growth | -0.086 | -0.35 | 2827 |
| With W55's house-price growth dose as a control: income D | -0.274 | -1.16 | 2103 |
|   same regression: W55 growth D | -0.053 | -0.85 | 2103 |
| d 1978Q1-2000Q4 | -0.254 | -0.54 | 1429 |
| d 2001Q1-2024Q3 | +0.027 | +0.16 | 1601 |
| Local-currency returns | +0.047 | +0.22 | 3030 |
| USD excess over US bill (not relative) | -0.122 | -0.47 | 3030 |
| No controls | -0.140 | -0.55 | 3030 |
| No market dummies (constant) | -0.095 | -0.38 | 3030 |
| Fama-MacBeth (quarterly slope, constant only, NW 4; n = quarters) | -0.103 | -0.37 | 181 |

