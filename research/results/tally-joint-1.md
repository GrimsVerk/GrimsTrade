# tally-joint-1: results (J3), 2026-12-07 20:31 UTC

Card `research/cards/tally-joint-1.md`. 1,000 joint draws of the five quarterly gates, 1,000 of the JST gates (W38, W39, W41n), each gate a shared-phase surrogate on its own span with phases from a joint union draw (J3); panel-power-1's PS fitter, rule (d). Checks (a), (b), 4: `results/tally-joint-1-check.md`. No calibration anywhere.

## The five and the JST pair: P(all fail | r), joint against independent

| | r 0% | r 0.25% | r 0.5% | r 0.75% | r 1% | r 1.25% | r 1.5% | r 2% | r 3% | r 4% |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| F5 joint | 0.8850 | 0.5270 | 0.3540 | 0.2300 | 0.1390 | 0.0870 | 0.0550 | 0.0260 | 0.0020 | 0.0000 |
| F5 independent | 0.8701 | 0.4311 | 0.2436 | 0.1230 | 0.0621 | 0.0330 | 0.0161 | 0.0034 | 0.0001 | 0.0000 |
| W38 / W39 joint | 0.9440 | 0.7490 | 0.5940 | 0.4570 | 0.3490 | 0.2550 | 0.1910 | 0.1000 | 0.0250 | 0.0050 |
| W38 / W39 independent | 0.9447 | 0.7483 | 0.5846 | 0.4517 | 0.3375 | 0.2422 | 0.1815 | 0.0959 | 0.0249 | 0.0067 |
| W38 / W39 / W41n joint | 0.9180 | 0.6590 | 0.4840 | 0.3480 | 0.2460 | 0.1600 | 0.1020 | 0.0440 | 0.0040 | 0.0020 |

## Dependence across draws (correlation of t; pass (d) at r 1%)

| Pair | t at r 0 | t at r 1% | pass at r 1% |
|---|---:|---:|---:|
| W53-W54 | +0.80 | +0.75 | +0.43 |
| W53-W55 | +0.22 | +0.20 | +0.12 |
| W53-W56 | +0.51 | +0.50 | +0.22 |
| W53-W59 | -0.13 | -0.14 | -0.10 |
| W54-W55 | +0.37 | +0.33 | +0.29 |
| W54-W56 | +0.52 | +0.49 | +0.24 |
| W54-W59 | -0.12 | -0.10 | -0.03 |
| W55-W56 | +0.58 | +0.52 | +0.28 |
| W55-W59 | +0.42 | +0.39 | +0.21 |
| W56-W59 | +0.27 | +0.23 | +0.13 |
| W38-W39 | +0.05 | +0.06 | +0.05 |
| W38-W41n | -0.05 | -0.05 | -0.07 |
| W39-W41n | +0.05 | +0.06 | +0.10 |

## F(r) and the common partial R^2 ruled out

| Reading | r 0% | r 0.5% | r 1% | r 2% | r90 | r95 |
|---|---:|---:|---:|---:|---:|---:|
| **main: the five joint, W38 / W39 joint, W57 independent** | 0.8212 | 0.1596 | 0.0268 | 0.0007 | 0.65% | 0.84% |
| five joint, W38 / W39 own runs independent | 0.8194 | 0.1538 | 0.0267 | 0.0007 | 0.64% | 0.84% |
| S1: W57 bounded with the five | 0.8354 | 0.2103 | 0.0485 | 0.0026 | 0.77% | 1.00% |
| reference: all eight independent (J3 marginals) | 0.8081 | 0.1081 | 0.0116 | 0.0001 | 0.52% | 0.69% |
| the five alone, joint | 0.8850 | 0.3540 | 0.1390 | 0.0260 | 1.19% | 1.59% |
| the five alone, independent | 0.8701 | 0.2436 | 0.0621 | 0.0034 | 0.85% | 1.11% |
| W38 / W39, joint | 0.9440 | 0.5940 | 0.3490 | 0.1000 | 2.01% | 2.65% |
| side (post hoc set): without W41, W41n in the JST draw, W50 independent | 0.7810 | 0.0957 | 0.0103 | 0.0001 | 0.49% | 0.66% |

tally-2 for comparison (r90 / r95): J main 0.61 / 0.81%; J2 main 0.61 / 0.83%; J2 main calibrated (post hoc) 0.67 / 0.91%; J main calibrated (post hoc) 0.65 / 0.89%. tally-3 post hoc without W41: r95 0.62%.

## MC error (2,000 bootstrap resamples, whole joint draws per cluster)

| Reading | r90 5 / 50 / 95% | r95 5 / 50 / 95% | r95 width |
|---|---|---|---:|
| main | 0.62% / 0.65% / 0.67% | 0.81% / 0.84% / 0.88% | 0.07 pts |

MC target (width <= 0.20 points): **met**.

# tally-joint-1: results (J3s8), 2026-12-07 20:31 UTC

Card `research/cards/tally-joint-1.md`. 1,000 joint draws of the five quarterly gates, 1,000 of the JST gates (W38, W39, W41n), each gate a shared-phase surrogate on its own span with phases from a joint union draw (J3); panel-power-1's PS fitter, rule (d). Checks (a), (b), 4: `results/tally-joint-1-check.md`. No calibration anywhere.

## The five and the JST pair: P(all fail | r), joint against independent

| | r 0% | r 0.25% | r 0.5% | r 0.75% | r 1% | r 1.25% | r 1.5% | r 2% | r 3% | r 4% |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| F5 joint | 0.8250 | 0.5930 | 0.4100 | 0.2750 | 0.1790 | 0.1270 | 0.0840 | 0.0250 | 0.0040 | 0.0000 |
| F5 independent | 0.7999 | 0.4896 | 0.2713 | 0.1391 | 0.0699 | 0.0363 | 0.0188 | 0.0039 | 0.0001 | 0.0000 |
| W38 / W39 joint | 0.9160 | 0.7620 | 0.6080 | 0.4080 | 0.2300 | 0.1180 | 0.0580 | 0.0150 | 0.0000 | 0.0000 |
| W38 / W39 independent | 0.9160 | 0.7591 | 0.5996 | 0.3953 | 0.2286 | 0.1215 | 0.0606 | 0.0151 | 0.0000 | 0.0000 |
| W38 / W39 / W41n joint | 0.9030 | 0.6870 | 0.5000 | 0.3130 | 0.1660 | 0.0790 | 0.0360 | 0.0070 | 0.0000 | 0.0000 |

## Dependence across draws (correlation of t; pass (d) at r 1%)

| Pair | t at r 0 | t at r 1% | pass at r 1% |
|---|---:|---:|---:|
| W53-W54 | +0.92 | +0.90 | +0.56 |
| W53-W55 | +0.62 | +0.58 | +0.07 |
| W53-W56 | +0.45 | +0.46 | +0.12 |
| W53-W59 | +0.05 | +0.02 | -0.10 |
| W54-W55 | +0.49 | +0.47 | +0.23 |
| W54-W56 | +0.38 | +0.41 | +0.25 |
| W54-W59 | -0.15 | -0.18 | -0.13 |
| W55-W56 | +0.92 | +0.93 | +0.81 |
| W55-W59 | +0.55 | +0.53 | +0.31 |
| W56-W59 | +0.49 | +0.46 | +0.22 |
| W38-W39 | +0.12 | +0.07 | +0.01 |
| W38-W41n | -0.24 | -0.23 | -0.14 |
| W39-W41n | -0.08 | -0.07 | -0.02 |

## F(r) and the common partial R^2 ruled out

| Reading | r 0% | r 0.5% | r 1% | r 2% | r90 | r95 |
|---|---:|---:|---:|---:|---:|---:|
| **main: the five joint, W38 / W39 joint, W57 independent** | 0.7429 | 0.1892 | 0.0228 | 0.0001 | 0.68% | 0.84% |
| five joint, W38 / W39 own runs independent | 0.7638 | 0.1782 | 0.0344 | 0.0006 | 0.69% | 0.90% |
| S1: W57 bounded with the five | 0.7557 | 0.2493 | 0.0412 | 0.0004 | 0.79% | 0.96% |
| reference: all eight independent (J3 marginals) | 0.7202 | 0.1234 | 0.0088 | 0.0000 | 0.55% | 0.69% |
| the five alone, joint | 0.8250 | 0.4100 | 0.1790 | 0.0250 | 1.41% | 1.78% |
| the five alone, independent | 0.7999 | 0.2713 | 0.0699 | 0.0039 | 0.89% | 1.15% |
| W38 / W39, joint | 0.9160 | 0.6080 | 0.2300 | 0.0150 | 1.33% | 1.59% |
| side (post hoc set): without W41, W41n in the JST draw, W50 independent | 0.7162 | 0.1145 | 0.0089 | 0.0000 | 0.54% | 0.69% |

tally-2 for comparison (r90 / r95): J main 0.61 / 0.81%; J2 main 0.61 / 0.83%; J2 main calibrated (post hoc) 0.67 / 0.91%; J main calibrated (post hoc) 0.65 / 0.89%. tally-3 post hoc without W41: r95 0.62%.

## MC error (2,000 bootstrap resamples, whole joint draws per cluster)

| Reading | r90 5 / 50 / 95% | r95 5 / 50 / 95% | r95 width |
|---|---|---|---:|
| main | 0.65% / 0.68% / 0.70% | 0.82% / 0.84% / 0.87% | 0.05 pts |

MC target (width <= 0.20 points): **met**.
