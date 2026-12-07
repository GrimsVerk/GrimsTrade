# Card tally-2: one joint simulation of the five quarterly-dose panel gates, to replace tally-1's 0.69-1.77% range with one number

Lane `tally-2` (2026-12-07, UTC; DEEPER / meta lane, descriptive; tally-1's (#362) DEEPER
follow-up 1). **Card written and pushed before any number of this lane is computed.** No
strategy, no new gate, **nothing re-scored, no verdict or count change, no mechanism
resurrected, nothing adopted.** Known before the card: tally-1's record and tables (per-design
rule (d) power, the readings, the real dose correlations within cluster P: W55-W56 +0.67,
W53-W54 and W53-W56 +0.41, effective 3.72 of 5), panel-power-1's and each gate's stored numbers.

## Question

tally-1 bounded the common partial R^2 r that the run of eight failed panel gates rules out:
r95 0.69% if the gates are independent, 1.77% under the cluster bound (any dependence within the
two shared outcome panels). Most of the gap comes from the five quarterly-dose gates that share
the 21-market relative USD outcome panel (W53, W54, W55, W56, W59). Here their dependence is
**simulated, not bounded**: one joint draw plants the same r in all five gates at once, each gate's
full adopted rule (d) is run on that draw, and P(all five fail | r) is counted directly. Combined
with the three gates outside this joint simulation (W38, W39, W57), it gives one r90 / r95.

## Design (fixed now)

**The error model is panel-power-1's PS cell (`panelpower1.batch_stats`, unchanged), made joint.**
In the PS cell the real outcome y of each gate is kept as it is and serves as the noise; the
randomness is in the dose: a shared-phase surrogate D of the gate's real dose (Prichard-Theiler:
each market's demeaned dose Fourier-transformed in time, one random phase per frequency common to
all markets, back-transformed, rank-remapped to the market's own values, demeaned by period), and
the planted outcome is y' = y + beta D at lag 0, beta set per draw so the planted term has partial
R^2 r against the real outcome net of the k = 0 controls and market dummies (`beta_for`). The
gate's full rule then runs on (D, y'): DK t, the 40 shifted calendars of D, 40 IAAFT surrogates of
D, the nested S kill (1,000 shared-phase surrogates of D).

**Joint draw.** The five gates' dose grids sit on one quarterly calendar (all end in the same
quarter; W53 / W54 start first, 280 quarters). Each draw stacks the five gates' zero-filled,
market-demeaned grids side by side (99 market columns: 21 + 21 + 21 + 18 + 18) on that common
calendar and applies **one random phase per frequency common to all 99 columns**, then splits the
result back: each gate's columns are read at its own defined cells, rank-remapped to their own
real values and demeaned by period over the gate's own markets (the same steps as
`paneldksize1.shared_phase`, which this reduces to exactly when only one gate is stacked: tested
offline). Each gate then gets its own planted outcome y'_i = y_i + beta_i D_i and its own rule (d).

**Why this keeps the cross-gate dependence.** In the PS cell a gate's t at r = 0 is, to first
order, the correlation of the drawn dose with the fixed real outcome; two gates' t's co-move
across draws as much as their drawn doses co-move with each other, both being read against the
same real outcome panel. A common phase per frequency keeps every cross-spectrum of the stacked
grids, so the drawn doses of two gates keep the real doses' contemporaneous and lagged
cross-correlation (W55-W56 +0.67 and the rest), as they keep each gate's own autocorrelation and
cross-market correlation. Both sources of dependence named by tally-1 (one shared outcome panel,
correlated doses) are therefore in the joint draw. The shifted calendars, IAAFT surrogates and
nested S stay per gate (they are each gate's own null, as in its rule).

**Not the "real doses fixed, outcomes simulated" variant.** The lead's description reads "real
doses fixed, outcomes simulated with the panel's own error structure". The PS fitter, which the
same sentence names, randomises the doses and fixes the real outcome (the two are dual: the
statistic depends on the joint draw only through dose-outcome alignment). Keeping the PS fitter
keeps the marginal power of every gate equal to tally-1's by construction (checked below), so
only the dependence is new. Simulated outcomes would need an outcome-noise model this repo has not
validated: a follow-up, not run.

**Plant: each gate its own planted term (main).** y'_i = y_i + beta_i D_i: every gate's dose has
partial R^2 r with its own outcome, as in tally-1. A single-world plant (y' = y + sum_i gamma_i
D_i, gammas chosen so each marginal partial R^2 is r) shifts each t by the same deterministic
amount and leaves the noise term (the drawn dose against the real outcome) unchanged, so it would
change mainly the placebo conditions; not run (a follow-up).

**Grid and draws.** r in {0, 0.25, 0.5, 0.75, 1, 1.25, 1.5, 2, 3, 4}% (panel-power-1's grid plus
0.75, 1.25, 1.5, 3% so that P(all fail) is interpolated over short stretches), 1,000 joint draws
(40 batches of 25), nested S 1,000 (panel-power-1's N_IN), IAAFT 40 x 30 rounds. Seeds: joint
dose stream [SEED 3622, 1, batch]; per gate IAAFT [3622, gate, batch, 1], nested S [3622, gate,
batch, 2]. Batches checkpointed to the local cache `tally-2/`, one process per gate (identical
joint batches regenerated in each), at most 3 processes, each under 0.7 GB (total RSS < 2 GB).

**Rule (d)** per gate and draw, as tally-1: b < 0, DK t <= -2, shifted rank <= 2 of 41, IAAFT rank
<= 2 of 41, abs t above the nested S 95% abs t.

**Reuse.** The cached per-gate draws of panel-power-1 / tally-1 are not joint (independent seed
streams per gate), so they are not valid for the five; they are reused for the three gates outside
the joint draw: W39 (panel-power-1 PS), W38 and W57 (tally-1 PS), rule (d) rates on the R grid
0 / 0.25 / 0.5 / 1 / 2 / 4%, linear in sqrt(r) between grid points (tally-1's convention).

## Checks (before any rate is read)

1. Offline: the joint surrogate with one gate stacked equals `paneldksize1.shared_phase` on the
   same random stream; two identical gates stacked give identical draws.
2. Cache: each gate's real t from the loaded design equals its recorded t (W53 -2.712, W54 -1.201,
   W55 -1.367, W56 -2.238, W59 -0.229, to 1e-3).
3. Dependence kept: mean over the first 200 joint draws of the pairwise pooled dose correlation
   (tally-1's `pair_corr` on the common cells) against the real one, every pair within 0.10.
4. **Size at r = 0:** each gate's rule (d) rate <= 5% (tally-1's 1.5-3.6%), and P(at least one of
   the five passes | r 0) reported.
5. Marginals equal tally-1's: each gate's rule (d) rate at r 0.5 / 1 / 2% within 3 binomial SE
   (of the difference) of tally-1's; a larger gap is reported and the joint FFT length named as the
   cause candidate (the joint calendar is longer than W55 / W56 / W59's own).

## Readings (fixed now)

- **F5(r)** = share of joint draws in which all five gates fail rule (d). **F5_ind(r)** = product
  of the five marginal fail rates from the same draws (what independence would give; compare
  tally-1). Also: the pairwise correlation of the five t's across draws at r 0 and 1%, and of the
  pass indicators at r 1%.
- **Main, one number:** F(r) = F5(r) x (1 - p_W57(r)) x (1 - p_W38(r)) x (1 - p_W39(r)), F5 linear
  in sqrt(r) between its ten grid points, on tally-1's fine grid (0..4% by 0.01%). The three
  outside gates enter as independent of the five and of each other (W57: annual July-June dose,
  no quarterly cells; W38 / W39: the JST annual panel, a different outcome). **r90 / r95** =
  smallest r with F < 0.10 / 0.05. This replaces the range 0.69-1.77%.
- **S1, W57 bounded:** min(F5, 1 - p_W57) x (1 - p_W38)(1 - p_W39) (W57 shares the outcome
  markets: any dependence with the five).
- **S2, all outside dependence bounded:** min(F5, 1 - p_W57) x min(1 - p_W38, 1 - p_W39).
- **S3, the five alone:** r90 / r95 of F5 and of F5_ind.
- **S4, Monte Carlo error:** 2,000 bootstrap resamples, whole joint draws resampled (the
  dependence stays inside a draw) and each outside gate's draws resampled; 5 / 50 / 95% of the
  main r90 / r95. **MC error target:** 5-95% width of the main r95 <= 0.20 points of r. If wider, one
  extension to 2,000 joint draws (batches 40-79, same seed scheme), then report whatever it gives.

## What it would imply, and what not

The main r95 is the smallest common effect that the run of eight fails jointly rules out at 95%
with the dependence among the five quarterly gates simulated rather than assumed away or bounded;
it rests on the remaining independence of W38, W39 and W57 (S1 / S2 show how much). It says
nothing about any one mechanism, effects that differ across gates, effects at other lags, or the
gates left out of tally-1's set. **No past verdict changes, no mechanism is resurrected, no count
changes, no rule changes; nothing is adopted.**

## Guess (before any number)

Marginals as tally-1 (within MC error). Correlation of t's at r 0: W55-W56 about +0.5, other pairs
+0.1 to +0.3. F5(1%) about 0.10-0.13 (F5_ind about 0.07); F5(0.5%) about 0.30. Main F(1%) about
0.02 (the outside three give about 0.19 at 1%); **main r95 about 0.8-0.9%, r90 about 0.65%**; S1
about 1.0%; S2 about 1.2%. Bootstrap width of the main r95 about 0.1 points (no extension).

## Size and data

No download (0 bytes): cached gate inputs through their loaders (`paneldksize1.load_gate`), the
cached per-gate draws of panel-power-1 / tally-1. New per-draw summaries (a few MB) in the local
cache `tally-2/`. CPU only. Code `research/lib/tally2.py`, offline tests `tests/test_tally2.py`,
pushed before the first run. Record `research/tally-2.md`; results `research/results/tally-2.md`
and `.json`. Tries: `note` rows only (no strategy or gate try).

## Addendum (15:10 UTC, after check 3, before any rate is read)

**Check 3 failed for the card's joint draw (J):** the mean drawn dose correlation is W55-W56
+0.44 (real +0.67) and W53-W56 +0.31 (real +0.41); the other eight pairs pass
([`results/tally-2-check.md`](../results/tally-2-check.md)). Cause: the five gates start in
different quarters (W56 119 quarters after W53); zero-filling the undefined cells before the
phase draw spreads each gate's cross-product over the whole calendar, so on the cells where two
gates are both read the drawn correlation shrinks by about the square root of the overlap share
(W53-W56: 0.41 x sqrt(161 / 280) = 0.31, as observed). J therefore keeps only part of the
dependence and would sit between independence and the truth.

**Post hoc variant J2 (`fill_stack`, code and test pushed before any rate):** the undefined
cells of each gate's market column are filled, for the phase draw only, with the best linear
prediction of that gate's standardised dose from the other gates' doses for the same market at
that quarter (coefficients from the real pooled 5 x 5 dose correlation matrix of reading 4), zero
where no other gate is defined; defined cells, the rank remap and the per-gate demeaning are
unchanged, and J2 uses the same phase, IAAFT and nested-S streams as J (paired draws). Check 3 on
J2 passes for all ten pairs (W55-W56 +0.664 against +0.666, W53-W56 +0.414 against +0.411;
[`results/tally-2-check-J2.md`](../results/tally-2-check-J2.md)).

**Headline:** J2's main reading, **if J2 also passes checks 4 and 5** (size, marginals equal to
tally-1's); otherwise J's main reading, with check 3's failure stated. J's readings are reported
in full either way (as the card's pre-stated design), and the J-J2 difference is the size of
the dependence correction. Processes: up to 6 at once (J and J2, each under 0.3 GB, two BLAS
threads for the J2 runs; total RSS < 2 GB), instead of the card's 3.
