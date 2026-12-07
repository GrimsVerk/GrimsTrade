# Card panel-power-1: what the adopted panel gate rule costs in power on real panel designs

Lane `panel-power-1` (2026-12-07, UTC; DEEPER methods lane, simulation, descriptive). From Lane
queue item 14(g1) ("size and power of shifted + shared-phase-surrogate rank; the power cost of
the adopted threshold at R^2 1%", open since 2026-12-02) and shift-wave-2's (#342) follow-up
("the full panel rule's power against a planted slope on these designs, with and without the
S kill"). Methodology study: no strategy, no backtest, no new gate, **no verdict or count
change, nothing adopted**. **Card written and pushed before any number of this lane is
computed** (the designs' real t, their S-null sizes from #284, panel-snull-2 and shift-wave-2,
and w73-power-1's / sapower-1's W73 power numbers are known).

## Question

Many panel gates have failed (W53-W59, W63, W64, W66, W73, ...). Either their mechanisms are
dead, or the adopted panel rule (predicted sign, Driscoll-Kraay t >= 2, rank <= 2 of 41 among
the 40 shifted calendars, rank <= 2 of 41 among 40 per-market IAAFT surrogates, and #284's
kill: abs t above the 95% abs t of a shared-phase (S) null of the gate's own dose) cannot see
a realistic effect on 16-21 markets x 30-95 years. On the real panel designs, how often does
each stage of the rule pass when the gate's dose truly moves the outcome by a stated amount?

w73-power-1 (#322) and sapower-1 answered this for W73's common-dose design only (full rule
29-32% at a planted t of about 2.4; not redone). New here: the cross-country designs with a
market-specific dose (W39, W55, W56; W53 if the timing check allows), effect sizes as partial
R^2 and in Sharpe-like units, and #284's untested proposal 2 (shifted + S-surrogate rank).

## Designs (real rows, outcome, controls, DK lags, shifts; fixed)

Loaded exactly as shift-wave-2 (`shiftwave2.load`, copied with attribution; W39 through
`dksmallt1.load_design`, W53 / W55 / W56 through `paneldksize1.load_gate`); a code check before
any draw must reproduce each gate's real t (W39 +0.1734, W53 -2.7122, W55 -1.3673, W56 -2.2378)
from the vectorised fitter.

- **W39** `bank-capital-premium`: JST next-year log equity excess return, 16 countries, 1,285
  country-years 1925-2020, three controls plus a crisis control, country dummies, DK 2 lags,
  shifts k = 5..44 years. Predicted b < 0.
- **W55** `house-price` and **W56** `house-value`: a market's 12-month USD return minus the
  others' (21 / 18 markets, quarterly rows, 2,500 / 2,615 rows), controls own excess 12 / 36
  months, market dummies, DK 6 lags, shifts k = 13..52 quarters. Predicted b < 0.
- **W53** `hh-credit` (only if the timing check projects all four designs within the budget):
  the same outcome panel, 3,114 rows. Predicted b < 0.

All four outcomes are one-year returns, so a partial R^2 is an R^2 for a one-year horizon.

## Planted link (fixed)

Every row (market i, period d) of every fit (k = 0, the 40 shifted calendars, the 40 IAAFT
surrogate fits and the nested S fits) gets y'(i, d) = y(i, d) + beta x D(i, d), with D the
planted dose of the draw at the row's own period (lag-0 link, as w73-power-1). The rule is then
run with D as the dose. The shifted calendars see D(i, d) through D's own memory, as a real link
would. A Frisch-Waugh identity makes this exact and cheap: for any regressor z, the fit on y'
has b(beta) = b_y + beta b_D and DK variance V(beta) = A + 2 beta B + beta^2 C (the DK score
sums are linear in beta), so one pass per fit gives t at every beta. Offline tests check that
this equals `gatenull5.dk_t` on the explicit y' to 1e-9.

**Effect size:** per draw, beta is set so the planted term has partial R^2 r against the real
outcome, net of the fit's controls and dummies at k = 0:
beta = -sqrt(r / (1 - r)) x sd(y~) / sd(D~), with y~ and D~ the real outcome and the draw's dose
residualised on the k = 0 controls and dummies (sign: the predicted side). **r in {0, 0.25,
0.5, 1, 2, 4}%.** Sharpe-like units, shown beside r: the per-market correlation rho = sqrt(r)
of a linear timing position with the next one-year return gives an annual information ratio of
about rho / sqrt(1 + rho^2) per market before costs (0.050, 0.071, 0.100, 0.141, 0.196 for
r = 0.25-4%). The record also shows each r as the mean k = 0 t across draws (w73-power-1's
"tau" scale) and as the 1-SD dose effect in the outcome's units.

## Cells (fixed)

- **PS (main):** D = shared-phase surrogates of the gate's real dose (#284's S: each market's
  values kept, one random phase per frequency common to all markets), on the earlier lanes'
  seed streams (panel-dk-size-1 for W53 / W55 / W56, panel-snull-2 for W39), so that r = 0
  reproduces their stored k = 0 t draw by draw (stop if not, to 1e-8). **1,000 draws per
  design.** The real outcome is the noise: what makes these designs oversized stays in.
- **PI (second):** D = independent-phase surrogates (#284's SI: the same values, independent
  timing per market; panel-dk-size-1's SI seed stream for W53 / W55 / W56, a lane seed for
  W39). **500 draws per design.** Where markets are independent, shift-wave-2 found the S kill
  not needed for size; PI prices it there.
- **PB (anchor, one world):** D = the real dose. The real fit is removed first,
  y0 = y - b_hat x D_real, then beta_r x D_real is planted for r = 0, 0.05, ..., 6%; the
  families of the real dose (40 shifted, 40 IAAFT with a lane seed, 1,000 S on the earlier
  lanes' stream). One realisation, no rate: the smallest r from which each rule passes on the
  grid.

Per draw: 40 IAAFT surrogates of D (per market, 30 rounds, as the gates' batched copy) and N_IN
nested S surrogates of D (the S kill's 95% abs t; its first 40 are the S family of proposal 2).
Both are computed only for draws whose t passes (b < 0, t <= -2) at some r of the grid; the
rest fail every rule. **N_IN = 1,000** (DECISIONS' number) if a 5-draw timing check (no rates)
projects PS + PI on W39, W55, W56 under 40 minutes with 3 processes, otherwise **500** (the
record says which). W53 runs (PS only) if the same check projects it within 20 more minutes.
Per-draw summaries are checkpointed to the local cache in batches of 25.

## Rules (predicted side, b < 0)

- (a) **t alone**: t <= -2.
- (b) **t + shifted**: (a) and rank <= 2 of 41 among the 40 shifted calendars.
- (c) **t + both ranks**: (b) and rank <= 2 of 41 among the 40 IAAFT surrogates.
- (d) **full rule**: (c) and abs t above the nested S 95% abs t (#284's kill).
- (e) **t + S kill** (no ranks): (a) and abs t above the nested S 95%.
- (f) **#284's proposal 2**: (b) and rank <= 2 of 41 among the first 40 nested S surrogates.

W39's halves, no-suspect and returns-bootstrap conditions are left out (an upper bound on its
pass rates, as panel-snull-2 and shift-wave-2).

## What is reported (fixed now)

Per design, cell and r: pass rates (%, MC SE) of (a)-(f); mean k = 0 t; median nested S 95%.
Costs at each r (points, paired SE): **shifted** (a) - (b), **IAAFT** (b) - (c), **S kill**
(c) - (d), and the whole rule (a) - (d). r at which each rule reaches 50% and 80% power
(linear in sqrt(r) between grid points; "> 4%" if not reached): the rule's minimum detectable
effect (MDE). Leak-free rates (draws with abs corr(D, D_real) < 0.3, dk-smallt-1's line)
beside (a) and (d) in PS. PB: per r, t, the two ranks, S 95%, which rules pass.

## Labels and reading rule (fixed now; descriptive, nothing adopted)

Main reading: PS at r = 1%; r = 0.5% and 2% shown.

1. **"The rule is underpowered at realistic sizes"** if the full rule (d) passes below 50% at
   r = 1% in PS in at least 2 of the 3 main designs (W39, W55, W56). Per design: **weak** < 50%,
   **adequate** 50-80%, **strong** > 80%.
2. A stage's cost at r = 1% is **cheap** <= 5 points, **moderate** 5-10, **expensive** > 10
   (raw, each rule at its own size; the r = 0 column shows those sizes). If PS and PI differ in
   label, both are reported and PS is read.
3. **Proposal 2** (f) is sized if its PS rate at r = 0 is <= 5.9% in every design run. It is
   **proposed** (not adopted) as a replacement for the IAAFT rank and the S kill only if it is
   sized and passes at least 5 points more than (d) at r = 1% in PS in at least 2 of 3 main
   designs; otherwise not proposed.
4. **What "underpowered" would imply:** a panel gate's fail is weak evidence against its
   mechanism for effects below the rule's MDE; the record then proposes (not adopts) that each
   new panel gate card states the rule's MDE on its own design (one PS run at r = 1%), and lists
   options for the lead (pooling the failed panel gates' evidence is not one of them here).
   **What it would not imply:** no past verdict changes (old records are not re-scored; a fail
   stays a fail), no count changes, no rule change by this lane, and nothing about whether any
   particular mechanism is real. If not underpowered: the past panel fails carry information
   against effects of r >= the MDE.

## Guess (before any number)

All three main designs **weak** at r = 1% (full rule 15-35%), MDE(50%) of the full rule about
2-4%; t alone 30-55% at r = 1%. S kill cost cheap on W39 (its S 95% is 2.08) and moderate to
expensive on W55 / W56 (2.70 / 3.62); shifted cost cheap to moderate; IAAFT cost moderate.
Proposal 2 sized but not proposed (power within 5 points of (d)). PI: the S kill cheap
everywhere. PB: the full rule passes on the real dose from r about 1.5-3%.

## Size and data

No download: the gates' cached inputs through their loaders. Per-draw summaries (a few MB) in
the local cache `panel-power-1/`. CPU only, at most 3 processes, each under 1 GB.
