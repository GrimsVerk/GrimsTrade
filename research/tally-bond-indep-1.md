# tally-bond-indep-1: W70 (a bond gate of tally-3 / tally-6) re-computed from scratch agrees with the fixed code path draw by draw; the bond headline 1.73% stands

**Verdict: the fixed bond code path is confirmed for W70 by an independent implementation (0 of
10,000 rule (d) booleans differ, t to 5e-14, drawn doses identical); W70 is planted and tested on
its predicted side (b > 0); a fresh tally reproduces the bond J2 headline (r95 1.73%, r90 1.37%);
nothing moves.**

DEEPER / meta lane `tally-bond-indep-1`, 2026-12-08 (UTC; descriptive, **post hoc by
construction**; desktop cache). Branch `tally-bond-indep-1` (from `main` 08e4f54), PR #469.
Follow-up named by tally-joint-2 (#457). Research only: no strategy, no new gate, **nothing
re-scored, no verdict or count change, no mechanism resurrected, nothing adopted**. No download
(0 bytes, no network); new per-draw summaries 1.3 MB in the local cache
(`tally-bond-indep-1/codepath/`, `tally-bond-indep-1/indep/`).

- Card [`cards/tally-bond-indep-1.md`](cards/tally-bond-indep-1.md), pushed before any number
  (aa97c5d).
- Code: `research/lib/tallybondindep1.py` (A: the existing code path, and the comparison report),
  `research/lib/tallybondindep1_indep.py` (B: the independent implementation); offline tests
  `tests/test_tallybondindep1.py` (10).
- Tables: [`results/tally-bond-indep-1.md`](results/tally-bond-indep-1.md), every number in
  `results/tally-bond-indep-1.json`; the real-dose check
  [`results/tally-bond-indep-1-real.md`](results/tally-bond-indep-1-real.md).
- Compute: 2 processes x 2 BLAS threads; A about 6 minutes, B about 7 minutes for 40 batches.

## In plain words

A sign slip in tally-3 had tested nine gates the wrong way round; tally-6 fixed it, and
tally-joint-2 re-checked the one equity gate with code written from scratch. The six bond gates
had only been checked through the code being checked. This lane took the bond gate where a slip
would matter most, W70, and computed its 1,000 simulated draws a second time with new code that
reads the predicted side from the gate's own record and does not use the tally code. Both
versions give the same numbers to the last digits and the same pass / fail in every one of the
10,000 cells. The bond "ruled out" line (about 1.7%) is reproduced exactly.

## Which bond gate, and why W70

All six bond gates predict **b > 0** in their own orientation (`gate-null.md`); **none has a
negative predicted side**. The brief's "predicted side negative" was read (on the card, before
any number) as the gate whose real result lies on the negative side, against its prediction,
where a flip matters most: **W70** (`inflation-uncertainty-curve`, record t -2.49). Shown fresh
here: on the mirror side the real W70 meets rule (d)'s t condition and ranks 1 of 41 shifted
calendars (41 of 41 on its own side); its record IAAFT rank 40 of 41 and S line 2.03 make it,
on the mirror side, about 2 of 41 and |t| 2.49 > 2.03. **A flipped implementation would have
scored the real W70 as a rule (d) pass.** (tally-3's slip was in the tally's planted draws, not
in any gate's own verdict code: W70's FAIL never depended on it.) W70 also takes W66's dose
inside the joint J2 draw, so its draw tests the dose sharing too.

## Method

- **A (existing code path, fixed):** `tally3.run_bond("W70", "J2", 0, 40)` unchanged in every
  seed (joint draw [3623, 50, batch]; IAAFT [3623, 5, batch, 1]; nested S [3623, 5, batch, 2];
  1,000 draws; r on tally-2's grid 0-4%) into a new folder.
- **B (independent):** imports none of `panelpower1`, `tally1`-`tally6`, `tallyjoint1`,
  `tallyjoint2*`, `gatenull5` or `paneldksize1`'s statistics for anything with a sign, rank,
  rule or tally. Outcome, rows and dose from W70's own gate code (`inflmemxc1`, `zccurve1gate`,
  as its `main` builds them), in the gate's orientation, no flip; side s = +1 from the record
  ("Predicted b > 0"); plant y' = y + s sqrt(r / (1 - r)) (sd_y / sd_D) D at the row's own month;
  fresh Driscoll-Kraay t (QR projection on c12, c36 and country dummies, month score sums,
  Bartlett 18 lags); fresh shifted ranks (k = 25..103 odd), IAAFT rank (40), nested S 95%
  (1,000), rule (d) on side s; the J2 dose draw **rebuilt fresh** from the filled stack (shared
  phases on A's stream, W70's block cut, rank remap to B's own real dose, demeaned by month).
  Shared with A, sign-free: the filled stack (data), the IAAFT and shared-phase generators on
  A's seed streams.
- **Fresh DK t against the gate's own statistic** (`inflmemxc1.fit` -> `gatepower.dk_fit`) on the
  real dose: k 0 b -2.5261, t -2.4905, 2,471 rows (the record: -2.53, -2.49, 2,471), and all 40
  shifted calendars with equal rows; largest gap 7e-14.

## Result

| Comparison (1,000 draws x 10 r) | largest gap / count |
|---|---:|
| A against tally-6's stored W70 J2 run: b, t, ranks, S 95%, betas, sd | 0 (all) |
| B's rebuilt J2 dose against A's | 0 (NaN pattern equal) |
| B against A: b, t (B = -A: A works in the fitter's frame, predicted side negative) | 5.2e-14, 4.6e-14 |
| B against A: planted slopes (B = -A), residual SD of the drawn dose | 0, 0 |
| B against A: shifted rank, IAAFT rank cells differing; S 95% cells computed differing | 0, 0; 0 |
| B against A: nested S 95% abs t | 2.6e-14 |
| **B against A: rule (d) booleans differing** | **0 of 10,000** |
| A against tally-3 (mirror side): t at r 0, max abs(A + tally-3); betas; sd | 0; 0; 0 |

**W70's J2 rule (d) power (%):**

| Draws | r 0 | 0.5% | **1%** | 2% | 4% |
|---|---:|---:|---:|---:|---:|
| B (independent, side from the record) | 1.1 | 12.1 | **23.3** | 45.4 | 75.6 |
| A (fixed code path) = tally-6 | 1.1 | 12.1 | **23.3** | 45.4 | 75.6 |
| tally-3 (mirror side) | 1.2 | 14.3 | 26.3 | 44.0 | 71.9 |

**Sides of all six bond adapters, against `gate-null.md`** (predicted sign and record t parsed
from the table text, not from the adapter's sign table): W63, W66, W70, W76, R76, W78 all
predicted > 0; each adapter's real t equals minus the gate's own fit t (W63 +0.70, W66 +1.59,
W70 +2.49, W76 -2.67, R76 -1.25, W78 +0.35 in the fitter's frame): **all six on their predicted
side.**

**Bond J2 joint headline, fresh tally** (W70 from B, the other five from tally-6's stored
summaries through B's rule (d) on the fitter's side): **r95 1.73%, r90 1.37%**, equal to tally-6.

## Reading (post hoc)

1. **The bond code path holds under an independent check.** For the gate where a sign slip would
   matter most, code that takes the side from the record and the outcome from the gate's own code
   reproduces every per-draw statistic and every pass / fail of the fixed code path; tally-3's
   mirror-side draws differ from it only by the sign of y (t at r 0 exactly negated).
2. **Numbers:** nothing moves. The bond headline (about 1.7%, J2 1.73%) and tally-6's per-gate
   W70 row stand.
3. **What it does not say:** nothing about any one mechanism; no verdict, count or rule change.

## Tests

`tests/test_tallybondindep1.py` (10, offline): **synthetic known-sign case** (a monthly panel
with a known slope: +0.5 passes the t condition on side +1 and fails on -1, -0.5 the reverse; the
true t ranks 1 of 41 against shifted calendars on its own side and 41 of 41 on the mirror); the
fresh plant gives b the side's sign and power rising with r (0 -> 5% -> 20%) on side s, almost
none on the mirror; the full per-draw pass with side and y both flipped gives exactly negated b
and t and equal ranks and S lines; partial R^2 of the plant; fresh DK t equals `gatepower.dk_fit`
(gaps, repeats, lags 0-18); period sums with empty months; ranks on both sides with ties; the
fresh joint draw equals `tally2.joint_phase` on a toy stack; the gate-null side parser; tally
pieces.

## Guess against result

A equals tally-6 exactly (**right**); fresh real t equals the gate's own fit at every shift
(**right**, 7e-14); drawn doses equal (**right**, gap 0); B = -A, 0 booleans differ (**right**);
W70 r 1% 23.3% / mirror 26.3% (**right**); mirror real W70 meets the t condition with shifted
rank 1 (**right**); all six adapters on their side (**right**); fresh tally 1.73% / 1.37%
(**right**).

## Limits

- Post hoc in every sense (known fails, a bug found after the readings).
- B shares with A the filled J2 stack (data, built by `tally2.fill_stack`), the IAAFT and
  shared-phase generators and their seed streams: an error inside a generator would be shared.
  Neither carries a sign (they rank-remap to the real dose values); the joint phase draw itself
  was rebuilt by B.
- Only W70 was re-fitted independently; the other five bond gates were re-tallied from their
  stored summaries by B's rule (d), with their adapters' sides checked against the gate-null text.
- The S 95% line and IAAFT rank of the real W70 on the mirror side are read from the record, not
  recomputed (only the t condition and shifted rank were).

## Do not redo

W70's J2 joint draws on the correct side (1,000, tally-3's seeds) by the fixed code path and by an
independent implementation; the bond J2 headline re-tallied on them.

## Follow-ups (not run)

None needed for the tally lanes: with tally-joint-2 (equity, W41n) and this lane (bond, W70)
every tally family has had one gate checked from scratch. Optional, small: the same check for a
bond gate on the J (zero-fill) variant, a sensitivity reading only.

## Rows in `tries.md`

One `note` row (the independent check and the re-tally), not counted as a try of a strategy or
gate.
