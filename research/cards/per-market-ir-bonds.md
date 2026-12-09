# Card per-market-ir-bonds: the per-market information ratio (no cross-market breadth) for the bond IR readings, and each bond gate's scale ratio k against a one-market yearly forecast

Lane `per-market-ir-bonds` (2026-12-09, UTC; WIDER meta lane, descriptive; per-market-ir-1's
(#527) WIDER follow-up "the same per-market reading for the bond six"). **Card written and pushed
before any number of this lane is computed.** No strategy, no new gate, **nothing re-scored, no
verdict or count change, no mechanism resurrected, nothing adopted. Post hoc by construction:**
every gate is a known fail and the yardstick was chosen after tally-4 to tally-9 and
per-market-ir-1 were read.

Known before the card (records only, no number of this lane): the pooled bond readings of
tally-6 / tally-8 / tally-9 (bond J2 joint r95 **1.73%** (r90 1.37%); bond IR95 J2 six **0.401**
(IR90 0.352), with W74 **0.380** (IR90 0.338), six independent 0.429); per-market-ir-1's equity
results (B 3-9 for most equity gates, k 1.1-1.8 for most, monthly gates on 12-month outcomes
1.8 (W121) and 3.3 (R117)). The bond designs from their records: monthly rows, DK 18 lags, dose
demeaned across countries by month, outcome a 12-month bond excess **relative to the other
countries' mean** (W63, W66, W70 on seven countries; W76, R76, W78 on four); W74 (with W74 only)
a relative term-premium **level** at m+2 on four countries.

## Gates

The bond six of tally-3 / tally-6 (J2 joint draws): **W63, W66, W70, W76, R76, W78**; and **W74**
(tally-5's addition, on the J2 batches through W66's dose) for the "with W74" reading. Designs
loaded by the same code tally-6 / tally-7 use (`tally3.load` with tally-6's correct-side cache,
`tally5.load_added("W74")`).

## The yardstick (per-market-ir-1's, unchanged)

Per gate g at shift 0 on its own design and projector (`gatenull5.sub(p, 0)`): xt the dose
residualised, et the outcome residualised on the design and xt, a = xt et per row. Pooled
A = sum xt^2, V = the gate's own Bartlett DK long-run variance of the period sums of a (its own
lags, 18), IR_pool = A / sqrt(V Y_g); per market A_m, V_m (same lags, m's own period series, zeros
inside its span), Y_m, IR_m = A_m / sqrt(V_m Y_m). c_g = root mean square over markets with at
least 10 years of IR_m, divided by IR_pool; **B_g = 1 / c_g^2**. Code: `permarketir1.scales` and
`permarketir1.breadth` unchanged.

Readings: each bond gate's IR map is tally-4's with Y_g replaced by Y_g B_g (the per-market IR at
r is c_g IR_g(r); the planted beta cancels in c_g), everything else as tally-5 / tally-7: the
same J2 draws, the same per-draw product for the joint six, W74 times it independently.
Readings: **per-market IR95 / IR90 of "bond J2 six" and "bond with W74"**; "bond six,
independent" shown as a sensitivity.

## The like-for-like comparison (fixed now)

- **r yardstick:** every bond-six outcome is a 12-month return on monthly rows, i.e. already a
  one-year outcome; under tally-9's rule (identity map for one-year outcomes, as W121 and R117)
  the bond J2 r95 1.73% is already on the one-year scale. The per-market IR95 of the J2 six is
  turned into r_eq = IR^2 / (1 + IR^2) and shown beside 1.73% (and r90 1.37%).
- **k per gate (an interpretation, not a test):** k_g = c_g IR_g(1%) / sqrt(s_A(1%)),
  s_A = r / (1 - r), r_A = r (identity). k near 1: the per-market IR credits about one
  independent yearly forecast per market-year; above 1: more. **W74:** its outcome is a level,
  not a 12-month return; its k is printed with the identity map and labelled not comparable.

## Check P (before any per-market number is read; a failure stops the lane)

1. With B_g = 1 for every gate, this lane's readings code reproduces the pooled bond readings
   IR95 / IR90: J2 six 0.401 / 0.352, with W74 0.380 / 0.338, six independent IR95 0.429
   (**gap 0**).
2. Pooled A / sqrt(V) times the fitted beta reproduces each gate's real DK t
   (`gatenull5.dk_t` at shift 0) to 1e-8 relative.
3. Y_g equals the years tally-5's IR map uses for the gate (gap below 1e-9).

## Sensitivities (shown, not the headline)

(i) all markets in the root mean square (no 10-year floor); (ii) markets weighted by Y_m;
(iii) surrogate doses: the first 50 J2 joint draws (`tally3.BondJoint.batch(bi, "J2")`,
batches 0-1), each gate's own dose column (W70 W66's; W74 through tally-5's `w74_map` of W66's),
mean c_g over the draws. All three readings are shown beside the main one.

## What it would imply, and what not

A per-market bond IR95 says which common annual Sharpe ratio of one country's dose-weighted
relative bond position the six failed bond panels rule out, under the J2 plant and the stated
dependence. It removes breadth, not overlap or persistence (those still enter through the DK
lags). It says nothing about any one mechanism; no past verdict changes, nothing is adopted.
Equity and bond are not pooled. Which yardstick SUMMARY quotes is the lead's call; the record
proposes wording.

## Guesses (before any number)

- Relative outcomes and cross-country-demeaned doses push the per-market terms toward slight
  positive or negative dependence; guess B_g 3-6 for the seven-country gates (B / N 0.45-0.85)
  and 1.8-3.5 for the four-country gates (0.45-0.9); none above N.
- k at r 1% 1.3-2.5 (monthly rows, overlapping 12-month outcomes, like W121's 1.8).
- Per-market IR95: J2 six 0.17-0.26, with W74 0.16-0.25; r-equivalent of the J2 six 3-6%, above
  the r95 1.73% by about k^2.

## Size and data

No download (0 bytes, no network); cached designs and draws only. CPU only, one process (at most
3 BLAS threads), well under 3 GB RSS. Code `research/lib/permarketirbonds.py` (pure pieces from
`permarketir1`; offline tests `tests/test_permarketirbonds.py`). Record
`research/per-market-ir-bonds.md`; results `research/results/per-market-ir-bonds.md` and `.json`;
per-gate pieces in the local cache (`per-market-ir-bonds/`). Tries: one `note` row, no gate row,
no count change.
