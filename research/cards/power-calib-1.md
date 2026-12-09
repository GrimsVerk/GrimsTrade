# Card power-calib-1: does the analytic power formula predict what our panel gates can really find?

Lane `power-calib-1` (2026-12-09, UTC; methods lane, descriptive). **Card written and pushed before
any number of this lane is computed.** Synthetic panels only: no market data, no cache read, no
outcome of any gate is read or re-computed. No strategy, no new gate, no gate row, nothing
re-scored, no verdict or count change, nothing adopted (the DECISIONS line at the end of the record
is a proposal for the lead).

Known before the card: every card and hunt since ideas-triage-2 plans with the analytic formula
P = Phi(IR x sqrt(N_eff) / 1.08 - z), N_eff = min(rows x (1 - rho) / (1 + rho), years x M_eff),
M_eff = M / (1 + (M - 1) c); the cards' stated powers (W125 0.83, W126 0.758, W127 0.656 assumed /
0.536 measured, W128 0.826, R106 0.89 in trilemma-shock-xc-1); gate-power-3's R106 row (about 0.71
at IR 0.30, simulated, on tally-4's yardstick); the four gates' recorded verdicts (all failed).
Counts on `main` at the branch point (24681687): 150 mechanisms, so z = Phi^-1(1 - 0.10 / 150) =
3.209.

## What "IR" means here (fixed)

The formula's IR is "the annual information ratio per independent unit-year" (ideas-triage-2/3).
This lane makes it operational: **IR = the annual Sharpe ratio, in one market, of a position equal
to the standardized dose as it enters the gate's fit** (after the design's market and period
effects), held against the outcome's residual noise (after the same effects). Planted per period:
y = s x sigma_e x d~ + e, with d~ the entering dose scaled to unit SD, sigma_e the SD of the
entering noise (pooled over the cell's IR-0 draws), and s = IR / sqrt(periods per year).

A second yardstick is printed, not used for any reading: tally-4's (gate-power-2 / -3's "IR at r"),
the mean planted shift of the DK t over sqrt(years). It is the Sharpe of the gate's whole pooled
position, so on a panel it is larger than the per-market IR by about sqrt(effective markets): the
record shows the ratio per cell, which is what any comparison with gate-power-3's R106 0.71 needs.

## Synthetic designs (balanced approximations of the gates' shapes; fixed)

| Shape | like | periods | T periods | M markets | rows | DK lags | effects | dose rho | dose c (raw) | earlier-dose shifts | rank need |
|---|---|---|---:|---:|---:|---:|---|---:|---:|---|---|
| S106 | R106 | annual | 88 | 12 | 1,056 | 2 | market only | 0.59 | about 0.30 | k = 5..44 (40) | <= 2 of 41 |
| S125 | W125 | annual | 125 | 13 | 1,625 | 2 | market + year | 0.75 | about 0.30 | k = 5..44 (40) | <= 2 of 41 |
| S126 | W126 | monthly | 357 | 49 | 17,493 | 12 | market + month | 0.84 | about 0.36 | s = 25, 27, .., 103 (40) | <= 2 of 41 |
| S127 | W127 | annual | 24 | 49 | 1,176 | 2 | market + year | 0.39 | about 0.15 | k = 6..25 (20) | 1 of 21 |
| S128 | W128 | annual | 109 | 7 | 763 | 2 | market + year | 0.56 | about 0.17 | k = 5..44 (40) | <= 2 of 41 |

M = the gate's rows / distinct periods, rounded; T = the gate's distinct periods. The gates' real
panels are unbalanced; that is a stated limit, not modelled (the helper below takes a real mask).

**Dose** (raw, per market i, period t): x = sqrt(cg) g(t) + sqrt(cb) b(block(i), t) +
sqrt(1 - cg - cb) u(i, t); g, b, u unit-variance stationary AR(1) with the shape's rho, simulated
far enough back that every earlier-dose shift exists. Blocks: 2 equal blocks (4 for M >= 40).
(cg, cb): S106 (0.20, 0.20), S125 (0.20, 0.20), S126 (0.25, 0.25), S127 (0.10, 0.15), S128 (0.10,
0.15). Fixed here, not tuned after any number; the measured rho and c of the draws are printed.

**Noise** (outcome before the plant): e = sqrt(eg) G(t) + sqrt(eb) B(block(i), t) +
sqrt(1 - eg - eb) v(i, t), serially independent (one-period, non-overlapping outcomes, as all five
gates). G is removed exactly by period effects (it matters only in S106).

**Cells per shape** (all fixed here):
- `base`: eg 0.40, eb 0.10, Gaussian.
- `iid`: eg 0.40, eb 0 (no residual block correlation after period effects).
- `fat`: as `base` with Student-t (4 df) innovations scaled to unit variance.
- S106 only: `eg50` (eg 0.50, eb 0.10): a stronger common return factor without period effects.

**Draws**: 1,000 worlds per cell, IR 0 / 0.15 / 0.30 / 0.50 on the same worlds (common random
numbers), seed [4242, shape index, cell index]. At most 2 processes.

## Statistics per draw

House DK t (`gatenull5.dk_t`'s formula: within-transformed OLS, Bartlett kernel with the shape's
lags, no small-sample factor) of the true dose and of each earlier-dose shift (same outcome rows).
Predicted side: b > 0.

- **(A) the formula's event:** t >= 3.209.
- **(B) the gates' own kill-only rule:** t >= 2, b > 0, rank of t among the shifts <= need, and
  the #284 condition (t above the null's 95% quantile and |t| above its 95% |t| quantile). The
  null here is the cell's own IR-0 draws (fresh worlds), an approximation of the shared-phase
  null of one real dose; stated, not hidden.
- **Size**: (A) and (B) at IR 0. Nominal (A) is 0.067%.
- Mean t and the oracle t (the same b over its true sampling SD across draws), to split a gap into
  "N_eff wrong" (mean t off the formula's IR x sqrt(N_eff) / 1.08) and "DK t noisy" (spread).

## The formula's prediction per cell (the card methods, applied to the synthetic dose)

Measured on each draw's dose, then averaged: rows, years (= T / periods per year), M, rho = pooled
within-market lag-1 acf, c = mean pairwise correlation. Two methods, both printed:
- **F1 (W125 / W127 / W128 / R106 cards):** rho and c of the raw dose.
- **F2 (W126 card):** rho of the entering (period-demeaned) dose, M_eff = participation ratio of
  the entering dose's correlation matrix.

## Reading rule (fixed)

Per cell and IR: gap = P_sim(A) - P_formula(F1). **Formula overstates** if gap < -0.05, **understates**
if gap > +0.05, else **agrees** (Monte Carlo SE <= 0.016 at 1,000 draws). Headline: the `base`
cells of the five shapes at IR 0.30, by majority. (B) against the formula is shown beside, with the
same labels, and so is (A)'s size (flag "DK t oversized" if size(A) > 0.5%).

**Proposal rule for the DECISIONS line (fixed now):** if the formula overstates in the majority of
`base` cells at IR 0.30, propose that the 0.70 bar and the re-test guard cite the simulated (A)
power from `powercalib1` on the card's own dose (dose-only), with the analytic number shown beside;
if it agrees or understates, propose keeping the analytic number as the guard figure and showing
the simulated one beside it. Either way, a guard compares like with like (same method for the new
design and for the best earlier gate).

## Read-only comparisons (no re-computation of any gate)

The cards' stated power at IR 0.30 against the matching shape's simulated (A) and (B); the
assumed N_eff of ideas-hunt-4/5/7 read through the calibration (what the measured gap implies);
gate-power-3's R106 0.71 put on the same yardstick as the analytic 0.89. gate-power-4's branch is
cited by head SHA only if pushed.

## Deliverable code

`research/lib/powercalib1.py`: the synthetic engine above, the report, and
`design_power(dose, ppy, lags, effects, shifts, rank_need, irs, draws, seed, ...)`: takes a dose
grid (T x M, NaN where missing; a card's own dose, dose only), plants the IR on synthetic noise and
returns the simulated (A) / (B) power and the formula's two predictions. It never reads an outcome
and never computes a gate's t. Offline tests in `tests/test_powercalib1.py`.

## Addendum (post hoc, before the full run; written after a timing smoke run)

A timing smoke run (20-100 draws of each shape's `base` cell, to size batches) printed mean t's:
at IR 0.30 they were far above the formula's IR x sqrt(N_eff) / 1.08 (about 6.6-10.9 against
about 3-5). Seen before this addendum. With serially independent outcomes, dose persistence does
not cost the OLS slope any information, so the formula's cap cannot bind there. Two cells are
added to every shape, **post hoc** and labelled so in the record: `slow20` (20% of the noise
variance in a slow AR(1) part, annual autocorrelation 0.5) and `slow40` (40%, 0.7), the same
factor structure as `base`. The headline reading rule stays on the `base` cells as carded; the
slow cells are shown beside it, with each cell's null SD of the DK t next to the real gates'
recorded shared-phase null SD (a realism check, read from the public records only). The helper
takes the same two noise parameters.
