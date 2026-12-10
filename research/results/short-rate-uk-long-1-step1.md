# short-rate-uk-long-1 step 1: dose properties and dose-only power (no outcome read)

Bar 0.10 / 150 mechanisms, z 3.209. Code `research/lib/shortrateuklong1.py`. Synthetic outcomes only; no share return opened.

## Short rate (M9 spliced prime short-term paper): 1718-03 .. 2017-02, 3588 months

| Segment source (matched by equality) | M9 col | First | Last | Months |
|---|---:|---|---|---:|
| East India bonds, end quarter 1718-1797 | 4 | 1718-03 | 1797-12 | 958 |
| East India bonds, April obs. interpolated 1797-1825 | 5 | 1798-01 | 1825-04 | 328 |
| prime bills 3m, month avg of weekly 1824-1939 | 6 | 1825-05 | 1854-12 | 356 |
| prime bills 3m, month avg 1855-1914 | 7 | 1855-01 | 1869-12 | 180 |
| prime bank bills 3m, end month 1870-1982 | 9 | 1870-01 | 1975-01 | 1261 |
| eligible bills, end month 1975-2005 | 10 | 1975-02 | 2005-07 | 366 |
| 3m sterling euro-commercial paper, end month | 12 | 2005-08 | 2013-04 | 93 |
| unmatched | -1 | 2013-05 | 2017-02 | 46 |

As-known rule: quarter-end source 320 observations in 958 months; April source 28 observations in 328 months; months where R differs from the spliced value (window 1780-02 .. 2005-10): 417.

## Main dose D(m), dose months 1781-01 .. 2005-10

Gate rows 2426 (1781-01 .. 2005-07); dropped by splice dummies 47; by the usury rule 211 (1783-06 .. 1827-04); SD 0.976 points; acf1 0.826; acf12 -0.095; end gap +0.16 SD (surrogate family phase; gating: True); corr with lvl +0.284.

| Era | Rows | SD | acf1 | acf12 | share of D = 0 |
|---|---:|---:|---:|---:|---:|
| 1781-1824 | 316 | 0.227 | 0.865 | -0.355 | 0.07 |
| 1825-1913 | 1022 | 1.015 | 0.772 | -0.051 | 0.02 |
| 1914-1951 | 456 | 0.753 | 0.809 | -0.163 | 0.16 |
| 1952-end | 632 | 1.247 | 0.887 | -0.122 | 0.01 |

## Bank Rate variant, dose months 1845-01 .. 2016-10

Gate rows 2062 (1845-01 .. 2016-10); dropped by splice dummies 0; by the usury rule 0; SD 0.991 points; acf1 0.836; acf12 -0.062; end gap +0.06 SD (surrogate family phase; gating: True); corr with lvl +0.272.

| Era | Rows | SD | acf1 | acf12 | share of D = 0 |
|---|---:|---:|---:|---:|---:|
| 1825-1913 | 828 | 1.042 | 0.775 | -0.029 | 0.05 |
| 1914-1951 | 456 | 0.598 | 0.814 | -0.253 | 0.59 |
| 1952-end | 778 | 1.112 | 0.898 | -0.061 | 0.13 |

## Power at a pooled (per-year) IR, against each design's own null critical value

Reading (i): mean t / sqrt(years); reading (ii): direct annualised Sharpe of the implied portfolio. Power in %: at z / at the own critical value.

| Design | Cell | Years | Rows | Own crit (null draws) | pooled / per-market (i) | (ii) | IR 0.15 (i) | (ii) | **IR 0.30 (i)** | **(ii)** | IR 0.50 (i) | (ii) | analytic IR 0.30 at crit |
|---|---|---:|---:|---|---:|---:|---|---|---|---|---|---|---:|
| main 1781-2005 (gate) | Gaussian | 202.2 | 2426 | 3.299 (100,000) | 1.017 | 0.983 | 14.5 / 12.6 | 16.1 / 14.1 | 83.2 / 80.7 | 86.4 / 84.4 | 100.0 / 100.0 | 100.0 / 100.0 | 83.3 |
| main 1781-2005 (gate) | t(4) | 202.2 | 2426 | 3.317 (100,000) | 1.014 | 0.975 | 14.9 / 12.3 | 17.4 / 14.4 | 83.0 / 80.5 | 86.5 / 84.2 | 100.0 / 100.0 | 100.0 / 100.0 | 82.9 |
| main 1781-2005 (gate) | slow20 | 202.2 | 2426 | 3.501 (100,000) | 0.757 | 0.990 | 15.2 / 9.7 | 7.1 / 3.8 | 83.2 / 74.5 | 51.0 / 40.4 | 99.9 / 99.8 | 97.7 / 95.1 | 77.8 |
| unseen part (1781-1875, 1914-1951) | Gaussian | 111.5 | 1338 | 3.368 (20,000) | 1.037 | 0.957 | 7.2 / 5.0 | 8.1 / 6.9 | 46.5 / 40.2 | 55.8 / 50.7 | 96.5 / 95.3 | 98.8 / 98.2 | 42.0 |
| from 1825-01 | Gaussian | 175.8 | 2110 | 3.303 (20,000) | 1.018 | 0.985 | 11.7 / 10.2 | 12.8 / 11.2 | 74.9 / 71.7 | 79.0 / 76.0 | 100.0 / 100.0 | 100.0 / 100.0 | 75.0 |
| from 1833-08 | Gaussian | 169.2 | 2031 | 3.313 (20,000) | 1.018 | 0.984 | 10.9 / 9.3 | 12.3 / 10.2 | 72.2 / 68.5 | 76.3 / 73.2 | 100.0 / 100.0 | 100.0 / 100.0 | 72.2 |
| Bank Rate variant 1845-2016 | Gaussian | 171.8 | 2062 | 3.322 (20,000) | 1.021 | 0.980 | 11.5 / 9.4 | 12.6 / 11.1 | 75.0 / 70.9 | 79.5 / 76.6 | 100.0 / 99.9 | 100.0 / 100.0 | 72.9 |

Earlier tests of `fed-hiking`'s mechanism, same yardstick and method (US: BIS US monthly rate, the hike flag, as W126's card proxied H.15; W126: the dose-side grid of its step 1):

| Earlier test | Cell | Years | Rows | Own crit (null draws) | pooled / per-market (i) | (ii) | IR 0.15 (i) | (ii) | **IR 0.30 (i)** | **(ii)** | IR 0.50 (i) | (ii) | analytic IR 0.30 at crit |
|---|---|---:|---:|---|---:|---:|---|---|---|---|---|---|---:|
| fed-hiking hike-and / hike-alone, train 1994-2025 | Gaussian | 31.8 | 381 | 3.699 (100,000) | 1.076 | 0.961 | 2.2 / 0.9 | 2.6 / 1.1 | 9.1 / 4.5 | 12.2 / 6.3 | 34.2 / 22.1 | 45.3 / 29.4 | 2.2 |
| hike-and@GSPC 1962-1993 | Gaussian | 31.1 | 373 | 3.538 (100,000) | 1.042 | 1.003 | 1.3 / 0.8 | 1.4 / 0.8 | 7.5 / 4.5 | 8.2 / 5.2 | 33.4 / 23.2 | 36.6 / 26.4 | 3.1 |
| deep-1 hike-and@idx 1962-2025 | Gaussian | 63.8 | 766 | 3.386 (100,000) | 1.022 | 0.992 | 2.6 / 1.6 | 2.9 / 1.7 | 20.6 / 16.9 | 22.8 / 18.1 | 77.8 / 72.2 | 81.5 / 75.8 | 16.1 |
| hike-and@N225 1966-2025 | Gaussian | 59.8 | 718 | 3.313 (100,000) | 1.027 | 1.019 | 3.0 / 2.3 | 3.0 / 2.4 | 20.4 / 18.1 | 20.9 / 18.6 | 74.0 / 70.0 | 74.8 / 71.2 | 16.1 |
| hike-and@FTSE 1985-2025 | Gaussian | 40.8 | 490 | 3.632 (100,000) | 1.068 | 0.993 | 1.8 / 0.8 | 2.1 / 0.9 | 12.0 / 5.2 | 14.8 / 7.4 | 48.1 / 33.3 | 55.6 / 41.2 | 4.3 |
| hike-and@GDAXI 1988-2025 | Gaussian | 36.9 | 443 | 3.727 (100,000) | 1.080 | 0.982 | 2.2 / 0.9 | 2.5 / 1.1 | 10.4 / 5.1 | 13.5 / 6.7 | 41.6 / 25.8 | 51.6 / 34.6 | 2.8 |
| W126 policy-rate-xc (57 markets, 1996-2025, two-way) | Gaussian | 29.8 | 17921 | 3.419 (20,000) | 7.437 | 6.495 | 1.6 / 0.9 | 2.0 / 1.4 | 7.9 / 5.5 | 11.7 / 8.4 | 31.1 / 25.1 | 43.6 / 36.9 | 3.7 |

POST HOC (after the carded run; never changes the guard figure below): a short-memory 'stale' noise cell on the gate design.

| Design | Cell | Years | Rows | Own crit (null draws) | pooled / per-market (i) | (ii) | IR 0.15 (i) | (ii) | **IR 0.30 (i)** | **(ii)** | IR 0.50 (i) | (ii) | analytic IR 0.30 at crit |
|---|---|---:|---:|---|---:|---:|---|---|---|---|---|---|---:|
| main 1781-2005 (gate) | stale (POST HOC) | 202.2 | 2426 | 3.381 (100,000) | 0.774 | 0.979 | 15.2 / 11.6 | 7.1 / 4.8 | 82.4 / 77.8 | 54.0 / 48.0 | 99.9 / 99.9 | 98.5 / 97.9 | 81.2 |

## Card amendment B (CoS ruling 2026-12-09, labelled 23:40 UTC): the untouched leg alone, and the years before 1962-05

| Design | Cell | Years | Rows | Own crit (null draws) | pooled / per-market (i) | (ii) | IR 0.15 (i) | (ii) | **IR 0.30 (i)** | **(ii)** | IR 0.50 (i) | (ii) | analytic IR 0.30 at crit |
|---|---|---:|---:|---|---:|---:|---|---|---|---|---|---|---:|
| untouched leg (1781-1875, 1914-1951) | Gaussian | 111.5 | 1338 | 3.490 (100,000) | 1.037 | 0.957 | 7.2 / 4.2 | 8.1 / 5.2 | 46.5 / 35.4 | 55.8 / 46.0 | 96.5 / 94.0 | 98.8 / 97.5 | 37.3 |
| untouched leg (1781-1875, 1914-1951) | t(4) | 111.5 | 1338 | 3.405 (100,000) | 1.029 | 0.966 | 6.3 / 4.0 | 7.3 / 5.4 | 48.1 / 41.2 | 55.1 / 48.1 | 96.0 / 94.3 | 98.0 / 96.9 | 40.6 |
| untouched leg (1781-1875, 1914-1951) | slow20 | 111.5 | 1338 | 3.661 (100,000) | 0.745 | 0.970 | 8.1 / 3.9 | 4.7 / 1.7 | 48.5 / 32.3 | 24.0 / 14.3 | 96.5 / 91.1 | 77.4 / 63.7 | 31.1 |
| outcome month before 1962-05 (shown) | Gaussian | 159.7 | 1916 | 3.297 (20,000) | 1.020 | 0.983 | 10.9 / 9.8 | 11.9 / 10.7 | 69.3 / 66.4 | 73.2 / 71.0 | 100.0 / 99.8 | 100.0 / 100.0 | 68.9 |

- Untouched-leg guard figure (lowest over the three cells and both readings): **14.3%**; needs >= 70%: **NOT MET: the lane stops at step 1**.

## Guard (the card's rule: lowest over the three carded cells and both readings)

- New design, lowest power at pooled IR 0.30 over cells and readings, own critical value: **40.4%**.
- Best earlier (the larger of each earlier test's lower reading): **18.1%** (hike-and@N225 1966-2025); twice: 36.1%.
- Guard (>= 70% and >= twice the best earlier): **FAILS**.
- Unseen part beside it (Gaussian cell, lower reading): 40.2%.
