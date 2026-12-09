# Card tally-calendar-adapters: R117 and W115 on R114's per-calendar adapter (one yardstick for the z-within-country gates); tally-9's equity readings re-read

Lane `tally-calendar-adapters` (2026-12-09, UTC; DEEPER follow-up of tally-r114, descriptive;
brief from desktop lead 2). **Card written and pushed before any number of this lane is
computed.** No strategy, no new gate, **nothing re-scored, no verdict or count change, no
mechanism resurrected, nothing adopted. Post hoc by construction:** R117 and W115 are known
fails, the tally is a descriptive reading of a run of known fails, and the choice to re-run
these two gates was made after every earlier tally's numbers were known. Every reading that
changes is labelled post hoc.

Known before the card (records only, no number of this lane): tally-7 (W115 enters; its own
re-scaled calendars differ from the k = 0-scaled ones by at most 0.041 in t, median 0.009; real-t
rank 2 of 41 under both; W115 power at r 1% 15.5%), tally-8 (R117 enters on the k = 0-scaled
adapter; its own re-scaled calendars differ by up to 0.545, median 0.121; rank 15 of 41 own / 16
k = 0 scale; R117 power at r 1% 18.1%), tally-9 (horizon map, cross-calendar check E, generic
Frechet chain; equity common r without W41 horizon-matched 0.47%, J3 0.58%, IR95 eleven 0.224 /
with additions 0.213, E-S2 1.52% / 0.474), tally-r114 (#528, merged: R114 on the per-calendar
adapter, power at r 1% 14.2%, below R117's on the old adapter at every r; every tally-8 and
tally-9 reading unchanged).

## Why

tally-r114 left a stated inconsistency: R114 runs on the per-calendar adapter
(`tallyr114.Rescaled`: each earlier-dose calendar fitted on the gate's own rows with its own
basis, every fitted dose column re-scaled within country on the fit's rows), while R117 (same 16
EC countries, same design, industry dose) and W115 (US + Japan lending standards, dose divided by
each country's SD on each calendar's rows) keep tally-7 / tally-8's draws on the k = 0 scale. The
R114 / R117 pair is bound (+0.57), so the Frechet minimum compares two curves measured with
different yardsticks, and R117 sits in the J3 minimum. This lane puts both on the same adapter.

## The adapters (before any power number)

**R117** (#491, `ecindustryrep1`): exactly R114's build with the gate's module swapped
(`ecindustryrep1.rows_of(inp, shift = s)`, `CTRL`, `SHIFTS`, `sentimenteu1.fit` / `design`).
Base design: tally-8's `_sentiment("R117")` (dose grid z within country over the k = 0 rows,
predicted b < 0, no flip, S draw not demeaned). Calendar s: rows R_s = `rows_of(inp, shift = s)`
held in one union row table with R_0; basis from the gate's own design on R_s (controls z within
country on R_s, country dummies); dose column = grid value at (country, m - s) z-scored within
country on R_s; DK 12 by month.

**W115** (#463, `lendstd1`): tally-7's `load_w115` base design (dose scaled by each country's SD
over the k = 0 rows, per-country c12 / rv controls and intercepts, DK 2 by quarter, no flip). Its
own calendars use a subset of the k = 0 rows (where the shifted dose exists; tally-7's check: rows
equal) and the same controls, so the calendar rows and basis are tally-7's; only the dose column
changes: z-scored within country on R_s (the gate divides by the country SD on R_s; the country
mean is absorbed by the country intercepts, so the t is the same; check 3 tests this).

**Hook, both gates:** the same as R114's: every fitted dose column (k = 0, the 40 calendars, the
IAAFT surrogates, the nested S draws) z-scored within country on the fit's own rows. **Planted
term:** the surrogate dose at the row's own period (lag 0, not re-scaled), 0 where that dose is
undefined (R117: none expected, tally-8 found 0 rows outside R_0; W115: none, its calendars are
subsets of R_0). Slope beta from the k = 0 rows (`beta_for`), as every gate.

**Checks** (per gate; if one fails, that gate stays on its stored draws, the record says why, and
the lane stops for that gate): (1) the adapter's k = 0 dose column equals the gate's own design
column (1e-10); (2) adapter t at k = 0 equals the gate's own fit (`sentimenteu1.fit` /
`lendstd1.fit`) to **1e-10**, the record (R117 -2.02, W115 -1.31) to its rounding, rows 2,873 /
243; (3) **each of the 40 calendars**: adapter t equals the gate's own calendar t
(`sentimenteu1.fit(rows_of(shift = s))` / `lendstd1.calendars`) to **1e-10** with equal rows;
(4) real-t calendar rank of 41 on the adapter equals the gate's own (R117 15 of 41 on the
predicted side; W115 2 of 41, `rank_low`) and the side check holds; (5) on a few shared-phase
paths the hook equals the gate's own null re-scaling (R117: `ecindustryrep1.s_null`'s
`zscore_within`; W115: `lendstd1.scale` on the k = 0 rows) to 1e-10.

## Draws

PS cell, rule (d) (need 2 of 41), the tally grid, **1,000 draws**, nested S 1,000, IAAFT 40 x 30,
batches of 25, by `tallyr114.batch_stats`. **Seeds: each gate's own earlier seeds** (R117 SEED
3628, gate index 25, as tally-8; W115 SEED 3627, gate index 20, as tally-7), so the outer
surrogate doses, IAAFT and S streams are the same as in the stored draws and the change is the
adapter alone (paired). Cache `tally-calendar-adapters/` (per-draw summaries only). Per-draw V on
tally-4's own-lag map with the re-scaled k = 0 dose (check A0 against the cached t at r 0 and
r 1%; per year 12 / 4). At most 3 worker processes, BLAS threads 1. Size at r 0 printed; above
6% is named. The stored tally-7 / tally-8 draws are kept, not overwritten.

## Dependence

Check E is a property of the real doses, not of the adapter: every same-calendar and
cross-calendar binding of tally-7, tally-8, tally-9 and tally-r114 stands unchanged (R117 with
R111, R114, R106; W115 with the joint five and R111). Horizon-map parameters (tally-9's
`hmap.json`, from the real dose and outcome) stand unchanged.

## Readings (tally-9's, with R114 in as tally-r114's reading B)

By tally-9's own pieces (generic Frechet tree in its order, R114 added last as in tally-r114,
horizon map, its bindings plus R114's): equity common r (without W41, horizon-matched: the
headline; ordinary; calibrated; as carded; E-S2; without R111, post hoc), J3 main / S1 and
tally-2's calibrated eight, equity IR95 (eleven, with additions, without W41, with additions
without W41, E-S2).

- **Baselines (gap 0 required, else nothing is reported until explained):** stored draws, no
  R114 against `results/tally-9.json`; stored draws with R114 against `results/tally-r114.json`
  reading B.
- **Steps:** R117 adapted only; W115 adapted only; both (the headline). Also shown: both adapted
  without R114 (tally-9's set).
- **Change table** against the baseline; "a headline moves" = more than 10%, or a change in
  SUMMARY's quoted rounding.
- **Monte Carlo error:** 2,000 resamples of the two adapted gates' draws, the rest fixed (5% /
  median / 95%), on the HM common r without W41, J3 main, IR with additions, IR eleven.
- **Leave one out** (25% line): tally-9's three readings (HM common r without W41, IR eleven,
  IR with additions), R114 in the list.
- Per gate: power at r 0 / 0.5 / 1 / 2 / 4%, r50, IR at r 1%, old adapter against new, and the
  R114 / R117 comparison on one yardstick (where R114's curve lies relative to R117's).

Bond: no gate changes; not re-read.

## Guesses (before any number)

- Both adapters reproduce to under 1e-12; ranks 15 / 2 of 41 on both.
- W115: power changes by under 1 point at every r (its re-scale gap was 0.041 at most).
- R117: power at r 1% between 13% and 20% (from 18.1%); R114 still at or below R117 at most grid
  points, but no longer at every one.
- Readings: W115 changes nothing (it sits inside min(F5, W115), F5 far lower). R117 sits inside
  the chained minimum in the common-r and IR readings: change 0 there. J3 main moves by 0-5%.
  No headline moves by more than 10%.

## Tests (offline)

`tests/test_tallycaladapt.py`: the hook on a toy panel with country intercepts gives the same t
as dividing by the country SD (W115's scale); the generalised build's pieces with the identity
hook equal `panelpower1.batch_stats` (as tally-r114's test, for the W115 path on the base panel);
the change-table helper (relative change, headline-moves rule).

## Record

`research/tally-calendar-adapters.md` (plain verdict line, proposed SUMMARY wording),
`results/tally-calendar-adapters-check.md`, `results/tally-calendar-adapters.md` / `.json`, one
`note` row in `tries.md` (eleven cells), a DONE line in `next-steps.md`. No gate row, no count
change.
