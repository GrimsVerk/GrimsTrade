# Card regime-null-2: a null for the t itself (the outcome block-resampled within regime blocks)

Lane `regime-null-2` (2026-12-07, UTC; DEEPER methods lane, desktop lead). Methodology study:
no strategy, no backtest, no new gate, no new verdict, no count change, **no adoption
decision** (a rule is proposed only; nothing is re-scored). **Card written and pushed before any
number of this lane is computed.** Only numbers already in the record were read before it:
regime-null-1's record and tables (PR #360, branch `regime-null-1`), gate-null-4 (#248) and
gate-null-6 (#272) as merged.

Source: regime-null-1's DEEPER follow-up ("a null for the t rather than for the rank: keep the
real dose and resample the outcome (with its controls) in blocks within regime blocks (2009-01
cut) ... size it on D46's S and D cells and D58's D cell"). regime-null-1 found that
regime-keeping placebo families fix the rank but not the size: for persistent doses a break moves
the true t itself, and the t >= 2 line, which holds the status quo's size, sees the break (D46
step, favoured sign: status quo 15.8%, best family (#248's dummy B) 6.6 / 6.5% but 11.3% on the
dip, F2 9.8%). Do not redo: regime-null-1's F0 / F1 / F2 / B comparison with its cells (here F0,
F2 and B are recomputed only as comparators on this lane's own draws), gate-null-2/4/5/6.

## Question

Keep the dose fixed and build the null distribution of the **t** by resampling the outcome
together with its controls in blocks **within** the regime blocks (rows before 2009-01-01, rows
from 2009-01-01). Each regime keeps its own outcome rows, so the dose's alignment with the
outcome's regime means (the break's share of t) stays in every null draw, while the timing inside
each regime is random. The gate would ask whether the true t is extreme against that null. Does
this hold size on the designs where every family failed, is it over-conservative where there is
no break, and what power does it give up against the status quo?

## The null (fixed now)

Rows i = 1..n in calendar order at grid positions c_i, outcome y, controls z (with the
constant), dose x on the rows. A null draw b is an index map pi_b on the rows that sends every
row to a row of **the same regime** (regime = c_i before / from the grid position of
2009-01-01). The draw's statistic t*_b is the design's own t (OLS of y[pi_b] on z[pi_b] and x,
Newey-West Bartlett with the design's lags over the rows' calendar positions c, i.e. in the dose's
time order), computed with `gatenull4.nw_t_cols`. The identity map gives the true t.

- **BP, block permutation (primary)**: per regime of n_r rows, a uniform random circular offset,
  then the rotated rows cut into consecutive blocks of L rows (the last one shorter), the blocks
  put in a random order (without replacement). Every row is used once, so each regime's means of
  y and z (and Z'Z, Z'y) are kept exactly.
- **SB, stationary bootstrap (secondary)**: Politis-Romano within each regime, circular inside
  the regime, block lengths geometric with mean L, with replacement (the regime means vary from
  draw to draw).
- **Block length L** (fixed now): weekly designs (D86, D58; 4-week outcomes, NW 4) **13 rows**
  (a quarter, over 3x the overlap and the NW lags); the monthly design (D46; 12-month outcome,
  NW 12) **24 rows** (twice the overlap; 9 and 8 blocks in its two regimes). No merging: a regime
  shorter than 2L rows (D86's 17 pre-2009 rows) gets one block plus a remainder.
  Sensitivity (secondary, BP only, cells G and S of D86 and D46): L/2 and 2L (weekly 7 and 26,
  monthly 12 and 48).
- **Draws**: B = 399 per null. The sims of a cell run in groups of 100; each group draws its own
  399 index maps, shared by its 100 sims (the outcome is the same real series in every sim, so
  only the dose differs between them). p_s = (1 + #{s t*_b >= s t}) / (B + 1) on predicted sign s.

## Rules compared (fixed now; single form throughout)

- **TN (primary)**: pass on sign s if p_s <= 2/41 (= 0.0488, the status quo's rank level), i.e.
  at most 18 of the 399 draws at or beyond the true t on the predicted side.
- **TN+t**: TN and s t >= 2 (the t line kept).
- **TN+F0**: TN and the true t's rank <= 2 of 41 among the 40 shifted calendars (the t-null
  replacing the t line in the status quo's pair).
- Comparators on the same draws: **SQ** (status quo single form: s t >= 2 and rank <= 2 of 41
  among the shifted calendars F0), **F2** and **B** single form as regime-null-1 defined them
  (code copied from `research/lib/regimenull1.py` on branch `regime-null-1`).
- TN, TN+t and TN+F0 are each read under BP and under SB.

## Designs (fixed now)

- **D86, D58, D46**: regime-null-1's three designs exactly (W86's rows, W58's rows, #248's W46
  shape; real outcomes and controls; its loaders copied). Synthetic doses on its regular grids.
- **No-break designs** (to check the null is not over-conservative): **D46f** and **D86f**, the
  same rows with the outcome replaced by y minus its regime mean plus its overall mean (no level
  break at 2009 in the outcome; controls unchanged).

## Cells (fixed now; regime-null-1's, seed 7201)

| Cell | dose | sims |
|---|---|---:|
| G | Gaussian AR(1), unit SD, phi of the design (D86 0.966, D58 0.68, D46 0.98), no break | 1,000 |
| S | G + a -1 SD step from 2009-01-01 | 1,000 |
| D | G + -1 SD over 2009-01-01 .. 2013-12-31 | 1,000 |
| R (D86, D86f) | W86's real dose IAAFT-resampled with random timing (`gatenull6.iaaft_batch`) | 1,000 |
| P-/P+ (power) | G with an effect planted so the dose explains 1% (weekly) or 5% (D46) of the outcome's variance, sign -1 / +1 | 500 each |
| PS-/PS+ (D46, D46f; secondary) | the same effect planted on an S dose (a real effect through a dose with a regime step) | 500 each |

The planted effect is added to y before the resampling (it moves with its rows), as a real effect
would. False passes in %, b < 0 / b > 0; the favoured sign is the one a -1 SD step pushes the true
t toward on that design (D46: b < 0, as found).

## Bar for a proposal (fixed now; applied to TN under BP)

1. **Size**: in every null cell (G, S, D, R) of every design (D86, D58, D46, D46f, D86f), **both
   signs <= 7.5%** (1,000 sims: SE about 0.8 points at 7.5%; within 1 SE of the line =
   borderline, not decided).
2. **Not over-conservative**: on D46f and D86f, cell G, the mean of the two signs is >= 2.5%.
3. **Power stated against SQ** in P (and PS): mean of the two planted signs, in points. If TN's
   power is more than 10 points below SQ's on any design, the rule is "size-safe, costly".

A rule meeting 1-2 is proposed as "size-safe" (with 3's label). The secondary rules (TN+t, TN+F0,
and all three under SB) are read against the same bar and reported; if only a secondary passes,
that is said as found among six readings, not as a pre-registered result.

## Part C (descriptive only; no verdict changes, no re-score)

The real W86, W58 and W46 doses and rows (regime-null-1's Part 1 reproduction, rows with a
missing dose dropped as in the gates): the true t, the BP null's median and 5/95%, and p on the
gate's predicted sign. Shown to illustrate where the break's share puts the null's centre.

## Guesses (before any number)

- TN/BP holds the step on D46: favoured 5-8% (status quo 15.8% in regime-null-1); the dip 5-8%.
- G cells: weekly 4-6%; D46 G 5-9% (a slow dose against an outcome whose slow parts longer than
  24 months are scrambled by the blocks: some risk of over-rejection).
- No-break designs: TN about as sized as on G, not over-conservative (mean of signs 3-6%).
- SB about as sized as BP, 0-2 points more conservative.
- Power: on weekly designs TN at least as high as SQ (no t line; 0 to +15 points); on D46 TN
  loses 5-15 points against SQ (part of a slow dose's signal is between the regimes); in PS on
  D46 the loss is larger (10-25 points).
- TN+t: size at or below TN's and SQ's, power below both.
- Probability that TN/BP meets bar 1-2: 45%; that it is also not "costly": 30%.

## Output

`research/regime-null-2.md` (record), `results/regime-null-2-*.md` (tables), code
`research/lib/regimenull2.py` (checkpointed per cell to the lane's scratch dir), offline tests
`tests/test_regimenull2.py` (the resamplers keep every row in its regime, BP uses each row once,
the identity map reproduces the true t). Rows in `tries.md`: kind `note` (methods study, not a
try), one per part. Budget: CPU only, under 3 GB RSS; no download (cached CFTC, NY Fed, French
and Yahoo files as regime-null-1 read them; **no new request to any Yahoo host**).
