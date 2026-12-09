# gate-power-2: most gates could see only effects of in-sample paper size or larger; at a realistic live effect (IR about 0.15, a post-hoc yardstick) the median gate had about 20% power, so 0 real passes in 118 says little about small true effects

**Custody (gate-power-custody, 2026-12-09):** a run-time audit found 15 rows whose capture read
P8-origin copies after #406 on the row's own path. **Held** (figures below kept, marked here, out
of every aggregate until an open copy is on disk and a cure lane rebuilds them): W48, W51, W63,
W66, W73, R73, W78, W82, W83, W90, W96, W97, W102, R99. **Withdrawn** (no open route): R36.
W50 and W53-W55 are withdrawn by p8-slip-3. The aggregates below are as first recorded; the
recomputed ones (65 gate-power-2 rows: median 46.3% at r 1%, 17 of 65 above 6% at r 0, classes
29 / 10 / 26, expected passes 3.1 / 21.7 / 30.7 / 41.2 / 50.2, rule (d) median 28.6%; 19
gate-power-3 rows; all 84 kept rows 41.5%) and the audit table are in
`research/gate-power-custody.md`.

Method / meta lane `gate-power-2`, 2026-12-08 (UTC; descriptive, **post hoc by construction**;
desktop cache). Branch `gate-power-2` from `main` 7733302c, PR #489. Finishes the per-gate power
table that `research/gate-power.md` (2026-11-19) planned and was cut off from after W25
(ledger-consistency-1 finding 11). Research only: no strategy, no new gate, **nothing re-scored,
no verdict or count change, nothing adopted**. No download (0 bytes, no network: sockets blocked
in-process); per-draw summaries in the local cache (`gate-power-2/`).

- Card [`cards/gate-power-2.md`](cards/gate-power-2.md), pushed before any number (b4960719). One
  wording fix after the runs: the card had named the retired macro data host behind P8 in plain
  words (owner data rule 3); it now says "P8-origin folders" (the guard test caught it).
- Code: `research/lib/gatepower2_capture.py` (runs a gate module as `__main__` with the shared fits
  wrapped), `research/lib/gatepower2.py` (record match, adapter, draws, report),
  `research/results/gate-power-2-records.json` (record t and predicted side per gate, read from
  `gate-null.md`, hand-corrected where the automatic reading took the wrong number; the
  corrected ids are listed under "Checks" 1; the script that wrote the file is not committed); offline tests
  `tests/test_gatepower2.py` (13).
- Table: [`results/gate-power.md`](results/gate-power.md), every number in
  `results/gate-power.json`.
- Machine: up to 8 processes, one BLAS thread each, peak RSS well under 8 GB; rule (b) a few
  seconds per gate (the two daily panels a few minutes), rule (d) about 1-20 minutes per gate.

**Slip (p8-slip-3, 2026-12-09):** this lane re-ran W50 and W53-W55 by reading P8-origin files after p8-exit-1 (#406; captures 2026-12-08 22:01 UTC, draws 22:10-22:44 UTC), so their power figures are withdrawn (P8-origin, p8-exit-1); W56's stand (its draws use only its own open-data design, `research/p8-slip-3.md`), and the counts, medians and sums below still include the four withdrawn rows, left as recorded for the lead.

## What was done (the card's method, as run)

1. **Capture.** Every gate module listed for the 116 gate ids of `gate-null.md` (97 module runs) was
   run offline as `__main__` with `gatepower.dk_fit` and `wide11_events.ols_dk` wrapped; file writes
   aimed into the repo went to a scratch sink, so no result file was touched. Inputs: the cache
   root, the held price bars (P0, reproduction use: a merged read-only link folder over the
   dated P0 copies under `<cache>/p0-held/`, earliest copy first; no file copied or changed) and
   four small gitignored inputs copied from older lane worktrees (ONI, Kp, HURDAT, stablecoins).
2. **True fit** = a captured call whose t equals the record t (two-decimal record, within 0.005);
   where several match, the one whose own placebo fits give the most recovered shifts.
3. **Adapter**: the call becomes a `gatenull5.Panel` (markets from the dummy columns, period
   dummies kept as controls, constant / one-market for a single series); its t must equal the
   captured t within 1e-6 (all 83 do, to about 1e-12). **Shift family**: each later call with the
   same outcome rows whose dose equals the true dose moved by k periods; a recovered shift is kept
   only if the adapter's t at that k equals the gate's own placebo t within 0.01 (worst kept gap
   about 1e-2 for W22 / W107 / W111 / R111, otherwise about 1e-12).
4. **Draws**: `panelpower1`'s planted-effect method unchanged (shared-phase surrogates of the gate's
   own dose grid, real outcome as noise, planted partial R^2 r on the predicted side), r 0, 0.5, 1,
   2, 4%, 1,000 draws, the same draws for every r, seed [4417, crc32(gate id)].
5. **Rules**: rule (b) (predicted side, |t| >= 2, shifted rank <= need) for the 63 gates with at
   least 20 recovered shifts; rule (a) only (no rank condition) for the 20 with fewer, marked
   `(a)`; rule (d) (tally rule) as a second pass.

## Coverage

- **83 of 116 gate ids re-run** (63 with their own shift family, 20 rule (a) only).
- **33 not re-run**, each with its reason in the results table: 19 use their own statistic (HC1
  OLS, an own Newey-West, event-window or cross-section tests: ann-1, critical-slowing, W3,
  W12-W17, W19, seasonal-20y, weather-1/2, W31, W37, W79, W105, W109, W110, W115; several of these
  also have no regression t in the record); W20 / W21 (the gate code stops on the held bars);
  W70, W76, R76 (an input file of the zero-curve set was quarantined today; tally-6 measured
  them before: rule (d) at r 1% 23.3 / 16.1 / 19.3%, all "large only" on this card's reading);
  W80 / W81 (their pinned French snapshot of 2026-12-07 came from a cloud run and is not in this
  cache); W64 / R64 (year fixed effects, a two-way design the adapter does not hold); R36, W61,
  R106 (no captured fit has the record t: nearest -0.35 / +0.95 / -1.10); W27 (adapter degenerate:
  no power at any r, the two-asset dose collapses in the surrogates; dropped, not estimated).
- Gate ids with code on `main` but no gate-null row (W112, W114): not entered (the summary lane
  had not added their rows at the branch point); W117 / W118 did not exist.

## Result (rule (b), the upper bound; full table in `results/gate-power.md`)

- **Size at r 0**: median 4.0%; 23 of 83 above 6% (W69 32% with 46 rows; W53 withdrawn (P8-origin, p8-exit-1); W56 12%, R73
  12%, W73 10%, W26 10%): the DK t is oversized on short or persistent designs, as
  panel-dk-size-1 found.
- **Power, median over the 83 gates**: 4.0% (r 0), 29% (0.5%), **46% (1%)**, 72% (2%), 92% (4%).
- **Classes (card's reading)**: realistic (power >= 50% at r 1%) 39; moderate 11; large only
  (power < 80% even at r 4%) 33.
  - Realistic: W22, W25, W26, W28, W30, W33, W34, W35, W36, W40, W41, W18, W50 and W53 (withdrawn (P8-origin, p8-exit-1)), R53,
    W54 and W55 (withdrawn (P8-origin, p8-exit-1)), W56-W59, W63, W113, W83, W90, W89, W93, W96-W99, W101-W104, W106, W111, R111, R106b.
  - Large only: W24, W32, R32, W38, W44, W45, R45, W46-W49, W51, W60, W62, W65, W66, W68, W69,
    W71-W75, R73, W77, W78, W116, W82, W84, W86, W87, W91, W107.
- **Family-bar t (>= 3.19 on the predicted side)** reached in at least half the draws at r 1%
  by 10 gates only (W28, W30, W35, W40, W41, W18, W59, W97, W111, R111); the pick-bar t 4.78 by
  W40, W41 and W18 only (sparse event doses on very many rows, see below).

**The r yardstick flatters long-horizon and sparse designs.** On tally-4's yardstick (mean planted
t shift over sqrt(years), post hoc), r 1% is an annual IR of **0.36 at the median gate** (0.09
for W68 up to 8-9 for the daily panels W40 and W18, 1.4 for W41). Review-2 (section 4c) put a
realistic live effect at IR 0.05-0.15 and published in-sample effects at 0.2-0.5. Read on that
scale (post hoc, interpolated on each gate's own r grid):

| Effect, annual IR | gates with power >= 50% (rule (b) / (a)) | median power |
|---|---|---:|
| 0.15 (realistic live, top of review-2's range) | 1 of 83 (W35) | 20% |
| 0.30 (in-sample paper size) | 11 of 75 reaching it on the grid | 38% |
| 0.50 | 46 of 61 reaching it on the grid | 68% |

**Sparse event doses are a special case** (as tally-3 / tally-4 found for W41): W41 (cabinet
starts, 18 markets, monthly), W40 and W18 (daily panels of quakes and match results, 25 markets,
169k / 123k rows) reach 100% at r 0.5% because a partial R^2 of 0.5% on that many rows is a huge
per-event effect (IR 1.4-9). Their "realistic" class says nothing about a plausible effect.

## Rule (d) (the tally rule) and check 2

Rule (d) (rule (b) plus an IAAFT rank <= 2 of 41 plus |t| above the nested-S 95% line, the
tally lanes' rule; closest to what the later gates actually required) ran for 81 of the 83 gates
(not for the two daily panels W40 / W18, for cost). Its size is about right (median 2.0% at r 0,
the largest 4.1%). Median power over the 81: 17% (r 0.5%), **32% (r 1%)**, 54% (r 2%), 82%
(r 4%); 18 gates reach 50% at r 1% (W25, W28, W30, W33, W35, W36, W41, R53, W59, W113, W99,
W101-W104, W106, W111, R111) and 39 stay below 80% at r 4%. Expected passes if every gate had
r 1%: about 28 (r 0: 1.6).

**Check 2 against the tally lanes (rule (d), r 1%)**: W38 23.3 vs 23.7, W41 100 vs 100, W41n 28.6
vs 27.6, W50, W53 and W54 withdrawn (P8-origin, p8-exit-1) (tally lanes 44.6, 35.8, 39.1), W56 32.0 vs 31.5, W57 46.8 vs 44.7,
W66 22.8 vs 22.9; within about 3 points (the simulation error at 1,000 draws), with W55 (withdrawn (P8-origin, p8-exit-1); tally
lane 43.2), W59 (58.9 vs 53.8), W63 (40.6 vs 36.1) and W78 (11.6 vs 14.6) at 3-6 points (different
seeds; W57 also has only 11 of its 20 shifts recovered). Rules (c) agree as closely (W53 and W54
withdrawn (P8-origin, p8-exit-1); W56 57.3 vs 56.4). A diagnostic run with the surrogate dose demeaned by
period, as tally-1 did (W54, W55, W59), moved rule (d) power by: withdrawn (P8-origin, p8-exit-1) (two of
its three gates are W54 and W55). **W39 is the
exception**: no captured fit reproduces the gate together with its own 21 shifts; the adapter took
a neighbouring fit with the same two-decimal t (351 rows, 6 shifts) and gives 27.6 against
tally-1's 54.5, so for W39 tally-1's number stands and this lane's row is not used in the reading
(marked "not used" in the table; it is still inside the 83 counts, classes and sums: without it
the median rule (b) power at r 1% is 47.6% instead of 46.3%, expected passes 38.2 instead of 38.6).

## What this says about the record (0 real passes in 118; 7 kill-only passes)

- If every re-run gate had a true effect of r 1% (rule (b), upper bound), about **39 passes**
  would be expected among the 83; at r 0.5% about 27; at r 0 about 4 (the sum of the sizes).
  The record has **7 kill-only passes** among these 83 (W32, W36, W45, W53, W73, W99, W111), all
  killed by their replication or the next condition, and no real pass. Seven is near what size
  alone gives (about 4; gates are not independent, so no p-value is claimed). So the record rules
  out "most gates carried an effect of r >= 0.5%" but says almost nothing about effects of
  realistic live size: at IR 0.15 the median gate had about 20% power, and only W35 had 50%
  (post hoc: the IR yardstick is not on the card, whose fixed reading is the r classes).
- A gate pass was never a project pass: a rank of 2 among 41 placebos bottoms at p 0.05, far
  above the family bar p 0.00071, so every pass was kill-only by construction, and the next
  step (a replication on another sample) had its own, often lower, power (R32 15%, R45 26%, R73
  32% at r 1%, all rule (a) upper bounds).
- **Plainly** (a post-hoc reading: the "realistic small" scale is the IR yardstick above, not
  the card's): the 0-of-118 record is what a set of honest but small-sample gates gives whether
  or not some of the ideas carry a real but realistic-size effect. It is good evidence against
  large effects (most gates had over 90% power at r 4%) and weak evidence against small ones.
  About 40% of the re-run gates (the "large only" class, mostly 20-70-row annual designs and
  short weekly / monthly samples) could not even see an effect of in-sample paper size.

## Checks

1. Reproduction: the record t is found among the captured fits for 86 ids; 83 build an adapter
   whose t equals the captured t within 1e-6 (to about 1e-12 in practice; check table in the
   cache's `check.json`). Hand corrections of the automatic record reading (the second gate of a
   two-gate section took the first gate's t, or the predicted side was not written next to the
   t): W85, W87, W91, W96, W98, W100, W102, W104, R106, W26, W28, W38, W81, R106b and the older
   rows ann-1 .. W45; each was read from the gate's own record or tries row.
2. Against the tally lanes: above ("Rule (d) and check 2"); agreement within simulation error
   except W39 (wrong neighbouring fit, tally-1's number stands).
3. Tests: `tests/test_gatepower2.py` (shift inference with ties and a permutation, dummy split,
   N_eff, rules, interpolation, classes, path-free reasons).

## Limits

- Rule (b) is an **upper bound** on every gate's own rule (gates add IAAFT / phase ranks, the S
  line, rule (b) regime step, split conditions); rule (a) rows are looser upper bounds.
- The planted alternative is a lag-0 linear effect of the gate's own dose on its own outcome,
  with the real outcome as noise (tally-1's PS cell). Effects with another shape (thresholds,
  regime-only) are not covered.
- Shared-phase surrogates are not demeaned by period unless the gate's own dose is (tally-1 / -2
  demeaned the S dose of W53-W59 by choice; small differences against their numbers are expected
  from that and from the different seeds).
- N_eff is summed over markets, an upper bound when doses co-move.
- The captured true fit is matched by its t; for ids where several fits share the t, the one
  with the most own placebos was taken (noted per gate in `check.json`).

## Follow-ups

- WIDER: adapters for the 19 own-statistic gates (HC1 / own NW / event windows), mostly the
  early wide-6 .. wide-10 gates and W105 / W109 / W110 / W115, and for the two-way designs W64 /
  R64; re-run W80 / W81 once their pinned French snapshot is on this machine.
- DEEPER: card rule for new gates, proposed for the lead (not adopted here): a gate card states
  its rule (b) power at IR 0.15 and 0.30 from this harness before it runs; a design under, say,
  50% at IR 0.30 is labelled "can only kill large effects" in advance.

## Scale note (power-scale-recompute-1, 2026-12-09)

**Which IR scale the IR columns here are on, read from the code: the pooled per-period scale,
not per row.** `research/lib/gatepower2.py`: `ir_at` divides the mean planted shift of the gate's
DK t (predicted side, paired within draws) by `sqrt(years)`, and `years_of` is the calendar years
spanned by the gate's DK periods; the number of markets or rows never enters. gate-power-3
(`gatepower3.report`, `ir_power`) and the custody recompute (`gpcustody_recompute.ir_of`) reuse
these two functions unchanged. This is tally-4's yardstick: the annual IR of the gate's pooled
position as its DK t sees it (mean t = IR x sqrt(years)), the scale of the 0.15 / 0.30 anchors
and of the CoS ruling R1 of 2026-12-09 (`docs/DECISIONS.md`, power-calib-1, #575). So these
columns do **not** overstate power on the pooled scale the way a per-row reading would. One
caveat from #575's review: on 22-24 periods the DK-t yardstick runs about 15% above the true
Sharpe of the pooled position, so on short panels an IR read here is a slightly high reading of
the true pooled Sharpe (power at a true pooled IR is a little lower than the column says).
The per-row (market-year) scale belongs to the cards' analytic guard formula. What the
columns give is the gate's kill-only rule (|t| >= 2 with the rank, an upper
bound), not power at the bar. Power at pooled IR 0.15 / 0.30 at the bar (3.209) and against
each design's own null critical value from 20,000 real shared-phase surrogates (R1 (b)'s
real-null value; R1's synthetic value is a floor under it, not computed there), for the kept rows:
`research/power-scale-recompute-1.md`. On the direct per-year Sharpe of the implied portfolio (the lead's clarification of R1, a
dated note under R1 in `docs/DECISIONS.md`) the mean-t yardstick reads far high for sparse event
and single-series rows (IR at r 1%: W40 8.09 against 0.49, W18 8.99 against 1.46, W118 0.60
against 0.10; the weekly W84, W85, W87) and low for the survey panels (W114, R114, W117, R117);
median power at the bar at pooled IR 0.30 falls from 15.9% to 12.8% on the lower of the two
readings (`research/power-scale-recompute-1.md`, section 2b). Nothing here is re-scored; counts unchanged.
