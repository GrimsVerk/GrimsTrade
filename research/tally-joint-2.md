# tally-joint-2: J3s8 fallback re-run on the correct side; an independent implementation agrees with the fixed code exactly; only the side reading moves (0.69% -> 0.71%)

**Readings provisional: rests on null draws built from a source copy now held for reproduction only; a re-tally without those gates is pending; direction of the correction: looser (conservative).** (p8-slip-2; see the note at the end.)

**Verdict: the fixed code path is confirmed by an independent implementation (0 of 10,000 rule (d)
booleans differ, t to 2e-14); on the correct side only the J3s8 side reading moves, r95 0.69% ->
0.71% (+2.9%); J3s8's main reading stays 0.84%; no headline moves.**

DEEPER / meta lane `tally-joint-2`, 2026-12-08 (UTC; descriptive, **post hoc by construction**;
desktop cache). Branch `tally-joint-2` (from `main` e1ba0e5), PR #457. The lead's queued
follow-up of tally-6 (#409): re-run tally-joint-1's J3s8 fallback with the corrected W41n draws.
Research only: no strategy, no new gate, **nothing re-scored, no verdict or count change, no
mechanism resurrected, nothing adopted**. No download (0 bytes, no network); new per-draw
summaries 1.3 MB in the local cache (`tally-joint-2/codepath/`, `tally-joint-2/indep/`).

- Card [`cards/tally-joint-2.md`](cards/tally-joint-2.md), pushed before any number (daccfd5).
- Code: `research/lib/tallyjoint2.py` (A: the existing code path), `research/lib/tallyjoint2_indep.py`
  (B: the independent implementation), `research/lib/tallyjoint2_report.py` (comparison);
  offline tests `tests/test_tallyjoint2.py` (9).
- Tables: [`results/tally-joint-2.md`](results/tally-joint-2.md), every number in
  `results/tally-joint-2.json`.
- Compute: 2 processes x 2 BLAS threads; A about 10 s, B about 25 s per 20 batches; report about
  2 minutes.

## In plain words

tally-joint-1 tested a "smoothed" joint draw (J3s8) as a fallback. One of its gates, W41n, had
been set up the wrong way round by a sign slip in tally-3's code (fixed by tally-6, which re-ran
only the headline variant). This lane re-ran the fallback the right way round, twice: once
through the fixed existing code, and once with code written from scratch that does not use the
code being checked (tally-6's lesson: a check that runs through the code it checks cannot catch
that code's sign slip). The two agree to the last digit. The only number that changes is the
fallback's side reading, from 0.69% to 0.71%; the headline readings do not use W41n's outcome
and do not move.

## Why the re-run was needed

W41n predicts b < 0 (`w41-neg-1.md`). `tally3.load` passed that sign (-1) as the y flip, so
W41n's outcome was negated and its draws planted and tested on the mirror side. tally-joint-1's
check expected the mirror t (+1.273) and passed because it ran through the same code. tally-6
fixed the flip and re-ran W41n's J3 draws, not its J3s8 draws; so J3s8's W41n check-(b) row, its
"W38 / W39 / W41n joint" curve and its side reading (which also took W50's own run from
tally-3's mirror-side cache) were still mirror side.

## Method

- **A (existing code path, fixed):** `tallyjoint1.run("W41n", "J3s8", 0, 40)` unchanged in every
  seed into a new folder; tally-joint-1's report code with W41n's J3s8 draws from there and
  W41n's / W50's own runs from `tally-6/`.
- **B (independent):** calls none of `panelpower1`, `tally1`-`tally3`, `tally6`, `tallyjoint1`
  or `gatenull5`'s statistics for anything with a sign or a tally. Outcome and design from W41n's
  own gate code, in the gate's own orientation, no flip; side s = -1 from the record; plant
  y' = y + s sqrt(r / (1 - r)) (sd_y / sd_D) D; fresh Driscoll-Kraay t (least-squares
  projection, Bartlett 2 lags); fresh shifted ranks (k = 2..21), IAAFT rank (40), nested S 95%
  (1,000), rule (d) on side s; fresh tally (all-fail shares, sqrt(r) interpolation, first r
  below 0.10 / 0.05). Shared with A, sign-free: the JST union stack (tally-2's stack fill, read through `tallyjoint1.Cluster`) and the IAAFT and
  shared-phase generators on A's seed streams (so the comparison is per draw). W41n's J3s8
  outer dose draw is **rebuilt fresh** from the union stack.
- **Fresh DK t against the gate's own statistic** (`w41neg1.fit` -> `gatepower.dk_fit`) on the
  real dose: k = 0 b -2.8947, t -1.2730, 305 rows (the record), and all 20 shifted calendars,
  largest gap 3e-15.

## Result

**Same draws three ways** (all 1,000 draws, all ten r):

| Comparison | largest gap / count |
|---|---:|
| B's rebuilt outer dose against A's | 0 (NaN pattern equal) |
| B against A: b, t | 2.1e-14, 1.8e-14 |
| B against A: planted slopes, residual SD of drawn dose | 4.4e-15, 2.2e-16 |
| B against A: shifted rank, IAAFT rank cells differing | 0, 0 |
| B against A: nested S 95% abs t (same cells computed) | 1.0e-14 |
| **B against A: rule (d) booleans differing** | **0 of 10,000** |
| A against original: t at r 0, max abs(A + original) | 0 (exactly negated) |
| A against original: residual SD, planted slopes | 0, 0 |

**No difference between A and B to explain**: the fixed code path is right for W41n. A and the
original differ only by W41n's side, as expected (same draws, t at r 0 exactly negated).

**Side check of every gate in the readings** (independent of the adapters' flip code): each
loaded adapter's real t equals -(predicted sign) x record t for all ten (W38, W39, W41n, W53,
W54, W55, W56, W59, W57, W50; W50 the only one predicted > 0). The loaded adapter t's of W50 and
W53-W55 are withdrawn (P8-origin, p8-exit-1; p8-slip-2); their record t's stand. So every adapter puts its gate's predicted side where the fitter plants.

**W41n's J3s8 rule (d) power (%):**

| Draws | r 0 | 0.5% | **1%** | 2% | 4% |
|---|---:|---:|---:|---:|---:|
| original (mirror side) | 1.3 | 14.7 | **25.9** | 46.5 | 78.5 |
| A = B (correct side) | 1.5 | 15.3 | **28.0** | 50.2 | 82.0 |
| own PS run, mirror (tally-3) | 2.2 | 19.4 | 33.6 | 57.4 | 83.8 |
| own PS run, correct (tally-6) | 2.0 | 15.0 | 27.6 | 49.5 | 81.5 |

Correct minus mirror side on the J3s8 draws at r 1%: +2.1 points (paired MC SE 2.3), the
opposite direction of the own PS run's -6.0 (tally-6), within noise. W41n's check-(b) row: on the
mirror side it compared mirror J3s8 draws with the mirror own run (z -1.5 to -4.9, five of the 39
cells beyond 2); on the correct side, z -0.9 to +0.3 against the corrected own run, none beyond
2. J3s8 still fails check (b) badly through the other gates (W38 z 12.1, 34 cells beyond 2).

**J3s8 readings (r90 / r95):**

| Reading | original | B on the original draws | A | **B** |
|---|---|---|---|---|
| main (five joint, W38 / W39 joint, W57 independent) | 0.68 / 0.84% | 0.68 / 0.84% | 0.68 / 0.84% | **0.68 / 0.84%** |
| S1: W57 bounded with the five | 0.79 / 0.96% | same | same | **0.79 / 0.96%** |
| five joint, W38 / W39 own runs independent | 0.69 / 0.90% | same | same | **0.69 / 0.90%** |
| W38 / W39, joint | 1.33 / 1.59% | same | same | **1.33 / 1.59%** |
| **side: without W41, W41n in the JST draw, W50 independent** | 0.54 / 0.69% | 0.54 / 0.69% | 0.56 / 0.71% | **0.56 / 0.71% (+2.9%)** |

The other readings (the five alone, all eight independent) are unchanged; all in the results
file. "B on the original draws" (B's fresh tally fed the original mirror-side W41n draws and
W50's mirror own run) reproduces all eight stored J3s8 readings exactly, so the fresh tally also
confirms tally-joint-1's tally code. P(W38, W39, W41n all fail) at r 0.5 / 1 / 2%: 0.500 / 0.166 /
0.007 -> 0.539 / 0.173 / 0.011.

## Reading (post hoc)

1. **The fix holds under an independent check.** A from-scratch implementation that takes the
   side from the gate's record and the outcome from the gate's own code gives the same per-draw
   statistics and booleans as the fixed code path; the old mirror-side numbers differ only by
   the sign of W41n's outcome. The sign test (synthetic panels with a known slope) shows the
   fresh code passes a known effect only on its predicted side and fails it on the mirror.
2. **Numbers:** only the J3s8 side reading moves (0.69% -> 0.71%); J3s8 is a fallback whose
   readings tally-joint-1 called not interpretable (failed marginals), and it stays so. No
   headline moves: tally-joint-1's headline (J3, 0.84%) and its lead's call (about 0.84-0.91%)
   stand.
3. **What it does not say:** nothing about any one mechanism; no verdict, count or rule change.

## Guess against result

B equals A exactly (**right**); A's t at r 0 exactly minus the original's (**right**); W41n's
J3s8 power at r 1% falls a few points (**wrong**: +2.1, within noise); J3s8 main stays 0.84%
(**right**); "W38 / W39 / W41n joint" rises a little (**right**); side r95 0.69-0.72%
(**right**: 0.71%); W41n's check-(b) row changes by under 2 SE (**wrong in a good way**: it moves
from five cells beyond 2 SE to none).

## Limits

- Post hoc in every sense (known fails, a post hoc variant, a bug found after the readings).
- B shares with A the union stack (data), the IAAFT and shared-phase generators and their seed
  streams: an error inside a generator would be shared. Neither generator carries a sign (they
  rank-remap to each market's real values), and B rebuilt the outer J3s8 draw itself.
- The other seven gates were not re-fitted independently: their stored per-draw summaries were
  re-tallied by B's fresh rule (d), and their adapters' sides checked against their records.
- Inherits tally-joint-1's limits (PS error model, rule (d) as the yardstick, J3s8's failed
  marginals).

## Do not redo

W41n's J3s8 joint draws on the correct side (1,000, tally-joint-1's seeds), by the fixed code
path and by an independent implementation; the J3s8 readings re-read on them.

## Follow-ups (not run)

- **DEEPER (general, small):** the same independent-reimplementation check for the bond gates of
  tally-3 / tally-6 (their adapters were checked by tally-6 through its own side check; a
  from-scratch fit of one bond gate would close the last code-path-only check).

## Rows in `tries.md`

One `note` row (the re-run, the independent check and the readings), not counted as a try of a
strategy or gate.

## Note 2026-12-09 (p8-slip-2): P8-origin inputs read after p8-exit-1

After p8-exit-1 (PR #406, merged 2026-12-08 10:21 UTC; the rule: no lane reads a P8-origin file) this lane read P8-origin files: it rebuilt the W50 and W53-W55 designs for its side check. Their loaded real t's are withdrawn (P8-origin, p8-exit-1) and kept only in a private note; their record t's stand; W56's loaded t stands (open IHPD dose; `research/p8-slip-2.md`). The J3s8 readings were computed before 08:55 UTC 2026-12-09 from cached null draws that include W53-W55's: they stay as recorded, marked provisional (CoS ruling 2026-12-09 13:27 UTC); nothing new may build on them and no decision may cite them.
