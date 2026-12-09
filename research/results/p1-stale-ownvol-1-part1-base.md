## Part 1: base-A4z (unfiltered), p1-stocks-1's primary at d = 25.0% (1000 worlds per null)

| Run | d | Falls / linked clusters | Clusters I > 0 (ties against) | Cluster sign p / boot p | Falls I > 0 / ties | Fall sign p / boot p | S rule / fixed / random (p_rot) | Gap G | p AR1 / BB (worlds) | P rule / fixed | G_cl | p_cl AR1 / BB | p_boot_cl | Verdict |
|---|---:|---|---|---|---|---|---|---:|---|---|---:|---|---:|---|
| base-A4z (unfiltered) (d = 25.0%) | 25.0% | 27 / 10 | 10 of 10 | 0.000977 / 0.000 | 27 / 0 of 27 | 7.45e-09 / 0.000 | +0.59 / +0.32 / +0.28 (0.026) | +0.280 | 0.010 / 0.017 (1000) | 1.06 / 3.82 | +0.224 | 0.093 / 0.105 | 0.002 | Holds only as lower exposure |

**Verdict: Holds only as lower exposure** (at the claimed strength; kept; cheaper than holding less).

| Test | n (value != 0) | Above 0 | Sign p | Mean, log pts | Bootstrap p |
|---|---:|---:|---:|---:|---:|
| I, linked clusters | 10 | 10 | 0.000977 | +25.5 | 0.000 |
| I, single falls | 27 | 27 | 7.45e-09 | +28.4 | 0.000 |
| N = I + B, linked clusters | 10 | 9 | 0.0107 | +9.7 | 0.005 |
| N = I + B, single falls | 27 | 22 | 0.000757 | +13.8 | 0.000 |

| | Mean S per fall | Pooled premium P |
|---|---:|---:|
| `tsmom12` monthly | +0.585 | 1.06 |
| Fixed exposure (each segment's mean position; mean 78%) | +0.321 | 3.82 |
| Random dates (1,000 rotations, median, 5-95%) | +0.275 (+0.196 to +0.548) | 4.81 (1.87 to 7.54) |
| p: rotations at least as good | 0.026 | 0.000 |

Gap G = +0.280. Mean S over linked clusters (rule): +0.557. Calm drag (rule minus holding per calm year): -0.60 log points.

| Null | Median G (5-95%) | p: worlds with G >= observed | Worlds without a fall |
|---|---:|---:|---:|
| AR1 (each segment's mean, sd, lag-1 acf) | +0.140 (+0.044 to +0.246) | 0.010 | 0 |
| BB (each segment's returns, mean block 3 m) | +0.135 (+0.025 to +0.249) | 0.017 | 0 |
| Reference: iid Gaussian | +0.092 (-0.057 to +0.226) | 0.010 | 0 |

p_null (larger of AR1 and BB) = 0.017.

Cluster level: G_cl = +0.224 over 10 linked clusters (g_c above 0 in 9); cluster-resampling p_boot_cl = 0.002.

| Null | Median G_cl (5-95%) | p: worlds with G_cl >= observed |
|---|---:|---:|
| ar1 | +0.133 (+0.006 to +0.247) | 0.093 |
| bb | +0.127 (-0.013 to +0.253) | 0.105 |
| iid | +0.086 (-0.078 to +0.239) | 0.073 |

p_null_cl (larger of AR1 and BB) = 0.105.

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

