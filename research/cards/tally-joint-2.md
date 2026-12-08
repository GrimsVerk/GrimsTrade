# Card tally-joint-2: tally-joint-1's J3s8 fallback re-run on the correct side, with an independent tally (DEEPER)

Lane `tally-joint-2` (2026-12-08, UTC; DEEPER meta lane, descriptive). Queued by the lead after
tally-6 (#409): "re-run tally-joint-1's J3s8 fallback with the corrected W41n draws". **Card
written and pushed before any number of this lane is computed.** No strategy, no new gate,
**nothing re-scored, no verdict or count change, no mechanism resurrected, nothing adopted.
Post hoc by construction** (every gate is a known fail; the J3s8 variant itself was chosen post
hoc in tally-joint-1's addendum).

## Why the re-run is needed (from the records and the code, no new number)

- tally-joint-1 (#385) drew its JST cluster (W38, W39, W41n) jointly and loaded W41n's design
  through `tally3.load`. Until tally-6, `tally3.load` passed W41n's predicted sign (-1) as the y
  flip, so W41n's outcome was negated: its draws were planted and tested on the mirror side of
  its prediction (b < 0). tally-joint-1's own check expected W41n's real adapter t at +1.273,
  the mirror of the record's -1.27, and passed, because the check ran through the same code.
- tally-6 fixed the flip (`tally3.flip_of`) and re-ran W41n's **J3** draws (the headline
  variant) on the same seeds; the **J3s8** draws (40 batches in the cache folder
  `tally-joint-1/W41n-J3s8-*`) were not re-run and are still mirror side. The J3s8 readings that
  use W41n are therefore wrong-side: W41n's J3s8 row of check (b), the "W38 / W39 / W41n joint"
  curve and the J3s8 side reading (without W41, W41n in the JST draw, W50 independent; stored
  r95 0.69%, which also took W50's own run from tally-3's mirror-side cache). J3s8's main
  reading (0.84%) does not use W41n's outcome and should not move.
- **tally-6's lesson:** a check that runs through the code it checks cannot catch that code's
  sign bug. So this lane does not only re-run the existing code path: it re-computes W41n's J3s8
  rule (d) booleans and the tally with an implementation written fresh from the definitions,
  which does not import or call the code under check.

## What this lane does

**A. Existing code path (fixed).** `tallyjoint1.run("W41n", "J3s8", 0, 40)` unchanged in every
seed, pointed at a new cache folder `tally-joint-2/codepath/` (as tally-6 did for J3); then
tally-joint-1's report code for J3s8 with W41n's J3s8 draws from that folder and W41n's / W50's
own runs from `tally-6/` (as tally-6's report did for J3).

**B. Independent implementation** (`research/lib/tallyjoint2_indep.py`). It imports **none** of
`panelpower1`, `tally1`, `tally2`, `tally3`, `tally6`, `tallyjoint1` or `gatenull5`'s statistics.
- **Outcome and design** from W41n's own gate code (`w41neg1`, `jstgates1`, `wide25`, built as
  in `panelsnull2.load_gate("W41n")`), in the gate's own orientation, **no flip anywhere**: row
  (i, t1) has y = 100 d(i, t1), regressor z(i, t1 - 1 - k), controls d(i, t) and d(i, t-2..t)
  summed, country dummies of the kept rows, Driscoll-Kraay by year with 2 lags.
- **Side** from W41n's record (`research/w41-neg-1.md`: "the sign fixed in advance (b < 0)"):
  s = -1. Everything below is written for a general s.
- **Plant:** y' = y + s sqrt(r / (1 - r)) (sd_y / sd_D) D(i, t), D the drawn dose at the row's own
  year, sd_y and sd_D the RMS of y and D residualised on the k = 0 controls and dummies; r on
  tally-2's grid (0, 0.25, 0.5, 0.75, 1, 1.25, 1.5, 2, 3, 4%).
- **Rule (d) on side s:** s b > 0 and s t >= 2; shifted rank (1 + shifted calendars k = 2..21
  strictly beyond t on side s) <= 2; IAAFT rank (40 surrogates of the drawn dose per market) in
  1..2; |t| above the 95% quantile of |t| over 1,000 nested shared-phase surrogates of the drawn
  dose. IAAFT and nested S only for draws with s b > 0 and s t >= 2 at some r (as the fitter).
- **DK t** by fresh code (Frisch-Waugh projection by least squares, period score sums,
  Bartlett weights); checked against the gate's own statistic (`gatepower.dk_fit`, the gate's
  code, not the tally's) on the real dose (record: b -2.895, t -1.27, 305 rows) and every
  shifted calendar.
- **Inputs shared with A (sign-free dose generators, so the comparison is per draw):** the J3s8
  union stack and W41n's real dose grid; the IAAFT generator (`gatenull6.iaaft_batch`) and the
  shared-phase generator (`paneldksize1.shared_phase`) on A's seed streams. The J3s8 outer dose
  draw of W41n is **rebuilt fresh** (smoothed union phases, own-span phase fit, rank remap) from
  the union stack and must equal A's draw exactly (else the lane stops and says so).
- **Tally (fresh):** all-fail share per r over a cluster's gates, the fine grid 0..4% by 0.01%
  linear in sqrt(r), r90 / r95 = the first fine r with F below 0.10 / 0.05. Applied to every
  J3s8 reading of tally-joint-1, with the other seven gates' per-draw summaries (b, t, ranks,
  S 95%) read from tally-joint-1's J3s8 cache and W38 / W39 / W57 / W50 own runs from their
  caches (W50 from `tally-6/`), each through the fresh rule (d) code.
- **Side check of the other gates (independent of the adapters):** each of the eight gates'
  loaded real t must equal -(predicted sign from its record) x (record t).

**C. Comparisons.** (1) original (tally-joint-1's stored J3s8 numbers, mirror side), (2) A,
(3) B. Per draw: B's t, b and rule (d) booleans against A's (expected equal: t to 1e-8,
booleans identical); A's t at r 0 against the original's (expected exactly negated, as tally-6's
S1). Every reading: original, A, B, relative change. **Any difference between A and B is
explained draw by draw**; if it cannot be, B's numbers are not used and the record says so.

## Tests (offline, `tests/test_tallyjoint2.py`)

- **Sign test with a known answer:** a synthetic panel with a known slope. A positive true
  slope under s = +1 and a negative one under s = -1 pass rule (d)'s t condition on side s and
  fail on the mirror side; the fresh plant with s raises power on side s with r (0 -> 5% -> 20%)
  and gives the planted slope's sign to the fitted b.
- Fresh DK t equals `gatepower.dk_fit` on random designs (with dummies, gaps, lags 0-3).
- Tally pieces on toy booleans (all-fail share, sqrt-r interpolation, first-below, inf).

## Corrections and logs

A dated correction note appended to `tally-joint-1.md` (nothing above it edited). `tries.md`:
`note` rows, append only, eleven cells. Record `research/tally-joint-2.md` with a plain verdict
line. No count change.

## Guesses (before any number)

- B's outer draws equal A's exactly; B's per-draw t equals A's to 1e-8 and the booleans agree in
  every draw. A's t at r 0 is exactly minus the original's.
- W41n's J3s8 power at r 1% falls by a few points on the correct side (as J3: -6 points).
- J3s8 main reading stays 0.84%; "W38 / W39 / W41n joint" rises a little; the J3s8 side reading
  r95 moves from 0.69% to 0.69-0.72%. W41n's J3s8 row of check (b) stays a fail-free row or
  changes by under 2 SE. No headline is involved (J3s8 is a fallback, not interpretable).

## Budget

CPU only, at most 2 worker processes x 2 BLAS threads, < 2 GB RSS. No download, no network.
