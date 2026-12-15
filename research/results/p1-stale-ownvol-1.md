# p1-stale-ownvol-1: stale-price check of the P1 equity index, then own-vol

Card: `cards/p1-stale-ownvol-1.md`. Written by `lib/p1staleownvol1.py`. Data: private dataset P1 (London equity sections; not named here, raw data never committed). Only derived statistics appear here. Indices as p1-stocks-1 (equal-weighted group means of monthly total returns, 5+ securities a month), A4 filled without the next month's price (A4z). Robust = only pairs whose start and end months are traded (high above low).

## Part 1, before scoring: smoothness (holding levels only; no rule position)

| Index | Segments | Segment lag-1 acf median (range) | Above noise line | Pooled index lag-1 acf | Pooled index vol a year | Group months with return exactly 0 |
|---|---:|---|---:|---:|---:|---:|
| robust (both ends traded) | 39 | +0.200 (-0.05 to +0.51) | 29 | +0.357 | 6.9% | 0.001 |
| base-A4z (unfiltered) | 39 | +0.231 (-0.06 to +0.56) | 30 | +0.412 | 5.4% | 0.001 |
| end-only (end month traded) | 39 | +0.245 (-0.09 to +0.57) | 31 | +0.410 | 6.9% | 0.001 |

| Group | acf base-A4z | acf robust | robust - base |
|---|---:|---:|---:|
| B.banks | +0.288 | +0.300 | +0.012 |
| B.insurance | +0.303 | +0.289 | -0.014 |
| M.breweries | +0.443 | +0.417 | -0.026 |
| M.electric | +0.325 | +0.309 | -0.015 |
| M.gas.water | +0.349 | +0.329 | -0.020 |
| M.iron.coal.steel | +0.346 | +0.314 | -0.032 |
| M.land.finance | +0.225 | +0.206 | -0.019 |
| M.mines | +0.162 | +0.126 | -0.036 |
| M.other | +0.453 | +0.371 | -0.082 |
| M.plantations.oil | +0.254 | +0.252 | -0.002 |
| M.shipping.docks | +0.234 | +0.234 | -0.000 |
| M.telegraphs | +0.104 | +0.083 | -0.021 |
| M.tramways | +0.095 | +0.094 | -0.001 |
| M.trusts | +0.152 | +0.097 | -0.055 |
| R.american | +0.056 | +0.047 | -0.009 |
| R.british | +0.233 | +0.288 | +0.055 |
| R.foreign | +0.290 | +0.215 | -0.075 |
| R.indian | +0.290 | +0.377 | +0.087 |
| R.mixed | +0.205 | +0.194 | -0.011 |

Delta (median over 19 groups of robust - base acf) = **-0.015**; groups with lower acf 16 of 19, one-sided sign p 0.002. Card: moves down if Delta <= -0.05 and p < 0.05: **does not move**.

Smoothness line (card): robust median segment acf +0.200 against the line +0.15: **NOT met, part 2 stops**.

Robust index fall counts on the ladder (card rule: the largest d with at least 10 linked clusters):

| Fall d | Falls | Linked clusters | Groups with a fall | One-month falls |
|---:|---:|---:|---:|---:|
| 25.0% | 30 | 9 | 14 | 0 |
| 20.0% **(chosen)** | 44 | 13 | 16 | 0 |
| 15.0% | 81 | 18 | 17 | 1 |
| 10.0% | 147 | 22 | 18 | 4 |
| 7.5% | 205 | 25 | 18 | 8 |
| 5.0% | 325 | 31 | 18 | 20 |

Part 2 power (card formula; part 1 index returns only, no own-vol return): M 19 groups with a 48-month segment, mean scored years 40.1, mean pairwise return correlation c +0.336; expected SE 0.026; power at D +0.022 0.21, at +0.06 0.73.
