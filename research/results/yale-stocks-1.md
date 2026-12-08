# yale-stocks-1: crash insurance of monthly `tsmom12` on London-quoted equities 1869-1926

Card: `cards/yale-stocks-1.md`. Written by `lib/yalestocks1.py`. Data: Yale ICF, London Investor's Monthly Manual (International Center for Finance at the Yale School of Management; non-commercial research use, raw data never committed). Only derived statistics appear here. Group index = chained equal-weighted mean of ordinary-share monthly total returns (price plus printed yield / 12), months with at least 5 securities; log points = 100 x natural log, rule minus holding. Cash earns 0 unless a row says otherwise.

## Before scoring (holding levels only; no rule position read)

Groups with any counted month: 21; scored segments (12 warm-up + at least 60 months, 1869-01..1926-12): 39 in 20 groups; group-months scored: 9,514. Lag-1 acf of the segments' monthly log total returns: median +0.23, range -0.06 to +0.56; above the noise line 1.645/sqrt(n): 30 of 39.

Fall counts on the ladder (card rule: the largest d with at least 10 linked clusters):

| Fall d | Falls | Linked clusters | Countries with a fall | One-month falls |
|---:|---:|---:|---:|---:|
| 25.0% **(chosen)** | 27 | 10 | 12 | 0 |
| 20.0% | 34 | 9 | 14 | 0 |
| 15.0% | 68 | 15 | 18 | 1 |
| 10.0% | 108 | 21 | 20 | 2 |
| 7.5% | 163 | 23 | 20 | 5 |
| 5.0% | 266 | 28 | 20 | 16 |

Column 'Securities' below = distinct equity securities with a valid pair in the group (all months 1869-1929).

| Segment | First scored | Last | Months | Securities (all months) | Mean log r a month | Sd | Lag-1 acf | Months with abs. log r > 0.4 |
|---|---|---|---:|---:|---:|---:|---:|---:|
| B.banks | 1870-03 | 1914-07 | 533 | 473 | +0.0055 | 0.0097 | +0.18 | 0 |
| B.banks | 1916-03 | 1926-12 | 130 | 473 | +0.0081 | 0.0136 | +0.49 | 0 |
| B.insurance | 1870-03 | 1914-07 | 533 | 243 | +0.0059 | 0.0121 | +0.22 | 0 |
| B.insurance | 1916-03 | 1926-12 | 130 | 243 | +0.0120 | 0.0286 | +0.34 | 0 |
| M.breweries | 1889-09 | 1914-07 | 299 | 151 | +0.0043 | 0.0193 | +0.30 | 0 |
| M.breweries | 1916-03 | 1926-12 | 130 | 151 | +0.0185 | 0.0274 | +0.50 | 0 |
| M.electric | 1905-02 | 1914-07 | 114 | 68 | +0.0014 | 0.0228 | +0.12 | 0 |
| M.electric | 1916-03 | 1926-12 | 130 | 68 | +0.0132 | 0.0273 | +0.39 | 0 |
| M.gas.water | 1876-02 | 1914-07 | 462 | 212 | +0.0052 | 0.0110 | +0.23 | 0 |
| M.gas.water | 1916-03 | 1926-12 | 130 | 212 | +0.0063 | 0.0169 | +0.53 | 0 |
| M.iron.coal.steel | 1873-08 | 1914-07 | 492 | 275 | +0.0052 | 0.0346 | +0.37 | 0 |
| M.iron.coal.steel | 1916-03 | 1926-12 | 130 | 275 | +0.0061 | 0.0352 | +0.24 | 0 |
| M.land.finance | 1876-02 | 1914-07 | 462 | 378 | +0.0049 | 0.0235 | +0.21 | 0 |
| M.land.finance | 1916-03 | 1926-12 | 130 | 378 | +0.0098 | 0.0261 | +0.25 | 0 |
| M.mines | 1870-03 | 1914-07 | 533 | 657 | +0.0047 | 0.0564 | +0.14 | 0 |
| M.mines | 1916-03 | 1926-12 | 130 | 657 | +0.0101 | 0.0374 | +0.36 | 0 |
| M.other | 1870-03 | 1914-07 | 533 | 1501 | +0.0054 | 0.0125 | +0.34 | 0 |
| M.other | 1916-03 | 1926-12 | 130 | 1501 | +0.0124 | 0.0221 | +0.56 | 0 |
| M.plantations.oil | 1876-02 | 1914-07 | 462 | 326 | +0.0055 | 0.0343 | +0.26 | 0 |
| M.plantations.oil | 1916-03 | 1926-12 | 130 | 326 | +0.0116 | 0.0468 | +0.24 | 0 |
| M.shipping.docks | 1876-02 | 1914-07 | 462 | 157 | +0.0045 | 0.0159 | +0.09 | 0 |
| M.shipping.docks | 1916-03 | 1926-12 | 130 | 157 | +0.0082 | 0.0323 | +0.35 | 0 |
| M.telegraphs | 1876-02 | 1896-07 | 246 | 79 | +0.0067 | 0.0255 | +0.14 | 0 |
| M.telegraphs | 1897-10 | 1914-07 | 202 | 79 | +0.0074 | 0.0217 | +0.07 | 0 |
| M.telegraphs | 1916-03 | 1926-12 | 130 | 79 | +0.0073 | 0.0225 | +0.06 | 0 |
| M.tramways | 1876-02 | 1910-05 | 412 | 100 | +0.0041 | 0.0237 | +0.10 | 0 |
| M.trusts | 1882-02 | 1887-11 | 70 | 181 | +0.0029 | 0.0262 | -0.06 | 0 |
| M.trusts | 1889-11 | 1914-07 | 297 | 181 | +0.0057 | 0.0244 | +0.14 | 0 |
| M.trusts | 1916-03 | 1926-12 | 130 | 181 | +0.0128 | 0.0177 | +0.33 | 0 |
| R.american | 1896-02 | 1907-12 | 143 | 55 | +0.0092 | 0.0604 | +0.04 | 0 |
| R.american | 1916-03 | 1926-12 | 130 | 55 | +0.0062 | 0.0523 | +0.08 | 0 |
| R.british | 1896-02 | 1914-07 | 222 | 130 | +0.0025 | 0.0211 | +0.06 | 0 |
| R.british | 1916-03 | 1923-08 | 90 | 130 | +0.0103 | 0.0328 | +0.38 | 0 |
| R.colonial | 1897-08 | 1907-12 | 125 | 35 | +0.0061 | 0.0304 | +0.03 | 0 |
| R.foreign | 1896-02 | 1914-07 | 222 | 108 | +0.0066 | 0.0272 | +0.17 | 0 |
| R.foreign | 1916-03 | 1926-12 | 130 | 108 | +0.0090 | 0.0354 | +0.41 | 0 |
| R.indian | 1896-02 | 1914-07 | 222 | 27 | +0.0043 | 0.0099 | +0.07 | 0 |
| R.indian | 1916-03 | 1926-12 | 130 | 27 | +0.0078 | 0.0185 | +0.38 | 0 |
| R.mixed | 1870-03 | 1894-12 | 298 | 475 | +0.0061 | 0.0177 | +0.20 | 0 |

## Summary

| Run | d | Falls / linked clusters | Clusters I > 0 (ties against) | Cluster sign p / boot p | Falls I > 0 / ties | Fall sign p / boot p | S rule / fixed / random (p_rot) | Gap G | p AR1 / BB (worlds) | P rule / fixed | G_cl | p_cl AR1 / BB | p_boot_cl | Verdict |
|---|---:|---|---|---|---|---|---|---:|---|---|---:|---|---:|---|
| Primary | 25.0% | 27 / 10 | 10 of 10 | 0.000977 / 0.000 | 27 / 0 of 27 | 7.45e-09 / 0.000 | +0.59 / +0.32 / +0.28 (0.026) | +0.280 | 0.010 / 0.018 (1000) | 1.06 / 3.82 | +0.224 | 0.093 / 0.108 | 0.002 | Holds only as lower exposure |
| Check 2: price only (own rule: 10.0%) | 10.0% | 149 / 10 | 8 of 10 | 0.00391 / 0.000 | 125 / 22 of 149 | 4.78e-35 / 0.000 | +0.54 / +0.43 / +0.42 (0.001) | +0.121 | 0.000 / 0.000 (200) | 0.64 / 1.36 | -0.011 | 0.460 / 0.450 | 0.534 | Holds only as lower exposure |
| Check 4: median per group month (own rule: 10.0%) | 10.0% | 37 / 15 | 13 of 15 | 0.000122 / 0.000 | 33 / 4 of 37 | 1.16e-10 / 0.000 | +0.45 / +0.36 / +0.33 (0.075) | +0.105 | 0.010 / 0.045 (200) | 0.87 / 1.90 | -0.048 | 0.530 / 0.600 | 0.743 | Holds only as lower exposure |
| Check 3: 1880-1926 only | 25.0% | 23 / 9 | 9 of 9 | 0.00195 / 0.000 | 23 / 0 of 23 | 1.19e-07 / 0.000 | +0.58 / +0.32 / +0.26 (0.065) | +0.276 | 0.050 / 0.025 (200) | 1.05 / 4.17 | +0.213 | 0.185 / 0.160 | 0.004 | Holds only as lower exposure |
| Check 5: keyword filter alone (own rule: 15.0%) | 15.0% | 61 / 14 | 12 of 14 | 0.000244 / 0.000 | 55 / 5 of 61 | 7.91e-16 / 0.000 | +0.54 / +0.32 / +0.29 (0.000) | +0.231 | 0.000 / 0.000 (200) | 1.05 / 2.81 | +0.124 | 0.105 / 0.135 | 0.085 | Holds only as lower exposure |
| Check 6: d = 20.0% | 20.0% | 34 / 9 | 9 of 9 | 0.00195 / 0.000 | 34 / 0 of 34 | 5.82e-11 / 0.000 | +0.59 / +0.32 / +0.29 (0.000) | +0.278 | 0.000 / 0.000 (200) | 1.05 / 3.45 | +0.225 | 0.010 / 0.035 | 0.002 | Holds, timing beyond autocorrelation (not exposure only) |
| Check 7: signal one month older | 25.0% | 27 / 10 | 10 of 10 | 0.000977 / 0.000 | 27 / 0 of 27 | 7.45e-09 / 0.000 | +0.54 / +0.32 / +0.28 (0.046) | +0.235 | 0.005 / 0.000 (200) | 1.53 / 3.80 | +0.174 | 0.075 / 0.075 | 0.012 | In between |
| Check 8a: 1869-1899 | 25.0% | 10 / 5 | 5 of 5 | 0.0312 / 0.000 | 10 / 0 of 10 | 0.000977 / 0.000 | +0.66 / +0.39 / +0.38 (0.000) | +0.286 | 0.055 / 0.070 (200) | 1.35 / 3.18 | +0.221 | 0.220 / 0.185 | 0.024 | Too few falls |
| Check 8b: 1899-1926 (1899 warm-up) | 25.0% | 17 / 5 | 5 of 5 | 0.0312 / 0.000 | 17 / 0 of 17 | 7.63e-06 / 0.000 | +0.55 / +0.31 / +0.23 (0.098) | +0.276 | 0.070 / 0.040 (200) | 0.75 / 3.82 | +0.234 | 0.175 / 0.110 | 0.000 | Too few falls |
| Check 10: span to 1929-12 | 25.0% | 27 / 10 | 10 of 10 | 0.000977 / 0.000 | 27 / 0 of 27 | 7.45e-09 / 0.000 | +0.59 / +0.32 / +0.30 (0.011) | +0.274 | 0.010 / 0.025 (200) | 0.96 / 3.85 | +0.218 | 0.100 / 0.150 | 0.001 | Holds only as lower exposure |

Check 1 (cash at the BoE discount rate when out; no nulls): falls with I > 0 27 of 27; sign p 7.45e-09; mean S +0.73.

**Primary verdict: Holds only as lower exposure** (at the claimed strength; kept; cheaper than holding less).

## Primary: tests

| Test | n (value != 0) | Above 0 | Sign p | Mean, log pts | Bootstrap p |
|---|---:|---:|---:|---:|---:|
| I, linked clusters | 10 | 10 | 0.000977 | +25.5 | 0.000 |
| I, single falls | 27 | 27 | 7.45e-09 | +28.4 | 0.000 |
| N = I + B, linked clusters | 10 | 9 | 0.0107 | +9.7 | 0.005 |
| N = I + B, single falls | 27 | 22 | 0.000757 | +13.8 | 0.000 |

## Primary: timing controls and AR-preserving nulls (single falls)

| | Mean S per fall | Pooled premium P |
|---|---:|---:|
| `tsmom12` monthly | +0.585 | 1.06 |
| Fixed exposure (each segment's mean position; mean 78%) | +0.321 | 3.82 |
| Random dates (1,000 rotations, median, 5-95%) | +0.275 (+0.196 to +0.548) | 4.81 (1.87 to 7.55) |
| p: rotations at least as good | 0.026 | 0.000 |

Gap G = +0.280. Mean S over linked clusters (rule): +0.557. Calm drag (rule minus holding per calm year): -0.60 log points.

| Null | Median G (5-95%) | p: worlds with G >= observed | Worlds without a fall |
|---|---:|---:|---:|
| AR1 (each segment's mean, sd, lag-1 acf) | +0.141 (+0.045 to +0.246) | 0.010 | 0 |
| BB (each segment's returns, mean block 3 m) | +0.135 (+0.026 to +0.249) | 0.018 | 0 |
| Reference: iid Gaussian | +0.092 (-0.056 to +0.228) | 0.010 | 0 |

p_null (larger of AR1 and BB) = 0.018.

## Primary: cluster-level timing

Cluster level: G_cl = +0.224 over 10 linked clusters (g_c above 0 in 9); cluster-resampling p_boot_cl = 0.002.

| Null | Median G_cl (5-95%) | p: worlds with G_cl >= observed |
|---|---:|---:|
| ar1 | +0.133 (+0.007 to +0.246) | 0.093 |
| bb | +0.127 (-0.012 to +0.253) | 0.108 |
| iid | +0.086 (-0.078 to +0.239) | 0.073 |

p_null_cl (larger of AR1 and BB) = 0.108.

## Check 9: the pooled index and the section indices as single series (description)

| Series | Months | Sharpe rule / hold | Worst DD rule / hold | Flips a year | d | Falls | I > 0 / ties | Sign p | Mean I, log pts |
|---|---|---|---|---:|---:|---:|---|---:|---:|
| pool | 1870-03..1926-12 | 1.54 / 1.49 | 14.7% / 28.4% | 0.58 | 5.0% | 6 | 3 / 1 | 0.5 | +3.8 |
| Railways | 1870-03..1926-12 | 1.27 / 1.14 | 9.2% / 21.6% | 0.81 | 7.5% | 8 | 7 / 1 | 0.00781 | +7.5 |
| Banks | 1870-03..1926-12 | 2.09 / 2.05 | 12.4% / 20.1% | 0.20 | 5.0% | 2 | 2 / 0 | 0.25 | +5.5 |
| Misc | 1870-03..1926-12 | 1.30 / 1.27 | 16.7% / 30.8% | 0.58 | 5.0% | 11 | 6 / 5 | 0.0156 | +3.0 |
| pool to 1929 | 1870-03..1929-12 | 1.52 / 1.44 | 14.7% / 28.4% | 0.57 | 5.0% | 6 | 3 / 1 | 0.5 | +3.8 |

## Primary: linked clusters

| # | First peak | Last trough | Falls | Groups | Mean depth | Mean I | Mean S | Mean N |
|---:|---|---|---:|---|---:|---:|---:|---:|
| 1 | 1872-05 | 1879-09 | 4 | M.iron.coal.steel M.land.finance M.mines M.plantations.oil | 41% | +41.6 | +0.73 | +16.9 |
| 2 | 1880-02 | 1885-07 | 3 | M.iron.coal.steel M.mines M.plantations.oil | 43% | +43.9 | +0.77 | +31.7 |
| 3 | 1888-01 | 1889-07 | 1 | M.mines | 34% | +6.2 | +0.15 | -14.7 |
| 4 | 1890-04 | 1893-11 | 1 | M.trusts | 28% | +15.4 | +0.47 | +4.1 |
| 5 | 1895-09 | 1897-04 | 1 | M.mines | 39% | +37.5 | +0.75 | +10.4 |
| 6 | 1897-06 | 1904-02 | 3 | M.mines M.plantations.oil R.american | 34% | +24.5 | +0.54 | +12.6 |
| 7 | 1904-11 | 1910-08 | 3 | M.breweries M.electric M.mines | 31% | +20.2 | +0.54 | +4.3 |
| 8 | 1916-10 | 1918-04 | 1 | R.american | 32% | +18.0 | +0.46 | +1.0 |
| 9 | 1920-01 | 1922-01 | 9 | B.insurance M.iron.coal.steel M.land.finance M.mines M.other M.plantations.oil M.shipping.docks R.american R.foreign | 37% | +26.2 | +0.54 | +15.9 |
| 10 | 1923-04 | 1925-09 | 1 | M.iron.coal.steel | 30% | +21.8 | +0.61 | +14.5 |

## Primary: single falls

| # | Group | Peak | Trough | Months | Depth | Holding | Rule | I | S | B (12 m) | N |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | M.mines | 1872-05 | 1874-03 | 22 | 54% | -77 | -25 | +52.3 | +0.68 | -17 | +36 |
| 2 | M.iron.coal.steel | 1873-10 | 1879-07 | 69 | 56% | -83 | -10 | +72.6 | +0.87 | -45 | +28 |
| 3 | M.land.finance | 1877-02 | 1879-04 | 26 | 27% | -32 | -7 | +25.1 | +0.79 | -16 | +9 |
| 4 | M.plantations.oil | 1877-08 | 1879-09 | 25 | 25% | -29 | -13 | +16.4 | +0.56 | -21 | -4 |
| 5 | M.iron.coal.steel | 1880-02 | 1885-07 | 65 | 42% | -55 | -10 | +44.2 | +0.81 | -14 | +30 |
| 6 | M.mines | 1880-02 | 1884-10 | 56 | 43% | -56 | -15 | +41.7 | +0.74 | -17 | +24 |
| 7 | M.plantations.oil | 1880-09 | 1885-02 | 53 | 45% | -60 | -14 | +45.9 | +0.76 | -5 | +41 |
| 8 | M.mines | 1888-01 | 1889-07 | 18 | 34% | -41 | -35 | +6.2 | +0.15 | -21 | -15 |
| 9 | M.trusts | 1890-04 | 1893-11 | 43 | 28% | -33 | -18 | +15.4 | +0.47 | -11 | +4 |
| 10 | M.mines | 1895-09 | 1897-04 | 19 | 39% | -50 | -12 | +37.5 | +0.75 | -27 | +10 |
| 11 | M.plantations.oil | 1897-06 | 1902-08 | 62 | 42% | -54 | -10 | +44.3 | +0.82 | -13 | +31 |
| 12 | M.mines | 1902-05 | 1904-02 | 21 | 29% | -34 | -24 | +9.2 | +0.27 | -11 | -2 |
| 13 | R.american | 1902-08 | 1904-02 | 18 | 32% | -38 | -18 | +20.1 | +0.52 | -12 | +8 |
| 14 | M.mines | 1904-11 | 1907-10 | 35 | 41% | -52 | -30 | +22.3 | +0.43 | -24 | -1 |
| 15 | M.electric | 1905-02 | 1908-05 | 39 | 28% | -33 | -6 | +26.3 | +0.80 | -10 | +16 |
| 16 | M.breweries | 1905-11 | 1910-08 | 57 | 26% | -30 | -18 | +11.9 | +0.40 | -14 | -2 |
| 17 | R.american | 1916-10 | 1918-04 | 18 | 32% | -39 | -21 | +18.0 | +0.46 | -17 | +1 |
| 18 | B.insurance | 1920-01 | 1920-12 | 11 | 28% | -33 | -23 | +10.6 | +0.32 | -8 | +3 |
| 19 | M.plantations.oil | 1920-01 | 1921-06 | 17 | 51% | -71 | -25 | +45.8 | +0.64 | -21 | +25 |
| 20 | M.shipping.docks | 1920-01 | 1921-11 | 22 | 39% | -50 | -23 | +26.6 | +0.53 | -5 | +22 |
| 21 | M.iron.coal.steel | 1920-02 | 1921-11 | 21 | 34% | -41 | -19 | +22.6 | +0.55 | -10 | +13 |
| 22 | M.land.finance | 1920-02 | 1921-12 | 22 | 29% | -34 | -11 | +23.7 | +0.69 | -4 | +19 |
| 23 | M.mines | 1920-02 | 1921-03 | 13 | 43% | -57 | -32 | +25.3 | +0.44 | -13 | +12 |
| 24 | M.other | 1920-02 | 1921-10 | 20 | 30% | -36 | -17 | +18.8 | +0.53 | -8 | +11 |
| 25 | R.foreign | 1920-02 | 1921-11 | 21 | 45% | -59 | -18 | +41.4 | +0.70 | -15 | +26 |
| 26 | R.american | 1920-10 | 1922-01 | 15 | 35% | -43 | -22 | +20.9 | +0.48 | -8 | +12 |
| 27 | M.iron.coal.steel | 1923-04 | 1925-09 | 29 | 30% | -36 | -14 | +21.8 | +0.61 | -7 | +14 |
