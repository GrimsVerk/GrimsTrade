# Card era-oos-1: out-of-sample check of era-screen-1's |era-dummy t| >= 1.0 screen

Lane `era-oos-1` (2026-12-03, UTC; DEEPER methods lane, simulation; the era-screen-1 follow-up
"DEEPER (era-screen-1): out-of-sample check of the 1.0 threshold (and the post hoc 'calendar
rank of the pure step <= 12' refinement) on smaller steps (+0.75, +1.0 SD) and on era-fix-1's
pre-1939 annual designs; card first"). Methodology study: no strategy, no backtest, no new gate,
**no verdict changes, no count change, nothing adopted**; open decision 7 stays open.
**Card written and pushed before any number of this lane is computed.**

## Question

era-screen-1 (#331) picked, in-sample on 50 design-years (five post-1950 designs x break years
1960-2005, +1.5 AR-SD aligned dose step), the screen "|era-dummy t at Y| >= 1.0 flags a
dangerous era step" (0 of 18 dangerous missed, 7 false alarms), and post hoc the refinement
"|t| >= 1.0 and calendar rank of the pure step <= 12" (18 of 18, 3 false alarms). Both rules
were chosen on the design-years they were scored on. Do they hold on design-years not used to
pick them?

## Frozen rules (exactly as era-screen-1 states them; not tuned here)

- **R1**: flag design-year (design, Y) iff P1 = |era-dummy t at Y| >= 1.0. The era-dummy t is
  the NW t of 1[dose year >= Y] in the gate's own regression on the true rows (outcome, the
  gate's controls and lags; outcome-only, no dose).
- **R2**: flag iff P1 >= 1.0 **and** the calendar rank of the pure step <= 12, where the rank
  is era-screen-1's `rank_cal`: 1 + the number of the 40 earlier-dose (outcome-forward)
  calendars whose era-dummy t, signed towards the sign of the true era-dummy t, is >= |t|
  (a calendar with fewer than 2 rows on one side of Y gets t 0).
- The side: the sign of the era-dummy t names the favoured side (era-screen-1: 50 of 50).

## Out-of-sample design-years (fixed now)

- **Set A1 / A2 (smaller steps, same designs)**: era-screen-1's five post-1950 designs (O62,
  O65, O71, X71eb, X71bb; `sizepost1950.designs()`, 69 / 66 / 66 / 66 / 66 rows, else stop) x
  Y = 1960, 1965, ..., 2005, with a **+0.75 AR-SD (A1)** and a **+1.0 AR-SD (A2)** step instead
  of +1.5: 50 design-years each. The predictors are outcome-only and so identical to era-screen-1's;
  only the labels are new. This tests whether 1.0 (tuned on a +1.5 step) still misses nothing
  when the step is smaller (expected: fewer dangerous, more false alarms).
- **Set B (pre-1939 designs, new outcome histories)**: annual-size-1 / era-fix-1's JST world
  designs **O68** (W68's equity-minus-bond design, gate dose years 1889-1934) and **O69** (W69's
  bond-minus-bill design, 1880-1934), rebuilt by `annualsize1.designs()` (37 / 46 rows, else
  stop), with a **+1.5 AR-SD step** (era-screen-1's size) at **Y = 1895, 1900, ..., 1930**
  (8 years, 16 design-years). A design-year whose true fit has fewer than 5 rows on either side
  of Y is dropped and listed (none expected). Era-dummy t with annual-size-1's NW lags (3);
  calendars = the design's 40 forward calendars (shifts 3-42). Rules T, F, I, B, SQ exactly as
  annual-size-1 (`annualsize1.draw_stats`, `rule_rates`).
- Doses: synthetic unit-SD AR(1) plus the step on dose years >= Y (`erabreak1.ar1_step_year`);
  phi **0.30, 0.50, 0.70, 0.80, 0.90, 0.95** for every set (six cells, so the label rule is the
  same as era-screen-1's). No real dose, no planted effect, NONE only (no dummy fitted).
- Cells: A1 300 + A2 300 + B 96 = **696 null cells, 1,000 draws each** (MC SE 0.8 points at
  7.3%; fewer than era-screen-1's 2,000 to fit the time). If time runs out, B first, then A2,
  then A1; any unfinished set is stated.
- Seeds: set A `default_rng([5150, design num, phi*100, round(step*10), 0, Y])` (the era-break-1 /
  era-screen-1 seed scheme with the step field; step 1.5 would reproduce era-screen-1's draws,
  checked by an offline test on a toy design); set B `default_rng([4310, design num, 0, phi*100,
  15, 0, Y, 1])` (annual-size-1's scheme plus Y and a lane tag). Batches of 100.

## Labels (era-screen-1's rule, unchanged)

- **Dangerous**: B or SQ over 7.3% in at least two of the six phi cells, favoured or other side.
- **Borderline**: second-highest favoured-side max(B, SQ) over phi within one MC SE of 7.3%.
- Severity: max over phi of favoured-side max(B, SQ).

## Scores (per set and pooled over the three sets, 116 design-years)

- For R1 and R2: flagged, caught, **misses** (and how many of them borderline), **false
  alarms**, hit rate (caught / dangerous), false-alarm share (false / flagged).
- **AUC of P1** (ties 1/2) with two SEs: **MC SE** (label noise: 400 re-draws of every cell's
  B and SQ rates as normal with their binomial MC SE, labels and AUC recomputed; SD of the AUC;
  also the SD of R1 / R2 misses) and a **cluster bootstrap SE** over designs (2,000 resamples;
  for set B with two designs, a design-year bootstrap instead, which understates dependence).
- Descriptive: share dangerous by P1 bin (0-1, 1-1.5, 1.5-2, 2-3, 3+); the side check (is any
  design-year dangerous only on the side opposite to the era-dummy t's sign?).

## Reading rule (fixed now)

Misses are counted on the labels as they fall; a miss with a borderline label counts half.

- **R1 holds out of sample** if its counted misses, pooled over A1, A2 and B, are <= 1 and no
  missed design-year has severity >= 10%.
- **R1 fails** if counted misses >= 3, or any set has >= 2, or any miss has severity >= 12%.
- Otherwise **R1 unclear**.
- R2 is read with the same rule. If R1 holds and R2 holds, R2 is proposed as the cheaper screen
  only if its false alarms pooled are at most two-thirds of R1's; if R1 holds and R2 does not,
  the refinement is dropped.
- AUC of P1 < 0.75 in set B (with >= 3 dangerous design-years there) is reported as "the screen
  does not transfer to pre-1939 designs", whatever the misses.
- A set with no dangerous design-year scores false alarms only (misses 0 by construction; AUC
  undefined): stated, not read as support.

## Guess (before any number)

- A1 (+0.75): 0-4 dangerous, all at P1 >= 2; R1 no miss, about 20 false alarms.
- A2 (+1.0): 5-10 dangerous; R1 no miss; 10-15 false alarms.
- B (pre-1939): 4-10 of 16 dangerous; 0-2 R1 misses (shorter designs, noisier calendars); AUC
  0.80-0.95. R2 drops more false alarms but may miss one in B.
- Overall: R1 holds or is unclear, most likely holds; R2 unclear.

## Limits known now

- Set A reuses the same outcome histories and predictors (only the step size differs): it tests
  the threshold's dependence on the step, not on new histories. Set B is the only new-history
  test and has 16 strongly dependent design-years on two outcomes.
- 1,000 draws per cell: labels are noisier than era-screen-1's (MC SE 0.8 vs 0.6 points).
- Gaussian AR(1) doses, one step shape (permanent), no ramp, no panel / DK t designs.

## Data and code

No new download: cached JST R6 only (CC BY-NC-SA 4.0: statistics only). Code
`research/lib/eraoos1.py` imports `erascreen1`, `erabreak1`, `sizepost1950`, `annualsize1`
(designs, seeds, rule rates, label rule, AUC); it adds only the step-size argument, the pre-1939
draw loop and predictors, and the scoring. Offline tests `tests/test_eraoos1.py`. Numbers:
`results/era-oos-1.md` / `.json`; record `research/era-oos-1.md`; tries rows in
`research/tries.md`.
