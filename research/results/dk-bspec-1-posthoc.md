# dk-bspec-1 post hoc (after the card's run; not card labels)

R = sum_j P_j I_U(j) / sum_j P_j Ibar_U(j): dose power P_j against the real outcome's periodogram I_U (monthly sum of residualised y) and its Bartlett(18)-smoothed version Ibar_U (what DK's long-run variance sees near each dose frequency, ignoring the partialling of the dose on controls and dummies). sqrt(R) approximates the SD of the DK t when the dose's phases are random. Per-draw R from each draw's own periodogram (first 2,000 draws of each cell, same seeds as the card's run).

Real B: R 1.80.

| Cell | draws | abs t >= 2 | SD of t | median R [5%, 95%] | sqrt(mean R) | corr(R, t^2) |
|---|---:|---:|---:|---|---:|---:|
| S | 2000 | 21.00 (0.91) | 1.55 | 1.78 [1.62, 1.94] | 1.33 | +0.06 |
| G | 2000 | 23.10 (0.94) | 1.67 | 1.80 [1.80, 1.80] | 1.34 | +nan |
| A1 | 2000 | 7.40 (0.59) | 1.14 | 0.96 [0.52, 1.66] | 1.01 | +0.27 |
| A2 | 2000 | 7.20 (0.58) | 1.12 | 0.90 [0.48, 1.59] | 0.98 | +0.29 |
| A24 | 2000 | 11.90 (0.72) | 1.30 | 1.27 [0.81, 1.85] | 1.14 | +0.18 |
| GL | 2000 | 22.15 (0.93) | 1.57 | 1.73 [1.73, 1.73] | 1.31 | +nan |
| GH | 2000 | 24.40 (0.96) | 1.66 | 1.97 [1.97, 1.97] | 1.40 | +nan |
| FD | 2000 | 7.05 (0.57) | 1.12 | 0.95 [0.58, 1.49] | 0.99 | +0.23 |
| U | 2000 | 4.30 (0.45) | 1.00 | 0.60 [0.36, 1.24] | 0.82 | +0.34 |
| GR (B periodogram x exp(1)) | 10000 | 21.59 (0.41) | 1.60 | 1.73 [1.06, 2.60] | 1.33 | +0.23 |
| GO (fixed amplitudes of 20 AR(24) draws, 500 each) | 10000 | 12.07 (0.33) | 1.29 | 1.23 [0.82, 1.60] | 1.12 | +0.17 |

B's eight largest periodogram bins (share of B's power; I_U / Ibar_U there):

j 4 (122 m): 0.224; 3.24, j 7 (69 m): 0.187; 0.88, j 11 (44 m): 0.099; 1.42, j 2 (243 m): 0.072; 0.20, j 5 (97 m): 0.062; 2.47, j 12 (40 m): 0.059; 6.38, j 3 (162 m): 0.042; 0.06, j 9 (54 m): 0.032; 0.27

