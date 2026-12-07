# tally-1: results, 2026-12-07 14:48 UTC

Card `research/cards/tally-1.md`. Rates in % of 1,000 PS draws per design (panel-power-1's planted lag-0 slope, partial R^2 r). Rule (d) = the full adopted panel rule with each design's own shifted rank need. F(r) = P(all eight fail given a common r).

## Power per design, rule (d) (and own rule)

| Design | cluster | n draws | r 0% | r 0.25% | r 0.5% | r 1% | r 2% | r 4% | own rule at r 0 / 1% | leak-free n | leak-free (d) at 1% |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|
| W38 | J | 1000 | 3.2 | 9.8 | 15.3 | 23.7 | 38.6 | 66.4 | (b) 7.1 / 37.6 | 964 | 23.4 |
| W39 | J | 1000 | 2.7 | 17.2 | 32.4 | 54.5 | 85.8 | 98.9 | (b) 3.4 / 60.6 | 918 | 54.1 |
| W53 | P | 1000 | 3.6 | 15.1 | 22.7 | 35.8 | 58.3 | 87.1 | (c) 10.8 / 52.9 | 549 | 30.1 |
| W54 | P | 1000 | 1.5 | 14.2 | 23.0 | 39.1 | 63.7 | 89.6 | (c) 3.3 / 53.1 | 584 | 39.2 |
| W55 | P | 1000 | 1.6 | 14.4 | 23.8 | 43.2 | 69.9 | 91.3 | (c) 4.5 / 55.6 | 681 | 42.6 |
| W56 | P | 1000 | 3.1 | 11.9 | 18.1 | 31.5 | 51.4 | 83.0 | (c) 9.3 / 56.4 | 637 | 28.4 |
| W57 | P | 1000 | 1.7 | 13.5 | 24.1 | 44.7 | 71.2 | 90.4 | (c) 1.8 / 48.5 | 814 | 46.9 |
| W59 | P | 1000 | 2.7 | 17.6 | 31.1 | 53.8 | 81.3 | 98.5 | (c) 5.5 / 67.4 | 989 | 53.7 |

## F(r): probability of the observed run

| Reading | r 0% | r 0.5% | r 1% | r 2% | LR at 0.5 / 1 / 2% (vs r 0) | r90 | r95 |
|---|---:|---:|---:|---:|---|---:|---:|
| 1 main, independent: all fail (d) | 0.8156 | 0.1112 | 0.0135 | 0.0001 | 0.136 / 0.017 / 0.000 | 0.53% | 0.69% |
| 2 cluster bound (P, J) | 0.9332 | 0.4658 | 0.2102 | 0.0266 | 0.499 / 0.225 / 0.028 | 1.45% | 1.77% |
| 3 no assumption (min) | 0.9640 | 0.6760 | 0.4550 | 0.1420 | 0.701 / 0.472 / 0.147 | 2.57% | 3.34% |
| S1 own rules: at most 1 pass (W53 passed) | 0.9290 | 0.1614 | 0.0193 | 0.0001 | 0.174 / 0.021 / 0.000 | 0.62% | 0.79% |
| S2 rule (d), W73 as a pass: at most 1 pass in G | 0.9842 | 0.3954 | 0.0931 | 0.0022 | 0.402 / 0.095 / 0.002 | 0.98% | 1.20% |
| S4 leak-free draws, independent | 0.8564 | 0.1300 | 0.0151 | 0.0001 | 0.152 / 0.018 / 0.000 | 0.56% | 0.72% |
| S4 leak-free draws, cluster bound | 0.9414 | 0.4718 | 0.2124 | 0.0269 | 0.501 / 0.226 / 0.029 | 1.45% | 1.78% |

## S3: Monte Carlo error (2,000 bootstrap resamples of the draws; 5 / 50 / 95%)

| Reading | r90 | r95 |
|---|---|---|
| main, independent | 0.51% / 0.53% / 0.55% | 0.67% / 0.69% / 0.71% |
| cluster bound | 1.40% / 1.44% / 1.49% | 1.73% / 1.77% / 1.82% |
| S1 own rules (at most 1) | 0.60% / 0.62% / 0.64% | 0.77% / 0.79% / 0.81% |

## Reading 5: how many of the eight could carry r (rest null), independent

| r | largest m with P(all fail) >= 10% | >= 5% | the m lowest-power designs |
|---|---:|---:|---|
| 1% | 5 | 6 | W38, W56, W53, W54, W55, W57 |
| 2% | 3 | 3 | W38, W56, W53 |

## Reading 4: real dose correlation within cluster P (quarterly; W57 annual, left out)

| | W53 | W54 | W55 | W56 | W59 |
|---|---:|---:|---:|---:|---:|
| W53 | 1 | +0.41 (3,449) | +0.11 (2,526) | +0.41 (2,510) | +0.03 (2,828) |
| W54 | +0.41 (3,449) | 1 | +0.14 (2,465) | +0.16 (2,480) | -0.02 (2,786) |
| W55 | +0.11 (2,526) | +0.14 (2,465) | 1 | +0.67 (2,082) | +0.14 (2,291) |
| W56 | +0.41 (2,510) | +0.16 (2,480) | +0.67 (2,082) | 1 | +0.03 (2,787) |
| W59 | +0.03 (2,828) | -0.02 (2,786) | +0.14 (2,291) | +0.03 (2,787) | 1 |

Effective number of independent doses (sum lambda)^2 / sum lambda^2: **3.72** of 5.
