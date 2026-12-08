# Card shift-wave-4: on the short 3-month overlapping designs of W72 and W75, does "t >= 2 and shifted rank" pass null doses below the 0.8 acf line too often?

Lane `shift-wave-4` (2026-12-07, UTC; DEEPER methods lane, desktop; simulation). Follow-up of
shift-wave-3 (#361, in review): "the same size check for a 3-month overlapping outcome (NW 3)
on short rows, the design of W72 (333 rows) and W75 (249 rows, acf 0.72, gated on TS alone)".
Methodology study: no strategy, no backtest, no new gate, **nothing re-scored, no verdict or
count change, nothing adopted**; anything below is proposed at most (rule changes are the
owner's open decisions).
**Card written and pushed before any simulation result of this lane is computed.**

## Question

The adopted single-series gate rule (gate-null-2, #207): a pass needs t >= 2 with the predicted
sign and rank <= 2 of 41 among 40 earlier-dose ("shifted") calendars (**TS**); when the dose's
lag-1 acf is 0.8 or more it also needs rank <= 2 of 41 among 40 phase / IAAFT surrogates
("both", **TSB**). shift-wave-3 found the rule sized below the line on 12-month overlapping
designs of 200-406 rows (TS 1.9-5.2%, no cell-arm over 4.88% at 2 SE). Two real gates use a
**3-month** overlapping outcome (NW 3) on short rows: W72 `storage-premium` (wide-44; 333 rows,
dose acf 0.96, so it was gated on "both") and W75 `rule-intensity` (wide-46; 249 rows, dose acf
0.72, so gated on TS alone).

1. On W72's and W75's real designs, how often does TS pass a dose with no link to the outcome,
   for doses with lag-1 acf 0 to 0.8, on each gate's favoured sign?
2. Where TS is over the bar, does the nested IAAFT rank ("both") bring it under?
3. Could W75's verdict be affected by a mis-sized TS (descriptive only)?
4. Beside: the power of TS and of "both" at a planted partial R^2 of 1%.

**Pre-stated about question 3 (before any number):** W75 failed on the sign (t -0.26 with
b > 0 predicted; shifted rank 30 of 41). A TS rule that is too lenient can only create false
passes; one that is too strict can only lose true ones, and no one-sided rule for b > 0 passes a
negative t. So **W75's fail cannot be turned by a size problem of TS in either direction**; the
study reads whether the rule W75 was gated on is sized for designs like it (which matters for
future 3-month gates and for any pass on such a design). W72 likewise failed (t -0.28 with
b < 0 predicted, rank 25 of 41; "both" gating). If TS is over on W75's design, the record says
what the lead would need to decide (whether "both" should gate below 0.8 on short 3-month
designs); nothing is re-scored here.

## What the repo already knows (searched before this card; not redone)

- **gate-null-2 (#207)**: next-month outcome, T 300 / 600: TS 0.9-3.1% for Gaussian AR(1)
  nulls; 0.8 line set from one cell (shifted rank alone 7.5% at phi 0.8).
- **shift-wave-1 (#339)**: 12-month outcome, W80's and W51's rows, persistent doses (acf >= 0.9).
- **shift-wave-3 (#361)**: 12-month outcome, W51's 406 / 300 / 200 rows and 1950-1974, phi 0 to
  0.9: holds. Its "do not redo" cells are not redone. Nothing has measured a **3-month**
  overlapping outcome, nor W72's futures-return outcome or W75's rows.

## Data and code

No download (0 bytes). Desktop cache, read as they are: wide-44's EIA files
(`wide-44/eia/2026-12-03/`: WTI contract 1 and 2 daily, weekly crude stocks ex SPR), wide-46's
Federal Register facet counts (`wide-46/fedreg/2026-12-03/`), French factors snapshot
2026-11-12 (monthly and daily Mkt-RF); for the optional section only, wide-32's P8 vintage
`G.19 DTCTLR.M` vintages. No Yahoo file is read. Code `research/lib/shiftwave4.py` (imports
`shiftwave1`, `wide44`, `wide46`, `wide28`, `wide32`, `gatenull2`; it re-implements
shift-wave-3's small helpers rather than importing its unmerged module), offline tests
`tests/test_shiftwave4.py`, pushed before the first run.

**Code check before any draw (else stop):** on each design the batched fitter
(`shiftwave1.fit_family`) equals the gate's own fitter on the gate's real dose at k = 0 and at
all 40 shifts to 1e-8 (W72: `wide44.fit`; W75: `wide28.fit` as `wide46` calls it) and
reproduces the published t (W72 -0.28, W75 -0.26, to two decimals); the rows are contiguous
(333 and 249) and the dose array covers the rows plus 103 earlier months.

## Designs (outcome, controls and rows real; only the dose is replaced)

| Design | Rows | Months | Outcome | Controls | NW | Favoured sign |
|---|---:|---|---|---|---:|---|
| W72 | 333 | 1996-03 .. 2023-11 | WTI futures excess return (contract 2 held into contract 1) over m+2 .. m+4 | own past 12-month and 1-month return, 12-month realised variance, constant | 3 | b < 0 (bottom) |
| W75 | 249 | 2004-10 .. 2025-06 | French Mkt-RF over m+2 .. m+4 | past 12-month and 1-month Mkt-RF, realised variance (`wide28.build`, h 3), constant | 3 | b > 0 (top) |

The gates' 40 shifts k = 25, 27, .., 103 months.

## Null doses (no link to the outcome by construction)

Raw series r = Gaussian AR(1) with unit innovations and an exact start (`shiftwave1.ar_paths`),
phi 0 (WN), 0.5 (AR50), 0.7 (AR70), 0.8 (AR80) and, as the reference above the line, 0.9
(AR90). Two arms from the **same** draw: **N** = r minus its own past 60-month mean
(`shiftwave1.own_norm`); **L** = r over the same months. 5 generators x 2 arms x 2 designs =
**20 cell-arms**, of which 16 are meant to sit below the line (WN .. AR80). Per draw the dose's
lag-1 acf over the dose months the gate holds (rows + 103); each cell-arm reports its mean and
the share of draws at or above 0.8. W75's own dose (acf 0.72, a level series) sits nearest
**AR70-L**.

## Per draw

True-calendar NW t, the 40 shifted t, the rank of the true t from the top and from the bottom.
**Nested IAAFT rank** (40 IAAFT surrogates of the draw's own dose over the months the gate holds,
`shiftwave1.nested_iaaft_rank`) on (a) the first 1,000 draws of every cell-arm and (b) every
other draw that passes TS on either side, so that TSB is exact over all draws.

Rates (in % of draws, binomial MC SE shown), on the **favoured** sign (W72 bottom, W75 top) and
the other sign beside: T (t past 2 on that sign), **TS**, **TSB**; beside: shifted rank alone
(S), IAAFT rank alone (I, first 1,000), abs t >= 2, SD of the true t.

## Draws, seeds, precision (fixed now)

- **4,000 draws per cell-arm** (MC SE 0.34 points at 5%); N and L share the raw draws.
  IAAFT rank alone on 1,000 draws (0.69 at 5%).
- Seeds: `numpy.random.default_rng([8014, design, generator])` for the raw series (batches of
  200, in order; design W72 = 0, W75 = 1; generator WN, AR50, AR70, AR80, AR90 = 0..4);
  `[8014, design, generator, 1, draw]` for a draw's nested surrogates (shared by its N and L arm).
- CPU only, at most 4 worker processes (one per design, power, optional), RSS < 2 GB in all;
  each (design, generator) is saved to scratch when done (`shift-wave-4-*.npz` in the lead's
  scratch dir) and skipped on a restart (checkpoint). If the main part would take more than
  about 45 minutes of wall time, cut in this order (never draws per cell): the optional section,
  then the AR90 reference, then the power part; the record says which.

## Power (secondary)

On both designs, L arm of WN, AR50 and AR80: 1,000 draws each; outcome y + s beta x, x = the
draw's true-calendar dose, s the favoured sign, beta > 0 set per draw so that x's partial R^2
after the controls is 1% (shift-wave-3's `planted` rule); the 40 shifted t and the nested IAAFT
rank (every draw passing TS on the favoured side, plus the first 300 draws). Seeds
`[8014, design, generator, 2]` and `[8014, design, generator, 3, draw]`. Rates T, TS, TSB on the
favoured sign; cost of "both" = TS minus TSB (paired SE).

## Reading rules (fixed now)

**The size bar** (the lead's): a cell-arm is **over** if TS on the favoured sign minus 2 MC SE
is above **5.0%**; **at** if above 5.0% but within 2 SE; **under** otherwise. Beside, the same
status against shift-wave-3's 4.88% (the rank's nominal level), for comparability only.
A cell-arm counts as below the line if its mean dose acf1 < 0.8 (an AR80 arm at 0.8 or more
moves to the reference group).

1. **Is TS sized below the line on these 3-month designs?** Over the below-the-line cell-arms
   (up to 16):
   - **"holds"**: over in at most one cell-arm (about what 16 reads at 2 SE give by chance) and
     in no WN cell-arm;
   - **"mis-sized on design X from acf a"**: both arms of one generator over on a design;
     a = the smallest mean acf1 among the over generator-arms on that design, rounded down to
     0.1 (if WN: "at every persistence");
   - **"unclear"**: anything else.
   The other sign is shown beside; the verdict is the favoured sign's.
2. **Does "both" fix it?** Only where TS is over: "fixes it" if TSB is under or at the 5.0% bar
   in all of them; "does not fix it" otherwise.
3. **W75 (question 3)**: the W75 cell-arms AR70-N and AR70-L (and AR80, which straddles W75's
   acf) are read. As pre-stated, W75's fail is not affected whatever they show. If either AR70
   arm is over, the record states the lead's decision: whether gates of W75's kind (3-month
   overlap, short rows, acf 0.6-0.8) should gate on "both", with TSB and the power cost beside.
   If they hold: "W75 was gated on a sized rule".
4. **Power** (secondary): "both" is **cheap** if TS minus TSB is at most 3 points in all six
   power cells, **costly** if above 5 points in any, **in between** otherwise.
5. Whatever the outcome: descriptive, **no rule is adopted here**.

## Optional second section (declared now; run only if the main part is done inside the budget)

Skewed and spiky doses below 0.8 on one short **12-month** design: shift-wave-3's **D200** (the
last 200 of W51's 406 rows, 2008-03 .. 2024-10 as shift-wave-3 builds it: French Mkt-RF
m+2 .. m+13, c12, c1, rv, NW 12; rebuilt here with shift-wave-3's recipe and checked: W51's
real dose on the full 406 rows reproduces t -0.416 and the fitter equality to 1e-8).
Generators (raw series; N and L arms as above):
- **LN0**: exp(z), z iid N(0, 1) (log-normal, skew about 6, acf 0);
- **LN80**: exp(z), z a Gaussian AR(1) with phi 0.8 scaled to unit variance (acf about
  (e^0.8 - 1) / (e - 1) = 0.71);
- **J0**: spikes: e = B x 5 u + 0.2 v, B Bernoulli(0.05), u, v iid N(0, 1) (acf 0, kurtosis
  far above 3);
- **J70**: the same spike innovations fed into an AR(1) with phi 0.7 (spike and decay, acf 0.7).
4,000 draws per cell-arm (8 cell-arms), the same per-draw statistics and nested IAAFT rule,
seeds `[8014, 2, g]` with g = 5 .. 8 in the order above. The bar is shift-wave-3's (over if TS
minus 2 SE above 4.88%, predicted side b > 0) with its rule 1 read on these 8 cell-arms:
"holds" if at most one is over; "skew breaks TS" if both arms of one generator are over; then
TSB as in rule 2. Descriptive; nothing adopted.

## Guess (before any number)

- T 3-6% on both designs (NW 3 on a 3-month overlap is close to right), rising a little with phi.
- TS 2-4.5% below the line on both designs: rule 1 **"holds"**; S (shifted rank alone) 4.5-8%.
- TSB 1.5-3.5%; I (IAAFT alone) 4-6%.
- W75's AR70 arms: TS 3-4.5%, under the bar: "W75 was gated on a sized rule".
- Power at partial R^2 1%: TS 25-45% for WN, 15-30% for AR80; "both" costs 1-4 points:
  **"in between"**.
- Optional: TS on log-normal and spike doses 2-5%; "holds".
