# Card: power-floor-1 (R1's synthetic critical-value floor for every kept power row; the R1 power column and its aggregate over all kept rows)

Methods lane `power-floor-1`, 2026-12-15 (UTC), lead 4 (DEEPER). Branch from `main` a62ed8a4,
PR #591. Descriptive and **post hoc by construction** (every row is a past gate): no gate, no
verdict, nothing re-scored, **no count change**, no download. This card (a design note) is
committed and pushed **before any number of this lane is computed**.

## Why

CoS ruling R1 (`docs/DECISIONS.md`, with its dated note): a power guard is read on the pooled
per-year IR, by simulation of the design, the lower of the mean-t and direct-Sharpe readings,
against the larger of the design's real-null critical value and its synthetic one
(`powercalib1.design_power`, at least 100,000 null draws; a floor). gate-power-4 (#570) computed
the synthetic value (`c_syn`) for its six rows only. power-scale-recompute-1 (#578) rebuilt 67
kept rows with the real-null value (`c_own`) but no `c_syn`. So the R1 column (critical value
`max(c_own, c_syn)`) covers six rows. held-rows-rebuild-3 (#589) brought W96 back on an open
copy, with no pooled draws. This lane fills both gaps.

## Rows (fixed here)

- **power-scale-recompute-1's 67 rows** (`results/power-scale-recompute-1.json`, every row's
  reproduction passed). Their 20,000 cached draws (`<cache>/power-scale-recompute-1/<id>.npz`,
  `<id>-direct.npz`) are read as they are; only `c_syn` is new.
- **gate-power-4's six rows** (W121, W125-W128, W115), from that lane's cache
  (`<cache>/gate-power-4/pooled/`), recomputed by the same functions; they must equal the
  recorded `r1_pooled` figures (else reported, not replaced).
- **W96's open copy** (held-rows-rebuild-3's pickled design `<cache>/held-rows-rebuild-3/designs/
  W96.pkl`, built from BEA's own table, no P8 path): it is not among the 67 (it was held when
  #578 ran), so it gets new pooled draws by `powerscale1`'s method unchanged (20,000 shared-phase
  draws with the design's own seed, true-position t and direct Sharpe; the first 1,000 are
  gate-power-2's draws) plus `c_syn`. Reproduction: the count of the first 1,000 draws with
  t >= 3.19 at r 1% and 4% must equal the recorded `bar_family` count (`results/gate-power.json`,
  W96) exactly; if not, W96 is reported and left out.
- **Out, as before:** the 14 custody-held rows except W96 (W48 stays held, lead's ruling on #589),
  R36 and W50 / W53-W55 (withdrawn), the P0-held rows (gate-power-4's CoS ruling; nothing under
  `gate-power-4/p0-held-2026-12-15/` is read), the 10 rows refused by the code gate (W56, W74 and
  `snaps.GP2_UNTOUCHED_P8_RUN`), and the 7 kept rows with no period calendar (W105, W109, W110,
  W120, W123, R123, W124). So **74 rows** at most. A row whose design cannot be rebuilt is
  reported and stays out.
- **P8 rule.** Designs are loaded only through `gatepower2.load` / `gatepower3.load` (they call
  `snaps.p8_guard`) and refused for any id in `powerscale1.OUT` before a load; W96 only from its
  open-copy pickle. Every run is under the audit hook (`uv run python -I research/lib/p8audit.py
  research/lib/powerfloor1.py ...`), `GRIMSTRADE_P8_REPRODUCE` unset. A refusal is reported, not
  worked around.

## Method (fixed here)

1. **c_syn per design** = `gatepower4.syn_crit(grid, ppy, lags, effects, 100_000)` (equal to
   `powercalib1.design_power(...)["null_crit"]` draw for draw; offline test on main), the
   (1 - 0.10/150) quantile of 100,000 synthetic null t's: the design's own dose grid (true rows
   at k = 0, `gatepower4.dose_grid`; DK periods x markets, NaN elsewhere), synthetic noise
   (design_power's default cell), the design's own DK lags, `ppy` = round(DK periods / years),
   seed `[powercalib1.SEED, T, M]` as design_power. **Effects:** `two-way` if the design's own
   k = 0 projection spans its period dummies (a random combination of period dummies leaves a
   residual below 1e-8 of its norm after the projection), else `market` (market dummies; one
   market = an intercept). Controls are not carried (as in gate-power-4). Where a design has
   more rows than grid cells (two rows on one period-market cell), the cell count is reported
   and the grid keeps the first; flagged in the table.
2. **R1 column per row** = `gatepower4.r1_figures(t, sharpe, years, c_syn)`: rules (a) the bar
   3.209, (b) `c_own`, (c) **R1's value `c_r1 = max(c_own, c_syn)`**, power at pooled per-year IR
   0.15 and 0.30 by linear interpolation along the r grid, per rule the **lower** of the mean-t
   and direct-Sharpe readings (the one present if the other does not reach the IR).
3. **Aggregate over all kept rows** (the deciding figures), on the lower reading at IR 0.15 and
   0.30, for rules (a), (b), (c): rows reaching the IR, rows >= 50%, median, expected passes (the
   sum of powers: passes expected if every gate carried that IR). **Classes** (R1 analogues of
   gate-power-2's): *realistic* = rule (c) lower power >= 50% at IR 0.15; *moderate* = not
   realistic and >= 50% at IR 0.30; *large only* = the rest (including rows whose grid does not
   reach 0.30). Also the count of rows >= 70% at IR 0.30 (the guard bar). Shown beside: the
   same by set (the 67 / gate-power-4's six / W96), and how many rows' critical value moves: rows
   with `c_syn > c_own` (the floor binds) and rows with `c_own` below the bar whose `c_r1` is
   above it.
4. **Finer r grid (#578 follow-up, if cheap: at most about 15 minutes per row with 3 workers).**
   For the sparse event rows W41, W40, W18 the first coarse grid step is far above IR 0.30 on the
   mean-t reading. New draws by `powerscale1`'s method (same design, same seed, same 20,000 draws)
   on r = 0, 1e-6, 2.5e-6, 5e-6, 1e-5, 2.5e-5, 5e-5, 1e-4, 2.5e-4, 5e-4, 1e-3, 2.5e-3, 5e-3,
   0.01, 0.02, 0.04 (t and direct Sharpe). Reproduction: the r = 0 t's equal the cached ones
   (relative 1e-9) and the pass counts at the bar at r 0.25%, 0.5%, 1%, 2%, 4% equal the cached
   draws' counts exactly. **Where this runs and reproduces, the fine-grid figures are the
   deciding ones for these three rows** in the aggregate; the coarse-grid aggregate is shown
   beside it. If not run, the coarse figures stand and the record says so.
   *Dated note 2026-12-15 (lead's call after the review of #591, after the first numbers):* W126
   (gate-power-4's row, first coarse step at mean-t IR 1.07 with 93.7% power) gets the same fine
   grid on gate-power-4's draws; the reproduction compares the t's directly; the fine figure decides.
5. **CPU**: 3 worker processes, set explicitly, one BLAS thread each; no GPU. Checkpoint: one
   cache file per design and job (`<cache>/power-floor-1/`), so a cut-off loses at most one design.

## gatepower4 nits (review of #570; no number changes)

- Module docstring: add the `pooled` subcommand.
- `pooled_report`'s reproduction check allowed 0.001 (one draw in 1,000) while the record says
  "equals": make it exact (equal draw counts out of 1,000). This lane's check is exact too.

## What would change the reading

Nothing here changes a verdict or a count. If the floor binds on many rows, the all-rows R1
medians fall below the rule (b) medians of #578; if it rarely binds, R1's column is close to
rule (b). Either is reported. Not read: any outcome beyond the recorded gates' designs; any held
P0 / P8 row.
