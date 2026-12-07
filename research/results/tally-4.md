# tally-4: results, 2026-12-07 20:18 UTC

Post hoc, descriptive (card `cards/tally-4.md`). Yardstick: annual information ratio IR = delta_t / sqrt(years) of each gate's implied position; rule (d) pass rates from the cached draws, read at the r that gives a common IR.

## Check R: the cached draws on the r yardstick reproduce the stored readings

tally-2's F5 (J) recounted from the draws equals its stored F5: **yes** (largest gap 0.0e+00).

| Reading | r95 recomputed | stored | within 0.01 pp |
|---|---:|---:|---|
| tally-2 J main | 0.81% | 0.81% | yes |
| tally-3 equity main | 0.18% | 0.18% | yes |
| tally-3 without W41 | 0.62% | 0.62% | yes |
| tally-3 bond J2 | 1.66% | 1.66% | yes |

Check R passes: **yes**.

## The map: each gate's r on the IR yardstick

delta = mean planted shift of the DK t (paired, t(0) - t(r)); Y = distinct DK periods / periods per year; kappa = slope of delta on sqrt(r / (1 - r)); IR = delta / sqrt(Y). Above 'grid top passed from IR' a gate's pass rate is held at its r 4% value, so a single-gate IR50 / IR95 'not reached' means not reached within the simulated grid.

| Gate | set | draws | rows | Y (span) | mean t at r 0 | delta at r 1% | kappa (max gap) | IR at r 0.25% | IR at r 0.5% | IR at r 1% | IR at r 2% | IR at r 4% | r at IR 0.1 | r at IR 0.2 | r at IR 0.3 | r at IR 0.5 | grid top passed from IR | single-gate IR50 | IR95 |
|---|---|---:|---:|---|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| W53 | equity | 1,000 | 3,114 | 46.8 (46.8) | -0.10 | 2.96 | 29.5 (0%) | 0.216 | 0.306 | 0.433 | 0.616 | 0.880 | 0.05% | 0.21% | 0.48% | 1.33% | 0.881 | 0.517 | not reached |
| W54 | equity | 1,000 | 3,077 | 46.8 (46.8) | -0.09 | 2.83 | 28.1 (0%) | 0.206 | 0.292 | 0.414 | 0.588 | 0.840 | 0.06% | 0.24% | 0.53% | 1.45% | 0.841 | 0.462 | not reached |
| W55 | equity | 1,000 | 2,500 | 46.8 (46.8) | -0.08 | 2.72 | 27.1 (0%) | 0.198 | 0.281 | 0.398 | 0.566 | 0.809 | 0.06% | 0.25% | 0.57% | 1.57% | 0.809 | 0.447 | not reached |
| W56 | equity | 1,000 | 2,615 | 37.8 (39.2) | -0.09 | 3.11 | 30.9 (0%) | 0.252 | 0.357 | 0.506 | 0.719 | 1.027 | 0.04% | 0.16% | 0.35% | 0.98% | 1.028 | 0.602 | not reached |
| W59 | equity | 1,000 | 3,030 | 45.2 (46.8) | +0.00 | 3.42 | 34.0 (0%) | 0.253 | 0.359 | 0.509 | 0.723 | 1.033 | 0.04% | 0.16% | 0.35% | 0.97% | 1.033 | 0.440 | 0.872 |
| W38 | equity | 1,000 | 355 | 30.0 (44.0) | +0.05 | 1.84 | 18.3 (0%) | 0.168 | 0.237 | 0.336 | 0.478 | 0.683 | 0.09% | 0.36% | 0.80% | 2.18% | 0.684 | 0.563 | not reached |
| W39 | equity | 1,000 | 1,285 | 88.0 (96.0) | -0.03 | 2.45 | 24.4 (0%) | 0.130 | 0.184 | 0.261 | 0.371 | 0.530 | 0.15% | 0.59% | 1.31% | 3.57% | 0.531 | 0.246 | 0.483 |
| W57 | equity | 1,000 | 710 | 47.0 (47.0) | +0.05 | 2.32 | 23.1 (0%) | 0.169 | 0.239 | 0.339 | 0.482 | 0.689 | 0.09% | 0.35% | 0.78% | 2.15% | 0.689 | 0.368 | not reached |
| W41 | equity | 1,000 | 9,300 | 47.0 (47.0) | +0.02 | 9.58 | 95.3 (0%) | 0.696 | 0.985 | 1.397 | 1.985 | 2.837 | 0.01% | 0.02% | 0.05% | 0.13% | 2.837 | 0.347 | 0.671 |
| W41n | equity | 1,000 | 305 | 28.0 (38.0) | -0.11 | 1.91 | 19.0 (0%) | 0.180 | 0.255 | 0.362 | 0.514 | 0.735 | 0.08% | 0.31% | 0.69% | 1.89% | 0.735 | 0.465 | not reached |
| W50 | equity | 1,000 | 534 | 28.0 (28.0) | -0.02 | 2.65 | 26.3 (0%) | 0.249 | 0.353 | 0.500 | 0.711 | 1.016 | 0.04% | 0.16% | 0.36% | 1.00% | 1.017 | 0.529 | not reached |
| W63 | bond | 1,000 | 2,461 | 33.6 (33.6) | +0.01 | 2.18 | 21.7 (0%) | 0.187 | 0.265 | 0.376 | 0.535 | 0.764 | 0.07% | 0.28% | 0.64% | 1.75% | 0.765 | 0.454 | not reached |
| W66 | bond | 1,000 | 2,461 | 33.6 (33.6) | -0.01 | 1.77 | 17.6 (0%) | 0.152 | 0.216 | 0.306 | 0.435 | 0.621 | 0.11% | 0.43% | 0.96% | 2.63% | 0.621 | 0.435 | not reached |
| W70 | bond | 1,000 | 2,471 | 33.6 (33.6) | -0.03 | 1.78 | 17.7 (0%) | 0.153 | 0.217 | 0.308 | 0.437 | 0.625 | 0.11% | 0.43% | 0.95% | 2.60% | 0.625 | 0.476 | not reached |
| W76 | bond | 1,000 | 1,614 | 33.7 (33.7) | -0.07 | 1.49 | 14.8 (0%) | 0.128 | 0.181 | 0.256 | 0.364 | 0.521 | 0.15% | 0.61% | 1.36% | 3.70% | 0.521 | 0.497 | not reached |
| R76 | bond | 1,000 | 1,616 | 33.7 (33.7) | -0.07 | 1.59 | 15.8 (0%) | 0.137 | 0.193 | 0.274 | 0.390 | 0.557 | 0.13% | 0.53% | 1.19% | 3.25% | 0.557 | 0.504 | not reached |
| W78 | bond | 1,000 | 1,351 | 28.7 (28.7) | -0.01 | 1.51 | 15.0 (0%) | 0.141 | 0.199 | 0.282 | 0.401 | 0.573 | 0.13% | 0.51% | 1.13% | 3.08% | 0.573 | not reached | not reached |

Gates with delta off the sqrt line by more than 15% or not increasing (grid used, not kappa): none.

## Equity set on the IR yardstick: tally-2's eight plus W41, W41n, W50

| Reading | F at IR 0.1 | 0.2 | 0.3 | IR90 | **IR95** |
|---|---:|---:|---:|---:|---:|
| main: eleven gates, W41 in (J five x six independent) | 0.361 | 0.131 | 0.0216 | 0.220 | **0.262** |
| main on tally-2's calibrated five (post hoc) | 0.375 | 0.139 | 0.0242 | 0.224 | **0.266** |
| E-S1 bounds | 0.530 | 0.285 | 0.0805 | 0.287 | **0.326** |
| E-S2 bounds | 0.580 | 0.348 | 0.1270 | 0.317 | **0.355** |
| without W41 (J five x five independent) | 0.429 | 0.187 | 0.0382 | 0.249 | **0.288** |
| without W41, E-S2 bounds | 0.594 | 0.348 | 0.1270 | 0.317 | **0.355** |
| W41 alone | 0.841 | 0.703 | 0.5639 | 0.635 | **0.671** |
| tally-2's eight alone | 0.504 | 0.250 | 0.0639 | 0.274 | **0.313** |

Leave one out (main IR95 0.262; rule: removal raising it by more than 25% names the gate as carrying the reading): W53 0.267 (+2%); W54 0.267 (+2%); W55 0.267 (+2%); W56 0.264 (+1%); W59 0.272 (+4%); W38 0.271 (+3%); W39 0.315 (+20%); W57 0.281 (+7%); W41 0.288 (+10%); W41n 0.273 (+4%); W50 0.271 (+3%). **Carried by: no single gate.**

S4 (main IR95, 2,000 resamples: the five as whole joint draws, the six each own draws): 5 / 50 / 95% 0.257 / 0.261 / 0.266.

Main IR95 0.262 read back as each gate's r: W53 0.37%, W54 0.40%, W55 0.44%, W56 0.27%, W59 0.27%, W38 0.61%, W39 1.01%, W57 0.60%, W41 0.04%, W41n 0.53%, W50 0.28%.

W41 at that IR: r 0.04%, a planted effect of about 1.32 points of six-month relative return per event month (0.13 outcome residual SD, SD 10.5 points; check: 3.50 points at r 0.25%, tally-3 3.5).

## Bond set on the IR yardstick (secondary; J2 joint draws)

| Reading | F at IR 0.1 | 0.2 | 0.3 | IR90 | **IR95** |
|---|---:|---:|---:|---:|---:|
| J2 joint (counted) | 0.674 | 0.443 | 0.1878 | 0.350 | **0.393** |
| independent product of the same marginals | 0.680 | 0.459 | 0.2065 | 0.366 | **0.419** |

Leave one out (J2 IR95 0.393): W63 0.432 (+10%); W66 0.445 (+13%); W70 0.441 (+12%); W76 0.447 (+14%); R76 0.430 (+9%); W78 0.412 (+5%).

S4 (bond J2 IR95, 2,000 resamples of whole joint draws): 5 / 50 / 95% 0.379 / 0.392 / 0.405.

