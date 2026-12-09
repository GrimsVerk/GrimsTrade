# p1-credit-bonds-1: crash insurance of monthly `tsmom12` on London-listed corporate and railway bonds 1869-1926

Card: `cards/p1-credit-bonds-1.md`. Written by `lib/p1creditbonds1.py`. Data: private dataset P1 (London-listed corporate and railway bonds 1869-1929; non-commercial research use, raw data never committed). Only derived statistics appear here. Country index = chained median of sterling corporate-bond monthly log total returns (price plus c/12) by the borrower's country, months with at least 3 securities, two-month gaps filled flat-then-whole (card); log points = 100 x natural log, rule minus holding. Cash earns 0 unless a row says otherwise.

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
