# Card panel-dk-size-1: the size of a panel gate's Driscoll-Kraay t, and of its full rule, under nulls built from the gate's own dose

Lane `panel-dk-size-1` (2026-12-02, UTC; DEEPER methods lane, next-steps 14(g)). Methodology
study: no strategy, no backtest, no new gate, no new verdict, no count change, **no adoption
decision** (changes are proposed only). **Card written and pushed before any number of this lane
is computed.**

## Question

panel-cycle-1 (#277) found that on the 21-market relative-return panel with market dummies a
Driscoll-Kraay (DK) test on two slow past-return blocks rejected at p < 0.05 in 27-43% of null
draws, with a null centre of b about half the real slopes. Its regressors were built from the
outcome's own past (a Stambaugh / Nickell setting). The panel gates' doses are not. For each
panel gate W53 `hh-credit`, W54 `corp-credit`, W55 `house-price`, W56 `house-value`, W57
`deficit-premium` and W59 `income-growth`, under null doses that keep the real dose's
persistence and cross-market structure but have no link to future returns:

- (a) how often is the gate's own DK t past |2| (and past 2 on each side)?
- (b) how often does the gate's rule pass falsely: the shifted-only rule (t past 2 on the
  predicted side AND the true t among the 2 most extreme of 41 shifted calendars; W57: rank 1 of
  21) and the full rule each gate used ("both": also rank <= 2 of 41 among 40 IAAFT surrogates
  per market)?
- (c) what is the null's mean b (and mean t): a Stambaugh / Nickell-type bias?

Not redone: gate-null-5 (#259) measured the shifted family's centre and the "both" rule's size
for **synthetic Gaussian AR(2)** doses on W53's (and post hoc W54's) outcome, and did not report
the t's own size. This card measures the t's size and both rules' size **per gate, on each
gate's own rows, with nulls resampled from each gate's real dose**, plus a feedback null for the
bias. W62 `cycle-sync` is left out: it is one annual world series with Newey-West errors, not a
panel (single-series gates are gate-null-4/6's ground).

## Data and statistic

No download. Each gate's cached inputs through the loaders that reproduced the gates exactly in
panel-cycle-1 (`panelcycle1.load_gates`: `gatenull5.load_real` / `load_w54`,
`panelepisodes1.load_w55`, `houseval1`, `wide34`) and, for W57, `wide33` / `patentgate1`
(imported, not edited). Each gate's real rows are fixed (outcome, controls c12 c36, market
dummies, DK by period with the gate's lags: 6 quarters; W57 by year, its own lags). The
statistic is a vectorised Frisch-Waugh copy of the gate's own fit (`hhcredit1.fit`,
`patentgate1.fit`), tested offline to equal it to 1e-8 (shifts included), and checked on the
real dose to reproduce each record's t and shifted median before any null is drawn. A shift k
reads the null dose at d - k and drops rows where it is undefined, as `fit` does; null doses live
on the real dose's defined periods, so every shift keeps the same rows as the real gate.

## Null doses (no link to future returns)

Per gate, D(i, d) is the real dose as the gate used it (demeaned across markets by period).

- **S, shared-phase surrogates (main).** Each market's D, minus its mean, on one calendar grid
  (first to last defined period of any market; undefined periods, including W56/W59's
  2012Q2-2013Q3 gap, set to 0). One random phase per Fourier frequency, **the same for all
  markets** (Prichard and Theiler 1994), added to each market's own phases; back-transform; read
  each market at its own defined periods; rank-remap to that market's own real values; demean
  across markets by period. Keeps each market's values exactly and, approximately, its
  autocorrelation and the cross-market correlations at all lags. 1,000 draws per gate.
- **Y, calendar-year permutation (contrast; the lead's example).** One random order of calendar
  years per draw; each market's own complete years are relabelled in that order (a market's year
  takes the values, in quarter order, of the year that holds its place in the order; partial
  first/last years and the 2012-2013 gap years stay where they are); then demeaned across
  markets by period. Keeps within-year dynamics and the cross-market structure within a year;
  **removes persistence beyond a year**, so it shows how much of any oversizing is slow
  persistence. 500 draws per gate.
- **F, feedback null (the bias).** A pooled within-market AR(2) of D (fitted on consecutive
  periods only), its residuals regressed (pooled, within market) on the market's own relative log
  return in periods d, d-1, d-2, d-3 (quarterly gates; W57: years t and t-1) from the gate's own
  return panel: coefficients gamma, residual SD sigma. Null dose: the AR(2) run on each market's
  defined periods from its real first two values, innovations gamma . r(i, past) + sigma eps
  (Gaussian eps), then demeaned by period. It links the dose to current and past returns as the
  real dose is linked (up to this linear fit) and to future returns not at all: the setting in
  which a Stambaugh / Nickell bias arises. **F0**: the same with gamma = 0 and the same eps
  (no feedback). 500 draws each per gate. F - F0 is the feedback channel.

Dose-only checks, computed before any t and reported first: pooled acf at lag 1 and 1 year,
mean pairwise cross-market correlation of D, real against the null mean, per gate and cell; and
gamma, its t, and the R^2 gain of the return terms in F.

Per draw: the true b and t, the shifted t's (the gate's k's: 13..52 quarters; W57 2..21 years)
and 40 IAAFT surrogates per market of that null dose (batched IAAFT, independent across
markets, not re-demeaned, as the gates did; capped at 30 rounds where the gates ran to
convergence: a stated deviation for speed). Seed 7474.

## What is reported (per gate and cell)

- (a) P(|t| >= 2), P(t <= -2), P(t >= +2), SD of t, the null's 95th percentile of |t| (the
  null-calibrated critical value), and the percentile of the real gate's t in S.
- (b) false-pass rates on the predicted side (b < 0 for all six gates): t-only (t <= -2),
  shifted-only rule, "both"; the mirror (b > 0) rates and the mean of the two.
- (c) mean and median b, mean t, with Monte Carlo SEs; mean b also as a share of the real |b|.
- Monte Carlo SE of a 5% rate: 0.7 points at 1,000 draws, 1.0 at 500.

## Rules (fixed now)

- **t oversized** in a gate and cell if P(|t| >= 2) >= 10% (about twice nominal); **badly** if
  >= 20%.
- **The rule keeps its size** if the predicted-side "both" false-pass rate is <= 5.9%
  (gate-null-5's line; nominal at most 4.9%, W57 4.8%) in S, F and F0 for every gate; the
  shifted-only rule is judged by the same line, shown.
- **Bias material** if |mean t| >= 0.30 in F, or if F's mean t differs from F0's by >= 0.30.
- **Proposals (never adopted here):**
  1. "both" keeps size everywhere but the t is oversized somewhere: propose a descriptive line
     for new panel gates (the true t's percentile in an S-type null beside its DK t; no verdict
     change).
  2. "both" over 5.9% in any gate and cell: propose a null-calibrated t threshold (the S-null's
     own critical |t| per gate in place of 2) and report that rule's size in the same draws.
  3. Bias material: propose that new panel gates show an F-type mean b / mean t beside the true t.
- A rate is read against its Monte Carlo SE; a single gate just over a line by less than one SE
  is reported as "at the line", not as a finding.

## Guesses (before any number)

- S: t oversized (10-15%) for the slow BIS doses W53-W56 (acf1 0.94-0.98), W56 highest (its
  own IAAFT family had 20% past |2|); W57 and W59 (acf1 0.54 / 0.72) near nominal (5-8%). 55%.
- "both" keeps its size in every gate and cell (2-4%). 75%.
- Y near nominal (4-7%) everywhere. 65%.
- F bias small (|mean t| < 0.15, F - F0 < 0.15) for all six; gamma mostly insignificant. 60%.

## Records

`research/panel-dk-size-1.md`, a section in `research/gate-null.md`, `note` rows in
`research/tries.md` (method notes, not tries of a strategy or gate), next-steps 14(g) updated.
Code `research/lib/paneldksize1.py`, offline tests `tests/test_paneldksize1.py`, results
`research/results/panel-dk-size-1*.md`.
