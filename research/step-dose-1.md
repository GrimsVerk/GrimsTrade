# step-dose-1: step doses do not break the surrogate families; the full single-series rule keeps its size (3.2-4.6%), the shifted family alone does not

Lane `step-dose-1` (2026-12-07, UTC, about 19:03-19:50; DEEPER methods lane, follow-up of
wide-57, #370). Methodology study: no strategy, no backtest, no new gate, no new verdict, **no
count change**, no change to gate code or `docs/DECISIONS.md`, **nothing proposed** (the card's
proposal condition was not met). Branch `step-dose-1` (from `main` cc4c187), PR #379.

- Card [`cards/step-dose-1.md`](cards/step-dose-1.md), pushed before any number (a0d91bd).
- Code `research/lib/stepdose1.py`, offline tests `tests/test_stepdose1.py` (5: the window
  statistics equal `wide57.hill` and use only past bars, an unchanged top gives an exact zero
  change, batched phase surrogates keep each spectrum, rotation / end gap / acf helpers, the
  full-rule logic).
- Output [`results/step-dose-1-real.md`](results/step-dose-1-real.md) (reproduction),
  [`results/step-dose-1-calib.md`](results/step-dose-1-calib.md) (dose features only, pushed
  before any t), [`results/step-dose-1-sim.md`](results/step-dose-1-sim.md) (all tables below).
- **No download.** Cached US equity implied-volatility index (P10 a) history (`snaps.p10_index`) and the cached Yahoo SPY daily
  file, read as cached: **no request to any Yahoo host**. CPU only, BLAS threads 1, four
  processes of about 0.25 GB each, about 14 minutes per 2,000-draw cell.

## Question

W93 `fear-quake`'s dose (the Hill index, k 25, of the positive daily US equity implied-volatility index (P10 a) log changes over 252
bars, read weekly) moves in steps: 37% of its weekly changes are exactly zero, and
`smoothscreen1` classes it `stale`. Phase surrogates keep its spectrum but are smooth; IAAFT keeps
its values and spectrum but not its zero runs; the shifted calendars overlap the true dose at
short k. Under no effect, are the three placebo families and the full single-series rule
correctly sized for such doses? (#272 asked the same for spike doses.)

## Design (as carded)

- **Outcome**: W93's 1,652 real gate rows (SPY log return T+1 .. T+29, rv4 rv52 c4 c52, NW 4
  by week). The vectorised statistic reproduces W93 exactly: t +1.213223 both ways, the 40
  shifted t to 6e-14, the 40 phase and 40 IAAFT t (seed 5393) to 2e-13, ranks 8 and 12 of 41 as
  published.
- **Doses** on W93's 1,818 dose weeks: G (Gaussian AR(1), phi 0.975, smooth reference); H0
  (Hill k 25 / 252 bars of iid t4 daily values); HG (the same Hill of GARCH(1,1)-t daily values,
  calibrated: alpha 0.15, persistence 0.98, nu 4 -> acf1 0.967, zero share 0.383, inside the
  card's tolerance); QG (the 26th largest positive value, a single order statistic; HG's
  parameters, acf1 0.992, zero share 0.46); MG (the trailing maximum; zero share 0.95,
  reference); R (the real W93 dose rotated circularly by every offset 210..1,608 weeks: real
  steps, random timing; 1,399 correlated draws).
- Per draw: the true t, 40 shifted t (k 27..105 odd), 40 phase and 40 IAAFT surrogates. 2,000
  null draws per synthetic cell; power at r2 1% (sign +, 1,000 draws) in HG and R.

## Result

Rates in %, b < 0 / b > 0 (mean of the two). Nominal rank-only 4.88%.

| Cell | acf1 / zero share | true t SD | t >= 2 alone | rank-only shifted | rank-only phase | rank-only IAAFT | t + shifted only | **full rule** | F1 (IAAFT gates) | F2 (both gate) |
|---|---|---:|---|---|---|---|---|---|---|---|
| G | 0.973 / 0.00 | 1.25 | 5.4 / 5.9 | 17.6 / 19.4 (18.5) | 4.4 / 4.4 (4.4) | 4.9 / 4.7 (4.8) | 3.5 / 4.0 (3.7) | **2.5 / 2.2 (2.3)** | 2.6 / 2.5 | 1.9 / 1.9 |
| H0 | 0.950 / 0.34 | 1.25 | 5.2 / 5.9 | 18.6 / 16.8 (17.7) | 4.3 / 5.5 (4.9) | 4.5 / 5.1 (4.8) | 4.4 / 4.5 (4.4) | **3.0 / 3.3 (3.2)** | 3.0 / 3.1 | 2.2 / 2.8 |
| HG | 0.966 / 0.38 | 1.24 | 4.2 / 7.0 | 17.1 / 16.9 (17.0) | 4.3 / 6.5 (5.4) | 4.5 / 5.8 (5.1) | 3.6 / 5.1 (4.4) | **2.9 / 3.6 (3.2)** | 2.6 / 3.5 | 2.0 / 2.8 |
| QG | 0.992 / 0.46 | 1.30 | 5.4 / 7.8 | 21.1 / 21.6 (21.4) | 5.0 / 5.8 (5.4) | 5.1 / 5.2 (5.2) | 4.5 / 6.6 (5.5) | **3.4 / 4.2 (3.8)** | 3.1 / 4.0 | 2.6 / 3.1 |
| MG (ref.) | 0.985 / 0.95 | 1.30 | 4.9 / 7.8 | 19.4 / 22.4 (20.9) | 4.2 / 6.6 (5.4) | 5.0 / 4.3 (4.7) | 3.8 / 5.8 (4.8) | **2.8 / 3.7 (3.2)** | 3.0 / 2.9 | 2.2 / 2.5 |
| R (real dose) | 0.972 / 0.37 | **1.53** | **9.5 / 10.5** | 24.3 / 22.4 (23.4) | 5.4 / 5.5 (5.4) | 6.8 / 4.7 (5.8) | **7.4 / 8.6 (8.0)** | **4.6 / 4.6 (4.6)** | 5.4 / 4.0 | 3.8 / 2.6 |

Family widths (mean SD of the 40 placebo t): shifted 0.77-0.85, phase 1.23-1.27 (R 1.47),
IAAFT 1.23-1.28 (R 1.47), against the true t's 1.24-1.30 (R 1.53).

Power at r2 1% for b > 0: HG t alone 64.9, shifted only 58.3, **full rule 51.1**, F1 50.0, F2
46.4; R 56.9, 45.3, **34.3**, 32.9, 29.5.

## Card lines, applied

- **Full rule: not material.** Two-sign mean 3.2-3.8% in H0 / HG / QG, 4.6% in R (line 5.9%);
  largest single sign 4.6% (line 7.3%). No proposal (the condition needs "material").
- **Phase and IAAFT: about right in every cell** (rank-only 4.4-5.8%), and **steps do not
  matter for either** (HG and QG within 1.0 point of G). The phase family's smoothness is not a
  sizing problem: the NW t responds to the dose's second-order structure, which phase keeps.
- **Shifted family: liberal everywhere** (rank-only 17-23%): with a 252-bar window and k 27..105
  weeks the shifted doses overlap the true one and the family is about two-thirds as wide as the
  true t's null. By the card's letter "steps matter" for it in QG (21.4 against G's 18.5), but QG's
  acf is also higher (0.992 against 0.973), so that difference is not attributable to steps
  (reading, post hoc). With t >= 2 the shifted family alone stays under the lines in the
  synthetic cells but **not for the real dose (R 8.0%, b > 0 8.6%; block SE about 2 points,
  see Reading)**: the surrogate family is
  what keeps W93-like gates at size, as #207's "both for acf >= 0.8" intends.
- Full rule conservative by the card's line: no.

## Reading

- The answer to the brief is **yes, the surrogate families are correctly sized for step doses**:
  phase and IAAFT are equivalent here (F1 vs the current end-gap choice differ by at most 0.8
  points), and the full rule is at or below nominal in every cell. W93's gating phase family was
  the right tool; its `stale` class is not a reason to change families.
- **The real dose is the hard case, not the synthetic step**: rotated, W93's own dose gives a
  true t SD of 1.53 and t >= 2 alone in 10% of draws per sign (synthetic 5-8%), and both
  surrogate families widen with it (SD 1.47). That is what the synthetic doses miss (the real
  dose's level shifts and heavy weeks, not its zero changes; descriptive, not tested). The
  rotations are correlated, so R's rates carry a wider error than 1,399 independent draws:
  the true t's acf over the offset is 0.88 at 10 weeks and 0.33 at 50, and a block SE over
  offsets (batch means and circular block bootstrap, blocks of 50-350 offsets; post hoc, added
  at review from the raw arrays) is about **1.2-1.7 points for the full rule's 4.6%** (binomial
  0.4), **1.3-2.2 for t + shifted only's 8.0%**, 2.1-2.7 for t alone's 10.0%, 1.3-1.8 for
  phase rank-only's 5.4%: about 100-200 independent draws' worth. So R's full rule sits about
  one SE under the 5.9% line and R's shifted-only rate about one SE above it; neither is a firm
  distance from the line on its own.
- **A W93-like gate has low power**: on the real dose the full rule detects r2 1% only 34% of the
  time (51% on HG), because the surrogate family is as wide as the real dose's t. A W93 fail
  rules out large effects, not one of 1%.
- F2 (both families gating) would cut size to 1.9-3.2% at a cost of 4.7 (HG) / 4.8 (R) points
  of power; not proposed (the rule is not material, and the card proposes nothing then).

## Guess against result

Guessed: phase and IAAFT near nominal with steps within 2 points of G (right: 4.4-5.8%, within
1.0); shifted rank-only liberal 8-15% (right in direction, larger: 17-23%); full rule 2-4% (right
for the synthetic cells, 3.2-3.8%; R 4.6%); power about 40-50% (HG 51%, R 34%).

## Limits

- One outcome (W93's SPY rows) and one window (252 bars, k 25). Monthly or panel step doses not
  covered.
- IAAFT hit the 100-round cap in 90-100% of batches (step doses have many ties; the stopping
  rule is per batch of 50 x 40), so the IAAFT surrogates match the spectrum to the cap's
  precision, as in #272.
- R reuses W93's real dose against the real outcome at offsets 4-31 years from the real
  alignment and away from every published shifted calendar; it is not independent of the outcome
  in the way a synthetic dose is (the dose's post-2009 step meets the outcome's regimes at other
  places).
- The shifted-family "steps matter" flag in QG is confounded with acf (stated above, post hoc).

## Lead's call (after review)

No protocol change. The 8.0% shifted-only false-pass rate on the real step dose (about one block
SE above the 5.9% line) supports keeping the surrogate family gating for doses with acf1 >= 0.8,
as now.

## What this changes in the record

Nothing in any verdict or count (meta lane): counts **unchanged by this lane (main after #381:
134 / 94 / 0.00075)**. Answers wide-57's open question: step doses from trailing order statistics
need no other surrogate family.
