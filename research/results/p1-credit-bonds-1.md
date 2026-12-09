# p1-credit-bonds-1: crash insurance of monthly `tsmom12` on London-listed corporate and railway bonds 1869-1926

Card: `cards/p1-credit-bonds-1.md`. Written by `lib/p1creditbonds1.py`. Data: private dataset P1 (London-listed corporate and railway bonds 1869-1929; non-commercial research use, raw data never committed). Only derived statistics appear here. Country index = chained median of sterling corporate-bond monthly log total returns (price plus c/12) by the borrower's country, months with at least 3 securities, two-month gaps filled flat-then-whole (card); log points = 100 x natural log, rule minus holding. Cash earns 0 unless a row says otherwise.

## Answer (card rules)

- Card verdict (per-segment nulls): **Too few falls** (-).
- Joint nulls: p_J G 0.025, p_J G_cl 0.170, p_boot_cl 0.246; joint verdict Holds, timing beyond autocorrelation; wording outcome (C).
- **Final verdict (weaker of the two): Too few falls. Answer: Too few falls.**
- Fragility flags (card verdict lost under checks 2, 3, 7): none.
- Overlap with the sovereign calendar (p1-bonds-1 primary, d 20%): 8 of 19 corporate falls overlap a same-country sovereign fall; 10 of 11 corporate linked clusters overlap a sovereign cluster window.

## Summary

| Run | d | Falls / linked clusters | Clusters I > 0 (ties against) | Cluster sign p / boot p | Falls I > 0 / ties | Fall sign p / boot p | S rule / fixed / random (p_rot) | Gap G | p AR1 / BB (worlds) | P rule / fixed | Verdict |
|---|---:|---|---|---|---|---|---|---:|---|---|---|
| Primary | 15.0% | 19 / 11 | 6 of 11 | 0.0156 / 0.000 | 13 / 5 of 19 | 0.000916 / 0.000 | +0.48 / +0.30 / +0.28 (0.071) | +0.198 | 0.008 / 0.025 (1000) | 1.46 / 2.96 | Too few falls |
| Check 2: price only (own rung 5.0%) | 5.0% | 100 / 7 | 5 of 7 | 0.109 / 0.001 | 78 / 18 of 100 | 3.81e-19 / 0.000 | +0.54 / +0.48 / +0.47 (0.103) | +0.065 | 0.000 / 0.000 (200) | 0.76 / 0.96 | Too few falls |
| Check 3: coupon only with a printed yield (own rung 10.0%) | 10.0% | 35 / 13 | 10 of 13 | 0.000977 / 0.000 | 25 / 9 of 35 | 4.02e-07 / 0.000 | +0.45 / +0.37 / +0.35 (0.096) | +0.094 | 0.035 / 0.070 (200) | 1.16 / 1.45 | In between |
| Check 4: at least 1 security a month (own rung 20.0%) | 20.0% | 41 / 13 | 8 of 13 | 0.0195 / 0.000 | 28 / 10 of 41 | 2.32e-06 / 0.000 | +0.50 / +0.28 / +0.24 (0.000) | +0.253 | 0.000 / 0.000 (200) | 1.49 / 2.03 | Holds, timing beyond autocorrelation (not exposure only) |
| Check 5: new countries only (no JST-16, no US) | 15.0% | 19 / 11 | 6 of 11 | 0.0156 / 0.000 | 13 / 5 of 19 | 0.000916 / 0.000 | +0.48 / +0.30 / +0.28 (0.071) | +0.198 | 0.000 / 0.020 (200) | 1.44 / 2.87 | Too few falls |
| Check 6: d = 20.0% | 20.0% | 11 / 8 | 5 of 8 | 0.0312 / 0.000 | 8 / 3 of 11 | 0.00391 / 0.000 | +0.57 / +0.32 / +0.30 (0.000) | +0.263 | 0.020 / 0.020 (200) | 1.53 / 3.43 | Too few falls |
| Check 6: d = 10.0% | 10.0% | 33 / 18 | 9 of 18 | 0.0107 / 0.000 | 22 / 9 of 33 | 1.79e-05 / 0.000 | +0.38 / +0.26 / +0.24 (0.093) | +0.129 | 0.025 / 0.020 (200) | 1.41 / 2.65 | Holds, timing beyond autocorrelation (not exposure only) |
| Check 7: signal one month older | 15.0% | 19 / 11 | 6 of 11 | 0.0156 / 0.000 | 13 / 6 of 19 | 0.000122 / 0.000 | +0.43 / +0.30 / +0.28 (0.085) | +0.146 | 0.035 / 0.060 (200) | 1.67 / 2.95 | Too few falls |
| Check 8a: 1869-1899 | 15.0% | 3 / 3 | 3 of 3 | 0.125 / 0.000 | 3 / 0 of 3 | 0.125 / 0.000 | +0.66 / +0.21 / +0.12 (0.001) | +0.464 | 0.095 / 0.125 (200) | 1.81 / 6.64 | Too few falls |
| Check 8b: 1899-1926 (1899 warm-up) | 15.0% | 15 / 7 | 3 of 7 | 0.125 / 0.019 | 10 / 4 of 15 | 0.00586 / 0.000 | +0.48 / +0.34 / +0.27 (0.000) | +0.213 | 0.025 / 0.025 (200) | 1.27 / 2.52 | Too few falls |

Check 1 (cash at the BoE discount rate when out; no nulls): falls with I > 0 13 of 19; sign p 0.000916; mean S +0.56.

## Joint nulls (p1-joint-null-1's JAR1 and JBB)

| Run | Falls / clusters (largest share) | G | p_J G (JAR1 / JBB) | G_cl | p_J G_cl (JAR1 / JBB) | p_boot_cl | Falls a cluster: observed / JAR1 / JBB median | JBB median G (5-95%) |
|---|---|---:|---|---:|---|---:|---|---|
| Primary | 19 / 11 (0.42) | +0.198 | **0.025** (0.009 / 0.025) | +0.091 | **0.170** (0.170 / 0.144) | 0.246 | 1.73 / 1.67 / 1.33 | +0.012 (-0.128 to +0.171) |
| Check 2: price only (own rung 5.0%) | 100 / 7 (0.56) | +0.065 | **0.006** (0.000 / 0.006) | -0.066 | **0.616** (0.616 / 0.561) | 0.766 | 14.29 / 20.25 / 13.38 | -0.023 (-0.083 to +0.034) |
| Check 7: signal one month older | 19 / 11 (0.42) | +0.146 | **0.060** (0.031 / 0.060) | +0.050 | **0.249** (0.249 / 0.219) | 0.352 | 1.73 / 1.67 / 1.33 | -0.000 (-0.139 to +0.157) |

## Primary: tests

| Test | n (value != 0) | Above 0 | Sign p | Mean, log pts | Bootstrap p |
|---|---:|---:|---:|---:|---:|
| I, linked clusters | 6 | 6 | 0.0156 | +12.3 | 0.000 |
| I, single falls | 14 | 13 | 0.000916 | +18.1 | 0.000 |
| N = I + B, linked clusters | 8 | 4 | 0.637 | -6.6 | 0.849 |
| N = I + B, single falls | 16 | 8 | 0.598 | +1.5 | 0.383 |

## Primary: timing controls and AR-preserving nulls

| | Mean S per fall | Pooled premium P |
|---|---:|---:|
| `tsmom12` monthly | +0.484 | 1.46 |
| Fixed exposure (each segment's mean position; mean 90%) | +0.300 | 2.96 |
| Random dates (1,000 rotations, median, 5-95%) | +0.277 (+0.133 to +0.513) | 3.65 (0.71 to 9.48) |
| p: rotations at least as good | 0.071 | 0.100 |

Gap G = +0.198. Mean S over linked clusters (rule): +0.379. Calm drag (rule minus holding per calm year): -0.30 log points.

| Null | Median G (5-95%) | p: worlds with G >= observed | Worlds without a fall |
|---|---:|---:|---:|
| AR1 (each segment's mean, sd, lag-1 acf) | +0.022 (-0.099 to +0.144) | 0.008 | 0 |
| Reference: iid Gaussian | -0.015 (-0.142 to +0.116) | 0.005 | 0 |
| BB (each segment's returns, mean block 3 m) | +0.015 (-0.126 to +0.160) | 0.025 | 0 |

p_null (larger of AR1 and BB) = 0.025.

## Check 9: the pool as one equal-slot book (description)

Equal slot over the countries scored each month, 7,704 country-months 1870-03..1926-12. `tsmom12` per country: Sharpe 2.83, total +2706%, worst drawdown 3.3%, 0.30 flips a country-year; holding every country: Sharpe 2.41, total +3105%, worst drawdown 9.3% (cash at 0, sqrt(12)). Book holding-index falls at 25/20/15/10/7.5/5%: 0/0/0/0/1/1; threshold 5.0%: rule lost less in 1 of 1 (sign p 0.5, ties dropped: 1 of 1).

| Peak | Trough | Holding, log pts | I |
|---|---|---:|---:|
| 1919-06 | 1920-08 | -9.7 | +6.6 |

## Primary: linked clusters (the pool's crash calendar)

| # | First peak | Last trough | Falls | Countries | Mean depth | Mean I | Mean S | Mean N |
|---:|---|---|---:|---|---:|---:|---:|---:|
| 1 | 1875-09 | 1877-04 | 1 | RUS | 23% | +21.1 | +0.80 | +7.1 |
| 2 | 1890-07 | 1892-09 | 1 | URY | 25% | +15.4 | +0.53 | +7.8 |
| 3 | 1896-05 | 1897-03 | 1 | URY | 15% | +10.5 | +0.64 | -2.5 |
| 4 | 1899-06 | 1899-09 | 1 | PHL | 17% | +0.0 | +0.00 | -17.6 |
| 5 | 1916-06 | 1918-04 | 2 | IND RUS | 33% | +31.2 | +0.56 | +11.2 |
| 6 | 1918-11 | 1921-04 | 8 | EGY MEX PHL RUS ZWE | 28% | +25.5 | +0.64 | +12.7 |
| 7 | 1921-07 | 1921-11 | 1 | RUS | 27% | +31.4 | +1.00 | -63.7 |
| 8 | 1922-04 | 1922-07 | 1 | RUS | 21% | +0.0 | +0.00 | +0.0 |
| 9 | 1922-09 | 1922-12 | 1 | RUS | 25% | +0.0 | +0.00 | -27.3 |
| 10 | 1924-01 | 1924-06 | 1 | RUS | 16% | +0.0 | +0.00 | +0.0 |
| 11 | 1925-06 | 1925-07 | 1 | RUS | 25% | +0.0 | +0.00 | +0.0 |

## Primary: every fall

| # | Country | Peak | Trough | Months | Depth | Holding | Rule | I | S | B (12 m) | N |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | RUS | 1875-09 | 1877-04 | 19 | 23% | -26 | -5 | +21.1 | +0.80 | -14 | +7 |
| 2 | URY | 1890-07 | 1892-09 | 26 | 25% | -29 | -14 | +15.4 | +0.53 | -8 | +8 |
| 3 | URY | 1896-05 | 1897-03 | 10 | 15% | -16 | -6 | +10.5 | +0.64 | -13 | -2 |
| 4 | PHL | 1899-06 | 1899-09 | 3 | 17% | -19 | -19 | +0.0 | +0.00 | -18 | -18 |
| 5 | IND | 1916-06 | 1917-01 | 7 | 17% | -19 | -14 | +4.6 | +0.25 | -5 | -0 |
| 6 | RUS | 1916-09 | 1918-04 | 19 | 49% | -67 | -9 | +57.9 | +0.87 | -35 | +23 |
| 7 | RUS | 1918-11 | 1919-04 | 5 | 19% | -21 | -21 | -0.0 | -0.00 | +0 | -0 |
| 8 | MEX | 1919-03 | 1920-05 | 14 | 20% | -22 | -18 | +4.0 | +0.18 | -13 | -9 |
| 9 | PHL | 1919-03 | 1920-08 | 17 | 16% | -17 | -4 | +13.1 | +0.75 | -5 | +8 |
| 10 | ZWE | 1919-03 | 1920-05 | 14 | 21% | -24 | -5 | +19.0 | +0.80 | -9 | +10 |
| 11 | RUS | 1919-05 | 1919-09 | 4 | 35% | -43 | -21 | +22.1 | +0.51 | -27 | -5 |
| 12 | EGY | 1919-09 | 1921-04 | 19 | 22% | -24 | -3 | +20.9 | +0.86 | -8 | +13 |
| 13 | RUS | 1919-10 | 1920-08 | 10 | 49% | -67 | +0 | +66.7 | +1.00 | -17 | +50 |
| 14 | RUS | 1920-11 | 1921-02 | 3 | 44% | -58 | -0 | +58.2 | +1.00 | -22 | +36 |
| 15 | RUS | 1921-07 | 1921-11 | 4 | 27% | -31 | +0 | +31.4 | +1.00 | -95 | -64 |
| 16 | RUS | 1922-04 | 1922-07 | 3 | 21% | -23 | -23 | +0.0 | +0.00 | +0 | +0 |
| 17 | RUS | 1922-09 | 1922-12 | 3 | 25% | -29 | -29 | +0.0 | +0.00 | -27 | -27 |
| 18 | RUS | 1924-01 | 1924-06 | 5 | 16% | -18 | -18 | +0.0 | +0.00 | +0 | +0 |
| 19 | RUS | 1925-06 | 1925-07 | 1 | 25% | -28 | -28 | +0.0 | +0.00 | +0 | +0 |

## Before scoring (holding levels only; no rule position read)

Countries with any counted month: 26; scored segments (12 warm-up + at least 60 months): 40 in 23 countries; country-months scored: 7,704. Lag-1 acf of the segments' monthly log total returns: median +0.17, range -0.22 to +0.46; above the noise line 1.645/sqrt(n): 22.

Fall counts on the ladder (card rule: the largest d with at least 10 linked clusters):

| Fall d | Falls | Linked clusters | Countries with a fall | One-month falls |
|---:|---:|---:|---:|---:|
| 25.0% | 6 | 6 | 2 | 0 |
| 20.0% | 11 | 8 | 4 | 1 |
| 15.0% **(chosen)** | 19 | 11 | 7 | 1 |
| 10.0% | 33 | 18 | 11 | 5 |
| 7.5% | 45 | 22 | 12 | 7 |
| 5.0% | 72 | 28 | 16 | 10 |

| Segment | First scored | Last | Months | Securities (all months) | Mean log r a month | Sd | Lag-1 acf | Months with abs. log r > 0.4 |
|---|---|---|---:|---:|---:|---:|---:|---:|
| ARG | 1878-08 | 1907-12 | 353 | 77 | +0.0053 | 0.0099 | +0.10 | 0 |
| ARG | 1916-03 | 1926-12 | 130 | 77 | +0.0065 | 0.0166 | +0.19 | 0 |
| AUS | 1889-04 | 1907-12 | 225 | 12 | +0.0042 | 0.0058 | -0.01 | 0 |
| BOL | 1916-04 | 1926-12 | 129 | 5 | +0.0047 | 0.0182 | +0.24 | 0 |
| BRA | 1874-08 | 1880-10 | 75 | 59 | +0.0074 | 0.0105 | +0.11 | 0 |
| BRA | 1882-01 | 1907-12 | 312 | 59 | +0.0055 | 0.0100 | +0.22 | 0 |
| BRA | 1916-03 | 1926-12 | 130 | 59 | +0.0077 | 0.0113 | +0.28 | 0 |
| CAN | 1870-03 | 1907-12 | 454 | 120 | +0.0058 | 0.0071 | +0.17 | 0 |
| CAN | 1916-03 | 1926-12 | 130 | 120 | +0.0049 | 0.0075 | +0.25 | 0 |
| CHL | 1889-10 | 1907-12 | 219 | 19 | +0.0032 | 0.0103 | +0.05 | 0 |
| CHL | 1916-03 | 1926-12 | 130 | 19 | +0.0064 | 0.0204 | -0.02 | 0 |
| COL | 1894-09 | 1900-10 | 74 | 11 | +0.0057 | 0.0185 | -0.04 | 0 |
| CRI | 1898-07 | 1907-12 | 114 | 4 | +0.0032 | 0.0126 | -0.22 | 0 |
| CRI | 1916-04 | 1926-12 | 129 | 4 | +0.0055 | 0.0107 | +0.17 | 0 |
| CUB | 1878-01 | 1890-03 | 147 | 21 | +0.0092 | 0.0111 | -0.01 | 0 |
| CUB | 1896-01 | 1907-12 | 144 | 21 | +0.0055 | 0.0138 | +0.19 | 0 |
| CUB | 1916-03 | 1926-12 | 130 | 21 | +0.0052 | 0.0123 | +0.31 | 0 |
| EGY | 1916-04 | 1926-12 | 129 | 3 | +0.0041 | 0.0168 | +0.21 | 0 |
| GBR | 1870-03 | 1907-12 | 454 | 498 | +0.0040 | 0.0044 | +0.25 | 0 |
| GBR | 1916-03 | 1926-12 | 130 | 498 | +0.0050 | 0.0123 | +0.41 | 0 |
| IND | 1870-03 | 1907-12 | 454 | 98 | +0.0035 | 0.0080 | +0.04 | 0 |
| IND | 1916-03 | 1926-12 | 130 | 98 | +0.0044 | 0.0181 | +0.22 | 0 |
| IRL | 1876-01 | 1907-12 | 384 | 35 | +0.0038 | 0.0051 | +0.21 | 0 |
| IRL | 1916-03 | 1926-12 | 130 | 35 | +0.0042 | 0.0159 | +0.17 | 0 |
| MEX | 1890-09 | 1907-12 | 208 | 17 | +0.0061 | 0.0194 | +0.02 | 0 |
| MEX | 1916-03 | 1926-12 | 130 | 17 | +0.0166 | 0.0456 | +0.24 | 0 |
| NZL | 1891-04 | 1907-12 | 201 | 6 | +0.0036 | 0.0094 | -0.20 | 0 |
| PHL | 1896-11 | 1906-12 | 122 | 7 | +0.0100 | 0.0302 | +0.12 | 0 |
| PHL | 1916-03 | 1926-12 | 130 | 7 | +0.0062 | 0.0233 | +0.25 | 0 |
| PRY | 1920-11 | 1926-12 | 74 | 3 | +0.0102 | 0.0170 | +0.17 | 0 |
| RUS | 1870-03 | 1895-05 | 303 | 16 | +0.0066 | 0.0207 | -0.12 | 0 |
| RUS | 1900-12 | 1907-12 | 85 | 16 | +0.0033 | 0.0168 | +0.15 | 0 |
| RUS | 1916-03 | 1926-12 | 130 | 16 | +0.0196 | 0.1404 | +0.05 | 2 |
| TUR | 1883-12 | 1907-12 | 289 | 17 | +0.0048 | 0.0111 | +0.01 | 0 |
| URY | 1889-03 | 1907-12 | 226 | 11 | +0.0037 | 0.0219 | +0.14 | 0 |
| URY | 1916-04 | 1926-12 | 129 | 11 | +0.0061 | 0.0117 | +0.29 | 0 |
| USA | 1870-03 | 1907-12 | 454 | 50 | +0.0063 | 0.0066 | +0.02 | 0 |
| USA | 1916-03 | 1926-12 | 130 | 50 | +0.0037 | 0.0150 | +0.30 | 0 |
| VEN | 1916-06 | 1926-12 | 127 | 6 | +0.0079 | 0.0157 | +0.09 | 0 |
| ZWE | 1916-03 | 1926-12 | 130 | 7 | +0.0064 | 0.0184 | +0.46 | 0 |

Amendment A1 screen (quoted per 100 nominal): 1163 of 1284 securities kept; dropped 88 by the yield ratio, 33 without a printed yield and a median price under 40; 15,927 of 197,581 priced rows. Two-month gaps filled by the card's rule (first month flat): 0 runs. Chosen rung 15.0% with 11 linked clusters (stop rule: fewer than 5).

