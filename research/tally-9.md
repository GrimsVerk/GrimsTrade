# tally-9: on one yearly scale the equity common r without W41 is 0.39% (tally-8: 0.35%); W125 enters and tightens every equity reading, but check E across calendars binds three more pairs, and the Frechet bound then loosens the readings past tally-8's: common r 0.47%, J3 0.58%, equity IR 0.224 / 0.213; bond unchanged

**Readings provisional: rests on null draws built from a source copy now held for reproduction only; a re-tally without those gates is pending; direction of the correction: looser (conservative).** (p8-slip-2; see the note at the end.)

**Verdict: the equity "ruled out" lines move in both directions and end looser than tally-8's.
(1) The horizon map (post hoc, the DEEPER item) puts every gate on a one-year scale. On
tally-8's own set it moves the common r without W41 from 0.35% to 0.39% (+11%), because R111's
monthly r is about 2.1 times larger as a one-year r. W41 counts more on this scale, so the
reading with W41 drops from 0.14% to 0.09%. (2) W125 enters the equity family by tally-7's
rules. With 76% power at r 1% it tightens every reading: common r 0.30%, J3 0.41%, IR 0.199.
(3) Check E across calendars (the WIDER item) finds three bound pairs that tally-8 did not
check: R111 with W115 (+0.45), W121 with W56 (+0.22), R117 with R106 (+0.23 on 35 cells). The
Frechet bound chains them into one minimum. That throws away the independent information of
R111, R117, W121 and R106, and the readings loosen: horizon-matched common r without W41
0.47% (+34% on tally-8), J3 0.58% (+14%), equity IR 0.224 (+0%) / with additions 0.213
(+10%), E-S2 1.52% / 0.474. Once the chain is in, the horizon map changes nothing, because
R111 sits inside the minimum. Bond: no new gate, unchanged.**

DEEPER / WIDER meta lane `tally-9`, 2026-12-09 (UTC; descriptive, **post hoc by construction**;
desktop cache). Branch `tally-9` (from `main` b91da7df), PR #519. Research only: no strategy,
no new gate, **nothing re-scored, no verdict or count change, no mechanism resurrected, nothing
adopted**. No download (0 bytes, no network). New per-draw summaries (W125, 40 batches) and
small JSON files go in the local cache (`tally-9/`).

- Card [`cards/tally-9.md`](cards/tally-9.md), pushed before any number (525209e1).
- Code: `research/lib/tally9.py` (W125 adapter, draws, horizon map, generic Frechet tree,
  outcome-start aggregation), `research/lib/tally9_report.py` (check E, horizon-map parameters,
  readings); offline tests `tests/test_tally9.py` (7).
- Checks: [`results/tally-9-check.md`](results/tally-9-check.md) (before any rate). Tables:
  [`results/tally-9.md`](results/tally-9.md), every number in `results/tally-9.json`.
- Compute: at most 3 processes x 1 BLAS thread (day mode). W125's 1,000 PS draws took about 1
  min over 3 processes; per-draw V and the report a few minutes each.

## In plain words

The tally asks: if every failed gate in a family had the same true effect, how big could it be
before so many fails in a row become unlikely? Three things changed. First, the gates now use
one ruler. A one-month gate (R111) and a one-year gate measured "r" on different horizons.
On a one-year ruler R111 is weaker than it looked, so the allowed effect rises a little (0.35%
to 0.39%). Second, a new well-powered failed gate (W125, investment rate in 16 countries over
125 years) joins, which lowers the allowed effect. Third, the dose of some monthly gates moves
with the dose of some quarterly and annual gates, which nobody had checked. The tally's rule
then treats those gates as possibly the same evidence counted twice and keeps only the
strongest of each linked set. That rule is deliberately cautious, and here it gives back more
than W125 added. If the links work the way their positive signs suggest, the truth lies between "W125 in, links ignored" (0.33% on the one-year ruler)
and "W125 in, links bounded" (0.47%).

## W125 enters (tally-7's rules, decided on the card)

W125 (#512) is a failed JST panel (16 countries, DK by year) with a one-year return outcome
(log excess return of year t + 2), so it is **equity, rule (d), and joins J3**. It is a re-test
under W48's dead mechanism. The tally groups by outcome and design, not by mechanism, and W48
itself is in no family.

- **Adapter reproduces** (results/tally-9-check.md): t -1.305117 against its own fit (gap
  3.6e-14), 1,585 rows as the record, every one of the 40 shifted calendars to 7.7e-14 with equal
  rows, side check -1.305 against -1.31. Country and year effects by tally-8's exact two-way
  projector.
- **Power** (rule (d), 1,000 PS draws, SEED 3628, gate index 27): r 0 4.0% (size), r 0.5% 48.7,
  **r 1% 76.5**, r 2% 95.7, r 4% 99.9; r50 0.52%, single-gate r95 1.94%, IR at r 1% 0.348; check
  A0 gap 0.
- **Check E, same calendar:** W125 is bound with R53 (+0.23, 1,092 cells) and independent of
  W38 (+0.19), W39, W41n, W64 (+0.16), R106b, R106 (-0.13); R64 shares no cell. R53 sits only in
  the IR readings with tally-5's additions, so the binding matters only there.

## The horizon map (card Part B)

r_A = the partial R^2 of the one-year return on the gate's dose at its own date, in one market:
r_A = s S^2 / (s Q + m VR), s = r / (1 - r), with S, Q from the gate's own residualised dose
autocorrelation at whole outcome windows and VR from its residualised outcome (card).

| Gate | outcome window | windows a year (m) | dose acf at 1, 2, 3 windows | S | Q | VR | r_A / r at r 1% | r50 | r_A50 |
|---|---|---:|---|---:|---:|---:|---:|---:|---:|
| R111 | 1 month | 12 | +0.61, +0.53, +0.49 | 5.35 | 71.2 | 1.07 | **2.13** | 0.40% | 0.88% |
| W115 | 1 quarter | 4 | +0.65, +0.51, +0.44 | 2.59 | 10.8 | 1.12 | 1.48 | 3.45% | > 4% |
| W41 | 6 months (found at the check) | 2 | +0.01 | 1.01 | 2.03 | 1.04 | 0.50 | 0.07% | 0.04% |

Every other gate in the equity readings has a one-year outcome (identity). **Found at the
check (not foreseen on the card):** W41's outcome is a 6-month return (`wide25.H = 6`), not a
one-month one. The card's formula maps it on 6-month windows (m = 2), as the card says to do
when a gate's horizon differs. Sensitivities: VR = 1 and the PS surrogates' own S / Q (50
draws: R111 5.25 / 71.2, W115 2.77 / 11.7, W41 1.00 / 2.00) leave every horizon-matched r95
unchanged except the reading with W41 under the surrogates' S / Q (0.09% against 0.10%).

## Check E across calendars (card Part C)

Monthly doses go to quarterly / annual cells by when the outcome starts (mean over the
period's months). 51 cross-calendar pairs plus W125 against W41 (results/tally-9-check.md):

- **Bound (|rho| >= 0.20 on >= 30 cells):** **R111-W115 +0.45** (101 Japan quarters;
  sensitivities +0.35 to +0.51), **W121-W56 +0.22** (143 cells; +0.21 to +0.23), **R117-R106
  +0.23** (35 cells, just past the 30-cell floor; +0.06 to +0.28).
- Independent: every other pair. Four pairs cross the line under one sensitivity only (shown,
  they do not decide): R111-W55 (withdrawn, P8-origin), R111-W57 (-0.26 moved +1), R117-W39 (+0.33
  last month only), R117-W125 (-0.22 moved -1). R111-R106b is +0.46 on 18 cells (below the
  floor). W121 against the annual cabinet gates is near 0 (W41n -0.10), against my guess.
- Several pairs share no cell (R117's EC countries against the quarterly five; R111 against
  W38, W41n, W64 by span).

**Combination:** the generic Frechet tree (card). Each new gate takes every top-level factor
holding a partner into min(product of those factors, its own curve). In the main readings this
chains: R111 joins min(F5, W115); R117 joins that and R106's group; W121 joins the result
through W56. So F5, W115, W39, R106b, R106, R111, R117 and W121 end up in one minimum. This is
an upper bound (it assumes the worst dependence the pairs allow), not an estimate. Three
moderate correlations are enough to remove the product of four well-powered gates.

## Change table (95%; 90% in results/tally-9.md)

Baseline: this lane's code with no W125, tally-8's bindings and the identity map reproduces
every tally-8 value (**largest gap 0**; IR curves against tally-8's code 3.3e-16).

| Reading | tally-8 | + W125 | + W125, cross-cal E | **tally-9 (horizon-matched, both)** | change | HM, tally-8's set (post hoc) | HM + W125, tally-8's E (post hoc) |
|---|---:|---:|---:|---:|---:|---:|---:|
| equity common r, **without W41** (post hoc; SUMMARY's working figure) | 0.35% | 0.30% | 0.47% | **0.47%** | **+34%** | **0.39%** | 0.33% |
| same, new gates without R111 (post hoc) | 0.43% | 0.35% | 0.47% | 0.47% | +9% | 0.43% | 0.35% |
| without W41, calibrated | 0.36% | 0.31% | 0.50% | 0.50% | +39% | 0.40% | 0.33% |
| without W41, E-S2 bounds | 0.64% | 0.57% | 1.52% | 1.52% | +138% | 0.65% | 0.58% |
| as carded (with W41) | 0.14% | 0.13% | 0.17% | **0.10%** | -29% | 0.09% | 0.08% |
| **J3 main** (one-year gates only: horizon map = identity) | 0.51% | 0.41% | 0.58% | **0.58%** | **+14%** | 0.51% | 0.41% |
| J3 S1 | 0.57% | 0.45% | 0.65% | 0.65% | +14% | 0.57% | 0.45% |
| tally-2's calibrated eight x one-year gates | 0.52% | 0.41% | 0.58% | 0.58% | +12% | 0.52% | 0.41% |
| **equity IR, eleven** (per year already: no map) | 0.223 | 0.199 | 0.224 | **0.224** | +0.4% | 0.223 | 0.199 |
| **equity IR, with additions** | 0.193 | 0.189 | 0.213 | **0.213** | **+10.4%** | 0.193 | 0.189 |
| IR without W41 (ten) | 0.246 | 0.216 | 0.244 | 0.244 | -0.8% | | |
| IR with additions, without W41 | 0.211 | 0.206 | 0.232 | 0.232 | +10.0% | | |
| IR with additions, E-S2 | 0.320 | 0.320 | 0.474 | 0.474 | +48% | | |
| bond J2 r95 / IR95 J2 six / with W74 | 1.73% / 0.401 / 0.380 | same | same | same | 0 | | |

**Monte Carlo error** (2,000 resamples of R106, R111, R117, W121, W125, the rest fixed; 5% /
median / 95%): horizon-matched common r without W41 0.46 / 0.47 / 0.48%; J3 main 0.57 / 0.58 /
0.59%; IR with additions 0.212 / 0.213 / 0.215; IR eleven 0.222 / 0.224 / 0.226.

**Leave one out** (25% line): the horizon-matched common r without W41 (0.47%) is **carried by
the joint five and by W125** (each +30% when left out); W57 and W50 +11%, the rest under 10%, and
R106, R111, R117, W121, W115 0% (they sit inside the chained minimum). IR eleven: no single gate
(largest W125 +14%, W41 +9%); IR with additions: no single gate (W39, W41 +9%).

**Headline moves** (card: more than 10% or a change in SUMMARY's rounding): common r without
W41 +34%, J3 +14%, IR with additions +10.4%. IR eleven does not move (+0.4%). Bond: nothing.

## Reading (post hoc throughout)

1. **Horizon matching alone is a small correction.** On tally-8's set the common r without W41
   goes 0.35% -> 0.39%, close to tally-8's "without R111" figure (0.43%). R111 still counts,
   at about half its monthly weight. It answers tally-8's caveat: the one-month outcome did
   flatter the 0.35%, by about 10%, not by 20%.
2. **W125 is a strong new fail.** It is as informative as W121 or R111 at r 1% and alone carries
   the horizon-matched headline in leave-one-out (+30%).
3. **The cross-calendar dependence is the larger effect, and it is a bound, not an estimate.**
   The three correlations are moderate (0.22-0.45). Under the Frechet rule they merge most of
   the strong gates into one minimum. If the links are positive dependence (as the signs of
   the three bound pairs suggest; not proven for the fail events), the real joint fail rate
   lies between the independent
   product (+ W125 column: 0.30%, or 0.33% horizon-matched) and the chained bound (0.47%). A
   joint simulation of the linked gates on common draws (as tally-joint-1 did for J3) would
   narrow it (follow-up).
4. **Proposed for SUMMARY (the lead decides):** headline, the like-for-like yardstick: equity
   IR **about 0.22 (0.224)**, with tally-5's additions **about 0.21 (0.213)** (tally-8: 0.22 /
   0.19; the change comes from W125 in and the cross-calendar bounds; post hoc, the chained
   bound included). Beside it, for
   comparison: equity common r without W41 **on one yearly scale (horizon-matched, post hoc)
   about 0.33-0.47%**: 0.33% with the cross-calendar links ignored, 0.47% with them bounded
   (tally-8: 0.35% per period, 0.39% on the yearly scale). tally-2's eight with the one-year
   panel fails (J3) **about 0.41-0.58%** (same two ends, post hoc). Bond unchanged (about 1.7%, IR 0.38 /
   0.40).
5. **What it does not say:** nothing about any one mechanism. No verdict, count or rule change.
   The horizon map assumes the PS plant (a lag-0 linear effect, noise independent of the dose
   path). It is a forecasting yardstick (one market, one-year return) and the IR a trading one
   (rebalanced each period, markets as breadth), so they need not agree.

## Guess against result

W125 reproduces (**right**); power at r 1% 35-55% (**wrong**, 76.5%); size at most 5% (**right**,
4.0%). Map factors: R111 1.3-4 (**right**, 2.13); W115 2-3.5 (**wrong**, 1.48); W41 0.08-0.15
(**wrong**, 0.50: its outcome is 6 months, not one); VR 0.8-1.2 (**right**, 1.04-1.12).
Horizon-matched common r without W41 0.40-0.45% (**wrong**: 0.39% on tally-8's set, 0.47% with
everything); with W41 below 0.14% (**right**, 0.10%). W125 bound with at most one JST gate
(**right**, R53); W121-W41n bound (**wrong**, -0.10); every other cross pair independent
(**wrong**: R111-W115, W121-W56, R117-R106 bound). IR and J3 move under 10% (**wrong** for J3
+14% and IR with additions +10.4%; right for IR eleven).

## Limits

- Post hoc in every sense (known results; a yardstick and a set chosen after them).
- The Frechet chain is the most cautious combination. A bound on 35 cells (R117-R106, whose
  sensitivities run from +0.06 to +0.28) counts as much as one on 1,000.
- The cross-calendar aggregation (mean over months, aligned by outcome start) is one choice.
  The sensitivities move four other pairs across the line, and the three bound pairs stay bound
  in most of their sensitivities.
- The horizon map uses the real dose's autocorrelation. The surrogates' agrees (S within 0.2).
  W41's map rests on its 6-month window and near-zero acf at 6 months.
- Inherits the earlier tallies' limits (rule (d) as a uniform yardstick, PS error model, lag-0
  plant, grid top 4%; W115's r_A50 is above the grid top).

## Do not redo

W125's 1,000 PS draws (SEED 3628, gate index 27) and its per-draw V; W125's family entry; the
horizon-map parameters of R111, W115, W41; the cross-calendar check E pairs listed above.

## Follow-ups (not run)

- **DEEPER:** a joint PS simulation of the cross-calendar linked gates (R111 with W115 and the
  five, W121 with W56, R117 with R106) on common phases, to replace the chained Frechet bound by
  an estimate, as tally-joint-1 did for J3.
- **DEEPER:** the horizon map inside the IR yardstick is not needed (IR is per year), but an IR
  version without cross-market breadth (per market) would make the two yardsticks comparable.
- **R114:** still out (tally-8's adapter follow-up stands).

## Rows in `tries.md`

One `note` row (W125's entry and draws, the horizon map, cross-calendar check E, the re-read
readings), not counted as a try of a strategy or gate. No gate row.

## Note 2026-12-09 (p8-slip-2): P8-origin inputs read after p8-exit-1

After p8-exit-1 (PR #406, merged 2026-12-08 10:21 UTC; the rule: no lane reads a P8-origin file) this lane read P8-origin files: it rebuilt the W50 and W53-W55 designs for check E (through `panelcycle1.load_gates` and `patentgate1.load_counts`). Every check-E cell pairing a gate with W50, W53, W54 or W55 is withdrawn (P8-origin, p8-exit-1) and kept only in a private note; those pairs stay as used in the readings (independent; their basis is withdrawn). The W56 cells stand (W56's dose is the open IHPD series; `research/p8-slip-2.md`), so W121-W56 stays bound. The headline readings were computed before 08:55 UTC 2026-12-09 from cached null draws that include W50 and W53-W55's: they stay as recorded, marked provisional (CoS ruling 2026-12-09 13:27 UTC); nothing new may build on them and no decision may cite them; the bond readings are provisional too (W63, re-sourcing pending).

## Correction 2026-12-09 (tally-12-joint, #553): W121-W56 binding

Check E here keyed W56's markets by two-letter codes, of which only US and JP were mapped to ISO3,
and W121 has no US market, so W121-W56 (+0.22 on 143 cells) was measured on Japan cells only. With every market keyed
by ISO3 it is **+0.030 on 2,406 cells** and does not bind (`research/tally-12-joint.md`). The
p8-slip-2 note above ("W121-W56 stays bound") rests on the subset. The readings above stay as
recorded (provisional, as noted).
