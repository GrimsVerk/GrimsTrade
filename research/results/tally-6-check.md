# tally-6 (S3): checks before any rate, 2026-12-08 00:41 UTC

## Reproduction (card checks 1-3), every gate

Adapter t on the gate's predicted side (y negated for gates predicted positive, so the adapter's t is -1 x the gate's; shown here back on the gate's sign).

| Gate | rows (record) | DK lags | controls | record t | gate's own fit t | adapter t | abs diff to own fit | shifted calendars: max abs diff (rows equal) | dose acf1 | fitter-side t (side right) | reproduces |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---|---|
| W41 | 9,300 (9,300) | 6 | 3 | -1.74 | -1.737233 | -1.737233 | 6.7e-16 | 1.8e-15 (yes; 40 shifts) | +0.01 | +1.7372 (yes) | **yes** |
| W41n | 305 (305) | 2 | 2 | -1.27 | -1.273018 | -1.273018 | 8.9e-16 | 2.2e-15 (yes; 20 shifts) | -0.02 | -1.2730 (yes) | **yes** |
| W50 | 534 (534) | 1 | 2 | +0.39 | +0.392313 | +0.392313 | 1.3e-15 | 1.1e-15 (yes; 12 shifts) | -0.14 | -0.3923 (yes) | **yes** |
| W63 | 2,461 (2,461) | 18 | 2 | -0.70 | -0.697463 | -0.697463 | 2.9e-15 | 1.3e-13 (yes; 40 shifts) | +nan | +0.6975 (yes) | **yes** |
| W66 | 2,461 (2,461) | 18 | 2 | -1.59 | -1.592055 | -1.592055 | 3.2e-14 | 5.9e-14 (yes; 40 shifts) | +nan | +1.5921 (yes) | **yes** |
| W70 | 2,471 (2,471) | 18 | 2 | -2.49 | -2.490524 | -2.490524 | 2.7e-15 | 4.2e-14 (yes; 40 shifts) | +nan | +2.4905 (yes) | **yes** |
| W76 | 1,614 (-) | 18 | 2 | +2.67 | +2.674231 | +2.674231 | 1.3e-15 | 4.0e-15 (yes; 40 shifts) | +0.89 | -2.6742 (yes) | **yes** |
| R76 | 1,616 (-) | 18 | 2 | +1.25 | +1.249094 | +1.249094 | 2.9e-15 | 1.3e-14 (yes; 40 shifts) | +nan | -1.2491 (yes) | **yes** |
| W78 | 1,351 (-) | 18 | 2 | -0.35 | -0.349751 | -0.349751 | 3.3e-16 | 5.8e-15 (yes; 40 shifts) | +0.90 | +0.3498 (yes) | **yes** |

## Check E: real pooled dose correlation of the equity pairs sharing a calendar

| Pair | rho | common cells | >= 0.20 (bound in main) |
|---|---:|---:|---|
| W41n-W38 | +0.061 | 451 | no |
| W41n-W39 | -0.038 | 574 | no |
| W50-W57 | +0.008 | 489 | no |

## Check 3: bond doses, real pooled correlation against the mean of 200 joint draws (doses: W63, W66, W76, R76, W78; W70 uses W66's dose)

| Pair | common cells | real | J2 mean | J mean | J2 within 0.10 | J within 0.10 |
|---|---:|---:|---:|---:|---|---|
| W63-W66 | 4,122 | +0.073 | +0.079 | +0.078 | yes | yes |
| W63-W76 | 1,453 | +0.083 | +0.096 | +0.050 | yes | yes |
| W63-R76 | 1,526 | +0.065 | +0.087 | +0.058 | yes | yes |
| W63-W78 | 1,048 | -0.019 | -0.029 | -0.008 | yes | yes |
| W66-W76 | 1,453 | -0.147 | -0.197 | -0.099 | yes | yes |
| W66-R76 | 1,526 | +0.233 | +0.249 | +0.201 | yes | yes |
| W66-W78 | 1,048 | +0.024 | +0.039 | -0.005 | yes | yes |
| W76-R76 | 0 | - | - | - | n/a | n/a |
| W76-W78 | 1,406 | -0.306 | -0.391 | -0.157 | yes | NO |
| R76-W78 | 0 | - | - | - | n/a | n/a |

Check 3 (J2, main) passes: **yes**.

Gates entering: W41, W41n, W50, W63, W66, W70, W76, R76, W78; dropped: none.

## S1 / S2: the new runs use tally-3's (and tally-joint-1's) draws

| Draws | n (new / old) | sd_w max gap | betas max gap | t(r 0): max abs(new + old) | planted shift t(0) - t(r): max gap | S1 | S2 |
|---|---|---:|---:|---:|---:|---|---|
| W41-PS | 1,000 / 1,000 | 0.0e+00 | 0.0e+00 | 0.0e+00 | 1.1e-14 | yes | yes |
| W41n-PS | 1,000 / 1,000 | 0.0e+00 | 0.0e+00 | 0.0e+00 | 2.7e-15 | yes | yes |
| W50-PS | 1,000 / 1,000 | 0.0e+00 | 0.0e+00 | 0.0e+00 | 3.6e-15 | yes | yes |
| W63-J2 | 1,000 / 1,000 | 0.0e+00 | 0.0e+00 | 0.0e+00 | 1.8e-15 | yes | yes |
| W66-J2 | 1,000 / 1,000 | 0.0e+00 | 0.0e+00 | 0.0e+00 | 1.8e-15 | yes | yes |
| W70-J2 | 1,000 / 1,000 | 0.0e+00 | 0.0e+00 | 0.0e+00 | 1.8e-15 | yes | yes |
| W76-J2 | 1,000 / 1,000 | 0.0e+00 | 0.0e+00 | 0.0e+00 | 1.8e-15 | yes | yes |
| R76-J2 | 1,000 / 1,000 | 0.0e+00 | 0.0e+00 | 0.0e+00 | 2.7e-15 | yes | yes |
| W78-J2 | 1,000 / 1,000 | 0.0e+00 | 0.0e+00 | 0.0e+00 | 2.2e-15 | yes | yes |
| W63-J | 1,000 / 1,000 | 0.0e+00 | 0.0e+00 | 0.0e+00 | 1.8e-15 | yes | yes |
| W66-J | 1,000 / 1,000 | 0.0e+00 | 0.0e+00 | 0.0e+00 | 1.8e-15 | yes | yes |
| W70-J | 1,000 / 1,000 | 0.0e+00 | 0.0e+00 | 0.0e+00 | 2.2e-15 | yes | yes |
| W76-J | 1,000 / 1,000 | 0.0e+00 | 0.0e+00 | 0.0e+00 | 1.8e-15 | yes | yes |
| R76-J | 1,000 / 1,000 | 0.0e+00 | 0.0e+00 | 0.0e+00 | 2.2e-15 | yes | yes |
| W78-J | 1,000 / 1,000 | 0.0e+00 | 0.0e+00 | 0.0e+00 | 2.2e-15 | yes | yes |
| W41n-J3 | 1,000 / 1,000 | 0.0e+00 | 0.0e+00 | 0.0e+00 | 2.7e-15 | yes | yes |
