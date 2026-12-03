# Card era-break-1: other era breaks (1973, 1980) on the post-1950 JST world designs, NONE vs DUM

Lane `era-break-1` (2026-12-03, UTC; WIDER methods lane, simulation; the summary-18 follow-up
"WIDER (era-fix-1): other era breaks (1973, 1980) on the post-1950 JST world designs, NONE vs
DUM"). Methodology study: no strategy, no backtest, no new gate, **no verdict changes, no count
change, nothing adopted**; any recommendation is proposed only (open decision 7 stays open).
**Card written and pushed before any number of this lane is computed.**

## Question

size-post1950-1 (#312) found that a dose step at 1984 (the gates' half-sample cut), lined up
with the outcome's own era shift, breaks the post-1950 rules on one side in three of five
designs (O62 SQ 7.8-9.0%, X71eb "both" 9.7-11.8%, X71bb "both" 7.5-12.7%), and, post hoc, that
the sign of the era-dummy t (NW t of 1[dose year >= 1984] in the gate's own regression,
outcome-only) named the broken side in all five designs. era-fix-1 (#307) proposed a dose-year
dummy (DUM) in every fit for 1914 on the pre-1939 designs.

1984 is not the only date a real post-war dose could step at. Two well-known macro era breaks
fall inside the post-1950 gate spans: **1973** (end of Bretton Woods, first oil shock) and
**1980** (the disinflation turn; rates peak 1980-81). A dose that steps there (an inflation,
policy or credit share) meets whatever the outcome did at the same date. This card asks, on the
same five designs:

1. Is a dose step at 1973 or at 1980 **dangerous** (false passes over the line on the side the
   outcome era favours) under the current rules with no remedy (**NONE**)?
2. Does **DUM** (a dummy for the same break year in every fit) bring those cells back under the
   line without lifting other cells?
3. What does DUM cost in power where the dose has no step (and, reported only, where it has)?
4. Out of sample for size-post1950-1's post hoc rule: does |era-dummy t| >= 1.5 at the break year
   predict which design-years are dangerous?

Not redone: size-post1950-1 ran these designs with a 1984 step and no remedy; era-fix-1 ran DUM
and DEM at 1914 on the pre-1939 designs; DUM at a 1984 cut is a separate queued follow-up
(DEEPER, size-post1950-1) and is not run here. No record simulates a 1973 or 1980 step on the
post-1950 designs (searched `tries.md`, `gate-null.md`, the size-post1950-1 and era-fix-1
records).

## Data and code

No new download. Cached JST R6 only (CC BY-NC-SA 4.0: statistics only). Code
`research/lib/erabreak1.py` **imports** `research/lib/sizepost1950.py` (designs, gate rows, the
NW t via `t_stats`, the earlier-dose calendars) and `research/lib/annualsize1.py` (AR(1) paths
via `gatenull4`, IAAFT batch, ranks, `rule_rates`, `se`); the AR step function is re-implemented
with a break-year argument. Offline tests `tests/test_erabreak1.py` pushed before the first run.

## Designs (as size-post1950-1, rebuilt by `sizepost1950.designs()`)

O62 (W62: world equity minus bills of t+2, NW 2, 69 rows 1950-2018), O65 (W65: equity minus
bonds of t+2, NW 2, 66 rows 1952-2017), O71 (W71: mean equity minus bills over t+2..t+4, NW 3,
66 rows 1951-2016), and the auxiliary W71-shaped X71eb (equity minus bonds) and X71bb (bonds
minus bills). Controls, rows, IAAFT spans, 40 earlier-dose calendars (dose of t - k, k = 3..42)
exactly as size-post1950-1 (the script must print 69 / 66 / 66 / 66 / 66 rows, else stop).

## Cells, seeds, draws (fixed now)

- **Doses: synthetic AR(1) only**, unit SD, phi 0.30, 0.50, 0.70, 0.80, 0.90, 0.95; **step**
  none, or +1.5 AR SDs on dose years >= 1973, or >= 1980. No real dose is used.
- **90 null cells** (5 designs x 6 phis x 3 step settings), 2,000 draws each (MC SE about 0.5
  points at 5%, 0.6 at 7.3%).
- **108 power cells** (O62, O65, O71 x 6 phis x 3 step settings x planted 1x and 2x of
  size-post1950-1's benchmarks: +0.0222, +0.0222, +0.0282 log points a year per dose SD, b > 0,
  planted exactly as there), 1,000 draws each.
- **Three variants on the same draws (paired)**: NONE, DUM73, DUM80. Every draw is fitted under
  all three, so "the right dummy" (DUM73 on the 1973 step, DUM80 on 1980) and "the wrong dummy"
  (DUM80 on the 1973 step and the reverse) are both on record; the reading uses the right one.
- **Seeds**: no-step cells use size-post1950-1's own seeds and call order
  (`default_rng([5150, design, phi*100, 0, size*10])`, batches of 100: AR paths, then one IAAFT
  batch); **code check: NONE must reproduce size-post1950-1's no-step rows in
  `results/size-post1950-1.json` exactly** (T, E, I, B, SQ, both signs, and |t| >= 2), else stop
  and fix before reading anything. Step cells: `default_rng([5150, design, phi*100, 15,
  size*10, year])`.

## DUM (fixed now)

D = 1[dose year >= Y] (Y = 1973 or 1980) added as a regressor next to the controls and the
constant in **every** fit: the true fit (dose year t), each earlier-dose calendar k (dose year
t - k, so the dummy follows the calendar's own dose step, era-fix-1's convention) and every
IAAFT surrogate fit (on the true rows, dose year t). In a fit where either side of Y has fewer
than 5 rows, the dummy is left out of that fit (the late calendars: at 1980 those with
k >= about 33-35, at 1973 k = 42 on O62 and a few on the 66-row designs; the dose step then
sits in the last few rows or outside the fit). The script prints how many calendars drop it.
The true fit and the IAAFT fits always keep it (1973: 23 / 46 rows or so; 1980: 30 / 39).

## Rules and lines

- Rules as size-post1950-1: **T** one-sided NW t >= 2 on the sign named; **E** T and
  earlier-dose rank <= 2 of 41; **I** T and IAAFT rank <= 2; **B** T and both; **SQ** E if the
  raw dose's gate-span acf1 < 0.8, else B (raw dose acf1 in every variant). Also |t| >= 2.
- **Size line 7.3%** (nominal 2/41 = 4.9%). **Material power cost: more than 5 points**
  (NONE minus DUM, paired SE beside).
- **Favoured side** of a design-year: the sign of its **era-dummy t** at Y (NW t of
  1[dose year >= Y] in the gate's own regression, outcome on the dummy and the gate's
  controls, the gate's lags; outcome-only, printed by the script before any simulated rate).
  The raw outcome shift at Y is printed beside it but does not set the label (it misnamed O65
  at 1984).

## Reading rule (fixed now)

Per design and break year Y (10 design-years), rules B and SQ (the rules gates use):

1. **Dangerous**: NONE's favoured-side rate on the Y-step cells exceeds 7.3% for B or for SQ in
   at least two of the six phi cells. **Elevated** (descriptive only): over 4.9% in two or more.
   The other side is checked the same way and reported (O65 broke on its "other" side at 1984).
2. **DUM fixes** Y if, on every dangerous design's Y-step cells, the right dummy brings B and SQ
   to <= 7.3% on both signs in all six phi cells.
3. **DUM lifts** a cell if, on any no-step or step null cell, B or SQ is <= 7.3% under NONE and
   over 7.3% under the right dummy (beyond one MC SE: "lifted"; within one SE: "borderline").
4. **Power cost** of the right dummy: NONE minus DUM, rules B and SQ, b > 0, on the no-step power
   cells (36 cells per Y per rule). Material if over 5 points. Step power cells are reported
   only (NONE's power there is moved by the same step-outcome alignment).
5. Verdict per Y: **no danger** (no design-year dangerous: no remedy is needed for that break on
   these designs); **dangerous, DUM fixes, cheap** (no material cost: DUM at Y proposed for
   post-1950 world gates whose dose steps at Y); **dangerous, DUM fixes with a material cost**
   (proposed only when the dry run shows a dose step at Y of the same sign as the era-dummy t);
   **dangerous, DUM does not fix** (no remedy proposed; reported).
6. **Era-dummy screen, scored**: predict "dangerous" iff |era-dummy t at Y| >= 1.5 (size-post1950-1's
   post hoc threshold). Score hits and misses across the 10 design-years (and the five 1984
   design-years from #312 shown beside, not new evidence).

## Guess (before any number)

X71bb (bonds minus bills: bonds lost to bills through the 1970s and beat them after 1981) is
dangerous at 1980 (B 8-15% on b > 0) and probably at 1973 on the other sign; at least one of
the three gate designs is dangerous at one of the two years; DUM brings B and SQ to 2-5% where
it is dangerous; the right dummy costs under 5 points at 1x on the one-year designs and 5-10
points on O71 somewhere; the wrong dummy helps little; the |era-dummy t| >= 1.5 screen gets at
least 8 of 10 right.
