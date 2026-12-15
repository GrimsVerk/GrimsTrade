## Part 1: base-A4z (unfiltered), p1-stocks-1's primary at d = 20.0% (post hoc, fixed rung, description only) (200 worlds per null)

| Run | d | Falls / linked clusters | Clusters I > 0 (ties against) | Cluster sign p / boot p | Falls I > 0 / ties | Fall sign p / boot p | S rule / fixed / random (p_rot) | Gap G | p AR1 / BB (worlds) | P rule / fixed | G_cl | p_cl AR1 / BB | p_boot_cl | Verdict |
|---|---:|---|---|---|---|---|---|---:|---|---|---:|---|---:|---|
| base-A4z (unfiltered) (d = 20.0%) (post hoc, fixed rung, description only) | 20.0% | 34 / 9 | 9 of 9 | 0.00195 / 0.000 | 34 / 0 of 34 | 5.82e-11 / 0.000 | +0.59 / +0.32 / +0.29 (0.000) | +0.278 | 0.000 / 0.000 (200) | 1.05 / 3.44 | +0.225 | 0.010 / 0.035 | 0.002 | Holds, timing beyond autocorrelation (not exposure only) |

**Verdict: Holds, timing beyond autocorrelation (not exposure only)** (at the claimed strength; kept; cheaper than holding less).

| Test | n (value != 0) | Above 0 | Sign p | Mean, log pts | Bootstrap p |
|---|---:|---:|---:|---:|---:|
| I, linked clusters | 9 | 9 | 0.00195 | +24.4 | 0.000 |
| I, single falls | 34 | 34 | 5.82e-11 | +26.1 | 0.000 |
| N = I + B, linked clusters | 9 | 8 | 0.0195 | +8.3 | 0.019 |
| N = I + B, single falls | 34 | 26 | 0.00147 | +11.2 | 0.000 |

| | Mean S per fall | Pooled premium P |
|---|---:|---:|
| `tsmom12` monthly | +0.587 | 1.05 |
| Fixed exposure (each segment's mean position; mean 78%) | +0.324 | 3.44 |
| Random dates (1,000 rotations, median, 5-95%) | +0.290 (+0.210 to +0.493) | 4.26 (1.82 to 6.67) |
| p: rotations at least as good | 0.000 | 0.000 |

Gap G = +0.278. Mean S over linked clusters (rule): +0.561. Calm drag (rule minus holding per calm year): -0.63 log points.

| Null | Median G (5-95%) | p: worlds with G >= observed | Worlds without a fall |
|---|---:|---:|---:|
| AR1 (each segment's mean, sd, lag-1 acf) | +0.105 (+0.029 to +0.180) | 0.000 | 0 |
| BB (each segment's returns, mean block 3 m) | +0.101 (+0.009 to +0.179) | 0.000 | 0 |
| Reference: iid Gaussian | +0.074 (-0.036 to +0.162) | 0.000 | 0 |

p_null (larger of AR1 and BB) = 0.000.

Cluster level: G_cl = +0.225 over 9 linked clusters (g_c above 0 in 8); cluster-resampling p_boot_cl = 0.002.

| Null | Median G_cl (5-95%) | p: worlds with G_cl >= observed |
|---|---:|---:|
| ar1 | +0.097 (-0.016 to +0.193) | 0.010 |
| bb | +0.072 (-0.052 to +0.205) | 0.035 |
| iid | +0.054 (-0.061 to +0.159) | 0.005 |

p_null_cl (larger of AR1 and BB) = 0.035.

| # | First peak | Last trough | Falls | Groups | Mean depth | Mean I | Mean S | Mean N |
|---:|---|---|---:|---|---:|---:|---:|---:|
| 1 | 1872-05 | 1879-09 | 4 | M.iron.coal.steel M.land.finance M.mines M.plantations.oil | 41% | +41.6 | +0.73 | +16.9 |
| 2 | 1880-02 | 1885-07 | 3 | M.iron.coal.steel M.mines M.plantations.oil | 43% | +43.9 | +0.77 | +31.7 |
| 3 | 1888-01 | 1889-07 | 1 | M.mines | 34% | +6.2 | +0.15 | -14.7 |
| 4 | 1890-01 | 1893-11 | 3 | M.land.finance M.mines M.trusts | 24% | +15.3 | +0.56 | +3.6 |
| 5 | 1895-09 | 1897-04 | 2 | M.mines R.american | 31% | +25.5 | +0.64 | +0.7 |
| 6 | 1897-06 | 1910-08 | 8 | M.breweries M.electric M.mines M.plantations.oil M.tramways R.american | 31% | +23.5 | +0.60 | +9.1 |
| 7 | 1916-10 | 1918-04 | 1 | R.american | 32% | +18.0 | +0.46 | +1.0 |
| 8 | 1918-12 | 1922-01 | 11 | B.insurance M.iron.coal.steel M.land.finance M.mines M.other M.plantations.oil M.shipping.docks R.american R.british R.foreign | 34% | +23.4 | +0.52 | +12.1 |
| 9 | 1923-04 | 1925-09 | 1 | M.iron.coal.steel | 30% | +21.8 | +0.61 | +14.5 |

