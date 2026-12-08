# Card shift-wave-3: on short designs with a 12-month overlapping outcome, does "t >= 2 and shifted rank" pass null doses with lag-1 acf below 0.8 too often, and does "both" fix it?

Lane `shift-wave-3` (2026-12-07, UTC; DEEPER methods lane, desktop; simulation). Follow-up of
shift-wave-1 (#339): "the 0.8 line for 'both' on overlapping outcomes: doses with acf 0 to 0.8
(white noise, AR 0.5, 0.7, 0.8; own-normed and level) on short 12-month designs (200-400 rows,
W51's and shorter), reading 't >= 2 and shifted' against 'both'". Methodology study: no strategy,
no backtest, no new gate, **nothing re-scored, no verdict or count change, nothing adopted**;
anything below is proposed at most (rule changes are the owner's open decisions).
**Card written and pushed before any simulation result of this lane is computed.**

## Question

The adopted single-series gate rule (gate-null-2, #207): a pass needs t >= 2 with the predicted
sign and rank <= 2 of 41 among 40 earlier-dose ("shifted") calendars; when the dose's lag-1
autocorrelation is 0.8 or more it also needs rank <= 2 of 41 among 40 phase / IAAFT surrogates
("both"). The 0.8 line was set on next-month outcomes (one cell, 7.5% against a 7.3% line).
shift-wave-1 found on W51's 406 rows with a 12-month overlapping outcome (NW 12) that
"t >= 2 and shifted" passed 5.9-6.4% of null doses (acf 0.95-0.97; the NW t alone 7.5-7.7%),
and that the shifted rank alone is at the 7.3% line even for a white-noise dose on W80's
12-month design. It did not measure doses **below** 0.8 on short designs, which are exactly the
ones the rule lets through on "t >= 2 and shifted" alone.

1. On short 12-month overlapping designs (200-406 rows), how often does "t >= 2 and shifted"
   (the rule below the line) pass a dose with no link to the outcome, for doses with lag-1 acf
   from 0 to 0.8?
2. Does adding the nested IAAFT rank ("both") bring those rates to nominal?
3. If the line should move, where to (any persistence, or from some acf up)?
4. Beside (secondary): what does "both" cost in power against "t >= 2 and shifted" for such
   doses at a planted partial R^2 of 1%?

## What the repo already knows (searched before this card; not redone)

- **gate-null-2 (#207)**: next-month outcome, T 300 / 600, Gaussian AR(1) doses: the full rule
  ("t >= 2 and shifted") passes 0.9-3.1% of nulls; the shifted rank alone 5.4-7.5% at phi 0.8;
  0.8 line set from one cell.
- **shift-wave-1 (#339)**: W80's 1,011 rows and W51's 406 rows, 12-month outcome, NW 12;
  own-normed and level doses with phi 0, 0.90, 0.96, 0.99, 1 (W51 only 0.96, 0.99, 1): see the
  question. Its "do not redo" list (those cells) is not redone; the white-noise / AR 0.5-0.8
  cells and the shorter row windows here are new.
- **shift-wave-2 (#342)**: panel DK designs (W39, W55, W56): the full panel rule keeps its size.
  Not single-series; not redone.

**New here**: doses below the 0.8 line (white noise, AR 0.5, 0.7, 0.8, own-normed and level),
with an AR 0.9 reference just above it; W51's rows cut to 300 and 200 rows (the real 12-month single-series gates W46 and W51 have
405-406 rows; W72's 333 and W75's 249 rows are on 3-month outcomes, so a shorter 12-month gate
is plausible); a second, earlier
market history of 300 rows; "both" computed for every draw that passes "t >= 2 and shifted";
a small planted-signal power contrast.

## Data and code

No download (0 bytes). Desktop cache: French factors snapshot 2026-11-12 (monthly and daily
Mkt-RF), wide-32's P8 vintage `G.19 DTCTLR.M` vintages (for the code check on W51's real dose only).
No Yahoo file is read. Code `research/lib/shiftwave3.py` (imports `shiftwave1`, `wide28`,
`wide32`, `gatenull2`), offline tests `tests/test_shiftwave3.py`, pushed before the first run.

**Code check before any draw (else stop):** on W51's 406 rows the batched fitter
(`shiftwave1.fit_family`) equals `wide28.fit` on W51's real dose to 1e-8 at k = 0 and at all 40
shifts and reproduces W51's published t -0.416; on the E300 rows the same equality on one
synthetic dose at all 41 calendars.

## Designs (outcome, controls and rows real; only the dose is replaced)

All: French Mkt-RF summed over months m+2 .. m+13 (12-month overlapping), controls c12, c1, rv
and a constant (wide-28's `build`, `h` 12), Newey-West 12 lags, the gates' 40 shifts
k = 25, 27, .., 103 months.

| Design | Rows | Months | Note |
|---|---:|---|---|
| D51 | 406 | 1991-01 .. 2024-10 | W51 `card-credit`'s rows (shift-wave-1's D51) |
| D300 | 300 | the last 300 rows of D51 | about W72's length (W72: 3-month outcome) |
| D200 | 200 | the last 200 rows of D51 | shorter than W75's 249 (3-month outcome) |
| E300 | 300 | rows 1950-01 .. 1974-12 | an earlier, non-overlapping market history |

## Null doses (no link to the outcome by construction)

Raw series r = Gaussian AR(1) with unit innovations and an exact start, phi 0 (WN), 0.5 (AR50),
0.7 (AR70), 0.8 (AR80) and, as the reference just above the line, 0.9 (AR90). Two arms from the
**same** draw: **N** = r minus its own past 60-month mean (`shiftwave1.own_norm`); **L** = r.
5 generators x 2 arms x 4 designs = **40 cell-arms**. Per draw the dose's lag-1 acf is computed
over the dose months the gate holds (rows + 103), and each cell-arm reports its mean and the
share of draws at or above 0.8 (a real gate would apply "both" to those draws). The arms of
AR80 and AR90 straddle the line (own-norm lowers the acf a little).

## Per draw

The true-calendar NW t, the 40 shifted t, the rank of the true t from the top (predicted b > 0)
and from the bottom (mirror side). **Nested IAAFT rank** (40 IAAFT surrogates of the draw's own
dose over the dose months the gate holds, `shiftwave1.nested_iaaft_rank`) on (a) the first
1,000 draws of every cell-arm (unconditional: the IAAFT rank alone) and (b) every other draw
that passes "t >= 2 and shifted" on either side, so that "both" is exact over all draws.

Rates read (in % of draws, binomial MC SE shown):
- **T**: t >= 2 (predicted side); **TS**: t >= 2 and shifted rank <= 2 of 41 (the rule below
  the line); **TSB** ("both"): TS and IAAFT rank <= 2 of 41; beside: shifted rank alone,
  IAAFT rank alone (first 1,000), abs t >= 2, SD of the true t; mirror side of T, TS, TSB.

## Draws, seeds, precision (fixed now)

- **4,000 draws per cell-arm** (MC SE of a rate: 0.34 points at 4.9%, 0.28 at 3%); N and L arms
  share the raw draws (paired). IAAFT rank alone on 1,000 draws (0.68 at 4.9%).
- Seeds: `numpy.random.default_rng([8013, design, generator])` for the raw series (batches of
  200, in order; design index in D51, D300, D200, E300 order, generator in WN, AR50, AR70, AR80,
  AR90 order); `[8013, design, generator, 1, draw]` for a draw's nested surrogates (the same
  surrogate seed for the N and L arm of a draw).
- One run on the CPU, at most 4 worker processes. If it would take more than about 45 minutes
  of wall time, cells are cut in this order (never draws per cell): E300, then the AR90
  reference, then the power part; the record says which.

## Secondary: power (planted signal)

On D51 and D200, the L arm of WN, AR50 and AR80: 1,000 draws each, outcome y + beta x (x = the
draw's true-calendar dose), beta > 0 set per draw so that the partial R^2 of x (after the
controls) is 1%; the 40 shifted t and the nested IAAFT rank (every draw passing TS, plus the
first 300 draws) on the same planted outcome. Seeds `[8013, design, generator, 2]` and
`[8013, design, generator, 3, draw]`. Rates T, TS, TSB; the cost of "both" = TS minus TSB
(paired, with SE).

## Reading rules (fixed now)

A cell-arm is **below the line** if its mean dose acf1 < 0.8. "Over" for a rate: rate minus
2 MC SE > 4.88% (the shifted rank's nominal level, shift-wave-1's reading of D51's 5.9-6.4%);
"at" if the rate is above 4.88% but within 2 SE; "under" otherwise.

1. **Does the rule below the line hold on short 12-month designs?** On TS, predicted side,
   over the 32 below-the-line cell-arms (WN, AR50, AR70, AR80 x N, L x 4 designs; an AR80 arm
   whose mean acf1 is 0.8 or more moves to the reference group):
   - **"move it to every persistence"**: TS over in both WN arms in at least two designs;
   - **"move it down to acf a"**: not the case above, but TS over in both arms of one generator
     in at least two designs; a = the smallest mean acf1 among those generator-arms, rounded
     down to 0.1;
   - **"holds"**: TS over in at most two of the 32 cell-arms (about what 32 reads at 2 SE give
     by chance) and in no WN cell-arm on two designs;
   - **"unclear"**: anything else.
   The same reading on the mirror side is shown beside; the verdict is the predicted side's.
2. **Does "both" fix it?** In every cell-arm where TS is over, TSB is read: "fixes it" if TSB is
   under or at in all of them; "does not fix it" if TSB is over in any (then the t itself is the
   problem; noted, nothing proposed beyond a follow-up).
3. **Power** (secondary): "both" is **cheap** below the line if TS minus TSB is at most 3 points
   in all six power cells, **costly** if above 5 points in any, **in between** otherwise.
4. Whatever the outcome: descriptive, **no rule is adopted here**; a "move" reading becomes a
   proposal for the owner's open decisions with the rates and the power cost beside it.

## Guess (before any number)

- T (t >= 2 alone) 5-7% on D51 and E300, 7-10% on D200 (NW 12 on 200 overlapping rows is
  under-wide), rising little with phi below 0.8.
- TS: 3.5-5.5% on D51 / E300, 5-7.5% on D300 / D200; rule 1 **"move it to every persistence"**
  driven by D300 and D200 (the short designs), not by D51.
- TSB ("both") 2-4% everywhere, so rule 2 **"fixes it"**.
- IAAFT rank alone 4-6%; shifted rank alone 6-9% at WN, 7-11% at AR80.
- Power: TS 20-35% at partial R^2 1% on D51, lower on D200; "both" costs 2-5 points:
  rule 3 **"in between"**.
