# Card: gate-power-5 (the R1-scale power columns with the cured rows W97 and W102 added)

Methods lane `gate-power-5`, 2026-12-15 (UTC), lead 4. Branch from `main` 634f5f69 (#613
merged), PR #615. Descriptive and **post hoc by construction** (both rows are past gates): no
gate, no verdict, nothing re-scored, **no count change**, no download. This card (a design note)
is committed and pushed **before any number of this lane is computed**.

## Why

held-rows-cure-4 (#613) cured W97 and W102 on BEA's release-archive files (same rows, t equal)
and put their open-copy rows back in gate-power-2's per-row aggregates. Two columns still leave
them out:
1. power-floor-1's R1 column (#591): 73 kept rows, lower of the mean-t and direct-Sharpe
   readings against R1's value max(c_own, c_syn); median 2.0% at pooled IR 0.30, 0.6% at 0.15,
   4.2 / 0.7 passes expected.
2. gate-power-4's per-row aggregate line (#570): 91 kept rows (W96 in), median main-rule power
   at r 1% 42.3%.

This lane adds the two rows to both, by the steps power-floor-1 used for W96's open copy.

## Rows (fixed here)

- **W97 and W102, open copies**: held-rows-cure-4's pickled designs
  (`<cache>/held-rows-cure-4/designs/<id>.pkl`, built from the three BEA archive files, no P8
  path). Nothing else is loaded: no gate-power-2 design or draw of these ids (they stay refused,
  `gpcustody_recompute.HELD`), no P8 copy, no archive file is re-read (the pickles hold the
  designs).
- **The 73 rows before**: read as recorded from `results/power-floor-1.json` (the deciding set:
  fine grid for W41, W40, W18, W126). The "before" aggregate must equal power-floor-1's recorded
  `aggregates.all` exactly; if not, reported and the lane stops.
- **The 91 rows before**: gate-power-4's `kept_prev()` plus its six rows as recorded
  (`results/gate-power-4.json`); the "before" aggregate must equal the recorded
  `aggregate_with_gate_power_4`. The two rows' per-row figures come from
  `results/held-rows-cure-4-power.json` (`rows.<id>.open`), which equal the recorded rows.

## Method (fixed here; power-floor-1's for W96, unchanged)

1. **Pooled draws**: `powerfloor1.draws_row` on the coarse grid (`powerscale1.R_GRID`): 20,000
   shared-phase draws with the design's own seed (the first 1,000 are gate-power-2's), the
   true-position t and the implied portfolio's annual Sharpe; years by `gatepower2.years_of` on
   held-rows-cure-4's design figures. **Reproduction**: the count of the first 1,000 draws with
   t >= 3.19 at r 1% and 4% must equal the recorded `bar_family` count of the row in
   `results/gate-power.json` exactly; a row that fails is reported and left out.
2. **c_syn**: `powerfloor1.syn_row` (`gatepower4.syn_crit`, 100,000 synthetic null draws on the
   design's own dose grid, its own DK lags, ppy = round(periods / years), seed as
   design_power; market effects, one market = an intercept, unless the projection spans the
   period dummies).
3. **R1 figures**: `gatepower4.r1_figures(t, sharpe, years, c_syn)`; rules (a) bar 3.209,
   (b) c_own, (c) R1's value max(c_own, c_syn); power at pooled IR 0.15 and 0.30 on the lower
   reading. **Fine grid** only if IR 0.30 lies inside the first coarse step on either reading
   (power-floor-1's rule): then `powerfloor1`'s fine grid, same seed, and the fine figures
   decide.
4. **Aggregates**: `powerfloor1.aggregate_r1` over the 73 rows (before) and the 73 plus the
   cured rows that reproduce (after): rows, median and expected passes at IR 0.15 and 0.30 per
   rule, rows >= 50%, classes, floor binds. gate-power-4's per-row line: `gatepower4.aggregate`
   before (91) and after (+ W97, W102): rows, median main-rule power at r 1%, expected passes,
   classes.
5. **SUMMARY** ("What we know now", the power bullet): updated, with the date, only if the R1
   aggregate's printed figures move at their printed precision (median 2.0% at IR 0.30, 0.6% at
   0.15, about 4.2 expected passes); otherwise left alone and the record says so.

Runs: `uv run --with openpyxl python -I research/lib/p8audit.py research/lib/gatepower5.py ...`,
`GRIMSTRADE_P8_REPRODUCE` unset; a refusal is reported, not worked around. At most 3 worker
processes, one BLAS thread each, no GPU. Per-design outputs in `<cache>/gate-power-5/` (not
committed). Results: `results/gate-power-5.json` / `.md`.

## Rows in `tries.md`

None planned: #589 and #613 added a note row because each was a cure check; power-floor-1 added
one for its new column. This lane extends existing columns by two rows; the record and dated
notes on power-floor-1 and gate-power-4 carry it.
