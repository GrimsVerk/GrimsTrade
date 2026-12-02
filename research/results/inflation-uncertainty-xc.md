# W66 `inflation-uncertainty` across countries: run output

Lane wide-39, card `research/cards/wide-39.md`; produced by `research/lib/wide39.py` (the one real run). Statistics only, no levels.

## Dry run (counts only)

| Country | CPI | u(m) defined | own-detrended x(m) | bond excess | gate rows |
|---|---|---|---|---|---:|
| CA | 1914-01 .. 2025-09 | 1977-11 .. 2025-09 | 1982-11 .. 2025-09 | 1955-02 .. 2025-09 | 403 |
| CH | 1921-01 .. 2025-09 | 1939-01 .. 2025-09 | 1944-01 .. 2025-09 | 1972-02 .. 2025-08 | 402 |
| DE | 1949-01 .. 2025-09 | 1975-09 .. 2025-09 | 1980-09 .. 2025-09 | 1956-06 .. 2025-09 | 267 |
| GB | 1915-01 .. 2025-09 | 1933-01 .. 2025-09 | 1938-01 .. 2025-09 | 1960-02 .. 2025-09 | 403 |
| JP | 1946-08 .. 2025-09 | 1964-08 .. 2025-09 | 1969-08 .. 2025-09 | 1989-02 .. 2025-09 | 392 |
| NO | 1920-03 .. 2025-09 | 1981-02 .. 2025-09 | 1986-02 .. 2025-09 | 1985-02 .. 2025-09 | 191 |
| SE | 1918-03 .. 2025-09 | 1972-06 .. 2025-09 | 1977-06 .. 2025-09 | 1987-01 .. 2025-09 | 403 |
| US | 1913-01 .. 2025-09 | 1973-04 .. 2025-09 | 1978-04 .. 2025-09 | 1953-05 .. 2025-09 | 0 |

Gate rows 2461 (1991-01 .. 2024-07).
Pooled within-country lag-1 acf of D on the gate rows 0.966: IAAFT gates: True.
D on the gate rows: SD 0.077; u(m) mean -5.81 (residual SD 0.301% a month), SD 0.22.
Shifted (row, k) pairs with no dose: 5635 of 98440.

Single-series regime check per country (gatenull6.dry_run_line, descriptive; local excess, x(m)):

- CA: W66-CA regime check: dose post-2008 shift -0.41 SD, outcome -0.48 SD, r_break +0.049; favours b > 0, predicted b > 0: FLAG (easy side).
- CH: W66-CH regime check: dose post-2008 shift +0.12 SD, outcome -0.24 SD, r_break -0.007; favours b < 0, predicted b > 0: no flag.
- DE: W66-DE regime check: dose post-2008 shift -0.07 SD, outcome -0.54 SD, r_break +0.009; favours b > 0, predicted b > 0: no flag.
- GB: W66-GB regime check: dose post-2008 shift +1.09 SD, outcome -0.31 SD, r_break -0.083; favours b < 0, predicted b > 0: no flag.
- JP: W66-JP regime check: dose post-2008 shift +1.56 SD, outcome -0.72 SD, r_break -0.280; favours b < 0, predicted b > 0: no flag.
- NO: W66-NO regime check: dose post-2008 shift +0.37 SD, outcome -0.64 SD, r_break -0.051; favours b < 0, predicted b > 0: no flag.
- SE: W66-SE regime check: dose post-2008 shift +0.76 SD, outcome -0.33 SD, r_break -0.061; favours b < 0, predicted b > 0: no flag.

## Result

**W66: b -6.236% over twelve months per unit of D (-0.479% per SD of 0.077), DK t -1.59, 2461 rows; rank of t 40 of 41 earlier-dose calendars and 36 of 41 IAAFT surrogates (gating): FAIL.**

Shared-phase null of the own dose (descriptive, 1000 draws, seed 6668): true t at percentile 7.0; P(|t| >= 2) 6.2%; 95% |t| 2.11; mean t -0.07.

Shifted null: SD 0.85, median +0.18, 5/95% -1.58/+0.95, extremes -1.65/+1.07, share |t| > 2 0%.
IAAFT null: SD 1.17, median +0.09, 5/95% -2.00/+1.65, extremes -2.58/+2.59, share |t| > 2 8%.

| Cell (% over twelve months per unit of D) | b | t | rows |
|---|---:|---:|---:|
| **Gate** | -6.236 | -1.59 | 2461 |
| No controls | -5.488 | -1.75 | 2461 |
| + term spread (10y - 3m, m+1), demeaned | -6.124 | -1.59 | 2461 |
| + 12-month CPI inflation to m, demeaned | -4.760 | -1.36 | 2461 |
| + W63's DFA dose D_dfa | -6.060 | -1.60 | 2461 |
| Level dose u(m), demeaned | -0.712 | -0.40 | 2461 |
| No stale rule | -1.455 | -0.38 | 2809 |
| Twelve-month forecast error (u12) | -3.482 | -1.60 | 2809 |
| Horizon 6 months (m+3 .. m+8, DK 9) | -3.283 | -1.59 | 2462 |
| Rows 1991-01 .. 2007-12 | +0.350 | +0.06 | 1181 |
| Rows 2008-01 .. 2024-07 | -12.776 | -3.32 | 1280 |
| Without rows 2020-01 .. 2023-12 | -1.972 | -0.48 | 2125 |
| Without DE and JP rows from 2020-01 (rebasing) | -6.365 | -1.47 | 2351 |
| Absolute: local excess, x(m) not demeaned, dummies | -11.952 | -2.18 | 2461 |
| With the US (8 countries) | -2.467 | -0.74 | 2864 |
| Fama-MacBeth (monthly slopes, NW 12; n = months) | -3.815 | -1.39 | 403 |

Pooled correlation of D with W63's D_dfa on the gate rows: +0.162 (2461 rows).

Per country (single series, local excess, x(m), c12 + c36 on local excess, constant, NW 18):

| Country | b | t | rows |
|---|---:|---:|---:|
| CA | +4.852 | +0.46 | 403 |
| CH | +36.139 | +2.92 | 402 |
| DE | -47.563 | -3.52 | 267 |
| GB | -6.314 | -1.10 | 403 |
| JP | -8.657 | -1.48 | 392 |
| NO | -52.358 | -2.36 | 191 |
| SE | -16.598 | -2.19 | 403 |

Descriptive diagnostic (docs/DECISIONS.md 2026-12-02; does not change the verdict):

| Cell | rows | true t | shifted median | SD | lean (SDs) | rank (1 = lowest of 41) | median move to 0 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Base | 2461 | -1.59 | +0.18 | 0.85 | +0.21 | 2 | |
| Drop Japan 1990-98 | 2379 | -1.30 | +0.36 | 0.76 | +0.48 | 5 | -0.18 |

| k | t_k | rho_k within-market | rows |
|---:|---:|---:|---:|
| 25 | -1.06 | +0.49 | 2411 |
| 27 | -0.89 | +0.45 | 2407 |
| 29 | -0.73 | +0.41 | 2403 |
| 31 | -0.55 | +0.38 | 2399 |
| 33 | -0.41 | +0.35 | 2395 |
| 35 | -0.15 | +0.33 | 2391 |
| 37 | +0.00 | +0.31 | 2387 |
| 39 | +0.11 | +0.28 | 2383 |
| 41 | +0.33 | +0.26 | 2379 |
| 43 | +0.54 | +0.24 | 2375 |
| 45 | +0.81 | +0.22 | 2371 |
| 47 | +0.85 | +0.21 | 2367 |
| 49 | +0.93 | +0.19 | 2363 |
| 51 | +1.07 | +0.17 | 2359 |
| 53 | +1.06 | +0.16 | 2355 |
| 55 | +0.94 | +0.14 | 2351 |
| 57 | +0.72 | +0.13 | 2347 |
| 59 | +0.63 | +0.11 | 2343 |
| 61 | +0.59 | +0.10 | 2337 |
| 63 | +0.53 | +0.08 | 2331 |
| 65 | +0.44 | +0.06 | 2325 |
| 67 | +0.42 | +0.05 | 2319 |
| 69 | +0.45 | +0.04 | 2313 |
| 71 | +0.46 | +0.03 | 2307 |
| 73 | +0.41 | +0.01 | 2301 |
| 75 | +0.35 | -0.01 | 2295 |
| 77 | +0.26 | -0.02 | 2289 |
| 79 | +0.20 | -0.03 | 2283 |
| 81 | +0.16 | -0.03 | 2277 |
| 83 | +0.01 | -0.03 | 2271 |
| 85 | -0.22 | -0.04 | 2265 |
| 87 | -0.47 | -0.06 | 2259 |
| 89 | -0.77 | -0.07 | 2253 |
| 91 | -1.13 | -0.07 | 2247 |
| 93 | -1.45 | -0.08 | 2241 |
| 95 | -1.54 | -0.09 | 2235 |
| 97 | -1.58 | -0.10 | 2229 |
| 99 | -1.65 | -0.11 | 2222 |
| 101 | -1.58 | -0.12 | 2214 |
| 103 | -1.55 | -0.13 | 2206 |

R66 not run (the gate failed).
