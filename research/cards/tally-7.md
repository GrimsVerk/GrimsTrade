# Card tally-7: the gates landed since tally-6 (W112-W118, R106b) put into the tally families, and the affected families' tallies re-read

Lane `tally-7` (2026-12-08, UTC; WIDER meta lane, descriptive; brief from desktop lead 2).
**Card written and pushed before any number of this lane is computed.** No strategy, no new
gate, **nothing re-scored, no verdict or count change, no mechanism resurrected, nothing
adopted. Post hoc by construction:** every gate entering is a known result; the tally is a
descriptive reading of a run of known fails, never a test of any mechanism.

Known before the card (records only, no number of this lane): the tally records (tally-1 to
tally-6, tally-joint-1 / -2, tally-bond-indep-1) and their current headlines in SUMMARY (equity
common r about 0.84-0.91% for tally-2's eight, 0.64% without W41 for the eleven; equity IR about
0.26 (0.265), 0.227 with tally-5's additions; bond about 1.7% (1.73%), bond IR 0.380 with W74 /
0.401 without); and the gate records of W112-W119 and R106b as listed below (their stored
verdicts and t only).

## Which family takes which gate (the families' own rules)

The tally families are defined by tally-1 / tally-3 / tally-5: **failed panel gates** (pooled
over several markets, Driscoll-Kraay t) **with a one-period-return-type outcome whose design loads
into the PS fitter** (`panelpower1.batch_stats` on a `gatenull5.Panel`), split by asset class of
the outcome: **equity** (country equity-index returns) and **bond** (bond / curve returns); equity
and bond are not pooled (tally-3's card: no shared mechanism or unit argument). Day / week panels
stay out (tally-1). Single-market gates have never been in a tally family (not panel gates).
Passes under the gate's own full rule are outside the run of fails; tally-1's S2 counts such a
pass as "at most one pass" (sensitivity). A gate that passed its own rule but fails rule (d) by
its stored numbers enters (W53). Replications enter like gates (R53, R64, R76).

The families' rules group by outcome and design, not by dose type, so **no new "survey /
sentiment" family is made**: the rules give no reason for one (a common effect across a
US-only annual survey gate, a European country panel and a variance outcome has no shared outcome
or unit), and a family needs panel gates on one outcome class.

| Gate | Design (from its record) | Result | Family by the rules |
|---|---|---|---|
| W112 cfo-survey (#462, main) | US only, next-year excess return, NW t | FAIL | **none** (single market) |
| W113 survey-mfg (#453, main) | US only, next-month excess return | FAIL | **none** (single market) |
| W114 sentiment-eu (#461, main) | 11 European markets, 12-month return, DK 12 | kill-only PASS | **equity, as a pass** (sensitivity only) |
| W115 lending standards (#476, main) | US + Japan pooled, next-quarter excess return, DK 2 by quarter | FAIL | **equity** (enters) |
| W116 maturity wall (#471, main) | US only, next-year excess return, NW t | FAIL | **none** (single market) |
| W117 EC industry (#482, main since 2026-12-08) | W114's design, other dose | kill-only PASS | **equity, as a pass** (sensitivity only) |
| W118 ip-asknown (#475, in review: **pending**) | 17 markets, outcome log realised variance | FAIL | **none** (variance outcome, not a return); shown as pending |
| W119 fraud-revelation (#477, draft: **pending**) | US only, next-month excess return | FAIL | **none** (single market); shown as pending |
| R106b money as-known (#451, main) | 15 markets (JST outcome panel, `jstgates1`), one-year excess return, DK 2 by year | clean kill (wrong sign) | **equity** (enters; also a one-year panel gate in tally-1's sense) |

So **only the equity family is affected**; the bond family takes no new gate and its readings
are unchanged by construction (printed from the stored draws as a baseline, not re-run). W118
and W119 enter no headline whatever their merge state (the coordinator's instruction: pending
gates in a separate shown line only; by the rules neither would enter anyway).

Not in this brief (stated, not chosen by outcome): panel gates landed between tally-5 and W112
that the families' rules might admit (for example R106 on the JST panel, R111's country panel,
W99 / R99, W105-W111 where pooled) were never added; a catch-up is a follow-up. R106b enters
although R106 (same mechanism, overlapping countries and years) is not in the tally; this is
named in the record.

## Adapters and the reproduction check (before any power number)

As tally-3 / tally-5: each gate's own code builds its rows and dose; the design is turned into a
`gatenull5.Panel` (market, dose period of each row, outcome, control columns, DK lags, dose
mask) and fitted by `panelpower1.batch_stats`, unchanged.

- **R106b:** `moneyasknown1.main` up to the rows (as-first-printed dose `feed(d_ak)`, R106's
  15 countries, years 1925-2020 without 1939-1946, `jstgates1.base_rows`); design captured from
  its own `jstgates1.stat` -> `gatepower.dk_fit` (tally-3's `capture`); cell (country, t1 - 1)
  as W41n. Its dose is already negated (`feed`), so the fitter's negative side is the predicted
  side (b > 0 for money growth): **no y flip**. Its shifts (k 5..12) were shown, not gating
  (phase rank decided): **rule (d')**, rule (d) without the shift condition, as R53 / W64 / R64
  in tally-5; its power is an upper bound. S draw not demeaned by period (JST gates as W38 /
  W39 / W41n).
- **W115:** `lendstd1` rows (`load`, `gate_rows`); the gate fits its own DK (not
  `gatepower.dk_fit`), so the design is rebuilt from its own `design()`: dose column = the raw
  dose divided by each country's SD over the k = 0 gate rows (`scale`), controls = its
  per-country c12 and rv columns, country intercepts as the Panel's dummies, DK by data quarter
  (the row's slot = its dose quarter), 2 lags. Predicted b < 0: **no y flip**. Shifted calendars
  k = 8..47 quarters (its own 40), need 2 of 41; IAAFT replaces its block bootstrap (rule (d),
  uniform; upper bound as for W41n). S draw demeaned by period: no (two countries, its dose is
  not cross-sectionally demeaned).
  **Stated deviation:** W115's own calendars re-scale each country's shifted dose by its SD on
  that calendar's rows; the PS fitter shifts the k = 0-scaled grid. Check 3 for W115 is therefore
  run against the gate's calendar fits with the k = 0 scale (`lendstd1.fit` on the adapter's
  shifted dose), and the gap to its own re-scaled calendars is printed (descriptive), with the
  real t's calendar rank under both (must be equal: 2 of 41, else W115 is dropped).

Reproduction per gate (tally-3's checks 1-3): (1) the adapter's dose column equals the gate's
dose column exactly; (2) adapter t at k = 0 equals the gate's own fit to 1e-8 and the record to
its rounding (R106b t -2.68 in gate orientation, i.e. +2.68 on the fitter's side, 416 rows;
W115 -1.31, 243 rows); (3) every shifted calendar to 1e-8 with equal rows (R106b: the 8 shown
shifts; W115: as above). **Side check (tally-6's lesson, independent of the flip code):** the
adapter's real t must equal -(predicted sign x record t in gate orientation): R106b +2.68, W115
-1.31. A gate failing any check is dropped with the reason in the record.

## Draws (same method and grid as the last tally; new seeds for the new gates)

PS cell (shared-phase surrogates of the gate's own dose, rank-remapped per market, the real
outcome as noise, planted lag-0 slope of partial R^2 r on the predicted side), r grid tally-2's
{0, 0.25, 0.5, 0.75, 1, 1.25, 1.5, 2, 3, 4}%, **1,000 draws per new gate**, nested S 1,000, IAAFT
40 x 30 rounds, batches of 25, checkpointed to the local cache `tally-7/`. **SEED 3627**; gate
index 20 (W115), 21 (R106b): outer [3627, i, 1], IAAFT [3627, i, batch, 1], nested S [3627, i,
batch, 2]. Every existing gate keeps its cached draws exactly (tally-1 / tally-2 / panel-power-1
cells, tally-6's corrected tally-3 draws, tally-5's additions, tally-joint-1's J3): **no existing
draw is re-run**, so "same seeds and draws as the last tally" holds by construction. For the IR
map, each new gate's per-draw V on tally-4's own-lag map (tally-5's `run_a`; per year: W115 4,
R106b 1). Up to 8 worker processes, BLAS threads 1.

## Dependence (check E, before any rate)

New gates enter as independent factors (tally-3's rule) unless check E says otherwise: the real
pooled dose correlation on common (market, period) cells (`tally3.dict_corr`) of R106b with W38,
W39, W41n (annual JST calendar) and of W115 with each of the quarterly five (W53-W56, W59) on
their common markets and quarters (markets matched by country). **If |rho| >= 0.20 for a pair,
the new gate is combined with that gate's group by the Frechet bound** (min of the fail
probabilities: with the JST group min, or min(F_five, q_W115) for the joint five) in the main
reading, stated. Fewer than 30 common cells: no check, independent, stated.

## Readings (old = current value by the same code on the stored draws; new = with the gates)

Baseline first: the same report code with no new gate must reproduce every current value
(tally-6's corrected readings and tally-joint-1's J3) exactly, else the readings are not
reported until explained.

Equity, common r (tally-3's code, tally-6 side; `t2.first_below` on the fine grid):
1. **without W41** (SUMMARY's 0.64%; tally-2 J main x W41n x W50) x W115 x R106b — **the common-r
   headline for the equity set**;
2. as carded (with W41), calibrated, and E-S2 bounds (R106b joins the JST min group; W115 joins
   the min with tally-2's S2 block and W50);
3. tally-joint-1's J3 main (0.84%, tally-2's eight) x R106b (one-year panel gate; W115's
   quarterly outcome is not one-year and does not join), and J3's S1 the same way.

Equity, IR (tally-5's code on tally-4's map, tally-6 side; W115 / R106b appended to tally-5's
additions):
4. **equity with additions** (fourteen, 0.227) + the two — **the IR headline for the equity
   set**; equity main (eleven, SUMMARY's 0.265) + the two; E-S2 (R106b in the JST bounded
   group, W115 bounded with the five / W57 / W50 block); without W41.
5. **Leave one out** (25% line) on reading 4 and on eleven + two.

Sensitivity, the passes (tally-1's S2 form): P(at most 2 passes) on readings 1 and 4 with W114
and W117 counted as passes; and P(at most 1 pass) (the two are not independent: doses +0.65,
same outcome panel). Per-draw Poisson-binomial inside the joint five, convolved with the
independent gates' marginal pass rates.

Bond (unchanged by construction): bond J2 1.73% / IR 0.401, with W74 0.380, printed from the
stored draws as baseline.

Per new gate: power at r 0 / 0.5 / 1 / 2 / 4%, r50, single-gate r95, IR at r 1%, size at r 0
(must stay at most about 5%; a gate above 6% at r 0 is named).

**"A headline moves"** = the new value differs from the current one by more than 10% (tally-6's
line), or crosses the rounding the SUMMARY quotes (0.64% -> a different first two digits; IR
0.26 / 0.23 -> a different second decimal) — both reported.

## Guesses (before any number)

- Both adapters reproduce; W115's re-scale gap small (under 0.1 in t) with the same rank.
- W115 weak (two markets, about 35 years of quarters): power at r 1% 10-25%. R106b weak on the
  predicted side because its real outcome leans hard the other way (t +2.68 on the fitter's
  side): power at r 1% under 15%.
- Check E: R106b with W39 / W41n |rho| under 0.20 (different money aggregate, different
  mechanism); W115 with the quarterly five |rho| under 0.20.
- Equity without W41 r95 0.64% -> 0.58-0.63%; IR with additions 0.227 -> 0.21-0.225; eleven + two
  0.265 -> 0.24-0.26. No move above 10%; the passes sensitivity raises the readings by 15-40%.
- Bond: nothing moves (no new gate).

## Tests (offline)

`tests/test_tally7.py`: the family assignment table (which gate enters which family, pending
gates never in a headline); W115's adapter on a toy two-country panel reproduces `lendstd1.fit`
(t to 1e-10) and the Panel's dose column equals the scaled dose; the R106b side convention (a
toy JST-like panel with a known positive money effect gives b < 0 and t <= -2 on the fed dose,
no flip); the at-most-k-passes combination against brute force on small toy booleans; the
Frechet / independent combination switch at |rho| 0.20.

## Record

`research/tally-7.md` (verdict line in plain words), `research/results/tally-7-check.md`,
`research/results/tally-7.md` / `.json`, one `note` row in `tries.md` (eleven cells), no gate
row, no count change. Cache `tally-7/` (computed per-draw summaries only; no download).
