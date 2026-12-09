# PRX1 results (policy-rate-xc-1), run 2026-12-09 04:12 UTC

Gate rows: 17445 market-months, 357 months, 57 markets, dose months 1996-01 .. 2025-09.
Rows per market: arg 352, aus 357, aut 357, bel 357, bra 357, can 357, che 357, chl 338, chn 351, col 357, cyp 207, cze 351, deu 357, dnk 357, esp 357, est 171, fin 315, fra 357, gbr 357, grc 343, hkg 319, hrv 259, hun 357, idn 237, ind 357, irl 315, isl 247, isr 357, ita 357, jpn 223, kor 311, kwt 274, ltu 123, lux 271, lva 129, mar 291, mex 317, mlt 203, mys 353, nld 357, nor 357, nzl 357, per 259, phl 357, pol 357, prt 357, rou 267, rus 312, sau 288, srb 182, svk 116, svn 219, swe 357, tha 299, tur 278, usa 357, zaf 357.
Markets with a policy rate but no gate row: none.
Dose on the gate rows: share of hiking months 0.196.

## Primary

| cell | b (% a month, hiking vs not) | DK t | rows | months |
|---|---:|---:|---:|---:|
| PRX1 primary (two-way FE, c12 c1 rv lvl, DK 12) | -0.345 | -2.07 | 17445 | 357 |

## Gate conditions

1. b < 0: -0.345 -> yes
2. DK t <= -2: -2.07 -> yes
3. rank of t among 41 (40 earlier-dose calendars s = 25..103 odd, most negative = 1): 2 -> yes
4. shared-phase joint null (1,000 draws, seed 1209): share of draws with t <= true 0.028; null 5% quantile -1.75, 95% |t| quantile 2.14 -> NO

**PRX1: FAIL**

Calendar t: median +0.14, 5% -1.54, 95% +2.12, min -3.28, max +3.88; rows per calendar 14269..16741.
Joint null t: median -0.02, SD 1.07, 5% -1.75, 95% +1.76; P(|t| >= 2) 0.067.

## Shown cells (never gating)

| cell | b | t | rows | months |
|---|---:|---:|---:|---:|
| 1 no controls | -0.331 | -1.71 | 17445 | 357 |
| 2 without lvl | -0.279 | -1.59 | 17445 | 357 |
| 3 country effects only (no month effects) | -0.731 | -2.00 | 17445 | 357 |
| 4 three-state dose (+1 / 0 / -1) | -0.113 | -1.10 | 17445 | 357 |
| 5 last change a cut (predicted b > 0) | +0.065 | +0.53 | 17524 | 357 |
| 6a developed | -0.653 | -2.17 | 7865 | 357 |
| 6b emerging | -0.277 | -1.92 | 9580 | 357 |
| 7 dose months 1986-1995 (seen) | +0.361 | +0.97 | 2417 | 120 |
| 8 without rows with rate > 20% | -0.217 | -1.31 | 16997 | 357 |
| 9 euro members other than deu dropped | -0.454 | -2.55 | 12275 | 357 |
| 11 DK lags 2 | -0.345 | -1.89 | 17445 | 357 |
| 11 DK lags 24 | -0.345 | -2.02 | 17445 | 357 |

Cell 10, each market alone (NW t, 12 lags, constant, no controls):

| market | b | t | rows |
|---|---:|---:|---:|
| arg | -1.961 | -1.77 | 352 |
| aus | -0.965 | -1.24 | 357 |
| aut | -0.877 | -1.02 | 357 |
| bel | -0.365 | -0.55 | 357 |
| bra | -1.084 | -0.87 | 357 |
| can | +0.231 | +0.43 | 357 |
| che | +0.642 | +1.26 | 357 |
| chl | -0.675 | -0.86 | 338 |
| chn | +2.214 | +0.90 | 351 |
| col | -0.749 | -0.77 | 357 |
| cyp | +2.552 | +1.00 | 207 |
| cze | +0.382 | +0.43 | 351 |
| deu | -0.318 | -0.38 | 357 |
| dnk | -0.941 | -0.83 | 357 |
| esp | -0.318 | -0.42 | 357 |
| est | -1.440 | -1.19 | 171 |
| fin | -1.287 | -1.20 | 315 |
| fra | -0.544 | -0.76 | 357 |
| gbr | -0.227 | -0.38 | 357 |
| grc | +1.178 | +1.05 | 343 |
| hkg | -0.409 | -0.56 | 319 |
| hrv | +0.642 | +0.54 | 259 |
| hun | -1.120 | -0.74 | 357 |
| idn | -2.836 | -1.59 | 237 |
| ind | -0.664 | -0.55 | 357 |
| irl | +0.740 | +0.92 | 315 |
| isl | -2.499 | -1.60 | 247 |
| isr | -2.168 | -2.38 | 357 |
| ita | -0.006 | -0.01 | 357 |
| jpn | +0.368 | +0.99 | 223 |
| kor | -1.342 | -1.44 | 311 |
| kwt | +0.280 | +0.27 | 274 |
| ltu | -0.489 | -0.60 | 123 |
| lux | -0.089 | -0.08 | 271 |
| lva | +0.287 | +0.31 | 129 |
| mar | -0.379 | -0.50 | 291 |
| mex | -0.251 | -0.24 | 317 |
| mlt | +0.039 | +0.08 | 203 |
| mys | -3.729 | -1.36 | 353 |
| nld | -0.197 | -0.29 | 357 |
| nor | -2.416 | -2.07 | 357 |
| nzl | -1.588 | -2.30 | 357 |
| per | +0.592 | +0.41 | 259 |
| phl | -1.416 | -0.99 | 357 |
| pol | -1.715 | -1.33 | 357 |
| prt | -0.793 | -0.92 | 357 |
| rou | -2.730 | -1.22 | 267 |
| rus | -5.779 | -2.52 | 312 |
| sau | +0.504 | +0.42 | 288 |
| srb | +2.143 | +2.26 | 182 |
| svk | -3.584 | -4.02 | 116 |
| svn | +1.115 | +0.99 | 219 |
| swe | -1.718 | -1.89 | 357 |
| tha | -1.162 | -1.34 | 299 |
| tur | +0.164 | +0.11 | 278 |
| usa | -0.143 | -0.31 | 357 |
| zaf | -0.884 | -0.91 | 357 |

b < 0 in 40 of 57 markets with variation.
