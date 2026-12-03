# outcome-swap-1: the outcome swap for W50 and W63, 2026-12-03 07:31 UTC

Card: `research/cards/outcome-swap-1.md`. 1,000 draws per cell; draw j of each dose column meets outcome draw j of O1. Bold: oversized (>= 10%). Controls real in every cell. Descriptive only: no gate re-scored.

## W50

Record: t +0.3923, rows 534. Reproduction: S x O0 P(|t| >= 2) 11.0% (panel-snull-2 11.0%); regenerated t's equal the stored ones: **yes**. Outcome construction on the real monthly panel reproduces the rows' outcome: max abs difference 5.6e-17.

| dose \ outcome | O0 real: P(abs t >= 2) (SE) | P(t <= -2) / P(t >= 2) | SD t | 95% abs t | O1 iid: P(abs t >= 2) (SE) | P(t <= -2) / P(t >= 2) | SD t | 95% abs t |
|---|---|---|---:|---:|---|---|---:|---:|
| S | **11.0** (1.0) | 4.9 / 6.1 | 1.25 | 2.44 | 7.0 (0.8) | 3.7 / 3.3 | 1.08 | 2.16 |
| SI | 7.4 (0.8) | 2.9 / 4.5 | 1.12 | 2.25 | 9.1 (0.9) | 4.0 / 5.1 | 1.20 | 2.42 |
| iid | 7.2 (0.8) | 3.4 / 3.8 | 1.11 | 2.16 | 7.8 (0.8) | 3.8 / 4.0 | 1.13 | 2.22 |

R1 (S x O1 >= 10%): no (7.0%). R2 (SI x O0 >= 10.95%): no (7.4%). S x O0 minus S x O1: +4.0 points (weak if below 2 SE of the difference): **not weak**. Floor (iid x O1, shown): 7.8%.

**Card's label for W50: "outcome-panel x common-timing driven, like W38".** Run time 16 s.

## W63

Record: t -0.6975, rows 2,461. Reproduction: S x O0 P(|t| >= 2) 11.0% (panel-snull-2 11.0%); regenerated t's equal the stored ones: **yes**. Outcome construction on the real monthly panel reproduces the rows' outcome: max abs difference 0.0e+00.

| dose \ outcome | O0 real: P(abs t >= 2) (SE) | P(t <= -2) / P(t >= 2) | SD t | 95% abs t | O1 iid: P(abs t >= 2) (SE) | P(t <= -2) / P(t >= 2) | SD t | 95% abs t |
|---|---|---|---:|---:|---|---|---:|---:|
| S | **11.0** (1.0) | 5.6 / 5.4 | 1.25 | 2.36 | 9.3 (0.9) | 4.9 / 4.4 | 1.20 | 2.36 |
| SI | **13.0** (1.1) | 6.2 / 6.8 | 1.33 | 2.62 | 7.8 (0.8) | 4.2 / 3.6 | 1.18 | 2.27 |
| iid | 7.3 (0.8) | 4.0 / 3.3 | 1.11 | 2.18 | 7.1 (0.8) | 4.2 / 2.9 | 1.09 | 2.26 |

R1 (S x O1 >= 10%): no (9.3%). R2 (SI x O0 >= 10.95%): yes (13.0%). S x O0 minus S x O1: +1.7 points (weak if below 2 SE of the difference): **weak**. Floor (iid x O1, shown): 7.1%.

**Card's label for W63: "outcome-panel driven, not common timing (weak)".** Run time 36 s.

