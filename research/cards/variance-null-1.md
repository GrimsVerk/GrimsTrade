# Card variance-null-1: are the shifted rank, the phase rank and the NW t sized for a variance outcome with persistent variance controls?

Lane `variance-null-1` (2026-12-07, UTC; DEEPER methods lane, desktop; simulation; wide-51's
follow-up "DEEPER (method): the size of the phase rank for a variance outcome with persistent
controls"). Methodology study: no strategy, no backtest, no new gate, **no verdict changes, no
count change, nothing adopted**; anything below is proposed at most (rule changes are the
owner's open decisions). **Card written and pushed before any simulation result of this lane is
computed.**

## Question

W83 `slow-variance-load` (wide-51, #344) was the first gate with a variance outcome: ln
realised variance of daily Mkt-RF over m+2 .. m+4 on as-known 12-month production growth,
controls rv (3-month ln RV to m+1), rv12 (12-month ln RV), c12, c1; NW 3; 1,020 rows
1940-07 .. 2025-06. It failed: t -1.54, -t rank 1 of 41 shifted calendars, 3 of 41 phase
surrogates (gating; dose acf1 0.953, end gap 0.09), IAAFT 5 of 41 shown.

The outcome is persistent (variance clusters), its level form is strongly right-skewed, and two
controls are persistent variance measures that overlap the dose's slow movements. Every
earlier size study (gate-null-2 #207, gate-null-4/5/6, common-dose-size-1 #317, shift-wave-1
#339) used return outcomes. Before any future variance-outcome gate:

1. Is the NW t (NW 3, as W83) sized for a null dose on this design: P(t <= -2) against the
   normal 2.28%?
2. Is the shifted rank (rank of -t <= 2 of 41, k 25 .. 103) sized: P against 4.88%?
3. Is the phase rank (<= 2 of 41 phase surrogates of the dose, the gate's family for W83) sized?
   The IAAFT rank beside it.
4. Is the gate's full rule (b < 0, t <= -2, shifted rank <= 2, surrogate rank <= 2: "both" + t)
   sized, and "both" without t?
5. Does the outcome's skew drive any mis-size (log against level outcome), and do the
   persistent variance controls (with against without rv, rv12)?

## What the repo already knows (searched before this card; not redone)

- gate-null-2 (#207): AR(1) level doses, next-month return outcome: shifted rank alone 5.4-19%
  for phi 0.8-0.99; phase / IAAFT surrogates near nominal; t >= 2 with the shifted rank
  0.9-3.1%. Rule "both" for acf >= 0.8 follows.
- shift-wave-1 (#339, `gate-null.md` "The wave in k"): on W80's real return design the shifted
  rank alone is 6.7% (white noise) to 26% (random-walk level) for rank <= 2 of 41; "both" with
  t 1.5-3.8%; the IAAFT rank alone 4.1-5.5%; NW t >= 2 2.0-4.6% (W80) and 5.9-6.4% (W51).
- shift-wave-2 (#342, same machinery, panel DK return designs W39, W55, W56): shifted rank
  alone 13-23%, the full panel rule 0.8-3.3%.
- No record has sized any family on a variance outcome. **New here**: a variance outcome, its
  level (skewed) form, and persistent variance controls.

## Data and code

No download. Desktop cache as wide-51 used it (P8 vintage `G.17 IP.B50001.S` vintages and the French factor
files, monthly and daily, all cached 2026-11-12). Code `research/lib/variancenull1.py` (pure
functions plus a run script; imports `wide51`, `wide28`, `shiftwave1`, `gatenull2`), offline
tests `tests/test_variancenull1.py`, pushed before the first draw.

**Code check before any draw (else stop):** on W83's rows the batched fitter (Frisch-Waugh on
the constant and the controls, then `gatenull2.nw_slope_t`, the dose read by month index) must
equal `wide28.fit` to 1e-8 on W83's real dose at k = 0 and at all 40 shifts, and reproduce W83's
published t -1.54, its shifted rank 1, its phase rank 3 and its IAAFT rank 5 (seed 5183, as
`wide51.run_gate`).

## Designs (outcome, controls and rows are real; only the dose is replaced)

The same 1,020 rows (1940-07 .. 2025-06, row month m, entry at the end of m+1), NW 3:

- **V** (main, W83's gate): outcome ln RV over m+2 .. m+4; controls rv, rv12, c12, c1.
- **VL** (skew contrast): outcome the level RV (sum of squared daily Mkt-RF, W83's cell 11),
  same controls (as W83's cell 11: ln rv, ln rv12).
- **V0** (control contrast): outcome ln RV, controls c12, c1 only (no persistent variance
  control).

W83's outcome is already the log; the brief's "log-variance outcome variant" is therefore read
the other way round: VL, the skewed level outcome, is the variant.

Every design is fitted to the **same** null doses (paired across designs).

## Null doses (no link to the outcome by construction)

Each null dose is a series over W83's real dose months (the first dose month the shifts and the
phase surrogates of W83 use, to 2025-09; the code takes the length from the real dose and
checks it is contiguous), so the shifted calendars and the surrogate span are W83's.

| Generator | Null dose |
|---|---|
| WN | Gaussian white noise |
| AR | Gaussian AR(1) with phi = the real dose's lag-1 acf (0.953 published; recomputed), exact stationary start |
| IV | IAAFT surrogate of W83's real dose G (`gatenull2.iaaft_surrogates`) |
| TR | level-trending: a linear trend plus the AR noise above; the trend moves the dose by 3 stationary SD from the first to the last month, sign + or - with equal probability per draw (end gap well above 1) |
| RW | Gaussian random walk (stochastic trend) |

## Per draw (each generator, each design)

- b and NW t at the true calendar (k = 0).
- The 40 shifted t (k = 25, 27, .., 103); the rank of -t among them (predicted side b < 0, as
  W83) and the rank of +t (mirror side).
- 40 phase surrogates and 40 IAAFT surrogates of the draw's whole null dose series (as the gate
  surrogates its whole dose); the rank of -t and of +t among each family's 40 t.
- The gate's family choice by its own rule (phase if abs(end - start) / SD <= 1, else IAAFT),
  and whether acf1 >= 0.8 (surrogate rank gating).

## Rates (all against the predicted side; mirror side and the two-side mean shown)

- **T**: P(t <= -2); reference 2.28% (one-sided normal). Also SD of t across draws (1 if sized).
- **S**: P(shifted rank <= 2 of 41); nominal 4.88%.
- **P**: P(phase rank <= 2 of 41); nominal 4.88%. **I**: the IAAFT rank, beside it.
- **F**: P(rank <= 2 in the gate's own surrogate family by its end-gap rule).
- **B**: "both" = S and F (F only when acf1 >= 0.8, as the gate).
- **G**: the gate's full rule: b < 0, t <= -2, S, and F when acf1 >= 0.8.
- Beside: S and t, P and t, and the null widths (median SD of the 40 shifted, 40 phase, 40
  IAAFT t of a draw, against the SD of t across draws).
- Where W83's real t (-1.54) sits in each generator's t null on V: P(t <= -1.54), descriptive.

## Draws, seeds, precision (fixed now)

- **2,000 draws per generator**, each fitted to V, VL and V0 (15 generator-design cells). MC SE
  of a rate: 0.33 points at 2.3%, 0.48 at 4.9%, 0.58 at 7.3%.
- Seeds: `numpy.random.default_rng([8383, generator])` for the null doses (batches of 250, in
  order; IV's surrogates and TR's sign drawn from the same stream); `[8383, generator, 1, draw]`
  for a draw's phase surrogates and `[8383, generator, 2, draw]` for its IAAFT surrogates.
- Checkpointed per batch of 250 draws (scratch folder, outside the repo); a restarted run skips
  finished batches and gives the same numbers.
- One run. If the nested surrogates would take more than about 60 minutes of compute, the IAAFT
  family is cut to the first 1,000 draws of each generator (never the phase family, never the
  draws of T and S); the record says so.

## Reading rules (fixed now)

1. **Mis-sized**: a rank rate (S, P, I, F) above 7.3% (1.5 x 4.88%, gate-null-2's line);
   **clearly** if the rate minus 2 MC SE is still above 7.3%. T is mis-sized above 3.42% (1.5 x
   2.28%), clearly if minus 2 SE still above. A gate rule (B, G) is mis-sized above 7.3% and is
   **sized** at or below 4.88% (the rank's nominal level, as gate-null-2 and shift-wave-1 read
   "both").
2. **Main reading on V with the three stationary generators WN, AR, IV** (the gate's own dose
   class: acf >= 0.8, end gap <= 1). TR and RW are read as the end-gap rule's check (does the
   phase family break on trending doses, and does the switch to IAAFT fix it).
3. **What would propose a convention for future variance-outcome gates** (each a proposal for
   the owner, never adopted here):
   - **(a) No new convention** if on V: G sized (<= 4.88%) in WN, AR and IV, and P not clearly
     mis-sized in any of them. The current rule ("both" + t, phase / IAAFT by end gap) then
     carries over to variance outcomes as is.
   - **(b) "Log outcome required"** if V meets (a) but VL has G or P or T clearly mis-sized in
     at least two of WN, AR, IV: the skew is the cause; future variance gates must use ln RV (as
     W83 did).
   - **(c) "Surrogate rank not enough"** if P is clearly mis-sized on V in AR or IV while S and
     T are not: the phase family is too narrow for this design; propose the IAAFT family or a
     wider surrogate (e.g. a block bootstrap of the outcome) for variance gates, as a follow-up
     size study, not a rule.
   - **(d) "t bar too low"** if T is clearly mis-sized on V in AR or IV: propose a stricter t
     (the generator's 2.28% quantile, read off the table) for variance gates, plus a follow-up.
   - **(e) "Phase-only"** (drop the shifted rank) is proposed only if S is clearly mis-sized on
     V in AR or IV **and** P and G are sized there: the shifted rank then adds nothing but loss
     of power for this design (descriptive; shift-wave-1 already showed S alone mis-sized on
     return designs and kept "both").
   - **Would not propose**: a mis-size in V0 only (the gate design keeps its variance
     controls), in TR / RW only (covered by the end-gap rule) when F is sized there, or one
     within 2 MC SE of its line.
4. Persistent controls: V against V0 with the same doses; a difference in a rate beyond 2
   paired SE is reported as "the variance controls change the size".
5. **W83's verdict does not change** (its card's rule, `cards/wide-51.md`, is the only one that
   can move it, and nothing here re-runs it): W83 failed on t and on the surrogate rank, which no
   size result here can turn into a pass. W83's real numbers are placed in the nulls,
   descriptively.

## Guess (before any number)

- T on V: 2.0-3.5% for WN, AR and IV (NW 3 on a 3-month overlap is about right; the controls
  absorb most of the outcome's persistence); VL somewhat higher (3-5%) from skew.
- S on V: WN about 5-6%, AR and IV 9-15% (the known persistent-dose mis-size), RW 15-25%.
- P on V: 4-6.5% for WN, AR, IV; on TR clearly mis-sized (phase surrogates of a trending series
  wrap the trend), IAAFT too; F sized-ish on TR because of the switch.
- G on V: 1-3% for every generator: proposal (a), no new convention.
- V0 against V: S and P a little higher without the variance controls; within 2 SE for T.
