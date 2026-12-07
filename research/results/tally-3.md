# tally-3: results, 2026-12-07 19:41 UTC

Post hoc, descriptive (card `cards/tally-3.md`). PS cell, rule (d), rates in % of draws; t on the fitter's side (negative = the gate's predicted side).

## Per panel (descriptive): rule (d) power

| Gate | set | draws | r 0% | r 0.5% | r 1% | r 2% | r 4% | r50 | **r95 (single gate)** | mean t at r 1% |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| W41 | equity | 1,000 | 2.0 | 100.0 | 100.0 | 100.0 | 100.0 | 0.07% | **0.24%** | -9.56 |
| W41n | equity | 1,000 | 2.2 | 19.4 | 33.6 | 57.4 | 83.8 | 1.65% | **> 4%** | -2.02 |
| W50 | equity | 1,000 | 2.2 | 26.4 | 45.7 | 73.8 | 94.2 | 1.12% | **> 4%** | -2.67 |
| W63 | bond (J2 joint draws) | 1,000 | 1.9 | 20.4 | 37.9 | 63.4 | 89.2 | 1.45% | **> 4%** | -2.17 |
| W66 | bond (J2 joint draws) | 1,000 | 1.0 | 12.9 | 25.9 | 50.0 | 75.8 | 2.00% | **> 4%** | -1.78 |
| W70 | bond (J2 joint draws) | 1,000 | 1.2 | 14.3 | 26.3 | 44.0 | 71.9 | 2.36% | **> 4%** | -1.81 |
| W76 | bond (J2 joint draws) | 1,000 | 2.6 | 12.1 | 18.8 | 31.7 | 53.5 | 3.65% | **> 4%** | -1.55 |
| R76 | bond (J2 joint draws) | 1,000 | 3.3 | 13.2 | 19.5 | 34.3 | 59.3 | 3.30% | **> 4%** | -1.66 |
| W78 | bond (J2 joint draws) | 1,000 | 2.0 | 9.2 | 15.0 | 23.6 | 43.8 | > 4% | **> 4%** | -1.52 |

## Equity set: tally-2's eight plus W41, W41n, W50

tally-2's curves rebuilt from its stored F5 and the cached outside draws: main r95 0.81% (record 0.81%), calibrated 0.89% (record 0.89%).

| Reading | F at r 0.5% | **1%** | 2% | r90 | **r95** |
|---|---:|---:|---:|---:|---:|
| main (tally-2 J main x three new, independent) | 0.000 | **0.0000** | 0.00000 | 0.14% | **0.18%** |
| main on tally-2's calibrated curve (post hoc) | 0.000 | **0.0000** | 0.00000 | 0.14% | **0.19%** |
| E-S1 bounds on tally-2's main | 0.000 | **0.0000** | 0.00000 | 0.17% | **0.21%** |
| tally-2's eight alone (J main) | 0.140 | **0.0263** | 0.00050 | 0.61% | **0.81%** |
| three new alone, independent | 0.000 | **0.0000** | 0.00000 | 0.20% | **0.23%** |
| E-S2 bounds on tally-2's S2 | 0.000 | **0.0000** | 0.00000 | 0.18% | **0.22%** |
| E-S2 on tally-2's calibrated S2 (post hoc) | 0.000 | **0.0000** | 0.00000 | 0.18% | **0.22%** |
| post hoc: without W41 (tally-2 J main x W41n x W50) | 0.083 | **0.0095** | 0.00006 | 0.46% | **0.62%** |
| post hoc: without W41, calibrated | 0.099 | **0.0136** | 0.00011 | 0.50% | **0.66%** |
| post hoc: without W41, E-S2 bounds | 0.218 | **0.0623** | 0.00284 | 0.81% | **1.10%** |

S4 (equity main r95, 2,000 resamples of the new gates' draws, tally-2's curve fixed): 5 / 50 / 95% 0.18% / 0.18% / 0.19%.

## Bond set: W63, W66, W70, W76, R76, W78 (one joint draw; W66 and W70 share their dose)

### J2 (main): 1,000 joint draws

| Reading | r 0% | r 0.5% | r 1% | r 2% | r 4% | r90 | **r95** |
|---|---:|---:|---:|---:|---:|---:|---:|
| P(all fail), joint (counted) | 0.882 | 0.404 | 0.177 | 0.022 | 0.000 | 1.34% | **1.66%** |
| P(all fail), independent product of the same marginals | 0.886 | 0.412 | 0.188 | 0.035 | 0.001 | 1.41% | **1.85%** |

Size at r 0 (rule (d) %): W63 1.9, W66 1.0, W70 1.2, W76 2.6, R76 3.3, W78 2.0; P(at least one passes | r 0) 11.8%.

Correlation of the gates' t across joint draws, r 0 / r 1%: W63-W66 +0.26 / +0.25; W63-W70 +0.22 / +0.18; W63-W76 -0.36 / -0.31; W63-R76 -0.17 / -0.16; W63-W78 -0.00 / -0.02; W66-W70 -0.05 / -0.09; W66-W76 -0.32 / -0.29; W66-R76 -0.35 / -0.33; W66-W78 -0.00 / -0.02; W70-W76 -0.35 / -0.32; W70-R76 -0.13 / -0.08; W70-W78 -0.04 / -0.02; W76-R76 +0.24 / +0.25; W76-W78 -0.17 / -0.18; R76-W78 +0.33 / +0.31.

S4 (2,000 resamples of whole joint draws): r95 5 / 50 / 95% 1.51% / 1.66% / 1.77%; r90 1.27% / 1.34% / 1.40%.

### J (sensitivity, paired): 1,000 joint draws

| Reading | r 0% | r 0.5% | r 1% | r 2% | r 4% | r90 | **r95** |
|---|---:|---:|---:|---:|---:|---:|---:|
| P(all fail), joint (counted) | 0.881 | 0.392 | 0.183 | 0.023 | 0.000 | 1.30% | **1.59%** |
| P(all fail), independent product of the same marginals | 0.884 | 0.409 | 0.192 | 0.036 | 0.001 | 1.41% | **1.85%** |

Size at r 0 (rule (d) %): W63 1.9, W66 0.9, W70 1.4, W76 2.1, R76 3.4, W78 2.5; P(at least one passes | r 0) 11.9%.

Correlation of the gates' t across joint draws, r 0 / r 1%: W63-W66 +0.25 / +0.24; W63-W70 +0.21 / +0.18; W63-W76 -0.36 / -0.32; W63-R76 -0.15 / -0.15; W63-W78 +0.02 / -0.00; W66-W70 -0.06 / -0.10; W66-W76 -0.33 / -0.30; W66-R76 -0.36 / -0.33; W66-W78 -0.01 / -0.03; W70-W76 -0.28 / -0.27; W70-R76 -0.15 / -0.11; W70-W78 -0.08 / -0.05; W76-R76 +0.23 / +0.24; W76-W78 -0.23 / -0.23; R76-W78 +0.36 / +0.33.

