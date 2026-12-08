# PX1 results (partisan-xc-1), run 2026-12-08 22:07 UTC

Primary rows: 9225 country-months, 564 months, 18 countries, dose months 1976-01 .. 2022-12.
Rows per country: AUS 564, AUT 414, BEL 564, CAN 541, CHE 564, DEU 564, DNK 397, ESP 546, FIN 409, FRA 564, GBR 564, IRL 373, ITA 496, JPN 564, NLD 564, NOR 564, NZL 409, SWE 564.
Participation ratio of the two-way-demeaned 12-month outcome (balanced months): 7.77 of 18.
Dose on the rows: mean 0.375, SD 0.406, share of rows with L > 0.5 0.364.

## Primary

| cell | b (% a month per unit L) | b x 12 (% a year) | DK t | rows | months |
|---|---:|---:|---:|---:|---:|
| PX1 primary (two-way FE, r12 r1 dp, DK 12) | +0.057 | +0.69 | +0.52 | 9225 | 564 |

## Gate conditions

1. b > 0: +0.057 -> yes
2. DK t >= 2: +0.52 -> NO
3. rank of t among 41 (40 earlier-dose calendars s = 25..103 odd, most positive = 1): 14 -> NO
4. shared-phase joint null (1,000 draws, seed 2612): share of draws with t >= true 0.301; null 95% quantile +1.86, 95% |t| quantile 2.34 -> NO

**PX1: FAIL**

Calendar t: median -1.18, min -2.23, max +1.44; rows per calendar 9097..9140.
Joint null t: median -0.06, SD 1.19, 5% -2.03; P(|t| >= 2) 0.097.

## Shown cells (never gating)

| cell | b (% a month per unit dose) | b x 12 | t | rows | months |
|---|---:|---:|---:|---:|---:|
| 1 no controls | +0.055 | +0.66 | +0.51 | 9225 | 564 |
| 2 local-currency returns | +0.040 | +0.48 | +0.38 | 9225 | 564 |
| 3 continuous position (10 - lr) / 10 | +0.257 | +3.08 | +0.94 | 9225 | 564 |
| 4 prime minister's party left (1/0) | +0.024 | +0.29 | +0.22 | 8560 | 564 |
| 5 k = 1 (DK 1) | +0.131 | +1.58 | +1.05 | 9225 | 564 |
| 5 k = 6 (DK 6) | +0.086 | +1.03 | +0.75 | 9225 | 564 |
| 5 k = 24 (DK 24) | -0.025 | -0.31 | -0.27 | 9225 | 564 |
| 6a dose months 1976-1999 | +0.326 | +3.91 | +1.81 | 4316 | 288 |
| 6b dose months 2000-2022 | -0.127 | -1.52 | -1.20 | 4909 | 276 |
| 8 month effects only | +0.116 | +1.39 | +1.30 | 9225 | 564 |
| 9 dose months from 1983-01 | +0.041 | +0.49 | +0.39 | 8174 | 480 |
| 10 without 2008-2009 | +0.051 | +0.61 | +0.44 | 8793 | 540 |

Cell 7, each country alone (NW t, 12 lags, constant, no controls):

| country | b | t | rows |
|---|---:|---:|---:|
| AUS | +0.290 | +0.77 | 564 |
| AUT | -2.702 | -2.30 | 414 |
| BEL | -1.212 | -1.08 | 564 |
| CAN | no variation | | 541 |
| CHE | -1.076 | -0.35 | 564 |
| DEU | -0.874 | -1.57 | 564 |
| DNK | +0.380 | +0.80 | 397 |
| ESP | +0.493 | +0.96 | 546 |
| FIN | +0.937 | +0.64 | 409 |
| FRA | +0.415 | +0.86 | 564 |
| GBR | -0.205 | -0.45 | 564 |
| IRL | +2.174 | +1.45 | 373 |
| ITA | -0.932 | -1.12 | 496 |
| JPN | -4.307 | -2.33 | 564 |
| NLD | -0.981 | -1.35 | 564 |
| NOR | -0.298 | -0.53 | 564 |
| NZL | -0.645 | -1.21 | 409 |
| SWE | +0.191 | +0.38 | 564 |

b > 0 in 7 of 17 countries with variation.
