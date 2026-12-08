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
