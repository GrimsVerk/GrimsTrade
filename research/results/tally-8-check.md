# tally-8: adapter and dependence checks (before any power number)

| Gate | rows (record) | DK lags | controls | record t | gate's own fit t (its fitter) | adapter t (same orientation) | gap to own fit | shifted calendars: max gap (rows equal) | side check: adapter t on the fitter's side, expected | reproduces |
|---|---|---:|---:|---:|---:|---:|---:|---|---|---|
| R106 | 1,095 (1095) | 2 | 3 | -1.09 | +1.085239 | +1.085239 | 4.4e-15 | 1.2e-14 (yes; 40 shifts) | +1.085, +1.09 (yes) | **yes** |
| R111 | 5,791 (5791) | 2 | 3 | +1.47 | +1.469914 | +1.469914 | 1.7e-14 | 4.8e-13 (yes; 40 shifts) | -1.470, -1.47 (yes) | **yes** |
| R114 | 2,864 (-) | 12 | 4 | -2.10 | -2.098655 | -2.098655 | 1.3e-15 | 2.1e-15 (yes; 40 shifts) | -2.099, -2.10 (yes) | **NO** |
| R117 | 2,873 (2873) | 12 | 4 | -2.02 | -2.024825 | -2.024825 | 1.8e-15 | 3.6e-15 (yes; 40 shifts) | -2.025, -2.02 (yes) | **yes** |
| W121 | 9,225 (9225) | 12 | 3 | +0.52 | +0.519978 | +0.519978 | 1.1e-16 | 6.7e-15 (yes; 40 shifts) | -0.520, -0.52 (yes) | **yes** |

R106 prints -t of its fitter (record -1.09 = fitter +1.09).
- R111: its own calendars (own rows; R114 / R117 re-scaled) against the adapter's (k = 0 scale, k = 0 rows): largest gap 0.042, median 0.015; real t's rank 4 of 41 (own) / 4 of 41 (k = 0 scale): same side of the rank line; its own calendars use 520 rows in all (over the 40) that the k = 0 rows lack.
- R114: its own calendars (own rows; R114 / R117 re-scaled) against the adapter's (k = 0 scale, k = 0 rows): largest gap 0.622, median 0.140; real t's rank 1 of 41 (own) / 4 of 41 (k = 0 scale): DIFFERENT SIDE of the rank line; its own calendars use 1438 rows in all (over the 40) that the k = 0 rows lack.
- R117: its own calendars (own rows; R114 / R117 re-scaled) against the adapter's (k = 0 scale, k = 0 rows): largest gap 0.545, median 0.121; real t's rank 15 of 41 (own) / 16 of 41 (k = 0 scale): same side of the rank line; its own calendars use 0 rows in all (over the 40) that the k = 0 rows lack.

## Check E: real pooled dose correlation on common cells

| New gate | with | rho | common cells | combination (abs(rho) >= 0.20 on >= 30 cells: bound) |
|---|---|---:|---:|---|
| R106 | W38 | +0.073 | 855 | independent |
| R106 | W39 | +0.305 | 1839 | bound |
| R106 | W41n | +0.115 | 503 | independent |
| R106 | R53 | +0.023 | 1154 | independent |
| R106 | W64 | -0.278 | 878 | bound |
| R106 | R64 | +nan | 0 | independent |
| R106 | R106b | +0.381 | 408 | bound |
| R111 | R117 | -0.436 | 272 | bound |
| R111 | W121 | -0.029 | 2780 | independent |
| R111 | W41 | +0.048 | 2832 | independent |
| R117 | W121 | +nan | 0 | independent |
| R117 | W41 | +nan | 0 | independent |
| W121 | W41 | -0.017 | 22673 | independent |

Entering: R106, R111, R117, W121; dropped: R114.
