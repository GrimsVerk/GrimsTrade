# W63 `inflation-memory` across countries: run output

Lane infl-memory-xc-1, card `research/cards/infl-memory-xc-1.md`; produced by `research/lib/inflmemxc1.py` (the one real run). Statistics only, no levels.

## Dry run (counts only)

| Country | CPI | stale months (a undefined) | a(m) | own-detrended x(m) | bond excess | gate rows |
|---|---|---:|---|---|---|---:|
| CA | 1914-01 .. 2025-09 | 646 | 1977-11 .. 2025-09 | 1982-11 .. 2025-09 | 1955-02 .. 2025-09 | 403 |
| CH | 1921-01 .. 2025-09 | 0 | 1939-01 .. 2025-09 | 1944-01 .. 2025-09 | 1972-02 .. 2025-08 | 402 |
| DE | 1949-01 .. 2025-09 | 267 | 1975-09 .. 2025-09 | 1980-09 .. 2025-09 | 1956-06 .. 2025-09 | 267 |
| GB | 1915-01 .. 2025-09 | 290 | 1933-01 .. 2025-09 | 1938-01 .. 2025-09 | 1960-02 .. 2025-09 | 403 |
| JP | 1946-08 .. 2025-09 | 13 | 1964-08 .. 2025-09 | 1969-08 .. 2025-09 | 1989-02 .. 2025-09 | 392 |
| NO | 1920-03 .. 2025-09 | 659 | 1981-02 .. 2025-09 | 1986-02 .. 2025-09 | 1985-02 .. 2025-09 | 191 |
| SE | 1918-03 .. 2025-09 | 73 | 1972-06 .. 2025-09 | 1977-06 .. 2025-09 | 1987-01 .. 2025-09 | 403 |
| US | 1913-01 .. 2025-09 | 537 | 1973-04 .. 2025-09 | 1978-04 .. 2025-09 | 1953-05 .. 2025-09 | 0 |

Gate rows 2461 (1991-01 .. 2024-07).
Pooled within-country lag-1 acf of D on the gate rows 0.694: surrogates gate: False.
D on the gate rows: SD 0.076; a(m) mean 0.54, SD 0.13.
Shifted (row, k) pairs with no dose: 5635 of 98440.

Single-series regime check per country (gatenull6.dry_run_line, descriptive; local excess, x(m)):

- CA: W63-CA regime check: dose post-2008 shift +0.40 SD, outcome -0.48 SD, r_break -0.048; favours b < 0, predicted b > 0: no flag.
- CH: W63-CH regime check: dose post-2008 shift +0.88 SD, outcome -0.24 SD, r_break -0.053; favours b < 0, predicted b > 0: no flag.
- DE: W63-DE regime check: dose post-2008 shift +0.88 SD, outcome -0.54 SD, r_break -0.116; favours b < 0, predicted b > 0: no flag.
- GB: W63-GB regime check: dose post-2008 shift +0.77 SD, outcome -0.31 SD, r_break -0.058; favours b < 0, predicted b > 0: no flag.
- JP: W63-JP regime check: dose post-2008 shift +0.33 SD, outcome -0.72 SD, r_break -0.059; favours b < 0, predicted b > 0: no flag.
- NO: W63-NO regime check: dose post-2008 shift +1.09 SD, outcome -0.64 SD, r_break -0.151; favours b < 0, predicted b > 0: no flag.
- SE: W63-SE regime check: dose post-2008 shift +0.44 SD, outcome -0.33 SD, r_break -0.035; favours b < 0, predicted b > 0: no flag.

Smoothing screen (smoothscreen1, monthly log CPI levels):

| Country, period | n | acf1 | acf2 | VR6 | class | flags | zero share |
|---|---:|---:|---:|---:|---|---|---:|
| CA 1962-1979 | 215 | +0.11 | +0.14 | 1.80 | stale | 2 | 0.33 |
| CA 1980-1999 | 239 | +0.39 | +0.45 | 3.17 | smoothed | 1b 1c 2 3a | 0.16 |
| CA 2000-2019 | 239 | +0.20 | -0.03 | 1.12 | stale | 2 3a | 0.06 |
| CA 2020-2025 | 68 | +0.30 | -0.04 | 1.76 | raw | - | 0.04 |
| CH 1962-1979 | 215 | +0.26 | +0.18 | 1.85 | mild | 3a | 0.03 |
| CH 1980-1999 | 239 | +0.21 | +0.23 | 2.03 | smoothed | 1c 3a | 0.00 |
| CH 2000-2019 | 239 | +0.15 | -0.05 | 0.61 | raw | - | 0.00 |
| CH 2020-2025 | 68 | +0.33 | +0.16 | 2.01 | smoothed | 1c 3a | 0.00 |
| DE 1962-1979 | 215 | +0.37 | +0.23 | 2.01 | smoothed | 1b 1c 2 3a | 0.21 |
| DE 1980-1999 | 239 | +0.34 | +0.14 | 2.02 | smoothed | 1c 2 3a | 0.20 |
| DE 2000-2019 | 239 | -0.24 | +0.13 | 0.67 | stale | 2 | 0.19 |
| DE 2020-2025 | 68 | +0.29 | +0.17 | 2.00 | smoothed | 1c 2 3a | 0.10 |
| GB 1962-1979 | 215 | +0.15 | +0.20 | 1.94 | stale | 2 | 0.33 |
| GB 1980-1999 | 239 | +0.34 | +0.14 | 1.67 | stale | 2 3a | 0.10 |
| GB 2000-2019 | 239 | -0.10 | -0.01 | 0.71 | stale | 2 | 0.10 |
| GB 2020-2025 | 68 | +0.21 | +0.24 | 1.92 | stale | 2 | 0.09 |
| JP 1962-1979 | 215 | +0.13 | -0.13 | 1.24 | stale | 2 | 0.16 |
| JP 1980-1999 | 239 | +0.11 | -0.25 | 0.61 | stale | 2 | 0.11 |
| JP 2000-2019 | 239 | +0.18 | -0.09 | 1.08 | stale | 2 3a | 0.18 |
| JP 2020-2025 | 68 | +0.00 | +0.08 | 1.46 | stale | 2 | 0.12 |
| NO 1962-1979 | 215 | -0.22 | -0.03 | 0.66 | stale | 2 | 0.45 |
| NO 1980-1999 | 239 | +0.25 | +0.29 | 2.35 | smoothed | 1c 2 3a | 0.22 |
| NO 2000-2019 | 239 | +0.03 | -0.06 | 0.75 | stale | 2 | 0.18 |
| NO 2020-2025 | 68 | -0.25 | -0.03 | 0.66 | stale | 2 | 0.07 |
| SE 1962-1979 | 215 | +0.17 | +0.05 | 1.39 | stale | 2 | 0.12 |
| SE 1980-1999 | 239 | +0.25 | +0.16 | 2.07 | smoothed | 1c 3a | 0.03 |
| SE 2000-2019 | 239 | -0.02 | -0.09 | 0.63 | raw | - | 0.01 |
| SE 2020-2025 | 68 | +0.01 | +0.14 | 2.07 | smoothed | 1c | 0.00 |
| US 1962-1979 | 215 | +0.45 | +0.55 | 3.43 | smoothed | 1b 1c 2 3a | 0.19 |
| US 1980-1999 | 239 | +0.61 | +0.39 | 2.71 | smoothed | 1a 1b 1c 2 3a | 0.07 |
| US 2000-2019 | 239 | +0.49 | +0.04 | 1.61 | mild | 3a | 0.02 |
| US 2020-2025 | 68 | +0.53 | +0.16 | 2.44 | smoothed | 1a 1c 3a | 0.00 |

## Result

**W63: b -1.966% over twelve months per unit of D (-0.149% per SD of 0.076), DK t -0.70, 2461 rows; rank of t 24 of 41 earlier-dose calendars and 29 of 41 IAAFT surrogates (shown): FAIL.**

Shifted null: SD 0.75, median -0.42, 5/95% -1.38/+0.91, extremes -1.87/+1.28, share |t| > 2 0%.
Surrogate null: SD 1.10, median -0.00, 5/95% -1.13/+2.05, extremes -2.22/+2.56, share |t| > 2 10%.

| Cell (% over twelve months per unit of D) | b | t | rows |
|---|---:|---:|---:|
| **Gate** | -1.966 | -0.70 | 2461 |
| No controls | -0.772 | -0.28 | 2461 |
| + term spread (10y - 3m, m+1), demeaned | -1.629 | -0.56 | 2461 |
| + 12-month CPI inflation to m, demeaned | -1.677 | -0.71 | 2461 |
| Level dose a(m), demeaned (own detrend skipped) | -2.229 | -1.00 | 2461 |
| AR(4) sum, own-detrended, demeaned | +0.003 | +0.00 | 2461 |
| Horizon 6 months (m+3 .. m+8, DK 9) | -2.838 | -1.48 | 2462 |
| Rows 1991-01 .. 2007-12 | -4.393 | -1.49 | 1181 |
| Rows 2008-01 .. 2024-07 | -4.371 | -1.25 | 1280 |
| Without rows 2020-01 .. 2023-12 | +0.970 | +0.40 | 2125 |
| Absolute: local excess, x(m) not demeaned, dummies | +1.266 | +0.27 | 2461 |
| With the US (8 countries, seen in W60) | -1.663 | -0.70 | 2864 |
| Fama-MacBeth (monthly slopes, NW 12; n = months) | +0.631 | +0.28 | 403 |

Per country (single series, local excess, x(m), c12 + c36 on local excess, constant, NW 18):

| Country | b | t | rows |
|---|---:|---:|---:|
| CA | +1.334 | +0.20 | 403 |
| CH | +10.212 | +1.73 | 402 |
| DE | -21.724 | -1.56 | 267 |
| GB | -5.491 | -0.75 | 403 |
| JP | +2.325 | +0.74 | 392 |
| NO | -27.819 | -1.33 | 191 |
| SE | +5.957 | +0.72 | 403 |

Descriptive diagnostic (docs/DECISIONS.md 2026-12-02; does not change the verdict):

| Cell | rows | true t | shifted median | SD | lean (SDs) | rank (1 = lowest of 41) | median move to 0 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Base | 2461 | -0.70 | -0.42 | 0.75 | -0.56 | 18 | |
| Drop Japan 1990-98 | 2379 | -0.64 | -0.13 | 0.93 | -0.14 | 11 | +0.29 |

| k | t_k | rho_k within-market | rows |
|---:|---:|---:|---:|
| 25 | -0.92 | +0.16 | 2411 |
| 27 | -0.01 | +0.18 | 2407 |
| 29 | +0.59 | +0.18 | 2403 |
| 31 | +1.17 | +0.17 | 2399 |
| 33 | +1.28 | +0.12 | 2395 |
| 35 | +0.89 | +0.01 | 2391 |
| 37 | +0.50 | -0.01 | 2387 |
| 39 | +0.40 | -0.03 | 2383 |
| 41 | +0.28 | -0.09 | 2379 |
| 43 | +0.03 | -0.14 | 2375 |
| 45 | -0.11 | -0.13 | 2371 |
| 47 | +0.10 | -0.13 | 2367 |
| 49 | +0.34 | -0.11 | 2363 |
| 51 | +0.12 | -0.12 | 2359 |
| 53 | -0.39 | -0.15 | 2355 |
| 55 | -0.84 | -0.12 | 2351 |
| 57 | -0.98 | -0.05 | 2347 |
| 59 | -1.23 | -0.01 | 2343 |
| 61 | -1.79 | +0.04 | 2337 |
| 63 | -1.87 | +0.03 | 2331 |
| 65 | -1.03 | -0.01 | 2325 |
| 67 | -0.38 | -0.01 | 2319 |
| 69 | +0.13 | -0.01 | 2313 |
| 71 | +0.23 | -0.04 | 2307 |
| 73 | +0.07 | -0.03 | 2301 |
| 75 | -0.46 | -0.04 | 2295 |
| 77 | -0.87 | -0.06 | 2289 |
| 79 | -0.99 | -0.05 | 2283 |
| 81 | -1.11 | -0.04 | 2277 |
| 83 | -1.14 | -0.08 | 2271 |
| 85 | -0.98 | -0.05 | 2265 |
| 87 | -0.64 | -0.02 | 2259 |
| 89 | -0.21 | +0.02 | 2253 |
| 91 | -0.14 | +0.06 | 2247 |
| 93 | -0.45 | +0.08 | 2241 |
| 95 | -0.70 | +0.07 | 2235 |
| 97 | -0.76 | +0.08 | 2229 |
| 99 | -0.82 | +0.03 | 2222 |
| 101 | -1.02 | -0.02 | 2214 |
| 103 | -1.36 | -0.05 | 2206 |

R63 not run (the gate failed).
