# tally-10-joint: checks (before any reading)

## Check R: regenerated surrogate doses give the stored t at r 0 (max abs gap)

| Gate | draws | gap | passes (< 1e-8) |
|---|---:|---:|---|
| W53 | 1000 | 1.8e-15 | yes |
| W54 | 1000 | 2.2e-15 | yes |
| W55 | 1000 | 2.2e-15 | yes |
| W56 | 1000 | 2.7e-15 | yes |
| W59 | 1000 | 2.2e-15 | yes |
| W115 | 1000 | 0.0e+00 | yes |
| W121 | 1000 | 6.7e-15 | yes |
| R111 | 1000 | 0.0e+00 | yes |
| R117 | 1000 | 0.0e+00 | yes |
| R106 | 1000 | 1.8e-15 | yes |
| W39 | 1000 | 3.1e-15 | yes |
| R106b | 1000 | 8.9e-16 | yes |
| W64 | 1000 | 0.0e+00 | yes |
| W125 | 1000 | 4.0e-15 | yes |
| R53 | 1000 | 0.0e+00 | yes |

## Check K and A: dose correlation per edge (ISO3 cells), real target and matched

| Edge | cells | real rho (target) | record rho (tally-9 cells) | matched mean | 5-95% | share within 0.10 | random pairs mean (sd) | A | spread kept: mean | t corr at r 0 (main) |
|---|---:|---:|---:|---:|---|---:|---|---|---:|---:|
| W53~W115 | 244 | +0.294 | +0.294 | +0.280 | +0.22 to +0.32 | 0.98 | -0.000 (0.173) | yes | +0.240 | -0.022 |
| W54~W115 | 244 | +0.317 | +0.317 | +0.305 | +0.24 to +0.35 | 0.98 | +0.002 (0.181) | yes | +0.252 | -0.043 |
| W56~W115 | 232 | +0.201 | +0.201 | +0.204 | +0.16 to +0.25 | 0.99 | -0.006 (0.179) | yes | +0.200 | +0.121 |
| W115~R111 | 101 | +0.448 | +0.448 | +0.434 | +0.38 to +0.46 | 0.99 | -0.005 (0.187) | yes | +0.385 | -0.357 |
| W56~W121 | 2406 | +0.030 | +0.219 | +0.030 | +0.03 to +0.03 | 1.00 | -0.000 (0.060) | yes | +0.033 | +0.003 |
| R117~R106 | 35 | +0.233 | +0.233 | +0.233 | +0.23 to +0.23 | 1.00 | +0.008 (0.210) | yes | +0.244 | -0.000 |
| R111~R117 | 272 | -0.436 | -0.436 | -0.400 | -0.45 to -0.31 | 0.89 | +0.000 (0.176) | yes | -0.355 | +0.184 |
| R106~W39 | 1839 | +0.305 | +0.305 | +0.186 | +0.15 to +0.22 | 0.20 | -0.002 (0.070) | NO | +0.185 | +0.370 |
| R106~W64 | 878 | -0.278 | -0.278 | -0.135 | -0.17 to -0.10 | 0.03 | +0.000 (0.047) | NO | -0.135 | -0.020 |
| R106~R106b | 408 | +0.381 | +0.381 | +0.206 | +0.14 to +0.27 | 0.02 | -0.001 (0.077) | NO | +0.206 | +0.266 |
| W125~R53 | 1092 | +0.230 | +0.230 | +0.168 | +0.12 to +0.22 | 0.88 | +0.002 (0.060) | NO | +0.163 | +0.246 |

## Check M: marginal fail curve from the tuples against the stored curve (max abs gap)

F5 6.0e-15, W115 2.0e-15, W121 5.7e-15, R111 5.3e-15, R117 1.8e-15, R106 2.9e-15, W39 3.2e-15, R106b 2.2e-15, W64 1.8e-15, W125 4.6e-15, R53 2.3e-15

## Found at the check (post hoc): monthly gates against the five on every common market

tally-9's check E keyed the five's markets by ISO2 (only US and JP mapped to ISO3), so a monthly gate met the five on US / Japan cells only.

| Pair | rho (all markets) | cells | combination | tally-9 rho | cells | tally-9 combination |
|---|---:|---:|---|---:|---:|---|
| R111~W53 | +0.052 | 1041 | independent | +0.049 | 134 | independent |
| R111~W54 | +0.061 | 1041 | independent | +0.071 | 134 | independent |
| R111~W55 | +0.125 | 946 | independent | +0.189 | 134 | independent |
| R111~W56 | +0.072 | 977 | independent | +0.058 | 128 | independent |
| R111~W59 | +0.031 | 979 | independent | +0.104 | 128 | independent |
| R117~W53 | +nan | 0 | independent | +nan | 0 | independent |
| R117~W54 | +nan | 0 | independent | +nan | 0 | independent |
| R117~W55 | +nan | 0 | independent | +nan | 0 | independent |
| R117~W56 | +nan | 0 | independent | +nan | 0 | independent |
| R117~W59 | +nan | 0 | independent | +nan | 0 | independent |
| W121~W53 | -0.107 | 2740 | independent | +0.018 | 217 | independent |
| W121~W54 | +0.018 | 2673 | independent | +0.140 | 217 | independent |
| W121~W55 | +0.070 | 2173 | independent | +0.037 | 248 | independent |
| W121~W56 | +0.030 | 2406 | independent | +0.219 | 143 | bound |
| W121~W59 | +0.008 | 3000 | independent | -0.042 | 178 | independent |
