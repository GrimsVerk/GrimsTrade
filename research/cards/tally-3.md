# Card tally-3: extend the failed-panel-gate evidence tally to W41, W41n, W50 and the bond panels (W63, W66, W70, W76, R76, W78)

Lane `tally-3` (2026-12-07, UTC; WIDER / meta lane, descriptive; tally-1's (#362) and tally-2's
(#372) WIDER follow-up). **Card written and pushed before any number of this lane is computed.**
No strategy, no new gate, **nothing re-scored, no verdict or count change, no mechanism
resurrected, nothing adopted.** **Post hoc by construction:** every gate entering here is known to
have failed, and the set is chosen by "failed panel gate with a one-period-return-type outcome
that loads into the PS fitter", not by any pre-registered plan; the tally is a descriptive
reading of a run of known fails, never a test of any mechanism.

Known before the card: tally-1's and tally-2's records and tables (headline: the eight failed
panel gates rule out a common partial R^2 of about 0.8-0.9% at 95%, 1.1-1.3% with nothing
assumed about W38 / W39 / W57), panel-power-1's method, and each gate's stored numbers (all fail:
W41 t -1.74 on the wrong side; W41n t -1.27; W50 t +0.39; W63 t -0.70, W66 t -1.59, W70 t -2.49
and W78 t -0.35, all on the wrong side; W76 t +2.67 killed by the S line 2.99 alone; R76 t
+1.25).

## Question

With power per gate of about 0.2-0.5 at r = 1%, each added fail tightens the tally. Under a
common-effect alternative (every gate's dose moves its outcome with the same partial R^2 r on its
predicted side), which r do the failed gates jointly rule out when W41, W41n, W50 join the equity
set and the bond panels are tallied as their own set?

## Which gates enter

- **Equity set (new):** W41 (monthly binary cabinet-start dose, 18 markets, six-month relative
  USD outcome, DK 6), W41n (annual cabinet-start dose on the JST panel, DK 2), W50 (annual patent
  growth dose, 20 markets, July-June relative USD outcome, DK 1). They join tally-2's eight (W38,
  W39, W53-W57, W59), whose all-fail curve is reused as stored (not re-run).
- **Bond set:** W63 and W66 (10-year bond excess relative to the other six of seven countries,
  months m+3..m+14, DK 18), W70 (duration-neutral 5y-10y curve trade, same seven countries, W66's
  dose), W76 (curve trade on the four zero-curve countries, curve-carry dose), R76 (the same on the
  four par countries) and W78 (bond excess relative to the other three of the four zero-curve
  countries, real-time term-premium dose). **W63 is put in the bond set**, not the equity set:
  its outcome is the same 10-year bond excess as W66 (the brief listed it with the equity gates).
- **Not entered (stated, not chosen by outcome):** the other failed panel gates without an
  adapter here (W64, R64, W74, R53) and the day / week panels (W18, W22, W23, W25, W28, W40), as
  tally-1 listed; the passes W73 / R73 are outside the run of fails. A follow-up can add them.

## Adapter per gate, and the reproduction check (before any power number)

Each gate's own module builds its rows and dose exactly as its gate run did (copied from the
gate's `main` up to the rows, or `panelsnull2.load_gate` for W41 / W41n / W50 / W63). The design
matrix is captured from the gate's own fit at k = 0 (`paneltdrop1.capture_design` on
`gatepower.dk_fit`: x, y, the DK period and the lag count), and turned into a
`gatenull5.Panel` (market, dose period of each row, outcome, the captured control columns, DK
lags, the dose grid's mask), the object `panelpower1.batch_stats` fits. Row-to-dose-period map:
W41, W50 and the bond gates (market, month or year of the row); W41n (market, t1 - 1).

**Predicted side.** The fitter tests the negative side. For gates predicted positive (W41, W50,
W63, W66, W70, W76, R76, W78) the outcome is negated (y -> -y): every t flips sign, the abs-t S
line, the ranks and the planted partial R^2 are unchanged, so rule (d) is the same test.

**Reproduction (pass / fail per gate, all before any power number):**
1. The dose column of the adapter equals the captured design's dose column exactly.
2. The adapter's t at k = 0 equals the gate's own fit t within 1e-8 and the stored record t
   within its printed rounding (+-0.005 for a two-decimal record); rows equal the record.
3. At every one of the gate's own shifted calendars, the adapter's t equals the gate's own fit
   at that shift within 1e-8 (so the shift semantics, rows kept and DK lags match).

**A gate failing any of 1-3 is dropped with the reason in the record** and the tallies run
without it. A gate whose cached inputs cannot be rebuilt offline (no download is made) is dropped
the same way.

## Error model and rule (as tally-1 / tally-2)

- **PS cell** (`panelpower1.batch_stats`, unchanged): the real outcome is the noise; the planted
  dose is a shared-phase surrogate of the gate's own dose (`paneldksize1.shared_phase`, demeaned
  by period where the gate's dose is: W50 and every bond gate; not W41 / W41n); y' = y + beta D at
  lag 0 with partial R^2 r against the outcome net of the k = 0 controls and dummies.
- **Rule (d), the uniform yardstick:** b on the predicted side, abs DK t >= 2, shifted rank <=
  the gate's own need (W41 and the bond gates 2 of 41; W41n 2 of 21; W50 1 of 13), IAAFT rank <= 2
  of 41 (`paneldksize1.surrogate_rows`, per market), abs t above the nested S 95% abs t (1,000
  draws). The gates' own extra conditions (W41n's bootstrap p and halves) are left out, and
  their own surrogate families (W41's random months, W50's `patentgate1` surrogates) are replaced
  by the uniform IAAFT: rule (d) power is an upper bound for W41n, so F leans low there.
- **Grid and draws:** r in {0, 0.25, 0.5, 0.75, 1, 1.25, 1.5, 2, 3, 4}% (tally-2's grid), 1,000
  draws per equity gate, 1,000 joint draws for the bond set, nested S 1,000, IAAFT 40 x 30 rounds.
  Seeds: SEED 3623; equity gate i outer [3623, i, 1], IAAFT [3623, i, batch, 1], nested S
  [3623, i, batch, 2]; bond joint dose stream [3623, 50, batch]. Batches of 25, checkpointed to
  the local cache `tally-3/`. If a 5-draw timing (no rates) projects more than 45 minutes for a
  gate on its process, that gate runs 500 draws (stated).

## Dependence between gates

- **Bond set: one joint draw** (tally-2's J2 machinery, `tally2.joint_phase` / `fill_stack`):
  the distinct bond doses (W63's; W66's, used by both W66 and W70; W76's carry; R76's carry;
  W78's term premium) are stacked on one monthly calendar, each country column of each dose
  getting **one random phase per frequency common to all columns**, then split back, rank-remapped
  per market and demeaned by period as `shared_phase`. W66 and W70 receive the identical drawn
  dose (they share the real dose). Undefined cells are filled, for the phase draw only, with the
  best linear prediction from the other doses of the same country (J2, tally-2's check-3 fix,
  adopted here as main up front); the zero-filled J runs on the same phase stream (paired) as a
  sensitivity. Each gate keeps its own outcome, planted term y'_i = y_i + beta_i D_i and own
  rule (d). Both sources of cross-gate dependence (shared outcome panels: W63 / W66, W70 / W76;
  correlated doses: W66 = W70, carry vs term premium) are inside each draw.
- **Equity set: new gates independent, stated.** W41 (monthly, six-month outcome), W41n (JST
  annual) and W50 (July-June annual) share no dose calendar with each other or with tally-2's
  quarterly five; a joint draw needs a common calendar and is not built here. They enter tally-2's
  F8 as independent factors. Pre-stated check E: the real pooled dose correlation on common cells
  for the pairs that do share a calendar and markets (W41n with W38 and with W39 on JST years; W50
  with W57 on July-June years). **If any |rho| >= 0.20, that pair enters the main reading by its
  Frechet bound (min of the fail probabilities) instead of the product**, stated.
- **Bounds (sensitivities):** E-S1: W41n bounded with W38 / W39, W50 with W57, and W41 with W41n
  (same cabinet events), each by min of fail probabilities, on tally-2's main curve; E-S2: the same
  bounds on tally-2's S2 curve (W38 / W39 / W57 bounded too).
- **Equity and bond are not pooled.** A common partial R^2 across a one-year equity-index
  outcome and a bond / curve outcome has no shared mechanism or unit argument behind it (different
  asset classes, horizons and doses); the card gives no reason for a common effect, so no pooled
  number is computed.

## Checks (before any rate is read)

1. Offline tests: the adapter's Panel reproduces a toy gate fit; the outcome flip negates t and
   leaves abs t and ranks' predicted-side meaning unchanged; the bond joint draw with one dose
   equals `shared_phase` (tally-2's test reused); a dose used by two gates gets identical draws.
2. Reproduction 1-3 above, every gate (results file `results/tally-3-check.md`).
3. Bond dependence kept: mean over the first 200 joint draws of the pairwise pooled dose
   correlation (`tally2.pair_corr`) against the real one, every pair of distinct doses with >= 200
   common cells within 0.10 (J2 and J reported).
4. **Size at r = 0:** each gate's rule (d) rate <= 6% (reported; a larger rate is named, the gate
   kept); P(at least one bond gate passes | r 0) reported.
5. Check E (real dose correlations of the equity pairs) reported before any rate.

## Outputs and readings (fixed now)

- **Per panel (descriptive):** rule (d) power at r 0 / 0.5 / 1 / 2 / 4%; r50 (r at 50% power)
  and **per-panel r95** = smallest r with 1 - p(r) < 0.05 (">4%" if not reached: a single gate
  rarely rules anything out alone); mean t at r 1%.
- **Equity, main:** F_eq(r) = F8(r) x prod over the entered new gates of (1 - p_i(r)), with F8
  tally-2's J main curve (its headline reading, `results/tally-2.json`), linear in sqrt(r) on
  tally-2's fine grid 0..4% by 0.01%. **r90 / r95** = smallest r with F < 0.10 / 0.05. Also on
  tally-2's post hoc calibrated main curve (its ~0.9% reading) and E-S1 / E-S2.
- **Bond, main:** F_bond(r) = share of the joint draws in which every entered bond gate fails
  rule (d) (J2), linear in sqrt(r); **r90 / r95**. Also: the independent product of the same
  draws' marginals (what independence would claim), the J variant, the correlation of the gates'
  t across draws at r 0 and 1%, and S4: 2,000 bootstrap resamples of whole joint draws, 5 / 50 /
  95% of r90 / r95 (equity: each new gate's draws resampled, F8 held fixed).
- Interpolation as tally-1 / tally-2 (linear in sqrt(r) between grid points).

## What it would imply, and what not

The equity r95 says which common effect the run of eleven equity panel fails rules out at 95%
under the stated dependence; the bond r95 the same for the six bond panels with their dependence
simulated. Neither says anything about any one mechanism, effects that differ across gates, other
lags, or the panels left out. **No past verdict changes, no mechanism is resurrected, no count or
rule changes; nothing is adopted.** Labelled post hoc throughout.

## Guess (before any number)

Rule (d) power at r = 1%: W41 about 40% (9,300 rows), W41n about 15% (about 31 years), W50 about
15% (28 years); the bond gates 15-30% each (seven or four countries, slow doses, DK 18). Equity
main r95 down from 0.81% to about 0.70-0.75%. Bond joint r95 about 1.5-2.5% (four to five
effective tests, weak each; W66 / W70 strongly co-moving). Check E: all |rho| < 0.2. Some bond
gate may fail reproduction 3 on shifted calendars (rows near the data edges).

## Size and data

No download (0 bytes): cached gate inputs through the gates' own loaders; no request to any
Yahoo Finance host (cached files read as they are, if a loader touches them). New per-draw
summaries (a few MB) in the local cache `tally-3/`. CPU only, at most 6 processes of 2-3 BLAS
threads, total RSS < 3 GB. Code `research/lib/tally3.py`, offline tests `tests/test_tally3.py`,
pushed before the first run. Record `research/tally-3.md`; results `research/results/tally-3.md`
and `.json`. Tries: `note` rows only (no strategy or gate try).
