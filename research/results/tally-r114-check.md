# tally-r114: checks (before any rate)

Card `research/cards/tally-r114.md`. R114's adapter with each calendar on its own rows and basis and every fitted dose re-scaled within country on the fit's rows.

| Check | value | needed | ok |
|---|---|---|---|
| 1 dose column vs the gate's design | 8.9e-16 | < 1e-10 | yes |
| 2 t at k = 0: adapter / own fit | -2.098655 / -2.098655 (gap 1.8e-15); rows 2,864 | < 1e-10; 2,864; record -2.10 | yes |
| 3 the 40 calendars: largest gap to the gate's own fit | 2.1e-15; rows equal: yes | < 1e-10, equal | yes |
| 4 real-t rank of 41: adapter / own | 1 / 1 | equal | yes |
| 4 side check: adapter t (fitter side) / expected | -2.099 / -2.10 | equal to rounding | yes |
| 5 hook vs the gate's own S-null re-z-scoring (5 paths) | 3.6e-15 | < 1e-10 | yes |

Row-calendar instances outside the k = 0 rows (over the 40): 1,438 (planted term 0 there, card).

**R114 passes every check and enters.**

## Check E (tally-8's, same calendar, monthly)

| New gate | with | rho | common cells | combination (abs(rho) >= 0.20 on >= 30 cells: bound) |
|---|---|---:|---:|---|
| R114 | R111 | -0.313 | 272 | bound |
| R114 | R117 | +0.574 | 5534 | bound |
| R114 | W121 | +nan | 0 | independent |
| R114 | W41 | +nan | 0 | independent |
