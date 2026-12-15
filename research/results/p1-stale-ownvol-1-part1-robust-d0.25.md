## Part 1: robust (both ends traded), p1-stocks-1's primary at d = 25.0% (post hoc, fixed rung, description only) (200 worlds per null)

| Run | d | Falls / linked clusters | Clusters I > 0 (ties against) | Cluster sign p / boot p | Falls I > 0 / ties | Fall sign p / boot p | S rule / fixed / random (p_rot) | Gap G | p AR1 / BB (worlds) | P rule / fixed | G_cl | p_cl AR1 / BB | p_boot_cl | Verdict |
|---|---:|---|---|---|---|---|---|---:|---|---|---:|---|---:|---|
| robust (both ends traded) (d = 25.0%) (post hoc, fixed rung, description only) | 25.0% | 30 / 9 | 9 of 9 | 0.00195 / 0.000 | 29 / 0 of 30 | 2.89e-08 / 0.000 | +0.60 / +0.33 / +0.29 (0.000) | +0.289 | 0.000 / 0.010 (200) | 1.02 / 3.30 | +0.270 | 0.005 / 0.015 | 0.000 | Holds, timing beyond autocorrelation (not exposure only) |

**Verdict: Holds, timing beyond autocorrelation (not exposure only)** (at the claimed strength; kept; cheaper than holding less).

| Test | n (value != 0) | Above 0 | Sign p | Mean, log pts | Bootstrap p |
|---|---:|---:|---:|---:|---:|
| I, linked clusters | 9 | 9 | 0.00195 | +33.7 | 0.000 |
| I, single falls | 30 | 29 | 2.89e-08 | +32.9 | 0.000 |
| N = I + B, linked clusters | 9 | 8 | 0.0195 | +15.2 | 0.000 |
| N = I + B, single falls | 30 | 25 | 0.000162 | +15.7 | 0.000 |

| | Mean S per fall | Pooled premium P |
|---|---:|---:|
| `tsmom12` monthly | +0.602 | 1.02 |
| Fixed exposure (each segment's mean position; mean 77%) | +0.331 | 3.30 |
| Random dates (1,000 rotations, median, 5-95%) | +0.290 (+0.216 to +0.528) | 4.04 (1.66 to 6.15) |
| p: rotations at least as good | 0.000 | 0.000 |

Gap G = +0.289. Mean S over linked clusters (rule): +0.613. Calm drag (rule minus holding per calm year): -0.75 log points.

| Null | Median G (5-95%) | p: worlds with G >= observed | Worlds without a fall |
|---|---:|---:|---:|
| AR1 (each segment's mean, sd, lag-1 acf) | +0.122 (+0.034 to +0.194) | 0.000 | 0 |
| BB (each segment's returns, mean block 3 m) | +0.126 (+0.032 to +0.222) | 0.010 | 0 |
| Reference: iid Gaussian | +0.095 (-0.023 to +0.196) | 0.000 | 0 |

p_null (larger of AR1 and BB) = 0.010.

Cluster level: G_cl = +0.270 over 9 linked clusters (g_c above 0 in 9); cluster-resampling p_boot_cl = 0.000.

| Null | Median G_cl (5-95%) | p: worlds with G_cl >= observed |
|---|---:|---:|
| ar1 | +0.116 (-0.010 to +0.202) | 0.005 |
| bb | +0.127 (-0.043 to +0.231) | 0.015 |
| iid | +0.086 (-0.052 to +0.223) | 0.005 |

p_null_cl (larger of AR1 and BB) = 0.015.

| # | First peak | Last trough | Falls | Groups | Mean depth | Mean I | Mean S | Mean N |
|---:|---|---|---:|---|---:|---:|---:|---:|
| 1 | 1872-05 | 1879-09 | 4 | M.iron.coal.steel M.land.finance M.mines M.plantations.oil | 44% | +47.8 | +0.73 | +20.7 |
| 2 | 1880-02 | 1885-07 | 3 | M.iron.coal.steel M.mines M.plantations.oil | 47% | +52.7 | +0.84 | +39.6 |
| 3 | 1888-01 | 1893-11 | 3 | M.land.finance M.mines M.trusts | 34% | +16.6 | +0.42 | -2.7 |
| 4 | 1895-09 | 1897-04 | 1 | M.mines | 51% | +45.9 | +0.64 | +14.0 |
| 5 | 1897-06 | 1904-02 | 3 | M.mines M.plantations.oil R.american | 34% | +18.1 | +0.41 | +2.9 |
| 6 | 1904-05 | 1908-08 | 4 | M.breweries M.electric M.mines M.tramways | 35% | +29.3 | +0.71 | +13.0 |
| 7 | 1916-10 | 1918-04 | 1 | R.american | 39% | +24.0 | +0.48 | +2.6 |
| 8 | 1918-12 | 1922-01 | 10 | B.insurance M.iron.coal.steel M.land.finance M.mines M.other M.plantations.oil M.shipping.docks R.american R.british R.foreign | 42% | +31.0 | +0.54 | +16.9 |
| 9 | 1923-04 | 1925-09 | 1 | M.iron.coal.steel | 40% | +37.4 | +0.74 | +30.0 |

Pooled robust index as one series (description):

| Series | Months | Sharpe rule / hold | Worst DD rule / hold | Flips a year | d | Falls | I > 0 / ties | Sign p | Mean I, log pts |
|---|---|---|---|---:|---:|---:|---|---:|---:|
| pool (robust) | 1870-03..1926-12 | 1.31 / 1.23 | 18.6% / 36.1% | 0.62 | 7.5% | 5 | 3 / 1 | 0.312 | +6.0 |

