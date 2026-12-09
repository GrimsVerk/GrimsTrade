# tally-calendar-adapters: results, 2026-12-09 12:31 UTC

Card `research/cards/tally-calendar-adapters.md`; checks `results/tally-calendar-adapters-check.md`. Post hoc, descriptive. Adapted gates (per-calendar adapter, 1,000 PS draws on each gate's earlier seeds): ['R117', 'W115'].

**Family readings: withheld under p8-exit-1 section 5.1** (tally-9's pieces read the cached draws and curves of W50 and the joint five, built from P8-origin files). This file holds per-gate numbers only.

## Per gate: rule (d) power, %, old adapter (k = 0 scale) against new (per calendar)

| Gate | adapter | r 0% | r 0.5% | r 1% | r 2% | r 4% | r50 | IR at r 1% | mean t at r 0 | A0 gaps |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| R117 | old | 2.9 | 11.6 | 18.1 | 29.7 | 49.5 | > 4% | 0.400 | -0.05 | 0e+00 / 0e+00 |
| R117 | new | 3.4 | 10.5 | 15.8 | 24.7 | 40.2 | > 4% | 0.358 | -0.04 | 0e+00 / 0e+00 |
| W115 | old | 2.0 | 10.1 | 15.5 | 30.3 | 57.3 | 3.45% | 0.255 | +0.05 | 0e+00 / 0e+00 |
| W115 | new | 2.0 | 10.3 | 15.3 | 30.5 | 57.8 | 3.43% | 0.255 | +0.05 | 0e+00 / 0e+00 |
| R114 | per calendar (tally-r114) | 1.8 | 8.7 | 14.2 | 25.7 | 47.5 | > 4% | 0.330 | +0.03 | 0e+00 / 0e+00 |

R114 minus R117 pass rate, points, on the tally grid (r: 0%, 0.25%, 0.5%, 0.75%, 1%, 1.25%, 1.5%, 2%, 3%, 4%): R117 old adapter -1.1, -3.2, -2.9, -3.8, -3.9, -4.8, -4.9, -4.0, -2.7, -2.0; R117 per calendar -1.6, -3.0, -1.8, -1.3, -1.6, -1.4, -0.7, +1.0, +5.2, +7.3. R114 above R117 (per calendar) at r = [0.02, 0.03, 0.04].

## Cache files read by this report

| cache folder | files | written by |
|---|---|---|
| `tally-calendar-adapters/` | check-ok.json | this lane, `tallycaladapt.py check` |
| `tally-calendar-adapters/` | R117-NNN.npz, W115-NNN.npz (40 each) | this lane, `tallycaladapt.py run` |
| `tally-calendar-adapters/` | A-R117.npz, A-W115.npz | this lane, `tallycaladapt.py a` |
| `tally-8/` | R117-NNN.npz (40), A-R117.npz | tally-8 (#505), R117's own design |
| `tally-7/` | W115-NNN.npz (40), A-W115.npz | tally-7, W115's own design |
| `tally-r114/` | R114-NNN.npz (40), A-R114.npz | tally-r114 (#528), R114's own design |
