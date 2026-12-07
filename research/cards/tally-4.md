# Card tally-4: one yardstick for sparse event doses and slow continuous doses (annual information ratio of the gate's implied position); re-read tally-3's equity tally with W41 back in

Lane `tally-4` (2026-12-07, UTC; DEEPER / meta lane, descriptive; tally-3's (#380) DEEPER
follow-up). **Card written and pushed before any number of this lane is computed.** No
strategy, no new gate, **nothing re-scored, no verdict or count change, no mechanism
resurrected, nothing adopted.** **Post hoc by construction:** every gate in the tally is a known
fail, and the yardstick is chosen after tally-3 showed that the common partial R^2 yardstick lets
W41 carry the equity reading. The tally stays a descriptive reading of a run of known fails.

Known before the card (from the records, no new number): tally-3's tables (equity as carded
0.18%, carried by W41 alone, single-gate r95 0.24%, mean t at r 1% -9.6 on 9,300 rows; post hoc
without W41 0.62%, calibrated 0.66%, bounds 1.10%; bond J2 joint r95 1.66%), tally-2's (eight
gates, J main 0.81%, calibrated 0.89%), and the lead's call that event doses stay out of common-r
tallies until a yardstick exists.

## Question

On a yardstick that puts a sparse 0/1 event dose and a slow continuous dose on one footing, which
common effect do the eleven failed equity panel gates (tally-2's eight plus W41, W41n, W50) jointly
rule out at 95%, with W41 back in, and does W41 still carry the reading?

## The yardstick: annual information ratio (IR) of the gate's implied position

**Definition.** For gate g and planted partial R^2 r:

- delta_g(r) = mean over the gate's cached draws of t_g(0) - t_g(r), the planted shift of the
  gate's DK t on its predicted side, paired within a draw (same drawn dose, same real outcome), so
  the real outcome's chance correlation with the drawn dose cancels. (The fitter's predicted side
  is negative; delta is positive.)
- Y_g = the number of distinct DK periods in the gate's k = 0 sample divided by periods per year
  (12 for W41 and the bond gates; 4 for W53, W54, W55, W56, W59; 1 for W38, W39, W41n, W50, W57).
- **IR_g(r) = delta_g(r) / sqrt(Y_g)**, in Sharpe units per year.

**Why this one (and not effect per unit of dose).** The DK t is the mean of the period sums of the
position (dose net of controls) times the outcome, over their long-run standard error with the
gate's own lags, so t / sqrt(years) is the annual Sharpe ratio of the dose-weighted position the
gate implies, with outcome overlap and cross-market correlation already handled by the gate's own
DK lags. Three reasons:

1. It is unit-free and needs no "unit" of dose. Effect per unit of dose in outcome SD needs one:
   a 0/1 dose has the event, a continuous dose only its SD, so "one event = one dose SD" would be
   an arbitrary equation of its own.
2. It counts what partial R^2 per row hides: how much independent information a row carries. A
   dose with no persistence (W41, acf about 0) gives about one independent observation per row
   even on overlapping six-month outcomes (its mean t at r 1%, -9.6, is sqrt(9,300 x 0.01)); a
   persistent dose on overlapping 12-month outcomes (the bond gates, DK 18) gives far fewer. A
   common r equates effects of very different size per year of data; a common IR does not.
3. It is the quantity this project cares about: the Sharpe ratio a mechanism would earn as a
   position. A common-IR alternative says every mechanism, traded as its gate's dose-weighted
   position, earns the same gross annual Sharpe.

Rejected alternative, stated: effect per event in outcome SD (reason 1). It is still reported for
W41 as a translation of the equity IR95 (points of six-month relative return per event month).

**What a common IR does not equalise.** Gates with longer samples have more power at a given IR
by design (the yardstick is per year, not per gate). The IR is gross, in sample, of the gate's
control-residual position, under the PS error model (real outcome fixed, doses drawn, lag-0
linear plant): a scale, not a trading result.

## Mapping each gate's r to IR (fixed now)

Per gate (the eleven equity and six bond gates): rows, Y_g, mean t at r 0 (reported, should be
near 0), delta_g on its r grid, kappa_g = least-squares slope of delta_g(r) on sqrt(r / (1 - r))
through the origin over the grid points r > 0, the largest relative gap of delta_g(r) from that
line (named if above 15%; the grid itself, not kappa, is used below), IR at r 0.25 / 0.5 / 1 /
2 / 4%, the r that gives IR 0.1 / 0.2 / 0.3 / 0.5, and the single-gate IR50 / IR95.

**Interpolation.** r_g(IR) inverts delta_g on the gate's own r grid (delta_g(0) = 0), linear in
sqrt(r) between grid points; if delta_g is not increasing on the grid the inversion uses its
running maximum (named). The pass rate at r_g(IR) is linear in sqrt(r) between the two bracketing
grid points (the tallies' rule). **Beyond the top of a gate's grid (4%)** its pass rate is held at
its 4% value (F is never lowered beyond what was simulated) and the IR at which that starts is
reported. **Joint draws** (tally-2's five, J; the bond six, J2): per draw, each gate's pass at
r_g(IR) is the same weighted mix of its two bracketing booleans, and P(all fail) is the mean over
draws of the product of (1 - mixed pass); for one gate this equals the marginal interpolation.
IR grid 0 to 3 by 0.001; **IR90 / IR95** = smallest IR with F < 0.10 / 0.05.

## Draws used (no re-simulation)

All cached, nothing re-run: tally-3's W41, W41n, W50 (PS, 1,000 each) and bond J2 / J joint draws
(1,000); tally-2's J joint draws of W53, W54, W55, W56, W59 (1,000; its headline variant); tally-1's
W38, W57 and panel-power-1's W39 PS draws (as tally-2 used them; grid 0 / 0.25 / 0.5 / 1 / 2 / 4%).
Rule (d) per gate as stored (`tally2.rule_d`, each gate's own rank need). Designs are loaded only
to count Y_g and rows. **Why no re-simulation:** every draw stores the planted t at each grid r,
which is all the IR map needs; the pass booleans per draw are unchanged by a change of yardstick.

## Readings (fixed now)

- **Check R (before any IR number is read):** the same loaded draws, read on the r yardstick by
  this lane's code, reproduce tally-3's equity main r95 (0.18%), without-W41 r95 (0.62%) and bond
  J2 r95 (1.66%) within 0.01 percentage points, and tally-2's J main 0.81%. A failure stops the
  lane before any IR tally (reported).
- **Equity, main (the headline on the new yardstick, W41 back in):** F_eq(IR) = F5_J(IR) x
  prod over W38, W39, W57, W41, W41n, W50 of (1 - p_g(r_g(IR))), F5_J the joint five's all-fail
  share on IR; the structure of tally-3's main (tally-2's J main and independent outside and new
  gates; check E passed). IR90 / IR95.
- **Sensitivities:** E-S1 / E-S2 (tally-3's Frechet bounds: W38 / W39 / W41n / W41 by their min,
  W50 with W57; E-S2 also W57 with the five); calibrated (tally-2's post hoc calibration: tally-1's
  marginals of the five, mapped by the same r_g(IR), times the simulated joint / independent
  ratio); S4: 2,000 resamples of the draws (each independent gate's own draws, the five and the
  bond six as whole joint draws), 5 / 50 / 95% of IR95.
- **Leave one out (decides how W41 is read):** IR95 with each of the eleven dropped in turn.
  **Rule, fixed now:** a gate whose removal raises the main IR95 by more than 25% (relative) is
  named as carrying the reading.
  - If W41 does **not** carry it: the eleven-gate IR95 is the equity reading on the IR yardstick,
    W41 in, and the record says event doses can enter tallies on this yardstick.
  - If W41 **still** carries it: the record says the IR yardstick does not neutralise W41 and why
    (its sample, read per year), cites the eleven-gate and without-W41 IR95 side by side, and the
    lead decides. Either way "without W41" is reported.
- **Translation:** the equity IR95 back into each gate's r (table) and, for W41, into the planted
  effect per event month (points of six-month relative return and outcome residual SD), from the
  cached planted betas.
- **Bond (secondary, the same yardstick):** the J2 joint all-fail share on IR, the independent
  product of the same marginals, IR90 / IR95, leave one out. **Equity and bond are not pooled**
  (tally-3's reason).

## What it would imply, and what not

The IR95 says which common annual Sharpe of the gates' implied positions the run of fails rules
out at 95% under the stated dependence. It says nothing about any one mechanism, effects that
differ across gates, other lags, net-of-cost trading, or the panels left out (W64, R64, W74, R53,
the day / week panels). **No past verdict changes, no mechanism is resurrected, no count or rule
changes; nothing is adopted.** Whether tallies switch yardstick is the lead's call.

## Also in this lane (housekeeping on tally-3, no new number)

- **Report bug:** `tally3_report.report` overwrites `js["bond"]` (the bond gate list) with the
  bond readings, so `results/tally-3.json` loses the list. Fix: readings go to
  `js["bond_readings"]`, the list stays in `js["bond"]`. Regenerate the JSON and verify every
  number is unchanged (all leaves of the old file equal the new file's, readings compared under
  the new key; the markdown table body unchanged).
- **tally-3's Limits:** one sentence appended, labelled "added by tally-4" and post hoc: the
  joint-below-independent bond result rests on the common-phase draw keeping cross-country spectra
  conditional on fixed outcomes.

## Guess (before any number)

IR_g at r 1%: W41 about 1.4 (t 9.6 over about 43 years); the annual JST / July-June gates
(W38, W39, W41n, W50, W57) about 0.3-0.5; the quarterly five about 0.3-0.4; the bond gates about
0.2-0.3 (slow doses, DK 18). Equity main IR95 about 0.15-0.25 with W41 in, and W41 **still the
strongest single gate but not carrying the reading** (leave-one-out < 25%); without W41 within 15%
of the all-in figure. Bond IR95 about 0.3-0.4.

## Size and data

No download (0 bytes); no request to any Yahoo Finance host (cached files read as they are, if a
loader touches them). CPU only, one process (2 BLAS threads), < 3 GB RSS. Code
`research/lib/tally4.py` (pure pieces tested offline in `tests/test_tally4.py`, pushed before the
first run). Record `research/tally-4.md`; results `research/results/tally-4.md` and `.json`.
Tries: `note` rows only (no strategy or gate try).
