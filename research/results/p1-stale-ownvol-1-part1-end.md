## Part 1: end-only (end month traded), p1-stocks-1's primary at d = 20.0% (200 worlds per null)

| Run | d | Falls / linked clusters | Clusters I > 0 (ties against) | Cluster sign p / boot p | Falls I > 0 / ties | Fall sign p / boot p | S rule / fixed / random (p_rot) | Gap G | p AR1 / BB (worlds) | P rule / fixed | G_cl | p_cl AR1 / BB | p_boot_cl | Verdict |
|---|---:|---|---|---|---|---|---|---:|---|---|---:|---|---:|---|
| end-only (end month traded) (d = 20.0%) | 20.0% | 44 / 10 | 10 of 10 | 0.000977 / 0.000 | 44 / 0 of 44 | 5.68e-14 / 0.000 | +0.62 / +0.34 / +0.30 (0.000) | +0.298 | 0.000 / 0.000 (200) | 0.86 / 2.64 | +0.252 | 0.000 / 0.000 | 0.001 | Holds, timing beyond autocorrelation (not exposure only) |

**Verdict: Holds, timing beyond autocorrelation (not exposure only)** (at the claimed strength; handed back in the rebound; cheaper than holding less).

| Test | n (value != 0) | Above 0 | Sign p | Mean, log pts | Bootstrap p |
|---|---:|---:|---:|---:|---:|
| I, linked clusters | 10 | 10 | 0.000977 | +29.9 | 0.000 |
| I, single falls | 44 | 44 | 5.68e-14 | +32.9 | 0.000 |
| N = I + B, linked clusters | 10 | 8 | 0.0547 | +10.7 | 0.007 |
| N = I + B, single falls | 44 | 36 | 1.27e-05 | +15.5 | 0.000 |

| | Mean S per fall | Pooled premium P |
|---|---:|---:|
| `tsmom12` monthly | +0.623 | 0.86 |
| Fixed exposure (each segment's mean position; mean 74%) | +0.342 | 2.64 |
| Random dates (1,000 rotations, median, 5-95%) | +0.296 (+0.235 to +0.559) | 3.23 (1.46 to 4.69) |
| p: rotations at least as good | 0.000 | 0.000 |

Gap G = +0.298. Mean S over linked clusters (rule): +0.610. Calm drag (rule minus holding per calm year): -0.77 log points.

| Null | Median G (5-95%) | p: worlds with G >= observed | Worlds without a fall |
|---|---:|---:|---:|
| AR1 (each segment's mean, sd, lag-1 acf) | +0.091 (+0.031 to +0.151) | 0.000 | 0 |
| BB (each segment's returns, mean block 3 m) | +0.098 (+0.029 to +0.163) | 0.000 | 0 |
| Reference: iid Gaussian | +0.063 (-0.026 to +0.137) | 0.000 | 0 |

p_null (larger of AR1 and BB) = 0.000.

Cluster level: G_cl = +0.252 over 10 linked clusters (g_c above 0 in 9); cluster-resampling p_boot_cl = 0.001.

| Null | Median G_cl (5-95%) | p: worlds with G_cl >= observed |
|---|---:|---:|
| ar1 | +0.066 (-0.037 to +0.189) | 0.000 |
| bb | +0.074 (-0.043 to +0.188) | 0.000 |
| iid | +0.049 (-0.057 to +0.153) | 0.000 |

p_null_cl (larger of AR1 and BB) = 0.000.

| # | First peak | Last trough | Falls | Groups | Mean depth | Mean I | Mean S | Mean N |
|---:|---|---|---:|---|---:|---:|---:|---:|
| 1 | 1872-05 | 1879-09 | 5 | M.iron.coal.steel M.land.finance M.mines M.other M.plantations.oil | 41% | +45.1 | +0.73 | +21.4 |
| 2 | 1880-02 | 1885-07 | 3 | M.iron.coal.steel M.mines M.plantations.oil | 47% | +43.2 | +0.68 | +27.2 |
| 3 | 1888-01 | 1889-07 | 1 | M.mines | 36% | +7.1 | +0.16 | -16.0 |
| 4 | 1890-01 | 1893-11 | 3 | M.land.finance M.mines M.trusts | 32% | +25.0 | +0.61 | +4.3 |
| 5 | 1895-09 | 1897-04 | 2 | M.mines R.american | 35% | +27.9 | +0.59 | -0.7 |
| 6 | 1897-06 | 1913-11 | 11 | M.breweries M.electric M.mines M.plantations.oil M.tramways R.american R.british | 39% | +37.4 | +0.68 | +22.9 |
| 7 | 1916-10 | 1918-04 | 1 | R.american | 37% | +21.3 | +0.46 | +2.4 |
| 8 | 1918-11 | 1922-01 | 16 | B.insurance M.breweries M.electric M.gas.water M.iron.coal.steel M.land.finance M.mines M.other M.plantations.oil M.shipping.docks M.telegraphs M.trusts R.american R.british R.foreign | 37% | +28.6 | +0.56 | +13.3 |
| 9 | 1923-04 | 1924-09 | 1 | M.iron.coal.steel | 33% | +25.7 | +0.63 | +6.2 |
| 10 | 1924-11 | 1925-09 | 1 | M.iron.coal.steel | 32% | +38.2 | +1.00 | +25.6 |

