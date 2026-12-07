# tally-2: results, 2026-12-07 15:17 UTC

Card `research/cards/tally-2.md` (with its addendum). J2 = post hoc filled joint draw (passes check 3; the headline if checks 4 and 5 pass), J = the card's zero-filled joint draw (check 3 failed: dilutes W55-W56 and W53-W56). Paired: same phase, IAAFT and nested-S streams.

## Variant J2

1,000 joint draws of the five quarterly doses (one Fourier phase per frequency across all five gates), panel-power-1's PS fitter per gate, full rule (d). Rates in %.

### Marginal rule (d) power per gate on the joint draws (tally-1's in brackets)

| Design | r 0% | r 0.25% | r 0.5% | r 0.75% | r 1% | r 1.25% | r 1.5% | r 2% | r 3% | r 4% |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| W53 | 4.5 (3.6) | 16.9 | 23.8 (22.7) | 31.6 | 39.0 (35.8) | 45.2 | 51.6 | 64.2 (58.3) | 80.6 | 89.7 |
| W54 | 1.6 (1.5) | 14.7 | 25.0 (23.0) | 33.5 | 42.1 (39.1) | 48.6 | 53.8 | 65.6 (63.7) | 81.5 | 91.0 |
| W55 | 3.0 (1.6) | 14.7 | 26.4 (23.8) | 33.6 | 44.1 (43.2) | 50.7 | 57.8 | 69.2 (69.9) | 83.8 | 91.8 |
| W56 | 3.5 (3.1) | 14.3 | 23.1 (18.1) | 29.5 | 36.9 (31.5) | 45.3 | 50.8 | 62.2 (51.4) | 79.4 | 89.4 |
| W59 | 2.3 (2.7) | 20.5 | 36.7 (31.1) | 49.7 | 59.4 (53.8) | 68.2 | 76.0 | 86.4 (81.3) | 95.9 | 98.6 |

Check 5 (marginals equal tally-1's within 3 SE of the difference at r 0.5 / 1 / 2%): outside: W56 at 2%: 62.2 vs 51.4; W59 at 2%: 86.4 vs 81.3.

Size at r 0 (check 4): per gate W53 4.5, W54 1.6, W55 3.0, W56 3.5, W59 2.3; P(at least one of the five passes | r 0) 11.1% (independent would be 14.1%).

### Dependence across the five (pairwise correlation across draws)

| Pair | t at r 0 | t at r 1% | pass (d) at r 1% |
|---|---:|---:|---:|
| W53-W54 | +0.82 | +0.78 | +0.47 |
| W53-W55 | +0.37 | +0.34 | +0.18 |
| W53-W56 | +0.51 | +0.49 | +0.26 |
| W53-W59 | -0.17 | -0.16 | -0.13 |
| W54-W55 | +0.46 | +0.44 | +0.31 |
| W54-W56 | +0.52 | +0.49 | +0.28 |
| W54-W59 | -0.13 | -0.11 | -0.04 |
| W55-W56 | +0.77 | +0.70 | +0.47 |
| W55-W59 | +0.42 | +0.40 | +0.25 |
| W56-W59 | +0.41 | +0.37 | +0.19 |

### The five: P(all five fail | r), joint against independent

| | r 0% | r 0.25% | r 0.5% | r 0.75% | r 1% | r 1.25% | r 1.5% | r 2% | r 3% | r 4% |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| F5 joint (counted) | 0.8890 | 0.5300 | 0.3160 | 0.2190 | 0.1520 | 0.0920 | 0.0550 | 0.0210 | 0.0020 | 0.0000 |
| F5 independent (product of marginals) | 0.8594 | 0.4120 | 0.2048 | 0.1071 | 0.0506 | 0.0242 | 0.0111 | 0.0019 | 0.0000 | 0.0000 |
| ratio joint / independent | 1.03 | 1.29 | 1.54 | 2.04 | 3.01 | 3.81 | 4.94 | 10.77 | 40.73 | 0.00 |

### F(r) over all eight and r90 / r95

| Reading | r 0% | r 0.5% | r 1% | r 2% | r90 | r95 |
|---|---:|---:|---:|---:|---:|---:|
| **main: five joint, W38 / W39 / W57 independent** | 0.8231 | 0.1373 | 0.0292 | 0.0005 | 0.61% | 0.83% |
| S1: W57 bounded with the five (Frechet) | 0.8373 | 0.1809 | 0.0528 | 0.0018 | 0.75% | 1.02% |
| S2: W57 bounded, W38 / W39 bounded with each other | 0.8606 | 0.2136 | 0.0692 | 0.0030 | 0.85% | 1.13% |
| reference: all eight independent (tally-1 reading 1) | 0.7957 | 0.0890 | 0.0097 | 0.0000 | 0.48% | 0.65% |
| S3: the five alone, joint | 0.8890 | 0.3160 | 0.1520 | 0.0210 | 1.22% | 1.57% |
| S3: the five alone, independent | 0.8594 | 0.2048 | 0.0506 | 0.0019 | 0.78% | 1.01% |

### Post hoc (after check 5 failed): the five's marginals calibrated to tally-1's

tally-1's five marginals, times this variant's simulated joint / independent ratio of P(all five fail); no bootstrap.

| Reading | r 0% | r 0.5% | r 1% | r 2% | r90 | r95 |
|---|---:|---:|---:|---:|---:|---:|
| five alone, calibrated | 0.9113 | 0.3950 | 0.2112 | 0.0446 | 1.44% | 1.79% |
| main, calibrated | 0.8437 | 0.1717 | 0.0405 | 0.0011 | 0.67% | 0.91% |
| S2, calibrated | 0.8821 | 0.2670 | 0.0961 | 0.0063 | 0.97% | 1.26% |

### S4: Monte Carlo error (2,000 bootstrap resamples; whole joint draws resampled; 5 / 50 / 95%)

| Reading | r90 | r95 | r95 5-95% width |
|---|---|---|---:|
| main | 0.58% / 0.61% / 0.64% | 0.79% / 0.83% / 0.87% | 0.08 pts |
| S2 | 0.79% / 0.84% / 0.89% | 1.08% / 1.13% / 1.17% | 0.09 pts |

MC error target (main r95 5-95% width <= 0.20 points): **met** (0.08).

## Variant J

1,000 joint draws of the five quarterly doses (one Fourier phase per frequency across all five gates), panel-power-1's PS fitter per gate, full rule (d). Rates in %.

### Marginal rule (d) power per gate on the joint draws (tally-1's in brackets)

| Design | r 0% | r 0.25% | r 0.5% | r 0.75% | r 1% | r 1.25% | r 1.5% | r 2% | r 3% | r 4% |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| W53 | 4.4 (3.6) | 16.0 | 23.5 (22.7) | 31.9 | 39.4 (35.8) | 45.3 | 52.4 | 64.6 (58.3) | 80.8 | 90.3 |
| W54 | 1.4 (1.5) | 14.1 | 24.6 (23.0) | 34.6 | 43.6 (39.1) | 50.2 | 56.1 | 66.5 (63.7) | 82.1 | 91.3 |
| W55 | 2.8 (1.6) | 14.5 | 23.2 (23.8) | 32.5 | 42.4 (43.2) | 49.8 | 56.8 | 68.0 (69.9) | 82.2 | 91.0 |
| W56 | 3.7 (3.1) | 13.7 | 22.9 (18.1) | 30.4 | 38.4 (31.5) | 46.2 | 52.1 | 61.2 (51.4) | 78.3 | 87.9 |
| W59 | 2.4 (2.7) | 20.5 | 36.7 (31.1) | 50.1 | 59.5 (53.8) | 68.9 | 76.4 | 86.2 (81.3) | 96.1 | 98.6 |

Check 5 (marginals equal tally-1's within 3 SE of the difference at r 0.5 / 1 / 2%): outside: W56 at 1%: 38.4 vs 31.5; W56 at 2%: 61.2 vs 51.4.

Size at r 0 (check 4): per gate W53 4.4, W54 1.4, W55 2.8, W56 3.7, W59 2.4; P(at least one of the five passes | r 0) 11.8% (independent would be 13.9%).

### Dependence across the five (pairwise correlation across draws)

| Pair | t at r 0 | t at r 1% | pass (d) at r 1% |
|---|---:|---:|---:|
| W53-W54 | +0.80 | +0.76 | +0.42 |
| W53-W55 | +0.28 | +0.26 | +0.17 |
| W53-W56 | +0.51 | +0.49 | +0.22 |
| W53-W59 | -0.17 | -0.15 | -0.13 |
| W54-W55 | +0.39 | +0.38 | +0.29 |
| W54-W56 | +0.52 | +0.48 | +0.26 |
| W54-W59 | -0.13 | -0.10 | -0.03 |
| W55-W56 | +0.69 | +0.62 | +0.39 |
| W55-W59 | +0.41 | +0.39 | +0.25 |
| W56-W59 | +0.40 | +0.37 | +0.15 |

### The five: P(all five fail | r), joint against independent

| | r 0% | r 0.25% | r 0.5% | r 0.75% | r 1% | r 1.25% | r 1.5% | r 2% | r 3% | r 4% |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| F5 joint (counted) | 0.8820 | 0.5210 | 0.3230 | 0.2040 | 0.1370 | 0.0910 | 0.0540 | 0.0200 | 0.0020 | 0.0000 |
| F5 independent (product of marginals) | 0.8611 | 0.4233 | 0.2162 | 0.1044 | 0.0491 | 0.0229 | 0.0102 | 0.0020 | 0.0001 | 0.0000 |
| ratio joint / independent | 1.02 | 1.23 | 1.49 | 1.95 | 2.79 | 3.98 | 5.29 | 9.84 | 38.63 | 0.00 |

### F(r) over all eight and r90 / r95

| Reading | r 0% | r 0.5% | r 1% | r 2% | r90 | r95 |
|---|---:|---:|---:|---:|---:|---:|
| **main: five joint, W38 / W39 / W57 independent** | 0.8166 | 0.1404 | 0.0263 | 0.0005 | 0.61% | 0.81% |
| S1: W57 bounded with the five (Frechet) | 0.8307 | 0.1849 | 0.0476 | 0.0017 | 0.72% | 0.99% |
| S2: W57 bounded, W38 / W39 bounded with each other | 0.8538 | 0.2183 | 0.0623 | 0.0028 | 0.81% | 1.10% |
| reference: all eight independent (tally-1 reading 1) | 0.7973 | 0.0940 | 0.0094 | 0.0001 | 0.49% | 0.65% |
| S3: the five alone, joint | 0.8820 | 0.3230 | 0.1370 | 0.0200 | 1.20% | 1.56% |
| S3: the five alone, independent | 0.8611 | 0.2162 | 0.0491 | 0.0020 | 0.77% | 1.00% |

### Post hoc (after check 5 failed): the five's marginals calibrated to tally-1's

tally-1's five marginals, times this variant's simulated joint / independent ratio of P(all five fail); no bootstrap.

| Reading | r 0% | r 0.5% | r 1% | r 2% | r90 | r95 |
|---|---:|---:|---:|---:|---:|---:|
| five alone, calibrated | 0.9023 | 0.3824 | 0.1960 | 0.0408 | 1.50% | 1.81% |
| main, calibrated | 0.8354 | 0.1662 | 0.0376 | 0.0010 | 0.65% | 0.89% |
| S2, calibrated | 0.8734 | 0.2585 | 0.0892 | 0.0058 | 0.92% | 1.28% |

### S4: Monte Carlo error (2,000 bootstrap resamples; whole joint draws resampled; 5 / 50 / 95%)

| Reading | r90 | r95 | r95 5-95% width |
|---|---|---|---:|
| main | 0.58% / 0.60% / 0.63% | 0.77% / 0.81% / 0.85% | 0.08 pts |
| S2 | 0.76% / 0.81% / 0.86% | 1.04% / 1.10% / 1.16% | 0.12 pts |

MC error target (main r95 5-95% width <= 0.20 points): **met** (0.08).

