# Card tally-bond-indep-1: one bond gate of tally-3 / tally-6 (W70) re-computed from scratch, against the fixed code path, draw by draw (DEEPER)

Lane `tally-bond-indep-1` (2026-12-08, UTC; DEEPER meta lane, descriptive). Follow-up named in
tally-joint-2 (#457): "the same independent-reimplementation check for the bond gates of
tally-3 / tally-6 ... a from-scratch fit of one bond gate would close the last code-path-only
check". **Card written and pushed before any number of this lane is computed.** No strategy, no
new gate, **nothing re-scored, no verdict or count change, no mechanism resurrected, nothing
adopted. Post hoc by construction** (every gate is a known fail; the sign bug was found after the
readings).

## Why (from the records and the code, no new number)

- tally-3 (#380) planted and tested its nine gates on the mirror side of their predictions
  (`tally3.load` passed the predicted sign as the y flip, the reverse of its own convention).
  tally-6 (#409) fixed it (`tally3.flip_of`) and re-ran every draw. tally-6's checks (S1-S3, the
  side check) and tally-joint-2's independent implementation covered the equity gate W41n; the
  six bond gates (W63, W66, W70, W76, R76, W78) have been checked only through the code path
  itself (the side check in `tally3.check` is a formula on the adapter's t, not a fresh fit).
- **Lesson (tally-6, tally-joint-2):** a check that runs through the code it checks cannot catch
  that code's sign bug.

## Which bond gate, and why

All six bond gates predict **b > 0** in their own orientation (`gate-null.md`: "predicted > 0"
for W63, W66, W70, W76, W78; R76 is W76's replication). **No bond gate has a negative predicted
side**, so the brief's "predicted side negative" is read as: the gate whose real result lies on
the negative side, against its prediction, where a flip would matter most. That is **W70**
(`inflation-uncertainty-curve`, zc-curve-1): record b -2.53, DK t **-2.49**, 2,471 rows, rank
41 of 41 shifted calendars, 40 of 41 IAAFT, true t beyond the S null's 95% |t| 2.03 on the
**wrong** side. On the mirror side the same real data would meet rule (d)'s t condition, rank 1
of 41 shifted, about 2 of 41 IAAFT and the S condition: **a flipped implementation would score
the real W70 as a pass of rule (d)**. No other bond gate is that close to a mirror-side pass
(W76's +2.67 is on its predicted side; W66 -1.59, W63 -0.70, W78 -0.35 do not reach |t| 2).
W70 also shares its dose with W66 inside the joint J2 draw, so its draw tests the joint
machinery's dose sharing.

## What this lane does

**A. Existing code path (fixed), unchanged in every seed.** `tally3.run_bond("W70", "J2", 0, 40)`
(tally-6's call: joint shared-phase draw J2 over the five distinct bond doses, seed stream
[3623, 50, batch]; IAAFT [3623, 5, batch, 1]; nested S [3623, 5, batch, 2]; 1,000 draws,
batches of 25; r on tally-2's grid 0, 0.25, 0.5, 0.75, 1, 1.25, 1.5, 2, 3, 4%) with
`tally3.CACHE_NAME` pointed at a new cache folder `tally-bond-indep-1/codepath/`. Its per-draw
summaries must equal tally-6's stored `tally-6/W70-J2-*` exactly (a re-run check of A itself).

**B. Independent implementation** (`research/lib/tallybondindep1_indep.py`). It imports **none**
of `panelpower1`, `tally1`-`tally6`, `tallyjoint1`, `tallyjoint2*`, `gatenull5` or
`paneldksize1`'s statistics for anything that carries a sign, a rank, a rule or a tally.
- **Outcome and design** from W70's own gate code (`inflmemxc1`, `zccurve1gate`, `zccurve1`,
  `wide39`, `wide30.detrend`, as `zccurve1gate.main` builds them), in the gate's own orientation,
  **no flip anywhere**: row (i, m) has y = the 12-month sum (months m+3 .. m+14) of country i's
  duration-neutral 5y-10y trade excess relative to the other six countries, regressor D(i, m - k),
  controls c12 and c36 (sums over m-10 .. m+1 and m-34 .. m+1), country dummies of the kept rows,
  Driscoll-Kraay by month with 18 lags; shifted calendars k = 25, 27, .., 103 (40).
- **Side from W70's record** (`research/zc-curve-1.md` and `zccurve1gate.py`'s docstring:
  "Predicted b > 0"): s = +1. Everything is written for a general s.
- **Plant:** y' = y + s sqrt(r / (1 - r)) (sd_y / sd_D) D(i, m), D the drawn dose at the row's own
  month, sd_y and sd_D the RMS of y and D residualised on the k = 0 controls and dummies.
- **Rule (d) on side s:** s b > 0 and s t >= 2; shifted rank (1 + shifted calendars strictly
  beyond t on side s) <= 2; IAAFT rank (40 surrogates per market of the drawn dose, 30 rounds,
  read at the k = 0 rows) in 1..2; |t| above the 95% quantile of |t| over 1,000 nested
  shared-phase surrogates of the drawn dose (demeaned by month, as the gate's S null). IAAFT and
  nested S only for draws with s b > 0 and s t >= 2 at some r.
- **DK t** by fresh code (Frisch-Waugh, least-squares projection on controls and dummies,
  per-month score sums, Bartlett weights). Checked against the gate's own statistic
  (`inflmemxc1.fit` -> `gatepower.dk_fit`: the gate's code, not the tally's) on the real dose at
  k = 0 (record: b -2.53, t -2.49, 2,471 rows) and all 40 shifted calendars.
- **Joint J2 draw rebuilt fresh:** from the J2 filled stack of the five bond doses (data only,
  read from `tally3.BondJoint`: the stack, its calendar offsets and column blocks, no sign), one
  uniform phase per frequency shared by all columns on A's seed stream, back-transformed, W70's
  block cut out, rank-remapped per market to the real dose values that B builds itself from
  the gate code, demeaned by month over the seven markets. Must equal A's drawn dose (gap
  < 1e-12, same NaN pattern), else the lane stops and says so.
- **Shared with A (sign-free generators, so the comparison is per draw):** the J2 filled stack
  (data), the IAAFT generator `gatenull6.iaaft_batch` and the shared-phase generator
  `paneldksize1.shared_phase` (generator only), on A's seed streams.

**C. Comparisons.** Per draw and r (10 x 1,000): B's b and t against A's (A is in the fitter's
frame, where the predicted side is negative, so B = -A is expected: t to 1e-8), shifted and
IAAFT ranks equal, nested S 95% |t| equal (1e-8) where both computed, **rule (d) booleans
identical**; A's t at r 0 against tally-3's mirror-side draws (expected exactly B's t, i.e.
-A's). W70's rule (d) power at r 0, 0.5, 1, 2, 4% for B, A and tally-3 (mirror). **Any
difference between A and B is explained draw by draw**; if it cannot be, the record says so and
B's numbers are not used.

**D. Side against the record.** (1) B's fresh real t on the real dose against the record
(-2.49) and B's s from the record: the real W70 fails on side s. (2) The real W70 under B's rule
pieces on both sides (descriptive, the real outcome, r 0): t condition and shifted rank on s =
+1 and s = -1, S line and IAAFT rank cited from the record. (3) For all six bond adapters
(`tally3.load`), the loaded real t equals -(predicted sign read from `gate-null.md`) x
(record t), checked against the record text, not the adapter's sign table.

**E. Tally (fresh, small).** The bond J2 joint headline (tally-6: r95 1.73%, r90 1.37%)
re-tallied by B's fresh code: all-fail share per r over the six gates on the common draws (W70
from B; the other five from tally-6's stored summaries through B's rule (d) on the fitter's side,
which D(3) ties to each record), fine grid 0..4% by 0.01% linear in sqrt(r), r90 / r95 the first
fine r with the all-fail share below 0.10 / 0.05. Expected to reproduce 1.73% / 1.37%.

## Tests (offline, `tests/test_tallybondindep1.py`)

- **Synthetic known-sign case:** a toy monthly panel (several markets, controls, dummies) with a
  known slope. A positive true slope with s = +1, and a negative one with s = -1, pass B's t
  condition on side s and fail on the mirror side; B's plant on side s gives the fitted b the
  planted sign and raises the share of draws meeting the t condition with r (0 -> 5% -> 20%).
- Fresh DK t equals `gatepower.dk_fit` on random designs (dummies, month gaps, lags 0-18).
- Ranks on side s (ties, both sides), rule (d) pieces, the fresh joint phase draw against
  `tally2.joint_phase` on a toy stack (used only in the test), tally pieces on toy booleans.

## Logs

`tries.md`: one `note` row, append only, eleven cells. Record `research/tally-bond-indep-1.md`
with a plain verdict line. No count change. No correction note unless A and B differ.

## Guesses (before any number)

- A's re-run equals tally-6's stored W70 J2 summaries exactly.
- B's fresh real t equals the gate's own fit to 1e-10 at k = 0 and every shift; -2.49, 2,471 rows.
- B's drawn doses equal A's (gap 0 or under 1e-14); B's t = -A's t to 1e-12; 0 of 10,000 rule (d)
  booleans differ.
- W70's J2 power at r 1%: 23.3% (tally-6) for A and B; tally-3's mirror 26.3%.
- On the mirror side the real W70 meets the t condition and shifted rank 1 of 41.
- All six adapters on their predicted side against the records.
- Fresh tally: bond J2 r95 1.73%, r90 1.37%.

## Budget

CPU only, at most 2 worker processes x 2 BLAS threads, < 2 GB RSS. No download, no network;
reads cached files only (the bond curves and CPI series W70 already used).
