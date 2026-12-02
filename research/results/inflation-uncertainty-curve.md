# W70 `inflation-uncertainty-curve`: run output

Lane zc-curve-1, card `research/cards/zc-curve-1.md`; produced by `research/lib/zccurve1gate.py` (the one real run). Statistics only, no levels.

## Dry run (counts and data checks; no dose-outcome number)

| Country | curve kind | trade months | gate rows | corr(curve 10y excess, W66 excess) |
|---|---|---|---:|---:|
| CA | zero | 1986-02 .. 2025-09 | 403 | 0.648 (476 months) |
| CH | zero | 1988-02 .. 2025-07 | 401 | 0.996 (450 months) |
| DE | par | 1987-03 .. 2025-09 | 267 | 0.645 (463 months) |
| GB | zero | 1970-02 .. 2025-09 | 403 | 0.619 (668 months) |
| JP | par | 1986-08 .. 2025-09 | 403 | 0.755 (440 months) |
| NO | par | 1985-04 .. 2025-09 | 191 | 0.724 (485 months) |
| SE | par | 1987-02 .. 2025-09 | 403 | 0.712 (464 months) |
| US | zero | 1961-07 .. 2025-09 | 0 | 0.686 (771 months) |

Gate rows 2471 (1991-01 .. 2024-07); W66 had 2,461.
Pooled within-country lag-1 acf of D on the gate rows 0.966: IAAFT gates: True. D SD 0.077.
Outcome y SD 2.30% (W66's y on common rows SD 3.86%); corr(y, W66 y) -0.153 on 2460 common rows.

## Result

**W70: b -2.526% over twelve months per unit of D (-0.194% per SD of 0.077), DK t -2.49, 2471 rows; rank of t 41 of 41 earlier-dose calendars and 40 of 41 IAAFT surrogates (gating): FAIL.**

Shared-phase S null of the own dose (descriptive, 1000 draws, seed 7072): true t at percentile 1.5; P(|t| >= 2) 5.3%; 95% |t| 2.03; mean t -0.08. (#284's S-null kill condition not merged: not applied.)

Shifted null: SD 0.73, median -0.51, 5/95% -1.41/+0.99, extremes -1.47/+1.11, share |t| > 2 0%.
IAAFT null: SD 1.14, median +0.17, 5/95% -1.95/+2.09, extremes -2.70/+2.49, share |t| > 2 12%.

| Cell (% over twelve months per unit of D) | b | t | rows |
|---|---:|---:|---:|
| **Gate** | -2.526 | -2.49 | 2471 |
| No controls | -1.803 | -1.74 | 2471 |
| Level dose u(m), demeaned | -0.593 | -0.68 | 2471 |
| Rows 1991-01 .. 2007-12 | -0.032 | -0.01 | 1192 |
| Rows 2008-01 .. 2024-07 | -2.132 | -1.90 | 1279 |
| Without rows 2020-01 .. 2023-12 | -2.661 | -1.73 | 2135 |
| + 12-month CPI inflation to m, demeaned | -2.339 | -2.02 | 2471 |
| Absolute: local trade, x(m) not demeaned, dummies | +0.651 | +0.41 | 2471 |
| With the US (8 countries) | -1.537 | -1.11 | 2874 |
| 2y-10y trade, CA CH GB JP SE | -5.787 | -2.40 | 2013 |
| Fama-MacBeth (monthly slopes, NW 12; n = months) | -0.577 | -0.28 | 403 |

Per country (single series, local trade, x(m), c12 + c36 on local trade, constant, NW 18):

| Country | b | t | rows |
|---|---:|---:|---:|
| CA | -0.579 | -0.07 | 403 |
| CH | -9.757 | -2.11 | 401 |
| DE | -5.905 | -1.52 | 267 |
| GB | +3.264 | +1.02 | 403 |
| JP | +5.800 | +2.03 | 403 |
| NO | -0.240 | -0.08 | 191 |
| SE | +2.844 | +1.14 | 403 |

Descriptive diagnostic (docs/DECISIONS.md 2026-12-02; does not change the verdict):

| Cell | rows | true t | shifted median | SD | lean (SDs) | rank (1 = lowest of 41) | median move to 0 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Base | 2471 | -2.49 | -0.51 | 0.73 | -0.70 | 1 | |
| Drop Japan 1990-98 | 2378 | -2.60 | -0.73 | 0.81 | -0.90 | 1 | -0.22 |

| k | t_k | rho_k within-market | rows |
|---:|---:|---:|---:|
| 25 | +1.08 | +0.48 | 2421 |
| 27 | +1.11 | +0.44 | 2417 |
| 29 | +0.99 | +0.41 | 2413 |
| 31 | +0.95 | +0.38 | 2409 |
| 33 | +0.82 | +0.35 | 2405 |
| 35 | +0.56 | +0.33 | 2401 |
| 37 | +0.40 | +0.31 | 2397 |
| 39 | +0.22 | +0.28 | 2393 |
| 41 | +0.17 | +0.26 | 2389 |
| 43 | +0.09 | +0.24 | 2385 |
| 45 | +0.05 | +0.23 | 2381 |
| 47 | +0.01 | +0.21 | 2377 |
| 49 | -0.10 | +0.19 | 2373 |
| 51 | -0.23 | +0.17 | 2369 |
| 53 | -0.33 | +0.16 | 2365 |
| 55 | -0.37 | +0.14 | 2361 |
| 57 | -0.35 | +0.13 | 2357 |
| 59 | -0.29 | +0.12 | 2353 |
| 61 | -0.39 | +0.10 | 2347 |
| 63 | -0.53 | +0.08 | 2341 |
| 65 | -0.74 | +0.07 | 2335 |
| 67 | -0.93 | +0.05 | 2329 |
| 69 | -1.18 | +0.04 | 2323 |
| 71 | -1.42 | +0.03 | 2317 |
| 73 | -1.47 | +0.02 | 2311 |
| 75 | -1.41 | -0.01 | 2305 |
| 77 | -1.26 | -0.02 | 2299 |
| 79 | -1.10 | -0.02 | 2293 |
| 81 | -1.04 | -0.03 | 2287 |
| 83 | -1.00 | -0.03 | 2281 |
| 85 | -1.10 | -0.04 | 2275 |
| 87 | -0.98 | -0.05 | 2269 |
| 89 | -1.01 | -0.06 | 2263 |
| 91 | -1.01 | -0.07 | 2257 |
| 93 | -0.90 | -0.08 | 2251 |
| 95 | -0.79 | -0.09 | 2245 |
| 97 | -0.63 | -0.10 | 2239 |
| 99 | -0.56 | -0.11 | 2232 |
| 101 | -0.50 | -0.12 | 2224 |
| 103 | -0.53 | -0.13 | 2216 |

No replication sample exists (card): a pass would stay unreplicated.

Correction (zc-curve-1, after the run): #284 was merged at 22:54:09 UTC, before the card; its extra kill condition applies and fails (true t -2.49 is not >= +2.03 on the predicted side). Verdict unchanged; see the record.
