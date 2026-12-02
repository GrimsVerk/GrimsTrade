# Card gate-null-4: does a shared regime break in the outcome push the shifted null off-centre?

Lane `gate-null-4` (2026-12-02, UTC; DEEPER methods lane). Methodology study: no strategy, no
backtest, no new gate, no new verdict, **no adoption decision** (remedies are proposed only).
**Card written and pushed before any number of this lane is computed.**

## Question

wide-31 (#245) found W49 `bank-births`' earlier-dose ("shifted") null off-centre (median t
-0.80, 5/95% -1.92/+0.10), and W46 `ipo-heat`'s 2008-2024 half carried all its sign. Both
doses were low after 2008, when the US market rallied (2009-2020). If the shifted null of a
1991-2024 monthly gate is systematically off-centre for a persistent dose with a post-2008
level shift, the rank rule (t on the predicted side, rank <= 2 of 41) is biased in one
direction: one predicted sign passes more easily than the other. This is not #207's question
(persistent doses make the rank rule liberal on average) nor #234's (family count); it is the
effect of a shared break in the outcome on the null's centre and on the two signs separately.

## Data and code

No new download. Cached inputs only: French factors (monthly, daily; 2026-11-12), and the
gates' own cached doses (W44 Philadelphia Fed vintages, W46 Ritter IPOs, W47 Shiller, W48
FRED inventories, W49 FDIC births; W36 EIA and W45 NICS as context gates that span 2008 on a
different window). Code `research/lib/gatenull4.py` (pure functions; offline tests in
`tests/test_gatenull4.py`), reusing each gate's own builder and `fit` (wide27/28/29/30/31).

## Part 1: the real gates (descriptive)

Gates: every 1991-2024 monthly gate in `gate-null.md` with earlier-only calendars: W44, W46,
W47, W48, W49 (W36 1974-2025 and W45 2008-2023 shown as context). For each:

- Reproduce the stored true t and the 40 shifted t (must match the stored results to two
  decimals; if not, say so and use the reproduction).
- Shifted-null median and its offset from 0.
- The dose's post-2008 mean shift: (mean of the gate-row dose for rows m >= 2009-01 minus mean
  for rows before) / SD of the dose on the gate rows, for the true calendar (Delta_0) and for
  each shifted calendar k (Delta_k).
- Relation: pooled over gates and k, the correlation of t_k with Delta_k, and the slope of t_k
  on Delta_k; per gate, the median t against the median Delta_k.

## Part 2: simulation against the real outcome

Outcome fixed at the real US market: French Mkt-RF, the W46 shape (wide28 builder: row m
enters at the end of m+1, y = sum over m+2..m+13, controls c12, c1, rv, NW 12), rows
1991-01 .. 2024-09. Shown: the 3-month shape (m+2..m+4, NW 3).
Synthetic dose over 1966-01 .. 2025-10 (as W46's full series), independent of the outcome:

- AR(1), phi in {0.95, 0.98, 0.99}, unit stationary SD;
- break shapes added to it: none; a step of delta x SD from 2009-01 to the end, delta in
  {-0.5, -1.0}; a 60-month dip of -1.0 SD 2009-01 .. 2013-12 (what a five-year detrend makes of
  a step, the shape of W46-W49's doses). A step down is the W49 case; a step up is the same
  problem with the predicted sign flipped, so both signs are reported for the step down.
- 2,000 simulations per cell; per simulation the true t, 40 earlier-dose calendars (k = 25..103
  odd, the gates' family) and 40 phase surrogates of the full series (the "both" family the
  cards adopt for acf >= 0.8), all through one vectorised Frisch-Waugh copy of `dk_fit`
  (tested equal to the gates' `fit`).

Measured per cell: the shifted-null median (mean over simulations, and 5/95%); the
false-pass rate of the gate rule for a b < 0 and a b > 0 prediction, in two versions: shifted
only (t <= -2 and rank <= 2 of 41, or the mirror) and "both" (also rank <= 2 among the phase
surrogates); and the rank-only rate. Also: where W49's -0.80 sits in the no-break cell's
distribution of the median.

## Part 3: remedies (proposed, not adopted)

Each evaluated for size (Part 2's break cells and the no-break cells) and power (an effect
planted in the outcome: y + beta x dose, beta set so the dose explains 5% of the 12-month
outcome's variance; planted in no-break doses and in step doses; both signs):

- A. **Centre**: the t condition reads t - median(shifted t) <= -2 (mirror for b > 0); rank
  unchanged.
- B. **Regime dummy**: a post-2008 dummy (rows m >= 2009-01) added to every fit, true and
  placebo (the same as demeaning the dose by regime, up to the residual variance).
- C. **Pre-2009 rows only**: every fit on rows 1991-01 .. 2008-12.
- Status quo for comparison: shifted only, and "both" (shifted and phase surrogates).

Descriptive: does any past gate verdict (W44, W46-W49; W36, W45 context) flip under A, B or C?

## Decision rule for "material" (fixed now)

- **Off-centre**: the mean over simulations of the shifted-null median is |.| >= 0.30 in a
  break cell (no-break cells are the reference: expected near 0).
- **Direction bias, material**: in some break cell with |delta| <= 1 SD and phi 0.95-0.99, the
  favoured sign's false-pass rate of the status-quo rule ("both", or shifted-only where the
  card did not use surrogates) is above 4.9% (the nominal rank level) **and** at least twice
  the disfavoured sign's rate. With 2,000 simulations the SE of a 5% rate is about 0.5 points.
- **Not material**: every break cell's favoured-sign false-pass rate <= 4.9%, whatever the
  asymmetry (a sign bias inside a size the record already accepts).
- **Remedy proposed** only if material, and only a remedy that brings every break cell's
  favoured-sign rate to <= 4.9% while losing <= 5 points of power (#207's line) on no-break
  doses against the status quo; among those, the one with the most power. If none qualifies,
  say so and propose none.
- Part 1's relation is descriptive (five gates): it cannot be material on its own.

## Guess (before any number)

Off-centre yes for the step and the dip (median near -0.5 for a -1 SD step: the shifted
calendars at k = 25..103 still put the low dose on part of the rally). Direction bias:
favoured-sign "both" false passes 5-8% at phi 0.98-0.99 with a -1 SD step, disfavoured near
1%: material. The phase surrogates do not keep the break's date, so they help less than the
shifted calendars here. Remedy B (regime dummy) fixes size at a power cost of 2-4 points;
A changes little (the rank still binds); C costs half the sample, too much power. No past
verdict flips (every 1991-2024 gate failed its t by a wide margin; W49 at -1.20 cannot reach
-2 by centring on -0.80... -1.20 - (-0.80) = -0.40, further away).
