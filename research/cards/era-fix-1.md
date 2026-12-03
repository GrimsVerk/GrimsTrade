# Card era-fix-1: an era remedy for pre-1939 JST world gates (1914 dummy vs within-era demeaning)

Lane `era-fix-1` (2026-12-03, UTC; DEEPER methods lane, simulation, next-steps 16(l1) from
annual-size-1, #302). Methodology study: no strategy, no backtest, no new gate, **no verdict
changes, no count change, nothing adopted**; any recommendation is proposed, not adopted.
**Card written and pushed before any number of this lane is computed.**

## Question

annual-size-1 found that on W69's slow bond-minus-bill design (O69) an upward dose step at 1914,
lined up with the outcome's own 1.27 SD era shift, makes every gate rule pass far too many nulls
on the favoured sign b > 0: one-sided t 69-79%, forward rule F 20-21%, IAAFT rule I 16-19%,
"both" B 9.7-12.8%, status quo SQ 11-19% (line 7.3%). Neither placebo family keeps the step
aligned with the outcome's shift, so the true fit is the only fit that pairs the two steps.

Two remedies, applied identically to **every** fit (the true fit, all 40 outcome-forward
calendars and all 40 IAAFT surrogate fits):

- **(a) DUM**: add D(t) = 1 if the row's dose year t >= 1914, else 0, as a regressor next to the
  controls and the constant.
- **(b) DEM**: on each fit's own rows, demean the dose (each draw's or surrogate's column) and
  the outcome within the two era groups (t < 1914, t >= 1914); controls and constant unchanged.
  (DUM partials the era out of the controls too; DEM does not. Both remove a pure dose step
  exactly from the true and the forward fits, since the step and the groups are both by dose
  year.)

Era is set by the row's dose year in every fit. In the true fit it equals the outcome's era: the
WWI gap leaves no row that straddles 1914 (last pre-war dose year 1909, outcome years to 1913;
first interwar dose year 1919). Every fit has both eras (counted before the card, design facts
only: true fit pre/post 21/16 rows on O68, 30/16 on O69; forward calendars at least 14 pre-war
and 10 interwar rows on O68, 16 and 10 on O69).

For each remedy: (1) does it bring the O69 step cells' favoured-sign false-pass rate under the
line; (2) what does it cost in power where no step exists (both designs) and on W68's design
(O68, with and without the step)?

Not redone: annual-size-1 (#302) ran these cells without any remedy; gate-null-4 simulated a
post-2008 regime break on monthly US rows (a dummy remedy was not its question); no record
simulates a 1914 dummy or within-era demeaning on the pre-1939 annual designs (searched
`tries.md`, `ideas.md`, `gate-null.md`).

## Data and code

No new download. Cached JST R6 only (CC BY-NC-SA 4.0: statistics only). Code
`research/lib/erafix1.py` **imports** `research/lib/annualsize1.py` (designs, AR(1) doses,
IAAFT batch, ranks, rule rates, the NW statistic via `gatenull4.nw_t_cols`); nothing copied.
Offline tests `tests/test_erafix1.py` pushed before the first run.

## Cells, seeds, draws (fixed now)

- **Doses: synthetic AR(1) only** (no cell R: annual-size-1's IAAFT copies of the real W69 dose
  stay partly aligned with it; this lane uses no real dose at all). phi 0.70, 0.80, 0.90, 0.95;
  step 0 or +1.5 AR SDs from 1914; designs O68 (W68: equity minus bond, 37 rows, gate sign
  b < 0) and O69 (W69: bond minus bill, 46 rows, gate sign b > 0), rebuilt by
  `annualsize1.designs()` (must print 37 / 46 rows and forward rows 26-35 / 35-44, else stop).
- **16 null cells** (2 designs x 4 phis x 2 steps), 2,000 draws each; **32 power cells** (the
  same x planted 1x and 2x the gate's own b x SD: O68 -0.0225, O69 +0.0182 log points a year per
  dose SD, planted into every outcome row exactly as in annual-size-1), 1,000 draws each.
- **Seeds: annual-size-1's own** (`default_rng([4310, design, 0, phi*100, step*10, size*10])`,
  batches of 100, the same call order), so every draw and every IAAFT surrogate is annual-size-1's
  and the three variants NONE / DUM / DEM are computed on the same draws (paired). **Code check:
  NONE must reproduce annual-size-1's AR rows in `results/annual-size-1.json` exactly** (every
  T, F, I, B, SQ rate, both signs); if not, stop and fix before reading anything.
- Rules as annual-size-1: **T** one-sided NW t >= 2 on the predicted side; **F** T and forward
  rank <= 2 of 41; **I** T and IAAFT rank <= 2; **B** T and both; **SQ** F if the dose's
  gate-span acf1 < 0.8, else B (acf1 of the raw dose, as the dry runs compute it, for every
  variant). Also |t| >= 2.
- MC SE beside every rate; for power costs the **paired** SE (SD of the per-draw difference /
  sqrt(n)).

## Lines (fixed now)

- **Size line 7.3%** (gate-null-2's mis-size line; nominal 2/41 = 4.9%). A rule keeps its size
  in a cell if its false-pass rate is <= 7.3%.
- **Material power cost: more than 5 points** (#207's line): cost = power(rule, NONE) minus
  power(rule, remedy), same draws.

## Reading rule (fixed now; applied separately to rule B and rule SQ, for each remedy)

1. **Fixes size** if (i) on all four O69 step cells the favoured-sign (b > 0) rate is <= 7.3%,
   and (ii) on no other null cell or sign (the other 12 cells x 2 signs, plus the O69 step
   cells' b < 0) does the remedy lift the rate from <= 7.3% under NONE to > 7.3% (a lifted rate
   within one MC SE of the line is reported as borderline and does not count).
2. **Costs no material power** if the cost is <= 5 points in every cell of the power-cost set:
   the 16 no-step power cells (both designs, 1x and 2x) and the 8 O68 step power cells. A gain
   (negative cost) is fine. O69 step power is reported only (NONE's power there is inflated by
   the step-outcome alignment, so it is no clean baseline).
3. Reading:
   - fixes size and no material cost: **proposed for every pre-1939 JST world gate** with
     outcome-forward calendars (with that rule);
   - fixes size with a material cost: **proposed only for gates whose dry run shows the 1914
     FLAG on the easy side**, with the worst cost stated;
   - does not fix size: not proposed; a flagged gate stays kill-only (annual-size-1's proposal).
   - If both remedies reach the same level, prefer the smaller worst cost over the power-cost
     set; within 2 points, prefer (a) DUM (a standard regression term that also partials the
     controls).
4. The recommendation is headed by rule B (annual-size-1's proposed rule: IAAFT gates at every
   acf); SQ is reported beside it.

Reported, not part of the rule: T, F, I and |t| >= 2 under each variant (e.g. whether a remedy
also cuts O69's no-step F oversize, 7.1-11.0% under NONE); O69 step power; null-family SD and
median under each variant.

## Guess (before any number)

Both remedies remove a pure dose step exactly from the true and forward fits, so their step
cells should behave like their no-step cells except through the IAAFT surrogates (which spread
the step over random years) and the acf rule. Favoured-sign B under DUM or DEM on O69 step cells
2-5% (fixes size); T stays oversized on O69 (|t| >= 2 15-35%: the within-era slow wave is left).
Power cost in no-step cells grows with phi (a persistent AR dose has a large between-era
component that both remedies throw away): B at 1x costs 2-8 points on O68 and 5-15 on O69,
material at phi >= 0.9. On O68 step cells both remedies gain power (+5-15 points; the step made
the forward placebos lean the other way). DEM and DUM within 2 points of each other. Likely
reading: fixes size with a material cost, so proposed only for FLAG-ged gates, preferring DUM.
