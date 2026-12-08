# regime-null-1: W86's leaning null is pre-window dose against the 2008-09 crash rows; no regime-keeping placebo family restores size, because a break moves the true t, not only the placebos

Lane `regime-null-1` (2026-12-07, UTC; DEEPER methods lane, desktop lead). Methodology study:
no strategy, no backtest, no new gate, no new verdict, no count change, **no adoption
decision**. Card: [`cards/regime-null-1.md`](cards/regime-null-1.md) (pushed before any number,
4d29131). Code: `research/lib/regimenull1.py` (`real`: Part 1; `sim`: Part 2; `posthoc`: the
post hoc check), offline tests `tests/test_regimenull1.py` (5). Numbers:
[`results/regime-null-1-real.md`](results/regime-null-1-real.md),
[`results/regime-null-1-sim.md`](results/regime-null-1-sim.md),
[`results/regime-null-1-posthoc.md`](results/regime-null-1-posthoc.md). **No download**: CFTC
TFF zips, the Yahoo daily files cached 2026-11-12 (read as cached, **no new request to any Yahoo
host**), W58's NY Fed file, French factors and the Ritter IPO sheet, all from the cache. CPU only,
under 0.3 GB RSS.

**Questions** (Lane queue 13(a), the open half: "a placebo family that keeps the outcome's
regime alignment", #248; wide-53's DEEPER follow-up (ii): W86's shifted family lay entirely
below zero, median -1.28, with rho_k at most 0.21). Families compared on three real-outcome
designs (W86's, W58's, #248's W46 shape), with planted nulls:

- **F0** shifted (status quo): dose k weeks / months earlier.
- **F1** window rotation: the dose rotated by k inside the gate rows' own span.
- **F2** regime-block rotation: the same inside blocks split at 2009-01-01 (W86: the pre-cut
  block has 17 weeks, merged, so F2 = F1 there, as the card said).
- **B** #248's remedy B (a post-2008 dummy in every fit), as comparator.

## Answer in six lines

1. **W86's lean is the pre-window dose meeting the crisis rows** (card's reading: true). Before
   the gate window (102 report weeks, 2006-06 .. 2008-08) the dose sat **+3.28 SD** above its
   gate-row mean (leveraged funds far less short in US equity implied-volatility index (P10 a) futures before the crisis); the shifted
   calendars pair those doses with the crash and rebound rows. On the 77 rows before 2010-09 the
   shifted median is -1.55 (38 of 40 negative); on the 771 rows from 2010-09 it is +0.59. With
   the dose kept inside the window (F1) the median is -0.34 and W86's true t ranks 25 of 41
   (F0: 6). Under random timing (cell R) W86's pattern (median <= -1.28, all 40 negative)
   occurs in 3.0% of draws (MC SE 0.5): rare without the real alignment, which fits the split
   above. It is not a slow pattern inside 2008-2025, and not the post-2009 rally as such.
2. **No family qualifies under the card's bar.** F1 and F2 fail on D86's step (8.5% / 1.1%)
   and on D46's step and dip (F2 9.8% and 11.9% favoured); B fails on D46 (S 6.6 / 6.5, D
   11.3 / 2.4, G 6.5 / 5.6) and is borderline on D86's G (5.2%). On D58, B is inside the lines
   and F2 is too except a borderline ratio (S 0.7 / 4.0 against the 3.4 ratio line).
3. **Why a regime-keeping family is not enough.** F2 does what it was built for: on D46's step
   the rank-only rate for the favoured sign falls from 29.3% (F0) to 16.7%, about the no-break
   level (19.7%). But the step also moves the **true t** toward the favoured side, and for
   persistent doses the t >= 2 condition is what holds the rule's size (#207). A placebo family
   can only fix the rank; the t line still sees the break.
4. **Post hoc (not on the card): centring the t on the family does not rescue it.** Judging
   t minus the family's median (#248's remedy A on each family) brings F2 on D46's step to
   6.4% / 5.4%, but inflates the no-break cells (D46 G 8.5-10.7%, D86 G 6.4-10.3%) because the
   family median's own noise enters the t; no family gets inside the lines.
5. **Status quo, as found before**: F0 reproduces #248's direction bias on D46 (single form
   15.8% / 0.6%, "both" with phase 9.7% / 0.4%; #248's "both" 10.9% / 0.8% at phi 0.98) and a
   smaller one on the weekly designs (D86 7.2% / 1.0%, D58 0.6% / 5.0%). On D86 a synthetic
   step at 2009-01 reproduces W86's lean direction (F0 median -0.61, F1 +0.02).
6. **No verdict changes**, nothing re-scored; W86 stays dead (wrong sign; on rows from
   2010-09 its t is +0.16, also no pass). Power: F1 / F2 within -1.7 .. +2.4 points of F0, B
   within -0.9 .. +4.1, at the card's planted sizes (MC SE of a mean of two 500-draw rates
   about 1.5 points).

## Part 1: the real gates (descriptive)

Each reproduction matches the gate's own code (W86 -0.784949, shifted t to 8e-14; W58
+1.156880, to 0; W46 -1.091434, to 0). Rank on the gate's predicted side (W86 +; W58, W46 -).

| Gate | family | median | SD | negative | rank of true t |
|---|---|---:|---:|---:|---:|
| W86 (t -0.78) | F0 | -1.28 | 0.52 | 40 of 40 | 6 of 41 |
| | F1 = F2 | -0.34 | 0.60 | 27 of 40 | 25 of 41 |
| | B (t -0.64) | +0.29 | 0.87 | 16 of 40 | 30 of 41 |
| W58 (t +1.16) | F0 | -0.30 | 0.91 | 27 of 40 | 41 of 41 |
| | F1 | -0.74 | 0.87 | 33 of 40 | 41 of 41 |
| | F2 | -0.35 | 1.06 | 25 of 40 | 38 of 41 |
| | B (t +1.16) | -0.34 | 0.90 | 26 of 40 | 41 of 41 |
| W46 (t -1.09) | F0 | -0.09 | 1.38 | 21 of 40 | 10 of 41 |
| | F1 | +0.24 | 1.00 | 19 of 40 | 8 of 41 |
| | F2 | +0.43 | 0.69 | 15 of 40 | 1 of 41 |
| | B (t -1.14) | -0.06 | 1.13 | 22 of 40 | 12 of 41 |

- W86: the split in line 1 was fixed on the card; the true t's own split (-2.54 on the 77 early
  rows, +0.16 after) says W86's wrong-sign t also sits in the crisis rows. Descriptive.
- W46 under F2 ranks 1 of 41 against a narrow family (SD 0.69): rotation inside a 189-month
  block of a slow dose gives placebos that resemble each other. W46 would still fail (t -1.09,
  not past -2). An illustration of why a narrow family is no remedy for persistent doses.

## Part 2: planted nulls against the real outcomes

Synthetic doses on a regular grid (no shutdown gaps), Gaussian AR(1) at the design's phi (D86
0.966, D58 0.68, D46 0.98), independent of the outcome; S adds a -1 SD step from 2009-01, D a
-1 SD dip over 2009-2013; R (D86) is W86's real dose IAAFT-resampled with random timing; power
cells plant R^2 1% (weekly) or 5% (D46). 1,000 nulls per cell, 500 per power sign (MC SE of a
rate: about 0.7 points at 5%, 1.1 at 15%; 2.2 at 40% with 500). False passes
in %, single form (t on the predicted side past 2, rank <= 2 of 41 within the family), b < 0 /
b > 0. Full tables (medians, "both" with phase, rank-only): `results/regime-null-1-sim.md`.

| Design | Cell | F0 | F1 | F2 | B |
|---|---|---|---|---|---|
| D86 | G | 3.7 / 3.9 | 3.8 / 4.4 | = F1 | 4.0 / 5.2 |
| | S | **7.2** / 1.0 | **8.5** / 1.1 | = F1 | 4.2 / 4.7 |
| | D | 1.4 / 2.1 | 1.6 / 2.3 | = F1 | 2.7 / 4.4 |
| | R | 2.7 / 3.8 | 2.9 / 4.6 | = F1 | 4.4 / 6.1 |
| D58 | G | 3.2 / 2.5 | 3.0 / 2.0 | 3.0 / 2.4 | 3.4 / 2.4 |
| | S | 0.6 / 5.0 | 0.6 / 5.0 | 0.7 / 4.0 | 2.4 / 3.9 |
| | D | 1.3 / 3.4 | 1.4 / 3.4 | 1.1 / 3.4 | 1.7 / 2.2 |
| D46 | G | 5.7 / 6.1 | 5.6 / 5.8 | 4.4 / 4.8 | 6.5 / 5.6 |
| | S | **15.8** / 0.6 | **13.9** / 0.6 | **9.8** / 0.6 | 6.6 / 6.5 |
| | D | **14.1** / 1.4 | **13.0** / 1.4 | **11.9** / 1.0 | **11.3** / 2.4 |

Power, single form, mean of the two planted signs: D86 F0 39.3, F1 = F2 41.7, B 43.4; D58 49.4,
49.8, 49.7, 49.3; D46 38.3, 38.4, 36.6, 37.4.

Family medians (mean over draws): D86 S F0 -0.61 against F1 +0.02 (the pre-window import in a
synthetic dose); D46 S F0 -0.47 (#248: -0.48), F1 -0.71, F2 -0.99, B +0.29; D58 D all families
-0.77 (the 2009-2013 dip sits under every 4-week window alike). R: F0's median <= -1.28 in 5.8%
of draws, with all 40 negative in 3.0% (F1: 3.5% and 1.9%).

**Bar (card).** (1) break cells favoured <= 4.9% and the larger sign <= 2 x the smaller + 2;
(2) G both signs <= 4.9%; (3) power within 5 points of F0. F1: fails (1) on D86 S, D58 S
(5.0%, and the ratio), D46 S and D; fails (2) on D46. F2: fails (1) on D86 S (= F1), D46 S and
D, borderline on D58 S (4.0 against a ratio line of 3.4); passes (2) and (3). B: fails (1) on
D46 S and D, (2) on D46 and borderline on D86 (5.2%). **None qualifies; no family is
proposed.**

## Post hoc: the t centred on each family (not on the card)

Written after the card's tables had been seen; the same draws (same seeds). Rule: s (t - the
family's median) >= 2 and rank <= 2 of 41 within the family. Rates in %, b < 0 / b > 0; power
rows are the planted sign. Table: `results/regime-null-1-posthoc.md`.

| Design | Cell | F0 | F1 | F2 | B |
|---|---|---|---|---|---|
| D86 | G | 6.4 / 6.8 | 7.2 / 8.3 | = F1 | 10.3 / 10.2 |
| | S | 5.1 / 4.1 | 15.0 / 2.1 | = F1 | 7.1 / 9.7 |
| D58 | G | 3.8 / 3.3 | 3.4 / 3.2 | 3.6 / 3.1 | 3.7 / 3.2 |
| | S | 1.4 / 5.4 | 1.0 / 6.4 | 2.1 / 3.0 | 1.6 / 7.6 |
| | D | 0.7 / 11.8 | 0.8 / 11.8 | 0.6 / 11.3 | 0.9 / 11.8 |
| D46 | G | 9.2 / 7.6 | 8.6 / 7.0 | 8.5 / 7.3 | 10.7 / 7.8 |
| | S | 12.7 / 3.8 | 9.0 / 4.1 | 6.4 / 5.4 | 9.9 / 7.7 |
| | D | 13.7 / 4.9 | 12.9 / 4.5 | 12.4 / 4.0 | 16.2 / 4.8 |

Centring helps only where the family carries the break (F2 on D46's step: 9.8% -> 6.4%; F0 on
D86's step: 7.2% -> 5.1%) and costs size everywhere else: on slow doses the family median wanders
(D46 G, 5/95% about -1.6 / +1.8), and subtracting it widens the centred t. It also turns D58's
dip into a b > 0 bias (11.3-11.8%): the dip pushes every family's median to -0.77, and centring
moves the true t up by that much. Post hoc, descriptive, nothing proposed.

## What this changes in the record

Nothing in any verdict or count (no change; on main after wide-55: 132 mechanisms, 29 tested by
a strategy, 90 gates, five kill-only passes, bar 0.00076). It closes the open half of Lane queue
13(a) as far as the card reached: a placebo family that keeps the regime alignment fixes the
rank but not the size, because a break shifts the true t itself; #248's pre-registered guard
(replication in another period) stays the one that works. It explains W86's leaning null: a dose
series that starts before the gate window carries its pre-window regime into the first k rows of
every shifted calendar; when those rows are a crisis (2008-09 .. 2010-08 here), the family
leans. wide-53 was right that the lean made a pass harder for W86's claim (b > 0) and did not
bear on its verdict.

## Guess against result

- F0 on D46 favoured 8-12%: single form **15.8% / 14.1%** (above), "both" 9.7% / 9.5%
  (inside). Weekly designs 3-7%: D86 S 7.2% (edge), D58 S 5.0% on the b > 0 side, D cells
  1.3-3.4% (about right).
- F2 restores the step on D46 and D58: **wrong on D46** (9.8%), borderline on D58 (4.0%,
  under 4.9% but over the ratio line); the dip partly (5-7%): **wrong** (11.9% on D46).
- F1 about as biased as F0 for steps: right (D86 8.5 against 7.2, D46 13.9 against 15.8).
- Power cost of F1 / F2 0-4 points: right (-1.7 to +2.4).
- W86's lean the pre-window import (F1 median within +-0.5): **right** (-0.34); R gives W86's
  pattern in under 5%: **right** (3.0%).
- Some family qualifies, 35%: none did.

## Limits

- Synthetic doses on a regular grid: the real W86 and W58 doses have shutdown gaps that drop
  rows from some shifted fits (W86: 557 of 848 rows have all 40); not simulated. D86's grid
  starts 10 weeks before the earliest shift (the dose's first report), not 52.
- One break date (2009-01-01) and two shapes (#248's step and dip), Gaussian AR(1) doses.
- The second family of the "both" form is phase surrogates (IAAFT not drawn); the single form
  is the card's measure.
- Part 1's W86 split at 2010-09-01 was fixed on the card; any further split would be post hoc.

## Proposals (for the lead; descriptive)

- **Dry-run line** (adopted in principle by the lead, see "Lead calls"; not implemented
  here): print the dose's mean over the largest-shift span before the gate window against its
  gate-row mean (SD units), and the F1 (window-rotation) median beside the shifted median.
  A gap of 1 SD or more marks a shifted family that imports a pre-window regime (W86: +3.28 SD,
  medians -1.28 against -0.34). Descriptive only, like #272's line; it never changes a verdict.
- Not proposed: F1, F2 or B as gating families (none meets the bar).

## Follow-ups

- **DEEPER** (launched by the lead 2026-12-07 as lane `regime-null-2`): a null for the **t**
  rather than for the rank: keep the real dose and resample the outcome (with its controls) in
  blocks **within** regime blocks (2009-01 cut), so the outcome's regime means stay where they
  are and the true dose's alignment with them is kept while the timing inside each regime is
  random. That puts the break's share of t into the null's centre, which no dose-side family
  here could. Card first; size it on D46's S and D cells and D58's D cell, where every family
  and the centred rule failed.
- **DEEPER (low)**: the pre-window gap line over the single-series gates already in the record
  (as gate-null-6's Part B did for #272's flag), descriptive.
- **Do not redo**: the F0 / F1 / F2 / B comparison on D86, D58 and D46 with these cells.

Rows logged in `tries.md`: 3 `note` (Part 1, Part 2, the post hoc check). Two slips in those
rows (append-only, left as logged): Part 1's start date should be W46's 1991-01, and Part 2's
"power within 2 pts" is -1.7 .. +4.1 (line 6 above).

## Review check (2026-12-07, PR reviewer; outside the card)

The card's cells re-run with the committed code reproduce the tables exactly (D46 G / S / D,
D86 G / S / R, seed 7101). With another seed (424242, 1,000 draws) the headline cells move by
about 1-3.5 points: D46 S F0 19.3 / 0.8, F2 13.4 / 0.8, B 8.4 / 5.8; D46 D F0 13.7, F2 11.2,
B 9.5 / 2.2; D86 S F0 6.3 / 0.7, F1 9.1 / 0.9. Every family still fails the bar on D46; the reading
stands.

## Lead calls (desktop lead, 2026-12-07)

- **Dry-run line: adopted in principle, descriptive only.** Every new single-series gate's dry
  run will print the dose's mean over the largest-shift span before the gate window against its
  gate-row mean (SD units), with the window-rotation (F1) median beside the shifted median. It
  is never a pass or kill condition and changes no verdict. Implementation is queued for a
  small engineering lane; not done in this PR.
- **DEEPER follow-up launched now** as lane `regime-null-2`: a t-null with the real dose fixed
  and the outcome (with its controls) block-resampled within regime blocks cut at 2009-01.
