# Card: gate-power-custody (cure / withdraw split and one recompute of gate-power-2 / -3)

Meta lane `gate-power-custody`, 2026-12-09 (UTC). Ruling: CoS plan 14:25 UTC. Descriptive and
post hoc by construction; no gate, no verdict, no count change. Committed and pushed **before**
any aggregate is recomputed and before any cure draw.

## What is fixed already (step 2, the audit; no statistic)

`research/lib/gpcustody_audit.py` re-ran each listed row's capture from a checkout of the code
as it ran (gate-power-2: `5c810d8e`, gate-power-3: `02cc8680`), with every P8-origin open blocked
before a byte is read. Each row falls in one of three classes:

- **Untouched**: the run opened no P8-origin file, or the row's true fit and its same-design
  fits were all recorded before the run's first P8-origin open, or (W74, W91, W98) the row's own
  inputs read no P8-origin file (the as-run code's loaders, or #544's reproduction for W74).
- **Confirmed**: the run hit a P8-origin open before the row's true fit, and the row's own dose
  or controls come from that P8-origin read (the as-run code and the gate's record).
- Each confirmed row gets its open route: a P8-free copy of the same series from its publisher
  (p8sub ids, BIS, publisher A, public-domain US series, the Philadelphia Fed real-time set), and
  whether that copy is on disk now.

## Treatment (fixed here, before any number)

1. **Cure** (preferred): a confirmed row whose open copy is on disk is rebuilt: its capture is
   re-run with the P8-origin read replaced by the open copy, then gate-power-2's adapter and
   draws unchanged (rule (b) / (a), rule (d), same r grid, same seeds), and the row is kept,
   labelled with its source. Only W82 has an open copy on disk (the Philadelphia Fed real-time
   unemployment vintages, monthly); its cure needs a new vintage loader for wide-51 and is
   **not run in this lane** (a follow-up lane, same rules). No other confirmed row is cured here.
2. **Held**: a confirmed row with an open route whose copy is not on disk (a hand download, a
   release archive, or a fetch not yet made) is held: excluded from every aggregate, its figures
   kept in the public tables with the mark "held: built from P8-origin reads after #406; cure
   pending (route)". A later cure lane brings it back.
3. **Withdraw**: a confirmed row with no open route. Its figures leave the public text
   ("withdrawn (P8-origin, p8-exit-1)") and go only to the private note
   `p8-slip-2-figures.md` under the heading "gate-power-custody, one-off, not to be repeated".
4. **Recompute once**, from the committed `results/gate-power.json` and
   `results/gate-power-3.json` (no new draw), over untouched rows only (no cured row exists
   here), dropping W50 and W53-W55 (withdrawn by p8-slip-3, #547) and every held or withdrawn
   row. The same definitions as gate-power-2 / -3:
   - number of rows; size at r 0: median and the count above 6%;
   - median main-rule power at r 0, 0.5, 1, 2, 4%;
   - classes (realistic / moderate / large only, `gatepower2.classify`);
   - expected passes (sum of main-rule power) at each r;
   - rule (d) median at r 1% over the rows that have it;
   - IR table (gate-power-3's `ir_power` interpolation): rows with power >= 50% and median power
     at IR 0.15, 0.30, 0.50, over the rows reaching that IR on their grid;
   - gate-power-3's combined figures: median main-rule power at r 1% over all kept rows of
     both lanes, and expected passes at r 0 and r 1%;
   - W39 stays in the counts as before ("not used" row); the median and expected passes at r 1%
     are also given without it, as gate-power-2 did.
   A before / after table (before = as recorded) goes in the record; the provisional marks of
   #549 are replaced by the new figures, each labelled "after gate-power-custody". If a later
   cure lane adds rows back, it states its own before / after; this lane does not re-run.
5. **Re-test guard**: every use of the guard (DECISIONS 2026-12-09) that cites a gate-power-2 /
   -3 row is re-checked with held and withdrawn rows taken out (falling back to the analytic
   figure the record already gives for that gate, where it gives one). A past re-test that would
   no longer qualify is said so in its record; its result stands and still counts in N.

## Not done

No draw, no capture of a P8-origin file, no new gate. The cached draws of the untouched rows
whose run opened P8 later (W58, W74, W91, W98, W108) are not read here; whether the code gate
should refuse them as it refuses W56's is left to the lead (follow-up).
