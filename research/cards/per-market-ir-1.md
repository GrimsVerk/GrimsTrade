# Card per-market-ir-1: a per-market information ratio (the gate's implied position in one market, no cross-market breadth) for the equity IR readings, so the IR and tally-9's one-market yearly r_A can be compared like for like

Lane `per-market-ir-1` (2026-12-09, UTC; DEEPER meta lane, descriptive; tally-9's (#519)
DEEPER follow-up "an IR version without cross-market breadth (per market) would make the two
yardsticks comparable"). **Card written and pushed before any number of this lane is
computed.** No strategy, no new gate, **nothing re-scored, no verdict or count change, no
mechanism resurrected, nothing adopted. Post hoc by construction:** every gate is a known fail
and the yardstick is chosen after tally-4 to tally-9 were read. Builds on tally-9's code and
cached draws (branch `tally-9` merged in; this PR goes in after #519).

Known before the card (records only, no number of this lane): tally-4's IR definition and
tally-9's readings (equity IR95 eleven 0.224, with additions 0.213, without W41 (ten) 0.244;
horizon-matched common r without W41 0.47%, 0.33% with the cross-calendar links ignored; J3
0.58%), tally-9's horizon-map parameters (R111 x2.13, W115 x1.48, W41 x0.50 at r 1%; every
other equity gate one-year, identity).

## Question

tally-4's IR_g(r) = delta_g(r) / sqrt(Y_g) is the annual Sharpe ratio of the gate's
dose-weighted position **pooled over all its markets**: more markets give a larger IR at the same
per-row effect (breadth). tally-9's r_A is the one-year forecasting R^2 **in one market**. On
one scale without breadth, which common per-market annual IR do the failed equity panels rule
out at 95%, and does that agree with tally-9's r_A readings once both are per market and per
year?

## The yardstick: per-market IR (fixed now)

Per gate g at shift k = 0, on the gate's own design and projector (`gatenull5.sub(p, 0)`, the
same residualisation tally-9 used: market dummies, controls, and period effects where the gate
has them):

- xt = the dose residualised on the design, et = the outcome residualised on the design and on
  xt (the gate's own fitter's residual at the real dose), a_n = xt_n et_n per row.
- **Pooled:** A = sum xt^2, V = the gate's own DK long-run variance of the period sums of a
  (Bartlett, the gate's lags `p.lags`), IR_pool = A / sqrt(V Y_g), Y_g = distinct periods / periods
  per year (tally-4's Y).
- **Market m:** A_m = sum over m's rows of xt^2, V_m = the same Bartlett long-run variance (same
  lags) of m's own period series of a (zeros where m has no row in a period inside its span),
  Y_m = m's distinct periods / periods per year, IR_m = A_m / sqrt(V_m Y_m).
- **Per-market IR scale:** c_g = sqrt(mean over markets of IR_m^2) / IR_pool (root mean square
  over markets with at least 10 years of rows; markets below that are counted and left out).
  **Effective breadth** B_g = 1 / c_g^2 (equals the number of markets when markets are
  independent and alike); B_g / N_g says how much cross-market dependence takes away.

Why this is exact for the readings: under the PS plant at k = 0 the planted shift is
delta = beta A / sqrt(V) (tally-4: t is linear in beta, the DK SE does not move), the same beta
in every market, so the per-market IR at r is c_g IR_g(r) for every r. The planted beta cancels
in c_g. **On the readings:** each gate's IR map is tally-4's `ir_map` with Y_g replaced by
Y_g B_g (delta / sqrt(Y_g B_g) = c_g IR_g), everything else as tally-9: the same mixes, the joint
five's per-draw product, tally-9's generic Frechet tree with tally-8's, W125's and the
cross-calendar bindings. Readings: per-market IR95 / IR90 of **equity main (eleven), without
W41 (ten), with additions, with additions without W41, with additions E-S2**. Bond: not in this
lane (follow-up).

## The like-for-like comparison with r_A (fixed now)

In one market, a one-year forecasting regression with non-overlapping years and an iid residual
has t = sqrt(T s_A), s_A = r_A / (1 - r_A), so its annual IR is **sqrt(s_A)**. Two comparisons:

1. **Per gate, at r 1%:** the ratio k_g = (c_g IR_g(1%)) / sqrt(s_A(1%)), r_A from tally-9's
   horizon map (identity for the one-year gates). k_g near 1: the two yardsticks agree for that
   gate; above 1: the per-market IR credits the gate with more than one independent year per year
   (dose persistence, outcome overlap or residual dependence that the gate's DK lags do not see);
   below 1: less.
2. **On the readings:** the per-market IR95 of **equity without W41 (ten)**, the same gate set as
   tally-9's headline common r without W41, turned into an r-equivalent r_eq = IR^2 / (1 + IR^2),
   beside tally-9's horizon-matched 0.47% (and 0.33% with the links ignored); the same for the
   eleven against tally-9's horizon-matched "as carded" (with W41, 0.10%).

## Sensitivities (shown, not the headline)

- (i) all markets in the root mean square (no 10-year floor); (ii) markets weighted by Y_m
  instead of equally; (iii) the PS surrogate doses (the planted regressor `panelpower1.row0`,
  first 50 draws of the gate's own outer batches) instead of the real dose, mean c_g over draws,
  for every gate whose design gives batches (others named).
- **Check P (before any per-market number is read):** this lane's pooled A / sqrt(V) at the real
  dose reproduces each gate's real DK t (from its own design, `gatenull5.dk_t` at k = 0) to
  1e-8 relative, and its Y_g equals the years tally-9's IR map used; with B_g = 1 for every gate
  the readings code reproduces tally-9's IR95 values (gap 0). A failure stops the lane before any
  per-market reading.

## What it would imply, and what not

A per-market IR95 says which common annual Sharpe ratio of one market's dose-weighted position
the run of fails rules out, under the PS plant and the stated dependence. It removes breadth,
not the rest: dose persistence and the outcome horizon still enter through the gate's own DK
lags. It says nothing about any one mechanism. No past verdict changes, no mechanism is
resurrected, no count or rule changes; nothing is adopted. Which yardstick SUMMARY quotes is the
lead's call.

## Guesses (before any number)

- B_g: JST annual gates (16-17 markets) 4-10; the quarterly five 3-8; W115 (two markets) 1.3-2;
  the monthly country gates 4-12. B_g / N_g mostly 0.3-0.7.
- k_g at r 1% between 0.6 and 1.4 for most gates; W41 above 1 (sparse dose, little persistence).
- Per-market IR95: eleven 0.06-0.12, without W41 0.07-0.13; r-equivalent of the ten 0.5-1.7%,
  i.e. at or above tally-9's 0.47% (the IR side credits fewer independent years per market).

## Size and data

No download (0 bytes, no network); cached designs and draws only. CPU only, one process (at
most 3 BLAS threads), well under 3 GB RSS. Code `research/lib/permarketir1.py` (pure pieces
tested offline in `tests/test_permarketir1.py`). Record `research/per-market-ir-1.md`; results
`research/results/per-market-ir-1.md` and `.json`; per-gate pieces in the local cache
(`per-market-ir-1/`). Tries: one `note` row, no gate row.
