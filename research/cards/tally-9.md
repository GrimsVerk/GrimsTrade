# Card tally-9: horizon-matched equity common r (every gate's effect on one yearly scale before combining), W125 by tally-7's entry rules, and check E across calendars

Lane `tally-9` (2026-12-09, UTC; DEEPER / WIDER meta lane, descriptive; brief from desktop lead
2, per tally-8's DEEPER and WIDER follow-ups). **Card written and pushed before any number of
this lane is computed.** No strategy, no new gate, **nothing re-scored, no verdict or count
change, no mechanism resurrected, nothing adopted. Post hoc by construction:** every gate in the
tally is a known result, and the horizon-matched reading is a new way of reading known fails,
chosen after tally-8's numbers were seen.

Known before the card (records only, no number of this lane): tally-1 to tally-8 and their
headlines (tally-8: equity common r without W41 0.35% (0.43% without R111), as carded 0.14%,
J3 0.51%, equity IR 0.223 (eleven) / 0.193 (with additions); bond 1.73%, IR 0.380 / 0.401);
`gate-null.md` up to "Count after summary-31" and the W125 entry after it; W125's record
(`invest-rate-xc-1.md`: stored verdict, t -1.31, rank 5 of 41, 1,585 rows).

## Part A: W125 by tally-7's family-entry rules (decided here, before any number)

The rules (tally-8 card, unchanged): **failed panel gates** (pooled over several markets,
Driscoll-Kraay t by period) **with a one-period-return-type outcome whose design loads into the
PS fitter**, split by the asset class of the outcome; single-market gates and day / week / event
panels stay out; passes under the gate's own rule stay out; replications enter like gates;
grouping by outcome and design, never by dose type or mechanism. J3 needs a one-year return
outcome.

| Gate | Design (record) | Result | Family by the rules |
|---|---|---|---|
| **W125** (#512) | JST R6, 16 countries, investment / GDP minus its trailing 10 kept years (dose of year t), outcome the log equity excess return of year t + 2, controls own past return, its 3-year sum and eq_dp of t + 1, country and year effects, DK by year, 2 lags; calendars k = 5..44 (gating) | FAIL (t -1.31, rank 5 of 41) | **equity, rule (d); joins J3** (one-year return) |

It is a re-test of a dead mechanism (W48's) under the re-test rule; the tally groups by outcome
and design, not by mechanism, and W48 itself is not in any family (single-market), so W125
enters on its own like any failed panel gate. **Adapter** (as W121's in tally-8):
`investratexc1` builds the rows (`keys`, `rows_of`, k = 0) and the dose (`doses`); the design
[dose, y1, y3, dp, country dummies], y, period = outcome year, DK 2 lags goes into a
`gatenull5.Panel` with cell (country, t + 2 - 2 = dose year) and the dose dict by dose year;
each subset's QR basis is replaced by tally-8's exact two-way projector (`tally8.FEProj`,
country and period effects; the period of a cell is the dose year, a constant offset of 2 from
the outcome year, so the same effects). Predicted b < 0: **no flip**; record orientation = the
fitter's. S draw not demeaned (its own surrogates `demeaned=False`). **Checks** (tally-8's):
dose column equal; adapter t at k = 0 equals the gate's own `investratexc1.fit` to 1e-6 (its
`demean_fe` stops at a tolerance) and the record to its rounding, rows 1,585; every shifted
calendar to the same tolerance with equal rows; side check (adapter t on the fitter's side =
-(predicted sign x record t) = -1.31 to rounding). A failed check drops W125 with the reason
in the record.

**Draws:** PS cell, rule (d) (need 2 of 41), tally-8's grid {0, 0.25, 0.5, 0.75, 1, 1.25,
1.5, 2, 3, 4}%, **1,000 draws**, nested S 1,000, IAAFT 40 x 30, batches of 25, **SEED 3628,
gate index 27** (outer [3628, 27, 1], IAAFT [3628, 27, batch, 1], nested S [3628, 27, batch,
2]); per-draw V on tally-4's own-lag map (per year 1). Cache `tally-9/`. Every other gate keeps
its stored draws exactly (tally-8's four new gates included). At most 4 worker processes, BLAS
threads 1 (day mode).

## Part B: horizon-matched common r (the DEEPER reading)

**Yardstick.** r_A = the partial R^2 of the **one-year** return on the gate's dose at its own
date, in one market, under the gate's own sampling. For a gate whose outcome is already a
one-year return (annual, or a 12-month return sampled monthly or quarterly), the planted r is
r_A: **identity**. Those are the quarterly five (12-month return), W38, W39, W57, W41n, W50,
R106b, R106, R117, W121 and W125. Three gates in the equity readings have a shorter outcome:
**W41 and R111 (next month, m = 12 periods a year) and W115 (next quarter, m = 4)**. The code
checks each gate's outcome horizon against this list from its design (a gate found otherwise is
mapped by the same formula and named in the record).

**Conversion (stated, with its justification).** The PS plant is y(t + 1) = beta w(t) + e(t +
1), with w the dose residualised on the gate's design (controls and effects) and partial R^2 r,
s = r / (1 - r) = beta^2 var(w) / var(e). The one-year return is Y(t) = y(t + 1) + ... + y(t +
m). Its covariance with w(t) is beta var(w) S, with S = sum over j = 0..m-1 of rho_w(j) (the
dose's own persistence carries the effect into later periods of the year), and its variance is
beta^2 var(w) Q + m var(e) VR, with Q = m + 2 sum over l = 1..m-1 of (m - l) rho_w(l) and VR = 1
+ 2 sum over l = 1..m-1 of (1 - l / m) rho_e(l). So

    r_A = s S^2 / (s Q + m VR),   (small r: r_A ~ r S^2 / (m VR))

(e independent of the w path, as the plant assumes). Why this and not a flat x m or / m: it is
the R^2 a one-year predictive regression on the same dose would have under the gate's own plant,
so a gate whose dose barely moves within a year (S near m) gains up to m times, a sparse event
dose (S near 1) loses m times, and nothing else is assumed. rho_w(l): pooled within-market
autocorrelation of the real dose residualised on the gate's k = 0 design (residual from the
gate's own projector), over pairs of rows l periods apart in the same market. rho_e(l): the
same for the real outcome residualised on the design (the PS noise is the real outcome).
**Sensitivities (shown, not the headline):** (i) VR = 1; (ii) rho_w from the PS surrogates
themselves (the planted regressor `panelpower1.row0`, first 50 draws of the gate's own outer
batches), mean S and Q over draws.

**Reading.** Each gate's fail curve q_g(r) (fine grid 0..4% by 0.01%) is carried onto the r_A
fine grid by q_A(r_A) = q_g(f_g^-1(r_A)), linear in sqrt(r) between grid points; where f_g^-1
leaves the gate's grid top (4%), the curve is held at its top value (conservative). The
products, Frechet minima and joint blocks are then exactly tally-8's (plus W125 and Part C), on
r_A. Readings: horizon-matched common r **without W41 (headline of this lane)**, as carded (with
W41), calibrated, E-S2; the same without R111 (post hoc, for comparison with tally-8's 0.43%).
J3 and tally-2's calibrated eight contain only one-year gates, so their horizon-matched value
equals their ordinary value (printed as a check). Per gate: S, Q, VR, the map factor r_A / r at r
1%, r50 on both scales.

**Comparison with the IR readings.** tally-4's IR puts each gate on a per-year scale by the
planted shift of its DK t per sqrt(year): a trading yardstick (a monthly dose rebalanced
monthly counts 12 bets a year, and pooled markets count as breadth). r_A is a forecasting
yardstick (one market, one-year return, the dose's persistence decides). They answer different
questions; the record prints both and says which gate moves which.

## Part C: check E across calendars (the WIDER item)

Real pooled dose correlation on common (market, period) cells (`tally3.dict_corr`, markets by
ISO3), between each **monthly** gate that enters (R111, R117, W121) and each **quarterly** (the
five, W115) or **annual** gate in the equity readings (W38, W39, W57, W41n, W50, R106b, R106,
R53, W64, R64, W125), and between W125 and the monthly W41. **Aggregation, aligned by when the
outcome starts:** a monthly dose of month m (outcome starting in month m + 1) goes to the
quarterly cell q with m + 1 in quarter q + 1 (month index 12y + mo - 1, quarter index 4y + q - 1:
q = (m + 1) // 3 - 1), and to the annual cell Y with m + 1 in year Y + 1 (Y = (m + 1) // 12 - 1;
the JST cell convention, outcome year - 1); the cell's value is the mean over its months, needing
all 3 months for a quarter and at least 9 of 12 for a year. Quarterly and annual doses keyed as
in tally-7 / tally-8 (`quarterly_doses`, `jst_dose`, `old_doses`; W125 moved by +1 to the JST
cell, outcome year - 1). Same binding line: **|rho| >= 0.20 on >= 30 cells binds.** Sensitivity
(shown, does not decide): the period's last month only, and the aggregate moved by +-1 period.
Same-calendar pairs for W125 (annual): with W38, W39, W41n, R53, W64, R64, R106b, R106.

**Combination (generic Frechet, reproducing tally-8):** a reading is a product of independent
top-level factors (a gate, or a non-separable block: the joint five, tally-2's calibrated curve,
J3's joint cluster, or an existing minimum). Each new gate (R106, R111, R117, W121, then W125)
is added in that order: every top-level factor holding a gate it is bound to is taken out and
replaced by min(product of those factors, the new gate's curve); unbound, it is a new
independent factor. With tally-8's bindings and no W125 this is tally-8's combination (R106 with
W39 / W64 / R106b, R111 with R117). E-S2 keeps its own fixed groups (JST group plus R106 and
W125; the monthly new gates one min), and any cross-calendar bound pair merges the groups it
touches the same way. A pattern the code does not handle stops the report until it is written.

## Baseline, changes, errors

- **Baseline first:** this lane's code with W125 out, tally-8's bindings and the identity map
  must reproduce every tally-8 "new" value (`results/tally-8.json`) with gap 0, else nothing is
  reported until explained.
- **Change table:** per reading, tally-8 / baseline / + W125 / + W125 and cross-calendar E
  (tally-9 ordinary) / **horizon-matched** (tally-9, with both), change against tally-8; "a
  headline moves" = more than 10% or a change in SUMMARY's quoted rounding (as tally-8).
- **Leave one out** (25% line): on the horizon-matched common r without W41 (every top-level
  factor, the joint five as one) and on both IR readings (tally-8's set plus W125).
- **Monte Carlo error:** 2,000 resamples of the draws of the five gates entering since tally-7
  (R106, R111, R117, W121, W125), others fixed: 5% / median / 95% of the horizon-matched
  headline, the ordinary common r without W41, J3 main and both IR readings.
- Bond: no new gate; printed unchanged.

## Guesses (before any number)

- W125's adapter reproduces; power at r 1% 35-55%; size at r 0 at most 5%.
- Map factors at r 1%: R111 1.3-4 (persistent trailing gap), W115 2-3.5 (lending standards
  barely move within a year), W41 0.08-0.15 (sparse events). VR within 0.8-1.2.
- Horizon-matched common r without W41: 0.35% -> 0.40-0.45% (R111 weaker on the yearly scale);
  as carded (with W41) lower than 0.14% (W41 stronger on it).
- Check E: W125 bound with at most one JST gate; across calendars W121-W41n bound (both cabinet
  doses), every other pair independent.
- With W125 and cross-calendar E, every IR and J3 reading moves by less than 10%.

## Tests (offline)

`tests/test_tally9.py`: the horizon map (identity for m = 1; S = m, rho_e = 0 gives r_A = m s /
(m s + 1) ... as the formula; a simulated AR(1) panel's one-year regression R^2 matches the map
within simulation error); the inverse-map carry of a fail curve (monotone, held at the top);
the generic Frechet tree reproduces tally-8's `new_factor` / `whole_bound` on toy curves; the
outcome-start aggregation (month -> quarter / year cells, minimum months); W125 in the family
table and in J3.

## Record

`research/tally-9.md` (plain verdict line, change table, proposed SUMMARY wording, post hoc
readings marked), `results/tally-9-check.md`, `results/tally-9.md` / `.json`, one `note` row in
`tries.md` (eleven cells), no gate row, no count change. Cache `tally-9/` (computed per-draw
summaries only; no download).
