# Card gate-null-5: slow cyclic panel doses and the earlier-dose ("shifted") null

Lane `gate-null-5` (2026-12-02, UTC; DEEPER methods lane). Methodology study: no strategy, no
backtest, no new gate, no new verdict, no count change, **no adoption decision** (remedies are
proposed only). **Card written and pushed before any number of this lane is computed.**

## Question

W53 `hh-credit` (hh-credit-1, #255) passed its panel gate (t -2.71, rank 1 of 41 earlier-dose
calendars and 1 of 41 IAAFT surrogates) and died in replication (R53 t +0.73). Its shifted null
leaned toward the predicted sign: median -0.91, SD 1.20, k = 27..33 quarters all past -2 (min
-2.64). gate-null-4 (#248) studied one US monthly series with a post-2009 break. This card asks
the same kind of question for **cross-country panel gates with slow cyclic doses** (credit
cycles of about 8-15 years), where the shifted calendars (k = 13..52 quarters) can sit at the
dose's own period (near-copies of the true dose) or half-period (anti-copies):

1. How often does the shifted family's median sit >= 1 family SD off zero under the null?
2. The false-pass rate of the status-quo rule ("both": t on the predicted side with |t| >= 2,
   rank <= 2 of 41 among the shifted calendars and among the surrogates), per predicted sign,
   unconditional and conditional on a W53-like lean.
3. Do remedies keep size, and at what power cost: A centring on the shifted median, B in-phase
   shifts near the dose's dominant period, C per-market circular shifts?
4. Descriptively: would W33, W39 or W53 change under a remedy?

## A point fixed before any number: the sign symmetry

The synthetic doses below are zero-mean Gaussian processes independent of the (fixed, real)
outcome. Replacing a dose by its negative is equally likely and flips every t (true, shifted,
surrogate, circular). So **unconditional** false-pass rates for a b < 0 and a b > 0 prediction
are equal in expectation; their difference is Monte Carlo noise and is reported as such. A
one-sided bias like gate-null-4's needs a deterministic alignment of the dose with the outcome
(a break), which these doses do not have by design. The sign question that remains is
**conditional**: given that a gate's shifted median leans toward its predicted sign (as W53's
did), is a pass more likely to be false? That is answered by comparing the lean among null
false passes with the lean among true passes (planted effect).

## Data and code

No new download. Cached inputs only, through `research/lib/hhcredit1.py` (imported, not
edited; PR #255, merged into this branch from `origin/hh-credit-1`): the P8 vintage household-credit
vintages (only to fix each market's defined dose quarters and for the real W53 part), the
French international country returns and the French US factors. Code
`research/lib/gatenull5.py` (pure functions; offline tests `tests/test_gatenull5.py`).

**The real outcome panel, fixed**: W53's rows exactly (`hhcredit1.base_rows` with the real
dose and the default `Spec`: 3,114 market-quarters, 21 markets, d 1978Q1-2024Q3): y = 100 x
the market's 12-month relative USD log return, controls c12 and c36, market dummies,
Driscoll-Kraay by decision quarter, 6 lags. The statistic in the simulation is a vectorised
Frisch-Waugh copy of `hhcredit1.fit` (test: equal to it to 1e-8 on synthetic panels), with
`fit`'s own rule for shifts (rows whose shifted dose is undefined are dropped).

## Synthetic doses

Per simulation, x(i, d) on each market's **real defined dose quarters** (so shifts lose rows
exactly as W53's did), then demeaned across markets by quarter (as `hhcredit1.demean`):

- x(i, d) = sqrt(c) lambda_i f(d) + sqrt(1 - c) u_i(d), with f and u_i independent stationary
  Gaussian AR(2) paths, unit SD, x_t = 2 r cos(w) x_{t-1} - r^2 x_{t-2} + e_t, w = 2 pi / P,
  r = 0.97 (spectral peak near period P; coherence of about one 8-15-year cycle);
  lambda_i ~ N(0, 1) drawn per simulation (equal loadings would vanish in the demeaning).
- Cells: P in {32, 48, 60} quarters (8, 12, 15 years) x c in {0, 0.5}; plus one **calibrated**
  cell: AR(2) coefficients fitted by pooled OLS to the real D (within market, demeaned by
  market), c = 0.5. Six cyclic cells + one calibrated = 7 cells. Reported per cell: the
  realised pooled acf of D at lags 1 and 4 (real W53: +0.98, +0.86), and the fitted AR(2)'s
  peak period.
- 2,000 null simulations per cell (seeded; SE of a 5% rate about 0.5 points).

Per simulation, all through the same statistic: the true t; the 40 shifted calendars k =
13..52 quarters (W53's family); 40 phase-randomised surrogates per market of D over its defined
quarters, independent across markets, not re-demeaned (W53 used IAAFT, which for Gaussian
doses is the same up to the amplitude step: a deviation for speed, stated); and the remedy
families below.

## Remedies (proposed, not adopted)

- **A. Centre**: the t condition reads t - median(shifted t) <= -2 (mirror for b > 0); both
  ranks unchanged.
- **B. In-phase shifts**: the dominant period P^ = 2 pi / angle of the complex root of the AR(2)
  fitted by pooled OLS to the gate's own D (dose only, no outcome); the shifted family is
  replaced by the 21 shifts k = round(P^) - 10 .. round(P^) + 10 (k >= 13), and a pass needs
  rank 1 of 22 (p 0.045) there, plus the surrogate rank <= 2 of 41 and |t| >= 2. If the roots
  are real or P^ is outside [23, 62] quarters, B falls back to the status-quo shifted family.
- **C. Per-market circular shifts**: 40 placebos, each market's D rotated by its own
  independent offset, uniform on [13, n_i - 13] of its defined quarters (wrapping), not
  re-demeaned; all true rows kept. Replaces the shifted family (rank <= 2 of 41), surrogates
  kept.
- Shown for reference: shifted only, surrogates only, rank-only rates.

Power: an effect planted in the outcome, y + beta D (true dose), b < 0 (W53's sign; the other
sign is the mirror by the same symmetry), beta set per simulation so that D explains R^2 = 1%
and 3% of the variance of y over the gate rows; 1,000 simulations per power cell (SE about 1.5
points), every dose cell.

## Measured

- Shifted median: distribution over null simulations; share with |median| >= the family's own
  SD; share with a lean toward a given sign >= W53's (0.91 / 1.20 = 0.76 family SD).
- False passes per sign, per rule (status quo shifted-only, both, surrogates-only, A, B, C).
- **The echo check**: share of a W53-like lean (median toward the predicted sign by >= 0.76
  family SD) among null false passes against among true passes (R^2 1% and 3%), status quo.
- Real W53 (descriptive): per shift k, rho_k = corr(D(i, d), D(i, d - k)) on the rows the
  shift keeps, and the slope of t_k on rho_k x t_0 (an echo of the true t predicts slope near
  1); W53's verdict under A, B (its own P^) and C (40 circular placebos, seed 5355).
- W33 and W39: from their stored records only (no recomputation): can any remedy change a
  failing verdict? (A changes the t condition; B and C only the rank.)

## Decision rule for "material" (fixed now)

- **Off-centre ordinary**: if >= 20% of null simulations in some cell have |shifted median| >=
  1 family SD, an off-centre median is ordinary for this design and is no evidence of a biased
  null on its own.
- **Size material**: the status-quo "both" false-pass rate, averaged over the two signs (4,000
  sign-trials per cell, SE about 0.35 points), above 5.9% (nominal 2/41 = 4.9% plus about 3 SE)
  in some null cell.
- **Lean informative**: the share of a W53-like lean among null false passes exceeds the share
  among true passes (R^2 3%) by >= 15 points in some cell. If not, the lean is an echo of an
  extreme true t (seen under the null and under an effect alike) and says nothing about whether
  a pass is false.
- **Remedy proposed** only if size is material or the lean informative, and only a remedy that
  brings every cell's two-sign mean to <= 5.5% while losing <= 5 points of power (#207's line)
  against the status quo in every R^2 3% cell; among those, the one with the most power. If
  neither problem is material, no remedy is needed; the remedies' size and power are still
  reported.

## Kill / pass

This is a methods study: no gate is killed or passed. Its result is the answer to the four
questions under the rule above.

## Compute

One process at a time (shared machine), batches of about 200 simulations; numpy only. 7 null
cells x 2,000 + 14 power cells x 1,000 simulations.

## Guess (before any number)

The lean is mostly an echo: shifted calendars near the dose's period are near-copies, so an
extreme true t drags them with it. Off-centre ordinary (20-30% of nulls past 1 SD at P 32-48).
Status-quo "both" size 3-5% (not material; the surrogate family carries it). The lean appears
about as often among true passes as among false ones (not informative). A costs 10+ points of
power and is conservative (1-3%); B is conservative with little power (near-copies); C behaves
like the surrogates (size near 5%, small power cost). W53 fails under A (-2.71 + 0.91 = -1.80);
B and C unknown. W33 and W39 cannot change (both fail their own t; centring moves W33 further
away: +0.05 - 1.70 for a b > 0 prediction).
