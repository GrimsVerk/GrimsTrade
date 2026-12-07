# step-dose-1: calibration (dose features only, no outcome, no t)

500 draws per row, 1818 weeks. Chosen: {"G_phi": 0.975, "alpha": 0.15, "pers": 0.98, "nu": 4.0, "HG_acf": 0.9667749064351927, "HG_zero": 0.38312493120528346, "within": true}

| generator | params | mean acf1 | mean zero share | mean end gap | end gap > 1 |
|---|---|---:|---:|---:|---:|
| G | phi 0.950 | 0.9480 | 0.000 | 1.22 | 0.536 |
| G | phi 0.955 | 0.9529 | 0.000 | 1.15 | 0.504 |
| G | phi 0.960 | 0.9583 | 0.000 | 1.14 | 0.502 |
| G | phi 0.965 | 0.9627 | 0.000 | 1.17 | 0.472 |
| G | phi 0.970 | 0.9675 | 0.000 | 1.26 | 0.510 |
| G | phi 0.975 | 0.9730 | 0.000 | 1.15 | 0.514 |
| G | phi 0.980 | 0.9780 | 0.000 | 1.11 | 0.488 |
| G | phi 0.985 | 0.9822 | 0.000 | 1.20 | 0.502 |
| G | phi 0.990 | 0.9878 | 0.000 | 1.20 | 0.510 |
| G | phi 0.995 | 0.9925 | 0.000 | 1.27 | 0.540 |
| H0 | iid t4 | 0.9496 | 0.338 | 1.20 | 0.522 |
| HG grid | alpha 0.05, pers 0.95, nu 4 | 0.9537 | 0.352 | 1.12 | 0.478 |
| HG grid | alpha 0.05, pers 0.95, nu 8 | 0.9472 | 0.350 | 1.14 | 0.512 |
| HG grid | alpha 0.1, pers 0.95, nu 4 | 0.9596 | 0.366 | 1.16 | 0.502 |
| HG grid | alpha 0.1, pers 0.95, nu 8 | 0.9526 | 0.365 | 1.11 | 0.448 |
| HG grid | alpha 0.15, pers 0.95, nu 4 | 0.9635 | 0.377 | 1.09 | 0.434 |
| HG grid | alpha 0.15, pers 0.95, nu 8 | 0.9587 | 0.378 | 1.13 | 0.478 |
| HG grid | alpha 0.05, pers 0.98, nu 4 | 0.9545 | 0.353 | 1.18 | 0.478 |
| HG grid | alpha 0.05, pers 0.98, nu 8 | 0.9478 | 0.351 | 1.22 | 0.514 |
| HG grid | alpha 0.1, pers 0.98, nu 4 | 0.9615 | 0.369 | 1.12 | 0.488 |
| HG grid | alpha 0.1, pers 0.98, nu 8 | 0.9567 | 0.369 | 1.11 | 0.478 |
| HG grid | alpha 0.15, pers 0.98, nu 4 | 0.9668 | 0.383 | 1.09 | 0.434 |
| HG grid | alpha 0.15, pers 0.98, nu 8 | 0.9634 | 0.385 | 1.16 | 0.490 |
| HG grid | alpha 0.05, pers 0.99, nu 4 | 0.9542 | 0.351 | 1.20 | 0.510 |
| HG grid | alpha 0.05, pers 0.99, nu 8 | 0.9489 | 0.350 | 1.09 | 0.464 |
| HG grid | alpha 0.1, pers 0.99, nu 4 | 0.9612 | 0.369 | 1.14 | 0.488 |
| HG grid | alpha 0.1, pers 0.99, nu 8 | 0.9569 | 0.367 | 1.05 | 0.430 |
| HG grid | alpha 0.15, pers 0.99, nu 4 | 0.9659 | 0.384 | 1.11 | 0.434 |
| HG grid | alpha 0.15, pers 0.99, nu 8 | 0.9636 | 0.385 | 1.05 | 0.408 |
| QG | HG's params | 0.9925 | 0.460 | 0.96 | 0.342 |
| MG | HG's params | 0.9848 | 0.949 | 0.91 | 0.276 |
