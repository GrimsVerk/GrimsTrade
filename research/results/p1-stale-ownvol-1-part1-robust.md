## Part 1: robust (both ends traded), p1-stocks-1's primary at d = 20.0% (1000 worlds per null)

| Run | d | Falls / linked clusters | Clusters I > 0 (ties against) | Cluster sign p / boot p | Falls I > 0 / ties | Fall sign p / boot p | S rule / fixed / random (p_rot) | Gap G | p AR1 / BB (worlds) | P rule / fixed | G_cl | p_cl AR1 / BB | p_boot_cl | Verdict |
|---|---:|---|---|---|---|---|---|---:|---|---|---:|---|---:|---|
| robust (both ends traded) (d = 20.0%) | 20.0% | 44 / 13 | 13 of 13 | 0.000122 / 0.000 | 44 / 0 of 44 | 5.68e-14 / 0.000 | +0.59 / +0.33 / +0.29 (0.001) | +0.277 | 0.000 / 0.000 (1000) | 1.02 / 2.91 | +0.269 | 0.001 / 0.001 | 0.000 | Holds, timing beyond autocorrelation (not exposure only) |

**Verdict: Holds, timing beyond autocorrelation (not exposure only)** (at the claimed strength; kept; cheaper than holding less).

| Test | n (value != 0) | Above 0 | Sign p | Mean, log pts | Bootstrap p |
|---|---:|---:|---:|---:|---:|
| I, linked clusters | 13 | 13 | 0.000122 | +26.3 | 0.000 |
| I, single falls | 44 | 44 | 5.68e-14 | +27.2 | 0.000 |
| N = I + B, linked clusters | 13 | 10 | 0.0461 | +8.1 | 0.008 |
| N = I + B, single falls | 44 | 30 | 0.0113 | +10.2 | 0.000 |

| | Mean S per fall | Pooled premium P |
|---|---:|---:|
| `tsmom12` monthly | +0.586 | 1.02 |
| Fixed exposure (each segment's mean position; mean 77%) | +0.327 | 2.91 |
| Random dates (1,000 rotations, median, 5-95%) | +0.292 (+0.218 to +0.515) | 3.53 (1.55 to 5.40) |
| p: rotations at least as good | 0.001 | 0.000 |

Gap G = +0.277. Mean S over linked clusters (rule): +0.619. Calm drag (rule minus holding per calm year): -0.75 log points.

| Null | Median G (5-95%) | p: worlds with G >= observed | Worlds without a fall |
|---|---:|---:|---:|
| AR1 (each segment's mean, sd, lag-1 acf) | +0.089 (+0.024 to +0.155) | 0.000 | 0 |
| BB (each segment's returns, mean block 3 m) | +0.093 (+0.017 to +0.165) | 0.000 | 0 |
| Reference: iid Gaussian | +0.059 (-0.024 to +0.147) | 0.000 | 0 |

p_null (larger of AR1 and BB) = 0.000.

Cluster level: G_cl = +0.269 over 13 linked clusters (g_c above 0 in 12); cluster-resampling p_boot_cl = 0.000.

| Null | Median G_cl (5-95%) | p: worlds with G_cl >= observed |
|---|---:|---:|
| ar1 | +0.066 (-0.048 to +0.162) | 0.001 |
| bb | +0.073 (-0.043 to +0.176) | 0.001 |
| iid | +0.047 (-0.069 to +0.157) | 0.001 |

p_null_cl (larger of AR1 and BB) = 0.001.

| # | First peak | Last trough | Falls | Groups | Mean depth | Mean I | Mean S | Mean N |
|---:|---|---|---:|---|---:|---:|---:|---:|
| 1 | 1872-05 | 1879-09 | 5 | M.iron.coal.steel M.land.finance M.mines M.plantations.oil | 39% | +39.8 | +0.65 | +14.8 |
| 2 | 1880-02 | 1885-07 | 3 | M.iron.coal.steel M.mines M.plantations.oil | 47% | +52.7 | +0.84 | +39.6 |
| 3 | 1888-01 | 1889-07 | 1 | M.mines | 35% | +7.4 | +0.17 | -14.4 |
| 4 | 1890-01 | 1893-11 | 4 | M.iron.coal.steel M.land.finance M.mines M.trusts | 27% | +17.5 | +0.49 | +0.5 |
| 5 | 1895-09 | 1897-04 | 2 | M.mines R.american | 37% | +29.2 | +0.55 | -2.8 |
| 6 | 1897-06 | 1898-07 | 1 | M.plantations.oil | 23% | +19.2 | +0.74 | -3.3 |
| 7 | 1898-11 | 1904-02 | 4 | M.breweries M.mines M.plantations.oil R.american | 31% | +19.0 | +0.53 | +5.2 |
| 8 | 1904-05 | 1908-08 | 5 | M.breweries M.electric M.mines M.tramways | 32% | +27.7 | +0.71 | +10.4 |
| 9 | 1909-05 | 1911-08 | 1 | M.mines | 29% | +25.4 | +0.75 | +12.0 |
| 10 | 1916-10 | 1918-04 | 1 | R.american | 39% | +24.0 | +0.48 | +2.6 |
| 11 | 1918-09 | 1922-01 | 15 | B.insurance M.breweries M.gas.water M.iron.coal.steel M.land.finance M.mines M.other M.plantations.oil M.shipping.docks M.telegraphs M.trusts R.american R.british R.foreign | 36% | +24.4 | +0.50 | +10.7 |
| 12 | 1923-04 | 1924-09 | 1 | M.iron.coal.steel | 30% | +22.4 | +0.62 | +4.0 |
| 13 | 1924-11 | 1925-09 | 1 | M.iron.coal.steel | 28% | +33.4 | +1.00 | +26.0 |

Pooled robust index as one series (description):

| Series | Months | Sharpe rule / hold | Worst DD rule / hold | Flips a year | d | Falls | I > 0 / ties | Sign p | Mean I, log pts |
|---|---|---|---|---:|---:|---:|---|---:|---:|
| pool (robust) | 1870-03..1926-12 | 1.31 / 1.23 | 18.6% / 36.1% | 0.62 | 7.5% | 5 | 3 / 1 | 0.312 | +6.0 |

