# dk-smallt-1: post hoc diagnostic (after the card's run, not carded), 2026-12-03 03:55 UTC

Effective periods = 1 / sum_t h_t^2, h_t = period t's share of sum x~^2 (the dose after controls and dummies); a few heavy periods make the DK variance rest on few scores, the usual small-cluster problem. Medians over the 2,000 draws (10% / 90% in brackets).

| Design | T | real dose: eff. periods / top share | S: eff. periods | S: top share | I: eff. periods | I: top share |
|---|---:|---|---|---|---|---|
| W38 | 30 | 16.3 / 0.15 | 18.0 (14.8 / 21.0) | 0.12 (0.09 / 0.16) | 25.7 (24.3 / 26.8) | 0.07 (0.06 / 0.08) |
| W39 | 88 | 51.3 / 0.06 | 61.6 (53.6 / 67.8) | 0.04 (0.03 / 0.05) | 76.7 (74.6 / 78.5) | 0.02 (0.02 / 0.03) |
| W53 | 187 | 104.7 / 0.02 | 118.1 (105.2 / 131.5) | 0.02 (0.02 / 0.02) | 155.0 (152.1 / 157.9) | 0.01 (0.01 / 0.01) |

## FBe: fixed-b with b = (L + 1) / effective periods of each draw's own dose

Post hoc variant (not carded): the critical value of FB with T replaced by the draw's effective periods (the dose's leverage spread, above; needs no outcome). Size and power (%) on the card's draws; FB and SA from the card's run beside it.

| Design | cell | FBe size | FB size | FBe power | FB power | SA | median FBe cv |
|---|---|---:|---:|---:|---:|---:|---:|
| W38 | S-O1 | 5.1 | 7.3 | 74.5 | 80.2 | 74.6 | 2.464 |
| W38 | S-O2 | 6.3 | 8.6 | 77.3 | 81.8 | 74.4 | 2.464 |
| W38 | S-O0 | 8.7 | 12.9 | 83.5 | 87.3 | 76.4 | 2.464 |
| W38 | I-O1 | 5.1 | 5.8 | 74.9 | 75.9 | 74.0 | 2.296 |
| W38 | I-O2 | 6.6 | 7.0 | 77.1 | 78.8 | 72.0 | 2.296 |
| W38 | I-O0 | 6.2 | 6.7 | 76.4 | 77.5 | 73.3 | 2.296 |
| W38 | real dose | eff. periods 16.3 -> FBe cv 2.526 | | | | | |
| W39 | S-O1 | 4.9 | 5.6 | 78.5 | 79.5 | 78.5 | 2.091 |
| W39 | S-O2 | 11.4 | 11.7 | 87.8 | 88.3 | 76.6 | 2.091 |
| W39 | S-O0 | 4.1 | 4.7 | 75.2 | 76.7 | 78.0 | 2.091 |
| W39 | I-O1 | 5.3 | 5.4 | 77.8 | 78.0 | 77.5 | 2.064 |
| W39 | I-O2 | 4.5 | 4.8 | 79.5 | 79.8 | 80.8 | 2.064 |
| W39 | I-O0 | 4.9 | 5.1 | 78.4 | 79.0 | 78.5 | 2.064 |
| W39 | real dose | eff. periods 51.3 -> FBe cv 2.119 | | | | | |
| W53 | S-O1 | 5.8 | 6.5 | 79.4 | 81.3 | 78.3 | 2.121 |
| W53 | S-O2 | 7.2 | 8.2 | 82.8 | 84.7 | 76.3 | 2.121 |
| W53 | S-O0 | 28.8 | 30.9 | 94.4 | 95.0 | 79.7 | 2.121 |
| W53 | I-O1 | 4.8 | 5.1 | 77.6 | 78.2 | 78.0 | 2.081 |
| W53 | I-O2 | 4.7 | 4.9 | 77.1 | 77.5 | 77.7 | 2.081 |
| W53 | I-O0 | 4.8 | 5.0 | 79.1 | 79.5 | 79.9 | 2.081 |
| W53 | real dose | eff. periods 104.7 -> FBe cv 2.143 | | | | | |

## Partial alignment of S draws with the real dose in the real-outcome cells (S-O0)

Post hoc (found in review, not carded): the card dropped only draws with abs corr >= 0.95. Rates (%) on S-O0 draws whose pooled correlation with the real dose is below a cut; SK on the first 500 draws.

| Design | corr(t, corr) | abs corr >= 0.5 | cut | draws | t2 | FB | WB | SK (draws) |
|---|---:|---:|---|---:|---:|---:|---:|---|
| W38 | -0.14 | 4 | all | 2000 | 18.3 | 12.9 | 11.4 | 5.2 (500) |
| W38 | -0.14 | 4 | < 0.5 | 1996 | 18.2 | 12.8 | 11.3 | 5.0 (499) |
| W38 | -0.14 | 4 | < 0.3 | 1883 | 18.3 | 12.9 | 11.5 | 5.3 (473) |
| W39 | +0.28 | 22 | all | 2000 | 5.1 | 4.7 | 3.9 | 5.8 (500) |
| W39 | +0.28 | 22 | < 0.5 | 1978 | 5.2 | 4.7 | 3.9 | 5.9 (494) |
| W39 | +0.28 | 22 | < 0.3 | 1678 | 5.2 | 4.7 | 3.8 | 6.1 (411) |
| W53 | -0.70 | 355 | all | 2000 | 32.8 | 30.9 | 29.8 | 7.8 (500) |
| W53 | -0.70 | 355 | < 0.5 | 1645 | 27.4 | 25.7 | 24.7 | 7.4 (417) |
| W53 | -0.70 | 355 | < 0.3 | 1045 | 22.6 | 20.6 | 20.3 | 5.2 (271) |
