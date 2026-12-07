# shift-wave-3: the 0.8 line holds on short 12-month overlapping designs; below it "t >= 2 and shifted" passes 1.9-5.2% of null doses (none over 4.88% at 2 SE in 32 cell-arms), "both" 1.5-3.9%; no rule change

Methods lane `shift-wave-3`, 2026-12-07 (UTC, about 14:10-15:05; DEEPER, simulation, descriptive;
desktop cache). Branch `shift-wave-3` (from `main` 71b2d48), PR #361. Follow-up of
shift-wave-1 (#339): "the 0.8 line for 'both' on overlapping outcomes". Research only: no
strategy, no gate, **nothing re-scored, no verdict or count change, nothing adopted**. No
download (0 bytes); no Yahoo file read. Per-draw arrays (26 npz files) stay in scratch.

- Card [`cards/shift-wave-3.md`](cards/shift-wave-3.md), pushed before any number (f430485).
- Code `research/lib/shiftwave3.py` and offline tests `tests/test_shiftwave3.py` (4), pushed
  before the run (b4ac525). Code check before any draw (passed): the batched fitter equals
  `wide28.fit` on W51's real dose at all 41 calendars to 6e-13 and reproduces W51's t -0.416;
  on the E300 rows to 2e-13 with a synthetic dose.
- One run, 14:37-14:49 UTC (four size workers, one per design; the two power workers started
  in freed slots, never more than four at once): tables
  [`results/shift-wave-3.md`](results/shift-wave-3.md), every number in
  `results/shift-wave-3.json`. **No cell was cut.**

## Question

The single-series gate rule (gate-null-2, #207) asks for "t >= 2 and shifted rank <= 2 of 41"
(TS) and, when the dose's lag-1 acf is 0.8 or more, also rank <= 2 of 41 among surrogates
("both", TSB). The 0.8 line was set on next-month outcomes. shift-wave-1 found TS at 5.9-6.4%
on W51's 406 rows with a 12-month overlapping outcome for doses of acf 0.95-0.97 (which get
"both" anyway). Does TS pass doses **below** the line too often on short 12-month designs, so
that the surrogate family should gate at any persistence when the outcome overlaps?

## Method (the card's, as run)

- **Designs** (real outcome, controls and rows; French Mkt-RF over m+2 .. m+13, c12, c1, rv,
  NW 12, shifts k 25..103): **D51** W51's 406 rows 1991-01 .. 2024-10; **D300** and **D200** its
  last 300 and 200 rows; **E300** 300 rows 1950-01 .. 1974-12 (an earlier market history).
- **Null doses**: Gaussian AR(1), phi 0 (WN), 0.5, 0.7, 0.8 and the reference 0.9 above the
  line; arm N = raw minus its past 60-month mean, arm L = raw (paired). 40 cell-arms x 4,000
  draws. Nested IAAFT rank (40 surrogates of the draw's own dose) on the first 1,000 draws and
  on every draw passing TS on either side, so TSB is exact over all 4,000.
- **Power** (secondary): D51 and D200, level arm of WN, AR50, AR80, 1,000 draws each, planted
  slope with partial R^2 1% on the true calendar.
- "Over" = rate minus 2 MC SE above 4.88%; "at" = above 4.88% within 2 SE.

## Result

Predicted side (b > 0), rates in %; MC SE 0.2-0.4 for T, TS, TSB, S, 0.6-0.8 for I (1,000
draws). Ranges over the four designs and both arms:

| Dose | mean acf1 (share >= 0.8) | T: t >= 2 | **TS** (rule below the line) | **TSB** ("both") | S: shifted rank alone | I: IAAFT rank alone | abs t >= 2 |
|---|---|---|---|---|---|---|---|
| WN | 0.00 (0%) | 2.0-2.9 | **1.9-2.5** | 1.5-2.2 | 4.8-7.8 | 4.4-5.9 | 4.4-5.9 |
| AR 0.5 | 0.49-0.50 (0%) | 2.8-4.8 | **2.2-3.6** | 1.9-2.8 | 5.9-9.2 | 4.1-5.6 | 6.0-9.5 |
| AR 0.7 | 0.69 (0%) | 3.2-6.3 | **2.8-5.2** | 2.0-3.9 | 6.2-9.8 | 3.7-6.1 | 7.2-12.0 |
| AR 0.8 | 0.79 (40-44%) | 4.5-7.0 | **3.6-5.0** | 2.3-3.3 | 6.8-10.4 | 3.3-6.1 | 8.4-14.2 |
| AR 0.9 (reference, above the line) | 0.89 (99-100%) | 4.1-8.1 | 3.5-5.8 | 2.6-3.9 | 8.1-12.8 | 3.6-5.1 | 8.8-16.1 |

By design, TS for the 32 below-the-line cell-arms: D51 2.4-5.2, D300 2.1-4.8, D200 1.9-4.0,
E300 1.9-5.0. Mirror side (b < 0): TS 2.2-4.9, TSB 1.8-3.3. The two "at" cells are D51 AR70-N
(5.2, SE 0.35) and E300 AR80-L (5.0, SE 0.35). Over only in the reference group: D51 AR90-N
5.8 and D300 AR90-L 5.6 (where the rule already asks for "both": 3.9 and 3.7).

Power at partial R^2 1% (level arm, 1,000 draws; cost = TS minus TSB, paired SE):

| Cell | T | TS | TSB | cost of "both" |
|---|---:|---:|---:|---:|
| D51 WN | 56.2 | 53.6 | 51.4 | 2.2 (0.5) |
| D51 AR 0.5 | 30.6 | 28.1 | 24.5 | 3.6 (0.6) |
| D51 AR 0.8 | 24.5 | 21.1 | 17.5 | 3.6 (0.6) |
| D200 WN | 36.3 | 33.6 | 32.4 | 1.2 (0.3) |
| D200 AR 0.5 | 23.7 | 19.7 | 17.5 | 2.2 (0.5) |
| D200 AR 0.8 | 19.4 | 14.8 | 11.8 | 3.0 (0.5) |

## Reading (by the card's rules)

1. **Rule 1: "holds".** 0 of 32 below-the-line cell-arms are over (mirror side: 0 of 32). TS
   rises with the dose's memory (WN 1.9-2.5%, AR 0.8 3.6-5.0%) but stays at or under the
   rank's nominal 4.88% within 2 SE everywhere below the line. The short designs are **not**
   worse: D200 is the best-sized design (TS 1.9-4.0%), because its shifted rank alone is closer
   to nominal (4.8-6.9% against 6.8-10.4% on the 300-406-row designs).
2. **Rule 2: not applicable** (TS over nowhere below the line). "Both" passes 1.5-3.9% in every
   cell, including the reference AR 0.9 cells where TS reaches 5.6-5.8%.
3. **Rule 3: "in between".** "Both" costs 1.2-3.6 points of power (3.6 in two D51 cells, so
   not "cheap" by the card's 3-point line; nowhere above 5).
4. What the numbers show beside the rules: the shifted rank alone is mis-sized on a 12-month
   overlapping outcome at every persistence (WN 4.8-7.8%, AR 0.8 6.8-10.4%, as shift-wave-1
   saw at 6.7-7.5% for WN on W80's rows), and the two-sided NW 12 t is wide for persistent
   doses (abs t >= 2 in 8-14% at AR 0.8). The one-sided t >= 2 line together with the rank
   hides both below 0.8; above it (AR 0.9) TS begins to leave the line, which is where the
   rule already adds the surrogate rank. So the 0.8 line sits about where these designs say it
   should.

**Verdict (2026-12-07).** On 12-month overlapping single-series designs of 200-406 rows the
adopted rule is sized below the 0.8 line: "t >= 2 and shifted" passes 1.9-5.2% of null doses
with acf 0 to 0.8 (no cell-arm over at 2 SE) and "both" 1.5-3.9%; extending "both" below the
line would buy no size and cost 1-4 points of power. **No rule change proposed; nothing
re-scored.** shift-wave-1's open candidate ("the 0.8 line on overlapping outcomes") closes as
"holds".

Guess against result. T 5-7% on D51 / E300 and 7-10% on D200 (**wrong**: 2.0-7.0%, D200 not
higher); TS 3.5-5.5% on D51 / E300 and 5-7.5% on the short designs with rule 1 "move it to
every persistence" (**wrong**: "holds", the short designs are the best-sized); TSB 2-4%
(**right**: 1.5-3.9); IAAFT alone 4-6% (**right** within noise: 3.3-6.1); shifted rank alone
6-9% at WN (**partly**: 4.8-7.8) and 7-11% at AR 0.8 (**right**: 6.8-10.4); power TS 20-35% on
D51 (**right** for AR 0.5 / 0.8, **too low** for WN: 53.6) and rule 3 "in between" (**right**).

## Proposed (for the lead and the owner; nothing adopted)

- **No rule change.** Keep "both" at acf >= 0.8 for 12-month overlapping outcomes too; this
  closes shift-wave-1's "candidate for the open decisions" (Lane queue 19(d)) as "holds".
- Reading convention (extends shift-wave-1's): on an overlapping outcome the shifted rank alone
  is never a p-value of rank / 41 (4.8-12.8% here); only the full rule is sized.

## Limits

- Gaussian AR(1) doses only (no skewed, spiky or stepped dose; gate-null-4 and -6 cover those
  elsewhere); the nested family was IAAFT in every cell (a real gate picks phase or IAAFT by
  the end gap; for these Gaussian doses the two are close, gate-null-2).
- One market outcome (French Mkt-RF) with W51's controls; D300 and D200 are sub-periods of D51,
  not independent histories (E300 is). No panel design (shift-wave-2 covers W39, W55, W56).
- An AR 0.8 arm has a mean acf of 0.79 with 40-44% of its draws at or above 0.8, which a real
  gate would send to "both"; the card counted the whole arm as below the line, so its TS is if
  anything a slight over-statement of what the rule lets through.
- Power is one alternative (a planted linear slope, partial R^2 1%) on two designs, level arm.

## Do not redo

Planted-null size of "t >= 2 and shifted", "both", the shifted rank alone and the IAAFT rank
alone on W51's rows (406, last 300, last 200) and 1950-1974 (300 rows) with a 12-month
overlapping outcome, for own-normed and level AR(1) doses with phi 0, 0.5, 0.7, 0.8, 0.9;
planted-slope power (R^2 1%) on D51 and D200.

## Follow-ups (not run)

- **DEEPER** (low priority while the rule holds): the same size check for a 3-month overlapping
  outcome (NW 3) on short rows, the design of W72 (333 rows) and W75 (249 rows, acf 0.72, gated
  on TS alone); expected sized, since the overlap is shorter.
- **DEEPER** (low priority): skewed or spiky doses below 0.8 on a short 12-month design (the
  IAAFT rank is what fixes skew; TS alone was not tried on them here).
- shift-wave-1's dependence-corrected shifted p-value stays low priority: below the line the
  full rule never needed it here.
