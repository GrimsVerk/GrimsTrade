# tally-7: adapter and dependence checks (before any power number)

| Gate | rows (record) | DK lags | controls | record t | gate's own fit t | adapter t (gate orientation) | gap to own fit | shifted calendars: max gap (rows equal) | side check: adapter t on the fitter's side, expected | reproduces |
|---|---|---:|---:|---:|---:|---:|---:|---|---|---|
| W115 | 243 (243) | 2 | 4 | -1.31 | -1.314568 | -1.314568 | 2.7e-15 | 2.2e-14 (yes; 40 shifts) | -1.315, -1.31 (yes) | **yes** |

W115's own re-scaled calendars against the k = 0 scale: largest gap 0.041, median 0.009; real t's rank 2 of 41 (own) / 2 of 41 (k = 0 scale).

| R106b | 416 (416) | 2 | 3 | -2.68 | -2.677586 | -2.677586 | 4.4e-16 | 2.8e-15 (yes; 8 shifts) | +2.678, +2.68 (yes) | **yes** |

## Check E: real pooled dose correlation on common cells

| New gate | with | rho | common cells | combination (|rho| >= 0.20 on >= 30 cells: bound) |
|---|---|---:|---:|---|
| R106b | W38 | +nan | 0 | independent |
| R106b | W39 | +0.117 | 431 | independent |
| R106b | W41n | +nan | 0 | independent |
| W115 | W53 | withdrawn (P8-origin, p8-exit-1) | withdrawn (P8-origin, p8-exit-1) | bound (stays: conservative default) |
| W115 | W54 | withdrawn (P8-origin, p8-exit-1) | withdrawn (P8-origin, p8-exit-1) | bound (stays: conservative default) |
| W115 | W55 | withdrawn (P8-origin, p8-exit-1) | withdrawn (P8-origin, p8-exit-1) | bound with the five as one block (as used; conservative default) |
| W115 | W56 | withdrawn (P8-origin, p8-exit-1) | withdrawn (P8-origin, p8-exit-1) | bound (stays: conservative default) |
| W115 | W59 | -0.137 | 232 | independent |

Entering: W115, R106b; dropped: none.
