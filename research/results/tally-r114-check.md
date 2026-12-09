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

## Check E across calendars (for reading B; tally-9's aggregation, outcome-start aligned; sensitivities: last month only, moved +1 / -1 period, shown, do not decide)

| Gate | with | kind | rho | cells | combination | sensitivities rho (cells) |
|---|---|---|---:|---:|---|---|
| R114 | W53 | monthly -> quarterly | - | 0 | independent | - (0); - (0); - (0) |
| R114 | W54 | monthly -> quarterly | - | 0 | independent | - (0); - (0); - (0) |
| R114 | W55 | monthly -> quarterly | - | 0 | independent | - (0); - (0); - (0) |
| R114 | W56 | monthly -> quarterly | - | 0 | independent | - (0); - (0); - (0) |
| R114 | W59 | monthly -> quarterly | - | 0 | independent | - (0); - (0); - (0) |
| R114 | W115 | monthly -> quarterly | - | 0 | independent | - (0); - (0); - (0) |
| R114 | W38 | monthly -> annual | - | 0 | independent | - (0); - (0); - (0) |
| R114 | W39 | monthly -> annual | +0.377 | 34 | bound | +0.52 (34); +0.45 (33); +0.32 (35) |
| R114 | W57 | monthly -> annual | - | 0 | independent | - (0); - (0); - (0) |
| R114 | W41n | monthly -> annual | - | 0 | independent | - (0); - (0); - (0) |
| R114 | W50 | monthly -> annual | - | 0 | independent | - (0); - (0); - (0) |
| R114 | R106b | monthly -> annual | -0.225 | 13 | independent | -0.29 (13); -0.50 (12); +0.14 (14) |
| R114 | R106 | monthly -> annual | -0.015 | 35 | independent | -0.09 (35); -0.18 (34); +0.12 (36) |
| R114 | R53 | monthly -> annual | -0.285 | 36 | bound | -0.30 (36); -0.26 (35); -0.23 (37) |
| R114 | W64 | monthly -> annual | - | 0 | independent | - (0); - (0); - (0) |
| R114 | R64 | monthly -> annual | - | 0 | independent | - (0); - (0); - (0) |
| R114 | W125 | monthly -> annual | -0.011 | 36 | independent | +0.15 (36); +0.30 (35); -0.27 (37) |
