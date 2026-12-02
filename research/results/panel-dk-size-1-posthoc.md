# panel-dk-size-1: post hoc diagnostics (after the card's run), 2026-12-02 22:41 UTC

## Is S slower or more coherent than the real dose?

200 draws each (seed 1). Low-frequency share: periodogram power at periods >= 10 years. First-eigen share: largest eigenvalue / trace of the cross-market correlation matrix over the last 25 years (quarterly) or 25 years (W57) of periods where >= 80% of markets are defined. Independent IAAFT: the gates' own surrogate family (one market at a time), demeaned by period. Mean [5%, 95%].

| Gate | real low-freq | S | indep IAAFT | real first-eigen (markets) | S | indep IAAFT |
|---|---:|---|---|---:|---|---|
| W53 | 0.845 | 0.739 [0.654, 0.809] | 0.832 [0.822, 0.842] | 0.452 (19) | 0.343 [0.255, 0.434] | 0.327 [0.265, 0.394] |
| W54 | 0.669 | 0.577 [0.450, 0.690] | 0.657 [0.645, 0.670] | 0.297 (18) | 0.273 [0.221, 0.330] | 0.268 [0.226, 0.316] |
| W55 | 0.658 | 0.576 [0.480, 0.655] | 0.645 [0.621, 0.667] | 0.287 (17) | 0.316 [0.239, 0.385] | 0.311 [0.260, 0.376] |
| W56 | 0.839 | 0.763 [0.732, 0.793] | 0.830 [0.820, 0.840] | 0.396 (16) | 0.305 [0.266, 0.352] | 0.341 [0.279, 0.413] |
| W57 | 0.480 | 0.434 [0.364, 0.503] | 0.466 [0.445, 0.484] | 0.286 (17) | 0.270 [0.228, 0.323] | 0.248 [0.206, 0.299] |
| W59 | 0.181 | 0.175 [0.165, 0.185] | 0.180 [0.172, 0.186] | 0.158 (17) | 0.162 [0.140, 0.188] | 0.154 [0.133, 0.175] |

## Which outcome makes the t oversized? S and SI doses against synthetic outcomes

200 draws per dose family (seed 11), the same draws for every outcome; P(abs t >= 2) (SD of t). AR(1) outcomes on the quarter grid, independent across markets, or with a common AR(1) carrying half the variance (random loadings).

| Gate | dose | iid y | AR(1) 0.75 | AR(1) 0.95 | AR(1) 0.95, common 0.5 | real y |
|---|---|---|---|---|---|---|
| W53 | S | 5.0 (1.03) | 19.5 (1.51) | 31.0 (1.92) | 24.5 (1.76) | 36.5 (1.99) |
| W53 | SI | 6.5 (1.01) | 15.0 (1.40) | 29.5 (1.98) | 29.5 (2.01) | 7.5 (1.14) |
| W59 | S | 5.5 (1.04) | 11.5 (1.22) | 13.0 (1.30) | 10.0 (1.25) | 19.5 (1.52) |
| W59 | SI | 4.0 (1.01) | 8.5 (1.08) | 11.5 (1.26) | 13.5 (1.32) | 12.5 (1.30) |

## Does S keep the real lagged cross-market correlations? (reviewer's check)

100 draws per dose family (seed 21). For each ordered market pair, corr(D_a(t), D_b(t - lag)) on the real dose and its mean over the null draws; the table shows the correlation across pairs of the real values with the null means (1 = the null keeps each pair's lagged correlation; 0 = it keeps none), and the mean abs real pair correlation.

| Gate | lag (quarters) | pairs | mean abs real corr | S: corr(real, null mean) | SI: corr(real, null mean) |
|---|---:|---:|---:|---:|---:|
| W53 | 0 | 210 | 0.37 | +0.97 | +0.18 |
| W53 | 4 | 420 | 0.37 | +0.96 | +0.13 |
| W53 | 12 | 420 | 0.38 | +0.93 | -0.01 |
| W56 | 0 | 153 | 0.28 | +1.00 | -0.06 |
| W56 | 4 | 306 | 0.29 | +1.00 | -0.06 |
| W56 | 12 | 306 | 0.30 | +0.97 | -0.02 |
| W59 | 0 | 153 | 0.12 | +1.00 | +0.27 |
| W59 | 4 | 306 | 0.11 | +0.99 | +0.04 |
| W59 | 12 | 306 | 0.12 | +0.97 | +0.03 |
