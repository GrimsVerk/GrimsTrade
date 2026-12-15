# Card: gate-size-deeper-1 (size of the FULL kill-only rule under #618's four noise cells)

Methods lane `gate-size-deeper-1`, 2026-12-15 (UTC), lead 4 (DEEPER follow-up of #618
`gate-size-persist-1`, its first follow-up). Branch from `main` 5eb2e15d. Simulation only, on the
gates' own captured designs; synthetic outcome noise; **no outcome series read, no new gate, no
verdict, nothing re-scored, no count change, no SUMMARY figure changed**, no download. This card
is committed and pushed **before any number of this lane is computed**. Under the CoS ruling of
2026-12-15 a size check flags only: a flagged PASS needs a replication before anyone leans on it.

## Question

#618 measured the size of t >= 2 alone in four noise cells, and t >= 2 plus the calendar rank
(rule (b)) in two. Every kept gate's kill-only rule also needed its dose-surrogate rank and, for
some rows, the #284 joint (shared-phase) null. What is the size of the FULL rule (every condition
the gate had that can be simulated on its design) in the same four cells?

## Rows

- **The 47 rows #618 lists with a surrogate, #284 or permutation condition** (its parser's
  value-type column in `results/gate-size-persist-1.json`): W102, W97, W49, W87, W116, W46, W47,
  W122, W121, W88, W93, W106, W44, W84, W72, W85, W96, W45, W77, W43, W114, W117, R114, W79, W86,
  W118, W113, W60, W89, W112, W126, R117, W61, W103, W104, W107, W69, W125, W64, R53, R45, W65,
  R64, W128, W57, W127, R106b (three of them below dose acf1 0.5: run anyway, marked).
- **Plus the three kill-only passes whose full rule is t >= 2 and the calendar rank only**:
  W32, W36, W111 (their full rule = #618's rule (b), here in all four cells).
- **Order** (time limit): the six kill-only passes first (W32, W36, W45, W111, W114, W117), then
  the rest by dose acf1, largest first; the large two-way #284 panels (W121, W126) last. Anything
  not run is recorded as "not run (time)".
- **Not modelled**: W64 and R64 (calendar-year permutations plus a tercile book with a block
  bootstrap; the book is not a DK t): recorded as "not run (rule not modelled)".
- Designs load only as #618 loads them (`gatesizepersist1.setup`: `powerfloor1.load_built`,
  W96's open copy, W97 / W102 held-rows-cure-4 open-copy pickles), under
  `research/lib/p8audit.py` with `GRIMSTRADE_P8_REPRODUCE` unset. Design only (dose grids,
  calendars, DK lags, effects); the outcome and controls are replaced by zeros before any use,
  as #618's rule (b). Never P8 / P0 raw, never P2. A refusal is reported, not worked around.

## Method

Per null draw, synthetic noise from `powercalib1.synth_noise` on the panel's own rows (#618's
cells, common share 0.40): **Gaussian**, **t(4)**, **slow20** (stress), **stale**. On that noise:

1. **t condition**: the DK t of the design's dose at k = 0 at or past 2 on the predicted side
   (the negative side, as #618's `rank_pass`).
2. **Calendar rank**: rank of t0 among the t's at each recovered shift <= need of 1 + K
   (gate-power-2's `need_of`), where the design has >= 20 recovered shifts (as #618). Where it
   has fewer, the calendar condition is **not modelled** and the row's figure is an upper bound
   on its full rule (it can only remove passes); marked.
3. **Dose-surrogate rank** (rows whose gating surrogate family is phase or IAAFT): 40 surrogates
   of the design's own dose grid, per market over its defined periods, family as the gate's
   gating family (phase: `gatenull4.phase_surr_batch`; IAAFT: `gatenull6.iaaft_batch`, 50
   rounds; multivariate shared-phase where the gate used it, W118), rank of t0 among the
   surrogates' t's on the same noise <= 2 of 41.
4. **#284 joint null** (rows whose #284 / shared-phase condition gates; W122's 1,000 phase
   surrogates likewise): shared-phase surrogates (`paneldksize1.shared_phase`, not re-demeaned,
   as W73's #284 row). **Departure for time, fixed now**: 200 surrogates and rank <= 10 of 201
   (4.98%) instead of 1,000 and the 5% level of the original.

Surrogates are drawn afresh for every batch of 200 null draws (so the figure averages over the
surrogate sets, where the gate drew one set once). **Draws: 10,000 per row and cell** (Monte
Carlo SE about 0.15 points at 2.3%); seed [4242, 3, D, M, cell]. The full-rule pass needs every
modelled condition. Reported per row and cell: the full rule's size, the t condition alone on the
same draws (a check against #618), and the full rule without the surrogate / #284 condition
(rule (b), a check against #618's rule (b) in Gaussian and slow20).

## Flag rule (as #618 / #625, fixed now)

- **Nominal**: 2.275% (the t condition's one-sided level; the full rule, an intersection with
  rank conditions, should sit at or under it under a null the ranks respect).
- **Flagged**: the full rule's size above **2 x nominal (4.55%)** in a **non-stress** cell
  (Gaussian, t(4) or stale), point estimate, MC SE shown.
- **Stress note** (not a flag): slow20 above 2 x nominal, or above 2 x the row's own Gaussian
  size, with the non-stress cells under 2 x nominal.
- **Attribution**: every cell is also shown as a ratio to the row's own Gaussian size; a row
  already above 2 x nominal under Gaussian noise is a short-sample or design effect, not a slow
  part.
- A flag or note is a finding for the lead and the CoS: no verdict, count or SUMMARY figure
  changes; a flagged PASS (none of these rows is a standing PASS) would need a replication.

## Compute and custody

At most 3 worker processes, one BLAS thread each, no GPU; per-row outputs in
`<cache>/gate-size-deeper-1/` (not committed). Code `research/lib/gatesizedeeper1.py`, pure parts
tested offline. Results `research/results/gate-size-deeper-1.md` / `.json`; record
`research/gate-size-deeper-1.md` with this card's rule at the top; one tries.md methods-note row.
