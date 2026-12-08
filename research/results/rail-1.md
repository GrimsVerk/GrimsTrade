# rail-1: crash insurance and own-vol on US railroad stocks 1857-1870

Card: `cards/rail-1.md`. Written by `lib/rail1.py run`. publisher D US railroad stock price index, raw (P15 a) (Macaulay 1938), price index, no dividends, cash at 0. Log points = 100 x natural log, rule minus holding unless said otherwise.

## Before scoring (card): sampling and autocorrelation

US railroad stock price index, raw (P15 a): 168 levels 1857-01 to 1870-12, 1 run(s) of consecutive months.

| Series | Months | Missing inside | Lag-1 acf (pairs) | Noise line | Lag-2 acf | Zero-change months | Mean, sd of log returns | Stale-suspect |
|---|---:|---:|---:|---:|---:|---:|---|---|
| Macaulay railroads (value-weighted, time-averaged) | 168 | 0 | +0.240 (166) | 0.128 | -0.063 | 0.6% | +0.0037, 0.0412 | yes |

Monthly log returns, demeaned; noise line 1.645/sqrt(pairs); stale-suspect: lag-1 acf above the noise line or more than 20% zero-change months (insure-1709-1's rule).

## Test 1: insurance, 25% falls (primary)

| # | Peak | Trough | Months | Depth | Holding, log pts | Rule, log pts | I | S | B (12 m) | N | Source at peak |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 1 | 1864-04 | 1865-04 | 12 | 26% | -30 | -16 | +14 | +0.46 | -3 | +11 | Macaulay railroads |

Unfinished fall at the end (peak): none.

| Test | Falls with value != 0 (n) | Above 0 (k) | Sign-test p | Mean, log pts | Bootstrap p |
|---|---:|---:|---:|---:|---:|
| I (insurance) | 1 | 1 | 0.5 | +13.6 | 0.000 |
| N = I + B | 1 | 1 | 0.5 | +10.8 | 0.000 |

| | Mean S (share avoided) | Pooled premium P |
|---|---:|---:|
| `tsmom12` monthly | +0.46 | 0.59 |
| Fixed exposure (x = 68%) | +0.33 | 3.80 |
| Random dates (1,000 rotations, median, 5-95%) | +0.15 (-0.00 to +0.88) | +4.43 (+0.73 to +41.49) |
| p: rotations at least as good | 0.295 | 0.033 |

Timing gap G = rule S minus mean rotation S: +0.171. Calm drag (rule minus holding per calm year): -0.48 log points. Premium from insure1's decomposition: 0.59.

| Null (1,000 worlds) | Median gap G (5-95%) | p: worlds with G >= observed | Worlds without a fall |
|---|---:|---:|---:|
| AR1: Gaussian AR(1), each source period's own mean, sd, lag-1 acf | +0.175 (-0.187 to +0.539) | 0.509 | 155 |
| BB: stationary block bootstrap of each period's returns, mean block 3 m | +0.204 (-0.239 to +0.619) | 0.560 | 237 |
| Reference: iid Gaussian (phi 0), the event definition alone | +0.162 (-0.361 to +0.523) | 0.493 | 351 |

Observed G +0.171; p_AR (larger of AR1 and BB) = 0.560.

**Verdict by the card: Too few falls** (at the claimed strength; handed back in the rebound; cheaper than holding less). Lost less in 1 of 1 falls (ties against).

Pooled pre-1871 monthly count (description): insure-1709-1's UK shares 7 of 7 plus these 1 of 1: 8 of 8, one-sided sign p 0.0039.

## Checks (description)

| Run | Falls | I > 0 (ties against) | Sign p / boot p | N > 0 | S rule / fixed / random (p_rot) | Gap G | P rule / fixed | Calm drag a year |
|---|---:|---|---|---|---|---:|---|---:|
| railroads, 25% | 1 | 1 of 1 | 0.5 / 0.000 | 1 of 1 | +0.46 / +0.33 / +0.15 (0.295) | +0.171 | 0.59 / 3.80 | -0.48 |
| railroads, 20% fall / 20% rise | 2 | 2 of 2 | 0.25 / 0.000 | 1 of 2 | +0.38 / +0.33 / +0.27 (0.385) | +0.095 | 0.74 / 2.48 | -0.53 |
| railroads, signal one month older | 1 | 1 of 1 | 0.5 / 0.000 | 1 of 1 | +0.38 / +0.33 / +0.19 (0.389) | +0.075 | 2.23 / 3.52 | -1.90 |

### Episodes: railroads, 20% fall / 20% rise

| # | Peak | Trough | Months | Depth | Holding, log pts | Rule, log pts | I | S | B (12 m) | N | Source at peak |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 1 | 1860-09 | 1861-05 | 8 | 23% | -26 | -18 | +8 | +0.30 | -8 | -0 | Macaulay railroads |
| 2 | 1864-04 | 1865-04 | 12 | 26% | -30 | -16 | +14 | +0.46 | -3 | +11 | Macaulay railroads |

Unfinished fall at the end (peak): none.

### Episodes: railroads, signal one month older

| # | Peak | Trough | Months | Depth | Holding, log pts | Rule, log pts | I | S | B (12 m) | N | Source at peak |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 1 | 1864-04 | 1865-04 | 12 | 26% | -30 | -18 | +11 | +0.38 | -4 | +7 | Macaulay railroads |

Unfinished fall at the end (peak): none.

Halves by peak year (counts only): 1858-1862 0 of 0, 1863-1870 1 of 1.

## Test 2: own-vol against `tsmom12`

| Market (P5 build) | Years | `tsmom12` Sharpe | own-vol Sharpe | `tsmom12` vol / maxDD | own-vol vol / maxDD | Mean share (held) |
|---|---:|---:|---:|---|---|---:|
| US-RR | 12.8 | +0.557 | +0.552 | 10.8% / 22.9% | 8.0% / 16.3% | 0.79 (0.82) |
| US | 55.3 | +0.412 | +0.329 | 7.7% / 29.3% | 4.2% / 21.4% | 0.59 (0.55) |
| GB | 50.8 | +0.394 | +0.442 | 4.3% / 31.0% | 3.2% / 22.4% | 0.76 (0.73) |
| DE | 42.8 | +0.541 | +0.533 | 7.2% / 23.9% | 5.6% / 21.0% | 0.86 (0.85) |
| FR | 21.8 | +0.355 | +0.370 | 10.0% / 32.1% | 6.8% / 23.5% | 0.64 (0.64) |

| Set | D | SE | z | Upper (D + 1.645 SE) | d > 0 | Per market d | Reading |
|---|---:|---:|---:|---:|---:|---|---|
| P4 (ownvol-indep-1, recomputed) | -0.007 | 0.021 | -0.34 | +0.028 | 2/4 | US -0.083, GB +0.048, DE -0.009, FR +0.015 | not confirmed, not contradicted (too little power to tell); upper bound below #110's +0.06 |
| P4+ (US extended by the railroads, DECIDING) | -0.002 | 0.019 | -0.11 | +0.029 | 2/4 | US -0.063, GB +0.048, DE -0.009, FR +0.015 | not confirmed, not contradicted (too little power to tell); upper bound below #110's +0.06 |
| railroads alone | -0.004 | 0.044 | -0.10 | +0.068 | 0/1 | US -0.004 | not confirmed, not contradicted (too little power to tell); +0.06 not excluded |
| P5 (railroads as a fifth market) | -0.007 | 0.019 | -0.35 | +0.024 | 2/5 | US-RR -0.004, US -0.083, GB +0.048, DE -0.009, FR +0.015 | not confirmed, not contradicted (too little power to tell); upper bound below #110's +0.06 |

P4+ combined with pooled-1's 41 (inverse variance, not deciding): D +0.012, SE 0.012, z +0.97.

