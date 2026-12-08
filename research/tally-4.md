# tally-4: on an information-ratio yardstick, W41 re-enters the equity tally without carrying it; the eleven failed equity panels jointly rule out a common annual IR of about 0.26 or more at 95% (0.29 without W41, 0.33-0.36 with dependence bounded); bond 0.39

DEEPER / meta lane `tally-4`, 2026-12-07 (UTC; descriptive, **post hoc by construction**; desktop
cache). Branch `tally-4` (from `main` ab4d90e), PR #383. tally-3's (#380) DEEPER follow-up.
Research only: no strategy, no new gate, **nothing re-scored, no verdict or count change, no
mechanism resurrected, nothing adopted**. No download (0 bytes; no Yahoo request); **no
re-simulation**: every number comes from cached draws of tally-1, panel-power-1, tally-2 and
tally-3.

- Card [`cards/tally-4.md`](cards/tally-4.md), pushed before any number (43eb93a).
- Code `research/lib/tally4.py` and offline tests `tests/test_tally4.py` (8), pushed before the
  first run (0f285c2).
- Tables: [`results/tally-4.md`](results/tally-4.md), every number in `results/tally-4.json`.
  One process, 2 BLAS threads, about 100 s (cached draws a few MB).
- Also in this lane: tally-3's report bug fixed (5034c8d) and one Limits sentence added to
  [`tally-3.md`](tally-3.md) (5907725), both below.

## Lead's calls (Desktop lead 2026-12-07, after review; reversible by the owner)

- **Cite both yardsticks.** For panel sets that mix event and continuous doses the **common-IR
  reading is the headline**: equity: a common IR of **about 0.26 or more is ruled out at 95%,
  0.33-0.36 with the outside dependence bounded**; bond: **about 0.39 or more**. The common-r
  readings stay beside them for comparability with tally-2 / tally-3: tally-2's eight 0.81%;
  tally-3 equity 0.18% as carded (W41-driven, not read as a common-r bound), about 0.6-0.7%
  without W41 (post hoc), 1.1% with dependence bounded; bond about 1.7% (J2 1.66%).
- **Caveat until the DK-lag robustness follow-up (DEEPER below) is done:** a finite-lag DK can
  overstate slow-dose gates' IR at a given r (second Limits item).
- Counts unchanged by this lane: main after #381 has 134 mechanisms, 94 gates, bar
  0.10 / 134 = 0.00075.

## Question

On a yardstick that puts a sparse 0/1 event dose and a slow continuous dose on one footing, which
common effect do the eleven failed equity panel gates (tally-2's eight plus W41, W41n, W50)
jointly rule out at 95% with W41 back in, and does W41 still carry the reading?

## The yardstick (the card's)

**Annual information ratio of the gate's implied position:** IR_g(r) = delta_g(r) / sqrt(Y_g),
with delta_g(r) the mean planted shift of the gate's DK t on its predicted side (paired within a
draw: t(0) - t(r)) and Y_g the gate's distinct DK periods over periods per year. The DK t is the
mean of the period sums of the dose-weighted position over their long-run standard error, so t /
sqrt(years) is that position's annual Sharpe ratio, with outcome overlap and cross-market
correlation handled by the gate's own DK lags.

**Why this one** (card): unit-free (no "one event = one dose SD" equation, which effect per unit
of dose would need), and it counts how much independent information a row carries (dose
persistence x outcome overlap), the part a common partial R^2 hides; and it is the quantity this
project cares about. A common IR says every mechanism, traded as its gate's position, earns the
same gross annual Sharpe; gates with longer samples get more power at a given IR, by design.

**Why W41 broke the r yardstick, in these terms:** W41's planted t shift at r 1% is 9.58 on 47
years (IR 1.40), against 1.5-3.4 for every other gate (IR 0.26-0.51). Its 9,300 rows of a dose
with no persistence count almost fully; the slow doses on overlapping outcomes count far less. At
a common r, W41's implied position has a Sharpe ratio about 2.7 to 5.5 times the others'.

## Check R (before any IR number was read)

The same loaded draws, read on the r yardstick by this lane's code, reproduce tally-2's F5 exactly
(gap 0) and its J main r95 0.81%, tally-3's equity main 0.18%, without-W41 0.62% and bond J2
1.66%. **Passes.**

## Result

**The map (r to IR), per gate** (delta lies exactly on the sqrt(r / (1 - r)) line for every
gate, gap 4e-16: at k = 0 the planted dose is the regressor, so the residual and the DK SE do not
move with beta and t is linear in it; mean t at r 0 between -0.11 and +0.05):

| Gate | Y (years) | IR at r 0.5% | **IR at r 1%** | IR at r 4% | r at IR 0.2 | r at IR 0.3 | single-gate IR95 |
|---|---:|---:|---:|---:|---:|---:|---:|
| W53 | 46.8 | 0.306 | **0.433** | 0.880 | 0.21% | 0.48% | not reached |
| W54 | 46.8 | 0.292 | **0.414** | 0.840 | 0.24% | 0.53% | not reached |
| W55 | 46.8 | 0.281 | **0.398** | 0.809 | 0.25% | 0.57% | not reached |
| W56 | 37.8 | 0.357 | **0.506** | 1.027 | 0.16% | 0.35% | not reached |
| W59 | 45.2 | 0.359 | **0.509** | 1.033 | 0.16% | 0.35% | 0.872 |
| W38 | 30.0 | 0.237 | **0.336** | 0.683 | 0.36% | 0.80% | not reached |
| W39 | 88.0 | 0.184 | **0.261** | 0.530 | 0.59% | 1.31% | 0.483 |
| W57 | 47.0 | 0.239 | **0.339** | 0.689 | 0.35% | 0.78% | not reached |
| **W41** | 47.0 | 0.985 | **1.397** | 2.837 | 0.02% | 0.05% | 0.671 |
| W41n | 28.0 | 0.255 | **0.362** | 0.735 | 0.31% | 0.69% | not reached |
| W50 | 28.0 | 0.353 | **0.500** | 1.016 | 0.16% | 0.36% | not reached |
| W63 | 33.6 | 0.265 | **0.376** | 0.764 | 0.28% | 0.64% | not reached |
| W66 | 33.6 | 0.216 | **0.306** | 0.621 | 0.43% | 0.96% | not reached |
| W70 | 33.6 | 0.217 | **0.308** | 0.625 | 0.43% | 0.95% | not reached |
| W76 | 33.7 | 0.181 | **0.256** | 0.521 | 0.61% | 1.36% | not reached |
| R76 | 33.7 | 0.193 | **0.274** | 0.557 | 0.53% | 1.19% | not reached |
| W78 | 28.7 | 0.199 | **0.282** | 0.573 | 0.51% | 1.13% | not reached |

"Not reached" = 95% power not reached within the simulated grid (r <= 4%; above it a gate's pass
rate is held at its 4% value). On IR, the strongest single gate is W39 (88 JST years; IR95
0.48), then W41 (0.67), then W59 (0.87).

**Equity set (eleven gates; tally-2's J joint five, the other six independent):**

| Reading | F at IR 0.1 | 0.2 | 0.3 | IR90 | **IR95** |
|---|---:|---:|---:|---:|---:|
| **main: eleven gates, W41 in** | 0.361 | 0.131 | 0.022 | 0.220 | **0.262** |
| main on tally-2's calibrated five (post hoc) | 0.375 | 0.139 | 0.024 | 0.224 | 0.266 |
| E-S1 bounds | 0.530 | 0.285 | 0.081 | 0.287 | 0.326 |
| E-S2 bounds | 0.580 | 0.348 | 0.127 | 0.317 | 0.355 |
| without W41 | 0.429 | 0.187 | 0.038 | 0.249 | 0.288 |
| without W41, E-S2 bounds | 0.594 | 0.348 | 0.127 | 0.317 | 0.355 |
| W41 alone | 0.841 | 0.703 | 0.564 | 0.635 | 0.671 |
| tally-2's eight alone | 0.504 | 0.250 | 0.064 | 0.274 | 0.313 |

**Leave one out** (main IR95 0.262; card rule: removal raising it by > 25% names the gate as
carrying it): W39 0.315 (+20%), **W41 0.288 (+10%)**, W57 +7%, W59 / W41n +4%, W38 / W50 +3%, the
other four quarterly gates +1-2%. **No single gate carries the reading.** S4 (2,000 resamples):
IR95 5-95% 0.257-0.266.

**Translation of the main IR95 (0.262) into each gate's r:** W41 0.04%; W56 / W59 0.27%, W50
0.28%; W53-W55 0.37-0.44%; W41n 0.53%; W38 / W57 0.60-0.61%; W39 1.01%. For W41 that is a
planted effect of about **1.3 points of six-month relative return per event month (0.13 outcome
residual SD)**; the same translation gives 3.50 points at r 0.25%, matching tally-3's 3.5.

**Bond set (secondary; J2 joint draws, six gates):** IR95 **0.393** (IR90 0.350; independent
product 0.419; S4 0.379-0.405); leave one out +5% (W78) to +14% (W76), no gate carries it. The
bond IR95 sits below every bond gate's grid top (0.52-0.76), so no gate's capped rate enters.
Joint below independent here too, by the same mechanism as tally-3's (see its added Limits line).

## Reading (by the card's rules, post hoc throughout)

1. **The IR yardstick puts W41 on the same footing as the slow doses.** On it W41 is the
   second-strongest single equity gate (after W39), and removing it raises the equity IR95 by 10%,
   under the 25% line: **by the card's rule, event doses can enter tallies on this yardstick.**
2. **Equity:** the eleven failed equity panels jointly rule out a common annual IR of the gates'
   implied positions of **about 0.26 or more at 95%** (IR90 0.22; calibrated 0.27; S4
   0.257-0.266), **0.33-0.36 with the outside dependence bounded** (E-S1 / E-S2), 0.29 without
   W41. In tally-3's units the common IR of 0.26 is a different r for each gate: from 0.04% (W41)
   through 0.27-0.44% (the quarterly five, W50) to 1.0% (W39).
3. **Bond (secondary):** the six bond panels rule out a common IR of about **0.39 or more at 95%**
   (0.42 if treated as independent). Equity and bond are not pooled (card).
4. **What it does not say:** nothing about any one mechanism, effects that differ across gates,
   other lags, net-of-cost trading (IR is gross, in sample), or the panels left out. A common IR
   gives long-sample gates more weight by construction (W39's 88 years make it the largest single
   contributor). No past verdict changes, no mechanism is resurrected, no count or rule changes;
   whether tallies switch yardstick is the lead's call.

## Guess against result

IR at r 1%: W41 about 1.4 (**right**, 1.40); the annual gates about 0.3-0.5 (**right**,
0.26-0.50; W39 at the low edge); the quarterly five 0.3-0.4 (**wrong, higher**: 0.40-0.51); bond
0.2-0.3 (**about right**, 0.26-0.38). Equity main IR95 0.15-0.25 (**wrong, slightly higher**:
0.262). W41 strongest single gate but not carrying it (**half right**: not carrying it, +10%; but
W39, not W41, is the strongest on IR). Without W41 within 15% of the all-in figure (**right**,
+10%). Bond IR95 0.3-0.4 (**right**, 0.393).

## Limits

- **Post hoc yardstick and set:** the yardstick was chosen after tally-3 showed W41 carrying the
  r reading; every gate is a known fail. Descriptive, never a test.
- **IR is the in-sample gross Sharpe of the control-residual dose position under the PS error
  model** (real outcome fixed, doses drawn, lag-0 linear plant), measured through the DK t with
  each gate's own Bartlett lags; a finite-lag DK long-run variance can understate it for slow
  doses on overlapping outcomes, which would overstate those gates' IR at a given r (and so make
  their contribution to the tally look weaker than it is: a true common IR would sit at a larger
  r for them, where they pass more often, so the IR95 readings would be conservative; sign
  corrected in review).
- **Y counts distinct DK periods** (W38: 30 distinct years over a 44-year span; W39 88 over 96;
  W41n 28 over 38); the span would lower those gates' IR at a given r by up to about 17%.
- **Grid top:** above r 4% a gate's pass rate is held at its 4% value; both IR95 readings lie
  below every entered gate's grid top, so this does not touch them.
- **Interpolation across grids:** for joint draws a gate's pass between grid points is the mixed
  boolean (exactly the marginal interpolation for one gate); P(all fail) between grid points is
  then an approximation of the joint, as tally-1 / tally-2's sqrt(r) interpolation is.
- Inherits tally-1's / tally-2's / tally-3's limits (rule (d) as a uniform yardstick, equity new
  gates independent by assumption, tally-2's failed checks inside F5, the bond draw's conditioning
  on fixed outcomes).

## tally-3 housekeeping (this lane)

- **Report bug fixed:** `tally3_report.report` overwrote `js["bond"]` (the bond gate list) with
  the bond readings. Readings now go to `js["bond_readings"]`; `results/tally-3.json` regenerated:
  all 331 numeric and text leaves of the old file equal the new file's (readings compared under
  the new key), the gate list is back, the markdown table body is unchanged (only the timestamp
  line differed; kept as committed).
- **tally-3's Limits:** one sentence added, labelled "added by tally-4" and post hoc, on the
  joint-below-independent bond result resting on the common-phase draw's conditioning on fixed
  outcomes. No number changed.

## Do not redo

The IR map and the IR tallies above (equity eleven with sensitivities, leave one out and S4; bond
six J2) from the cached draws.

## Follow-ups (not run)

- **DEEPER:** an IR map robust to the DK lag choice (delta with a longer Bartlett window, or the
  position's own non-overlapping annual returns) for the slow-dose gates, to bound the second
  Limits item.
- **WIDER:** tally-3's still-open additions (W64, R64, W74 on the joint bond draw; R53) enter
  directly on the IR yardstick; the day / week panels need their own fitter.
- **Lead's decision:** whether tally headlines switch from common r to common IR (this lane's
  equity 0.26, bond 0.39), or cite both. Done: see "Lead's calls" above.

## Rows in `tries.md`

Two `note` rows (the map and checks; the tallies), none counted as a try of a strategy or gate.

## Correction (tally-6, 2026-12-08; appended, nothing above edited)

tally-3's cached draws used here were planted and tested on the mirror side of each of its nine
gates' prediction (tally-3's y flip was reversed). [`tally-6`](tally-6.md) re-ran them on the
same seeded draws on the correct side; the r-to-IR map is unchanged (planted shift identical per
draw), only pass rates move. On the correct side: **equity main IR95 0.262 -> 0.265** (IR90 0.220
-> 0.224; S4 0.260-0.270); E-S1 / E-S2 0.326 / 0.355 unchanged; without W41 0.288 -> 0.291;
**bond J2 IR95 0.393 -> 0.401** (IR90 0.350 -> 0.352; independent 0.419 -> 0.429; S4
0.384-0.421); W41 single-gate IR95 0.671 -> 0.670. Leave one out: largest W39 +21% (equity), W76
+15% (bond); no gate carries either. No headline moves by more than 10%; numbers above this note
are the mirror-side history.
