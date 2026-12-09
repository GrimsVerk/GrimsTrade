# tally-calendar-adapters: checks (before any rate)

Card `research/cards/tally-calendar-adapters.md`. Each gate on tally-r114's per-calendar adapter: every calendar on the gate's own rows and basis, every fitted dose column re-scaled within country on the fit's rows.

| Check | R117 | W115 | needed |
|---|---|---|---|
| 1 dose column vs the gate's design | 8.9e-16 (yes) | 0.0e+00 (yes) | < 1e-10 |
| 2 t at k = 0: adapter / own fit (gap); rows | -2.024825 / -2.024825 (1.8e-15); 2,873 (yes) | -1.314568 / -1.314568 (2.9e-15); 243 (yes) | < 1e-10; rows 2,873 / 243 |
| 2 record t (rounding) | -2.02 | -1.31 | to rounding |
| 3 the 40 calendars: largest gap to the gate's own calendar t; rows equal | 2.7e-15; yes | 2.0e-14; yes | < 1e-10, equal |
| 4 real-t calendar rank of 41: adapter / own / record | 15 / 15 / 15 | 2 / 2 / 2 | equal |
| 4 side check: adapter t (fitter side) / expected | -2.025 / -2.02 (yes) | -1.315 / -1.31 (yes) | equal to rounding |
| 5 hook vs the gate's own null re-scaling (5 paths) | 4.0e-15 (yes) | 1.0e-14 (yes) | < 1e-10 |
| row-calendar instances outside the k = 0 rows (over the 40) | 0 | 0 | planted term 0 there |

Found at the check (not foreseen in the card's check 1 wording): W115's gate divides its dose by the country SD without removing the country mean, the hook z-scores; check 1 compares the within-country deviations (the country intercepts absorb the mean, as the card says; checks 2, 3 and 5 compare t directly).

**R117 passes every check and goes on the per-calendar adapter.**
**W115 passes every check and goes on the per-calendar adapter.**
