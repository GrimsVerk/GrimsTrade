# tally-3: the six failed bond panels jointly rule out a common partial R^2 of about 1.7% (1.5-1.8%) or more at 95%; equity carded 0.18%, driven by W41's sparse event dose alone, so not read as a common-r bound; working figure about 0.6-0.7% without W41 (post hoc), 1.1% with dependence bounded

WIDER / meta lane `tally-3`, 2026-12-07 (UTC; descriptive, **post hoc by construction**; desktop
cache). Branch `tally-3` (from `main` cc4c187), PR #380. tally-1's (#362) and tally-2's (#372)
WIDER follow-up. Research only: no strategy, no new gate, **nothing re-scored, no verdict or count
change, no mechanism resurrected, nothing adopted**. No download (0 bytes; no Yahoo request);
new per-draw summaries 9.4 MB in the local cache (`tally-3/`).

- Card [`cards/tally-3.md`](cards/tally-3.md), pushed before any number (36ca457).
- Code `research/lib/tally3.py` (adapters, joint bond draw, runs) and offline tests
  `tests/test_tally3.py` (5), pushed before the first run (503802c); report module
  `research/lib/tally3_report.py`. It imports `panelpower1` (PS fitter `batch_stats`, planted
  slope, unchanged) and `tally2` (joint phase draw, J2 fill, rule (d), F8 pieces).
- Checks before any rate: [`results/tally-3-check.md`](results/tally-3-check.md).
- Tables: [`results/tally-3.md`](results/tally-3.md), every number in `results/tally-3.json`.
  1,000 draws per equity gate, 1,000 joint draws for the bond set (J2 main, J paired), nothing
  cut. Up to 6 processes of 2 BLAS threads (one extra process started when one finished; never more
  than 6 at once), about 30 minutes, about 1.4 GB RSS in all at the peak (W41 about 0.5 GB).

## Lead's calls (desktop lead, 2026-12-07)

- **Bond headline:** the six failed bond panels jointly rule out a common partial R^2 of **about
  1.7% (1.5-1.8%) at 95%** (J2 1.66%, MC 1.51-1.77%, J 1.59%; r90 1.34%).
- **Equity, citing both:** carded 0.18%, **driven by W41's sparse event dose alone, so not read as
  a common-r bound**; working figure **about 0.6-0.7% without W41 (post hoc), 1.1% with
  dependence bounded**. The "without W41" figures were chosen after the rates and stay labelled
  post hoc.
- **Sparse event doses (W41-like) stay out of common-r tallies** until the sparse-event yardstick
  follow-up (DEEPER below) is done. Equity and bond are not pooled.
- **Counts unchanged by this lane:** main after #381 has 134 mechanisms, 94 gates, bar
  0.10 / 134 = 0.00075.

## Question

Which common partial R^2 r do the failed panel gates jointly rule out when W41, W41n and W50 join
tally-2's eight equity gates, and when the bond panels (W63, W66, W70, W76, R76, W78) are tallied
as their own set with their dependence simulated?

## Method (the card's, as run)

- **Adapters.** Each gate's rows and dose are built by its own code; the design is captured from
  the gate's own fit (`gatepower.dk_fit`) and turned into a `gatenull5.Panel`. Gates predicted
  positive (all but W41n) get y -> -y so the fitter's negative side is the predicted side.
  **All nine reproduce** (card checks 1-3): the adapter t equals the gate's own fit to 3e-14 or
  better and the record t to its rounding, rows equal the record where it gives them (W41 9,300,
  W41n 305, W50 534, W63 / W66 2,461, W70 2,471), and every shifted calendar's t equals the
  gate's own to 1.3e-13 or better with equal rows. None dropped. W63 is in the bond set (its
  outcome is W66's 10-year bond excess).
- **PS cell, rule (d)** as tally-1 / tally-2: planted lag-0 slope of partial R^2 r on
  shared-phase surrogates of the gate's own dose, the real outcome as noise; b on the predicted
  side, abs DK t >= 2, shifted rank <= the gate's need (W50 1 of 13, W41n 2 of 21, the rest 2 of
  41), IAAFT rank <= 2 of 41, abs t above the nested S 95% line (1,000). r grid 0-4% (tally-2's).
- **Bond set: one joint draw** over the five distinct doses (W66 and W70 share one; W70 gets the
  identical drawn dose), one Fourier phase per frequency for all columns, J2 fill (main) and J
  (zero fill, paired). **Check 3 passes for J2** on all eight pairs with common cells (largest gap
  W76-W78: real -0.31, drawn -0.39); J fails one pair (W76-W78 -0.16).
- **Equity set:** W41, W41n, W50 independent of each other and of tally-2's eight; **check E
  passes** (W41n-W38 +0.06, W41n-W39 -0.04, W50-W57 +0.01: no pair needs its bound in the main
  reading). F8 is tally-2's J main curve, rebuilt from its stored F5 and the cached outside draws
  (reproduces its 0.81% and calibrated 0.89%).

## Result

**Per panel (descriptive), rule (d) power, %:**

| Gate | r 0 | 0.5% | **1%** | 2% | 4% | r50 | single-gate r95 |
|---|---:|---:|---:|---:|---:|---:|---:|
| W41 | 2.0 | 100.0 | **100.0** | 100.0 | 100.0 | 0.07% | **0.24%** |
| W41n | 2.2 | 19.4 | **33.6** | 57.4 | 83.8 | 1.65% | > 4% |
| W50 | 2.2 | 26.4 | **45.7** | 73.8 | 94.2 | 1.12% | > 4% |
| W63 | 1.9 | 20.4 | **37.9** | 63.4 | 89.2 | 1.45% | > 4% |
| W66 | 1.0 | 12.9 | **25.9** | 50.0 | 75.8 | 2.00% | > 4% |
| W70 | 1.2 | 14.3 | **26.3** | 44.0 | 71.9 | 2.36% | > 4% |
| W76 | 2.6 | 12.1 | **18.8** | 31.7 | 53.5 | 3.65% | > 4% |
| R76 | 3.3 | 13.2 | **19.5** | 34.3 | 59.3 | 3.30% | > 4% |
| W78 | 2.0 | 9.2 | **15.0** | 23.6 | 43.8 | > 4% | > 4% |

Every gate keeps its size (1.0-3.3% at r 0). Apart from W41, no single gate rules out any r up to
4% alone.

**W41 is a special case of the yardstick.** Its dose is a sparse binary event (2.3% of rows) with
no persistence (acf about 0), so a given partial R^2 is a very large per-event effect: the median
planted effect is 3.5 / 5.0 / 7.0 points of six-month relative return per event month at r 0.25 /
0.5 / 1% (residual SD 10.5 points), seen in 171 event months; the mean t at r 1% is -9.6. The PS
cell is right about W41's power for such an effect, but a "common r" across a sparse event dose
and slow continuous doses equates effects of very different economic size.

**Equity set (tally-2's eight plus three):**

| Reading | F at r 0.5% | **1%** | r90 | **r95** |
|---|---:|---:|---:|---:|
| **main, as carded** (F8 x W41 x W41n x W50, independent) | 0.000 | **0.0000** | 0.14% | **0.18%** |
| main on tally-2's calibrated curve (post hoc) | 0.000 | 0.0000 | 0.14% | 0.19% |
| E-S1 / E-S2 bounds (W38-W39-W41n-W41 and W50-W57 bounded) | 0.000 | 0.0000 | 0.17-0.18% | 0.21-0.22% |
| tally-2's eight alone (reference) | 0.140 | 0.026 | 0.61% | 0.81% |
| **post hoc, without W41** (F8 x W41n x W50) | 0.083 | **0.0095** | 0.46% | **0.62%** |
| post hoc, without W41, calibrated | 0.099 | 0.014 | 0.50% | 0.66% |
| post hoc, without W41, E-S2 bounds | 0.218 | 0.062 | 0.81% | 1.10% |

S4 (new gates' draws resampled, F8 fixed): main r95 5-95% 0.18-0.19%.

**Bond set (six gates, one joint draw):**

| Reading | r 0 | 0.5% | **1%** | 2% | r90 | **r95** |
|---|---:|---:|---:|---:|---:|---:|
| **J2 joint, P(all six fail), counted (main)** | 0.882 | 0.404 | **0.177** | 0.022 | **1.34%** | **1.66%** |
| J2, independent product of the same marginals | 0.886 | 0.412 | 0.188 | 0.035 | 1.41% | 1.85% |
| J joint (sensitivity, paired) | 0.881 | 0.392 | 0.183 | 0.023 | 1.30% | 1.59% |

S4 (2,000 resamples of whole joint draws): r95 5-95% 1.51-1.77%, r90 1.27-1.40%. P(at least one
of the six passes | r 0) 11.8%. The gates' t's across joint draws correlate from -0.36 (W63-W76,
W66-R76, W70-W76) to +0.33 (R76-W78), +0.26 (W63-W66), +0.24 (W76-R76); W66-W70 (the same dose
on two outcomes) only -0.05. With several negative pairs, the joint run of six fails is slightly
*less* likely than independence says at r >= 1% (within simulation noise at r 1%: 0.177 vs
0.188; clearer at r 2%: 0.022 vs 0.035), so the joint r95 (1.66%) sits below the independent
one (1.85%).

## Reading (by the card's rules, post hoc throughout)

1. **Bond:** the run of six failed bond panels rules out a common partial R^2 of **r >= 1.66% at
   95% (r90 1.34%)**, with their dependence simulated (J2, check 3 passed; J 1.59%; MC 1.51-1.77%).
   Each bond gate is weak alone (15-38% power at r 1%), so the set says little below about 1.3%.
2. **Equity, as carded:** adding W41, W41n, W50 moves the equity r95 from tally-2's 0.81% to
   **0.18%** (bounds 0.21-0.22%), but that number is W41's: W41 alone gives 0.24%. Read in outcome
   units, W41 rules out a mid-term cabinet start moving the country's six-month relative return
   by about 3.5 points or more (r 0.25%), which says nothing about r on a slow continuous dose.
   The carded common-r yardstick is the wrong scale for a sparse event dose; the lane does not
   propose 0.18% as the equity headline.
3. **Equity, post hoc without W41:** tally-2's eight plus W41n and W50 rule out **r >= 0.62% at
   95% (r90 0.46%)**, 0.66% on tally-2's calibrated curve, **1.10% with every outside dependence
   bounded** (tally-2's 1.1-1.3% becomes 1.10%). A fair summary for the equity panels with slow
   doses: **a common r of about 0.6-0.7% or more is ruled out at 95%; about 1.1% if nothing is
   assumed about the gates outside tally-2's joint five.**
4. **Not pooled:** equity and bond outcomes stay separate (the card gives no reason for a common
   effect across asset classes).
5. **What it does not say:** nothing about any one mechanism, effects that differ across gates,
   other lags, or the panels still left out (W64, R64, W74, R53, the day / week panels). No past
   verdict changes, no mechanism is resurrected, no count or rule changes.

## Guess against result

W41 at r 1% about 40% (**wrong, far higher**: 100%, the sparse-dose scale effect, not foreseen),
W41n about 15% (**wrong, higher**: 33.6%), W50 about 15% (**wrong, higher**: 45.7%); bond gates
15-30% (**about right**: 15-38%). Equity main r95 0.70-0.75% (**wrong, far lower**: 0.18%, by
W41; without W41 0.62%, close). Bond joint r95 1.5-2.5% (**right**: 1.66%); "W66 / W70 strongly
co-moving" (**wrong**: t correlation -0.05 despite the shared dose). Check E all below 0.2
(**right**). Some bond gate failing reproduction 3 (**wrong**: all reproduce).

## Limits

- **Post hoc set:** every gate is a known fail; the set follows tally-1's loader list and the
  brief, not outcome, but the tally is descriptive, never a test.
- **The common-r yardstick** treats a partial R^2 as comparable across doses; W41 shows it is not
  for a sparse event dose. The "without W41" readings were chosen after the rates.
- **Rule (d) is a uniform yardstick:** W41n's bootstrap and halves conditions are left out (its
  power is an upper bound), W41's random-month and W50's own surrogate families are replaced by
  per-market IAAFT; the bond gates' S kills used `wide39.shared_phase` in their own runs, here
  `paneldksize1.shared_phase` (same construction).
- **Equity new gates are independent by assumption** (no common calendar with tally-2's joint
  five; real dose correlations of the calendar-sharing pairs 0.01-0.06); the E-S bounds cover any
  dependence within W38 / W39 / W41n / W41 and W50 / W57.
- Inherits tally-1's / tally-2's / panel-power-1's limits: PS error model (real outcome fixed,
  doses drawn), lag-0 linear plant, real controls not moved, each gate its own planted term, and
  tally-2's own failed checks inside F8 (its calibrated curve shown).
- **Added by tally-4 (post hoc, no number changed):** the joint-below-independent bond result
  (J2 1.66% against 1.85%) rests on the common-phase draw keeping cross-country spectra
  conditional on fixed outcomes: each draw gives every dose column one common phase per frequency
  while every gate's real outcome stays fixed, so the negative t correlations come from how the
  drawn doses line up against the same fixed outcomes, and a draw that also moved the outcomes,
  or kept only within-country spectra, could put the joint fail share at or above the
  independent product.

## Do not redo

Rule (d) power, PS, 1,000 draws, nested S 1,000, r 0-4% (tally-2's grid) on W41, W41n, W50; the
joint bond draw (J2 and J, 1,000 joint draws) on W63, W66, W70, W76, R76, W78; and the equity
(with tally-2's F8) and bond tallies with the readings above.

## Follow-ups (not run)

- **DEEPER:** an effect-size yardstick for event doses (per-event effect in outcome SD, or the
  information ratio of the implied position) so that W41-type gates enter a tally on a comparable
  scale; then re-read the equity tally with W41 in.
- **WIDER:** add W64, R64, W74 (W66's dose on a term-premium level; same joint bond draw) and R53;
  the day / week panels need their own fitter.
- **DEEPER (tally-2's, still open):** joint draw that passes both the correlation and the
  marginal-power checks; joint JST draw for W38 / W39 / W41n.

## Rows in `tries.md`

Two `note` rows (the runs and checks; the tallies), none counted as a try of a strategy or gate.

## Correction (tally-6, 2026-12-08; appended, nothing above edited)

This lane's code passed its predicted sign as the y flip, the reverse of the convention stated in
Method, so **all nine gates were planted and tested on the mirror side of their prediction**; the
reproduction check multiplied the same sign back in and could not see it (found by tally-5,
widened by its reviewer). Fixed in `research/lib/tally3.py` (`flip_of`) and re-run on the same
seeded draws by [`tally-6`](tally-6.md) (checks: same draws, same planted shift, exact). On the
correct side: **bond J2 r95 1.66% -> 1.73%** (r90 1.34% -> 1.37%; S4 1.51-1.77% -> 1.60-1.84%;
independent 1.85% -> 1.91%; **J 1.59% -> 1.75%, +10.1%**), so "about 1.7% (1.5-1.8%)" reads
**about 1.7% (1.6-1.8%)**; equity as carded 0.18% -> 0.19%; **without W41 0.62% -> 0.64%** (r90
0.46% -> 0.48%; calibrated 0.66% -> 0.68%; E-S2 1.10% unchanged). Per gate at r 1%: W41 100.0
(unchanged), W41n 33.6 -> 27.6, W50 45.7 -> 44.6, W63 37.9 -> 36.1, W66 25.9 -> 22.9, W70 26.3 ->
23.3, W76 18.8 -> 16.1, R76 19.5 -> 19.3, W78 15.0 -> 14.6. No headline moves by more than 10%;
no verdict or count changes. Numbers above this note are the mirror-side history.
