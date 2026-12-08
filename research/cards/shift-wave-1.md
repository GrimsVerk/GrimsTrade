# Card shift-wave-1: does the 60-month own-norm step make the wave in k of the shifted family, and is the shifted rank mis-sized on such doses?

Lane `shift-wave-1` (2026-12-07, UTC; DEEPER methods lane, cloud; simulation; wide-49's
follow-up "DEEPER (method): the wave in k of the shifted family on single-series gates with a
60-month-detrended slow dose and a 12-month outcome"). Methodology study: no strategy, no
backtest, no new gate, **no verdict changes, no count change, nothing adopted**; anything below
is proposed at most (rule changes are the owner's open decisions).
**Card written and pushed before any simulation result of this lane is computed.**

## Question

W80 `output-variability` (wide-49) failed on the sign. Its 40 earlier-dose ("shifted")
placebo t's were not scattered: they ran +2.3 to +3.3 at k 39..55, -0.5 to -1.0 at k 65..75 and
back to +1.4 at k 91..93, "a wave in k", as W46, W76 and W77 showed. W80's dose is the 12-month
variability of production in logs **minus its own mean over the past 60 months** (the
"own-norm" step), on a 12-month overlapping outcome.

1. Does the own-norm step make the wave (the same raw series with and without it)?
2. Is W80's observed wave ordinary for a dose with no link to the outcome?
3. Is the shifted rank rule (rank <= 2 of 41) mis-sized on such doses, by how much, and does the
   own-norm step make that better or worse?
4. Would another choice of shifts (inside the 60-month window only, beyond it only, far beyond
   it) be sized?

## What the repo already knows (searched before this card; not redone)

- **gate-null-2 (#207)**: with Gaussian AR(1) level doses and a next-month outcome (NW 3; a
  3-month overlap and NW 12 shown), P(rank <= 2 of 41 earlier-dose calendars) under no effect is
  5.4-7.5% at phi 0.8, 7.5-10.7% at 0.9, 13-19% at 0.98-0.99; the 40 placebo t correlate with
  each other (+0.17 at phi 0.9, +0.64 at 0.99); with t >= 2 the false passes stay at 0.9-3.1%;
  phase / IAAFT surrogates are near nominal. Rule "both" for acf >= 0.8 follows from it.
- **gate-family-1 (#234)**: the family count arithmetic; uses #207's rank-only 5.4-19%.
- **gate-null-4 (#248)**: a level break at the outcome's own regime break pushes the shifted
  family off-centre and favours one sign (a five-year dip, "the shape a 5-year detrend makes of
  a step", 6.9-10.3% against 0.4-0.5%).
- **gate-null-5 (#259)**: slow cyclic panel doses: an off-centre shifted median is ordinary,
  "both" keeps its size. **gate-null-6**: crisis-dominated weekly doses, the same.
- **common-dose-size-1 (#317)**: W73's panel design: shifted rank alone 17-25% for every slow
  common dose, "likely because the 40 calendars are a smooth wave in k"; the full rule sized.
- **The gates' own records** (W46 wide-29, W76 wide-47, W77 wide-48, W51 wide-32, W80 wide-49;
  also W44, W45, W47-W49) report the wave and read it as "a slow dose against a 12-month
  overlapping outcome"; wide-49's caveat adds that an own-normed dose anti-correlates with
  itself at 4-5 years.

**New here** (in no record): (a) the own-norm step itself, as a paired contrast on the same raw
series; (b) a wave statistic and its null distribution, and where a real gate's wave sits in
it; (c) the shifted rank's size on a real single-series design with a 12-month overlapping
outcome, four controls and NW 12 (W80's own rows), for own-normed doses; (d) the role of the
overlap (a 1-month outcome on the same rows); (e) shift sets inside and beyond the window.

## Data and code

No download. The cloud cache as wide-49 left it (fetched 2026-12-07): French factors, P8 vintage
`G.17 IP.B50001.S` vintages, P8 vintage `G.19 DTCTLR.M` vintages. Code `research/lib/shiftwave1.py` (pure
functions plus a run script; imports `wide49`, `wide28`, `wide32`, `gatenull2`), offline tests
`tests/test_shiftwave1.py`, pushed before the first run.

**Code check before any draw (else stop):** on W80's rows the batched fitter (Frisch-Waugh on
the constant and the controls, then `gatenull2.nw_slope_t`) must equal `wide28.fit` to 1e-8 on
the real dose at k = 0 and at all 40 shifts, and reproduce the published gate t -1.20 and the 40
published shifted t (two decimals, `results/output-variability.md`).

## Designs (outcome, controls and rows are real; only the dose is replaced)

- **D80** (main): W80's 1,011 rows 1940-07 .. 2024-09, Mkt-RF over m+2 .. m+13, controls c12,
  c1, rv and the cycle G, NW 12.
- **D80h1** (constructed contrast, not a gate): the same rows and controls with the 1-month
  outcome (Mkt-RF of m+2), NW 3: no outcome overlap.
- **D51** (second real design): W51 `card-credit`'s 406 rows 1991-01 .. 2024-10, 12-month
  outcome, controls c12, c1, rv, NW 12 (reproduced by wide-49 from the same cache).
  Both real designs in the cloud cache gated an own-normed dose, so the "design without an
  own-norm dose" contrast is made inside each design by the level arm below, and by W80's own
  level dose (its shown cell 10) as the real-data counterpart.

## Null doses (no link to the outcome by construction)

A raw series r plays the part of ln V. Two arms from the **same** r, draw by draw:

- **N (own-norm)**: D(m) = r(m) minus the mean of r(m-60) .. r(m-1) (`wide48.detrend`'s rule).
- **L (level)**: D(m) = r(m).

Raw generators:

| Generator | Raw series | Designs |
|---|---|---|
| WN | Gaussian white noise | D80, D80h1 |
| AR90, AR96, AR99 | Gaussian AR(1), phi 0.90, 0.96, 0.99 | D80 (all three); D80h1 and D51: AR96, AR99 |
| RW | Gaussian random walk (phi 1) | D80, D80h1, D51 |
| IV | IAAFT surrogate of the real as-known ln V (1,174 months 1926-12 .. 2024-09, `gatenull2.iaaft_surrogates`) | D80 |

Plus one direct cell **SD** on D80: IAAFT surrogates of W80's real dose D (1,114 months), used
as the dose itself (the real own-normed dose's spectrum without re-applying the step).

That is 6 x 2 + 1 = 13 cell-arms on D80, 4 x 2 = 8 on D80h1, 3 x 2 = 6 on D51: **27**.

## Per draw

b and NW t at the true calendar; the **40 shifted t** at k = 25, 27, .., 103 (the gates'
family; every row is defined at every shift, so all calendars share the rows); the rank of the
true t from the top (predicted b > 0) and from the bottom (mirror side); half-families **near**
(k 25..63, 20 shifts) and **far half** (k 65..103, 20 shifts), rank 1 of 21 each (nominal
4.76%); for the AR and RW generators (synthetic history is free) also **FAR40**, 40 shifts
k = 125, 127, .., 203, all beyond two windows, rank <= 2 of 41.

Wave statistics of the 40 shifted t of one draw (t_j, j = 0..39 in order of k):

- **A** (amplitude): their SD (ddof 1). W80: 1.32.
- **R1** (smoothness): lag-1 autocorrelation along k (about the family mean).
- **LF** (low-frequency share): share of the sum of squares about the family mean carried by
  the two lowest Fourier harmonics of the 40-point sequence (periods 80 and 40 months of k).
- **WA** (slow-wave size, **primary**): A x sqrt(LF), the size in t units of the slow part of
  the movement across k. A family of near-copies (an offset, no wave) has a small A; a family
  of unrelated values has a small LF; a slow wave has both large.
- Beside: the family median, max, min, and corr of the true t with each t_k across draws.

**Nested IAAFT rank** (the "both" rule's second family) on the first 1,000 draws of every N
arm and of SD: 40 IAAFT surrogates of the draw's own dose series over the dose months the gate
would use, seed fixed per draw; rank <= 2 of 41.

## Draws, seeds, precision (fixed now)

- **4,000 draws per cell-arm**; the N and L arms of a cell share the raw draws (paired). MC SE
  of a rate: 0.34 points at 4.9%, 0.41 at 7.3%, 0.56 at 15%; nested IAAFT rates (1,000 draws):
  0.68 at 4.9%.
- Seeds: `numpy.random.default_rng([8007, design, generator])` for the raw series (batches of
  200, in order); `[8007, design, generator, 1, draw]` for a draw's nested IAAFT surrogates.
- One run. If it would take more than about 40 minutes of compute, cells are cut in this order
  (never draws per cell): D51, then D80h1's AR96, then the nested IAAFT rank; the record says
  which.

## Reading rules (fixed now)

1. **"The own-norm step makes the wave"**, read on WA in the three persistent D80 cells (IV,
   AR99, RW; the gates' raw series are of this kind) with the ratio of medians N / L and the
   paired share P(WA_N > WA_L):
   - **yes**: ratio >= 1.25 and paired share >= 65% in all three, **and** no level arm with a
     shorter memory (WN, AR90, AR96 on D80) has a median WA within 20% of the N arms' (so the
     wave needs the step);
   - **no**: ratio <= 1.10 in all three;
   - **partly**: anything else (for example: the step turns the offset of a near-unit-root
     series into a wave, but a level dose with a memory of one to three years waves just as
     much, so the wave belongs to "a slow dose on this outcome", not to the step alone).
   The role of the overlap is read beside it: D80h1 against D80, same generators.
2. **W80's wave is ordinary** if its observed WA, A, LF and R1 each lie inside the central 90%
   of the IV-N arm and of the SD cell; the same percentiles are shown for every D80 cell-arm,
   and for the family of W80's real level dose (descriptive; W80 stays dead on its sign).
3. **The shifted rank is mis-sized** in a cell-arm if P(rank <= 2 of 41) > 7.3% (gate-null-2's
   line, 1.5 x nominal); **clearly** if the rate minus 2 MC SE is still above 7.3%; "by how
   much" is the rate over the nominal 4.88%. Read on the predicted side (b > 0), with the
   mirror side and the mean of the two shown. The step **worsens / improves** the size if the
   paired difference N minus L in a cell is beyond 2 paired SE.
4. **Gate-level reading**: false passes of "t >= 2 and shifted rank <= 2" and of "both" (plus
   the nested IAAFT rank) against 4.9%; t >= 2 alone and the IAAFT rank alone beside.
5. **Another shift set is proposal-worthy** only if it sits inside 3.4-6.4% (gate-null-2's
   "fixes it" band) in every N arm on D80 and D51 where the standard family is mis-sized.
   Otherwise nothing is proposed about the shifts.
6. Whatever the outcome: descriptive, **no rule is adopted here**.

## Guess (before any number)

- Rule 1: **partly**. Own-norm of a near-unit-root series roughly doubles WA against the level
  arm (ratio 1.5-2.5 in RW and AR99, smaller in IV), but the AR96 level arm waves almost as
  much; D80h1 shows a smaller, rougher wave (R1 lower by 0.1 or more).
- Rule 2: W80's WA (about 1.2) inside the central 90% of IV-N and SD, above their medians.
- Rule 3: mis-sized in every persistent arm: N arms 8-12%, level AR99 and RW 14-20% (the step
  improves the size); WN about 5-6%.
- Rule 4: t >= 2 with the shifted rank 2-4%; "both" under 3%; IAAFT rank alone 4-6.5%.
- Rule 5: no shift set proposal-worthy (near half more liberal than far half; FAR40 8-10%).
