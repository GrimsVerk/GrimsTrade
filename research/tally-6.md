# tally-6: tally-3's mirror-side plant fixed; on the correct side every headline moves by 0-6% (bond about 1.7% stays, now 1.73%; equity IR 0.26 stays, 0.265; bond IR 0.39 becomes 0.40); one sensitivity reading moves by just over 10%

DEEPER / meta lane `tally-6`, 2026-12-08 (UTC; descriptive, **post hoc by construction**; desktop
cache). Branch `tally-6` (from `main` 8b0850b), PR #409. Follow-up of tally-5 (#392) and its
reviewer. Research only: no strategy, no new gate, **nothing re-scored, no verdict or count
change, no mechanism resurrected, nothing adopted**. No download (0 bytes; no network; no Yahoo
request, the loaders read cached files as they are). New per-draw summaries 11 MB in the local
cache (`tally-6/`); tally-3's mirror-side draws stay untouched in `tally-3/`.

**In plain words.** A sign slip in tally-3's code meant that nine failed gates were tested for
the opposite of what they predicted. Fixed and re-run on exactly the same random draws, the gates
are a little *weaker* on the correct side (about 2 points of power less at r 1% on average; W41n
6 points less), so the "ruled out" lines move up a little: **no headline moves by more than 10%.**
The bond line goes from 1.66% to **1.73%** (still "about 1.7%"), the equity IR line from 0.262 to
**0.265**, the bond IR line from 0.393 to **0.401**, the bond-with-W74 line from 0.376 to
**0.380**. **One sensitivity reading moves by more than 10%:** tally-3's paired bond J draw goes
from 1.59% to 1.75% (+10.1%), so the bond range quoted beside the headline narrows from
1.5-1.8% to **1.6-1.8%**. W41, the most skewed dose, does not move at all (its power is 100% from
r 0.5% on either side).

- Card [`cards/tally-6.md`](cards/tally-6.md), pushed before any number (4a88733).
- Fix, tests and runner pushed before the first run (9a562f3): `research/lib/tally3.py`
  (`flip_of`, side check), `research/lib/tallyjoint1.py` (W41n's expected real t),
  `research/lib/tally6.py`, offline tests `tests/test_tally3.py` (+3) and `tests/test_tally6.py`
  (5); report module `research/lib/tally6_report.py` (3833e1d) before any power number.
- Checks: [`results/tally-6-check.md`](results/tally-6-check.md) (S3 before any run; S1 / S2 after
  the runs, before the report). Tables: [`results/tally-6.md`](results/tally-6.md), every number
  and all 148 compared readings in `results/tally-6.json`.
- Compute: 4-5 processes x 2 BLAS threads, about 23 minutes for all runs (W41 about 16 minutes),
  peak about 2 GB RSS in all (W41 1.1 GB); report about 6 minutes, one process.

## Lead's calls (Desktop lead 2026-12-07, after review, reversible by the owner)

- **Headlines quote the corrected values, as proposed:** bond partial R^2 **about 1.7%
  (1.6-1.8%)** at 95% (J2 1.73%, S4 1.60-1.84%, J 1.75%); equity IR **about 0.26** (0.265);
  bond IR **about 0.38 with W74, 0.40 without** (0.380 / 0.401); tally-5's robust-map ranges
  beside them read **equity 0.261-0.275, bond 0.396-0.422**. The mirror-side numbers stay in the
  older records as history under their correction notes.
- **Follow-up queued (small):** re-run tally-joint-1's J3s8 fallback with the corrected W41n
  draws.
- Counts unchanged by this lane.

## The bug and the fix

`panelpower1`'s fitter plants a negative slope and rule (d) asks b < 0 and t <= -2: its negative
side is the predicted side, so tally-3's stated convention is "gates predicted positive get y ->
-y". Its `load()` passed `sign(name)` (+1 for W41, W50 and the six bond gates; -1 for W41n) as the
flip, where flip -1 negates y: the reverse. All nine gates were planted and tested on the mirror
side. tally-3's reproduction check multiplied the same sign back in, so it reproduced the gates'
t perfectly and could not see it.

- **Fix:** `flip_of(name) = -sign(name)`, used by `load()`. The reproduction check now also asks
  that the adapter t carries the sign of -(predicted sign x record t), a condition that does not
  go through the flip code.
- **Tests that would have caught it** (`tests/test_tally3.py`): a toy gate with a known positive
  effect under a predicted-positive name (W41, W66), and one with a negative effect under W41n's
  name, must come out of the adapter with b < 0 and t <= -2 (rule (d)'s side), and the old
  convention must put them on the other side; and panel-power-1's plant (negative beta on the
  adapter's y) must be a positive effect on a predicted-positive gate's own outcome, with power on
  the gate's side rising with r (0 -> 5% -> 20% partial R^2) and equal to the adapter's.
- tally-joint-1's check expected W41n's real adapter t at +1.273 (the mirror); it now expects
  -1.273 (comment dated in the code).

## Checks (card)

- **S3 (fixed adapters reproduce):** all nine; adapter t equals the gate's own fit to 3e-14 and
  the record to its rounding, every shifted calendar to 1.3e-13 with equal rows, and the side
  check holds for all nine (W41 +1.74, W41n -1.27, W50 -0.39, W63 +0.70, W66 +1.59, W70 +2.49, W76
  -2.67, R76 -1.25, W78 +0.35 on the fitter's side). Checks E and 3 unchanged (doses unaffected).
- **S1 (same draws):** for all 16 draw sets (three equity PS, six bond J2, six bond J,
  tally-joint-1's W41n J3) the drawn doses' residual SD and the planted slopes equal the old runs'
  exactly (gap 0) and the new t at r 0 is exactly minus the old (gap 0).
- **S2 (planted shift unchanged):** t(0) - t(r) per draw equal to 1e-14 in all 16. So tally-4's
  r-to-IR map and tally-5's V ratios carry over unchanged; only the pass booleans move.
- **Baseline:** the same report code on the old draws reproduces every one of the 148 stored r / IR
  readings of tally-3, tally-4, tally-5 and tally-joint-1 exactly (largest gap 0).

## Result 1: per gate, correct side against mirror side (same 1,000 draws)

Rule (d) power, %, old / new; paired difference in points with its paired MC SE in brackets;
bond gates on the J2 joint draws.

| Gate | r 0 | r 0.5% | **r 1%** | r 2% | r 4% | max abs z | r50 old / new |
|---|---|---|---|---|---|---:|---|
| W41 | 2.0 / 1.9 | 100 / 100 | **100 / 100** | 100 / 100 | 100 / 100 | 0.2 | 0.07% / 0.07% |
| W41n | 2.2 / 2.0 | 19.4 / 15.0 (-4.4, 1.8) | **33.6 / 27.6 (-6.0, 2.4)** | 57.4 / 49.5 (-7.9, 2.7) | 83.8 / 81.5 | 3.0 | 1.65% / 2.03% |
| W50 | 2.2 / 2.0 | 26.4 / 23.7 | **45.7 / 44.6 (-1.1, 2.7)** | 73.8 / 73.8 | 94.2 / 95.7 | 1.5 | 1.12% / 1.16% |
| W63 | 1.9 / 2.1 | 20.4 / 21.8 | **37.9 / 36.1 (-1.8, 2.6)** | 63.4 / 64.3 | 89.2 / 90.5 | 0.9 | 1.45% / 1.40% |
| W66 | 1.0 / 2.0 | 12.9 / 12.7 | **25.9 / 22.9 (-3.0, 2.2)** | 50.0 / 43.3 (-6.7, 2.6) | 75.8 / 75.4 | 2.5 | 2.00% / 2.37% |
| W70 | 1.2 / 1.1 | 14.3 / 12.1 | **26.3 / 23.3 (-3.0, 2.2)** | 44.0 / 45.4 | 71.9 / 75.6 | 1.7 | 2.36% / 2.24% |
| W76 | 2.6 / 2.6 | 12.1 / 9.5 | **18.8 / 16.1 (-2.7, 1.9)** | 31.7 / 27.6 | 53.5 / 48.7 | 1.8 | 3.65% / > 4% |
| R76 | 3.3 / 2.3 | 13.2 / 12.2 | **19.5 / 19.3 (-0.2, 2.0)** | 34.3 / 33.2 | 59.3 / 55.8 | 1.3 | 3.30% / 3.42% |
| W78 | 2.0 / 2.1 | 9.2 / 9.5 | **15.0 / 14.6 (-0.4, 1.7)** | 23.6 / 24.4 | 43.8 / 41.0 | 1.1 | > 4% / > 4% |

Every gate keeps its size (1.1-2.6% at r 0 on the correct side). Mean difference over the nine
at r 0.5 / 1 / 2 / 4%: -1.3 / -2.0 / -1.9 / -0.8 points; only W41n (z 3.0 at r 2%) and W66 (z
2.5 at r 2%) move beyond about 2 SE. Single-gate r95: unchanged except W50 (> 4% -> 3.90%: its
rate at r 4% crosses 95%).

## Result 2: the reviewer's point (dose skew)

Per-market sample skewness of each dose's real values (the PS draw rank-remaps to them):

| Dose (gates) | markets | min | median | max | largest abs diff at any r (z) |
|---|---:|---:|---:|---:|---|
| W41 (0/1 events, 2.3% of cells) | 18 | +3.38 | **+7.52** | +18.90 | 0.1 pts (0.2) |
| W41n | 15 | -1.18 | **+0.84** | +4.09 | 7.9 pts (3.0) |
| W50 | 21 | -0.97 | -0.02 | +1.21 | 2.7 pts (1.5) |
| W63 | 7 | -0.47 | +0.03 | +0.66 | 1.8 pts (0.9) |
| W66 (W66, W70) | 7 | -1.32 | **+0.44** | +0.88 | W66 6.7 pts (2.5); W70 3.7 pts (1.7) |
| W76 | 4 | -0.69 | -0.24 | +0.59 | 4.8 pts (1.8) |
| R76 | 4 | -0.47 | +0.23 | +1.09 | 3.5 pts (1.3) |
| W78 | 4 | **-3.21** | -0.37 | +0.81 | 2.8 pts (1.1) |

**Reading (descriptive, eight doses, no test):** the reviewer's argument holds in direction: the
two gates that move beyond MC noise, W41n and W66, have the two clearly positive median skews
among the continuous doses (+0.84, +0.44), and the near-symmetric doses (W50, W63) move least.
But skew alone does not predict it: W78's one strongly skewed market (-3.2) leaves it within
noise, and W41, by far the most skewed, does not move because its power is saturated (100% from
r 0.5%) and its size is the same on both sides (2.0 / 1.9%). The mirror-side numbers were
therefore not "about the same by symmetry" for W41n and W66; for the rest they were, within MC
error.

## Result 3: every headline, old against new

"old" is the same report code on tally-3's mirror-side draws (equal to the stored value for all
148 readings); change = new / old - 1.

| Record | Reading | old | **new** | change |
|---|---|---:|---:|---:|
| tally-3 | bond J2 joint r95 (headline) | 1.66% | **1.73%** | +4.2% |
| tally-3 | bond J2 joint r90 | 1.34% | 1.37% | +2.2% |
| tally-3 | bond J2 S4 r95 5-95% | 1.51-1.77% | 1.60-1.84% | |
| tally-3 | bond J2 independent product r95 | 1.85% | 1.91% | +3.2% |
| tally-3 | bond J joint r95 (sensitivity) | 1.59% | **1.75%** | **+10.1%** |
| tally-3 | equity main as carded r95 (W41-driven) | 0.18% | 0.19% | +5.6% (one grid step) |
| tally-3 | equity without W41 r95 / r90 (post hoc) | 0.62% / 0.46% | **0.64%** / 0.48% | +3.2% / +4.3% |
| tally-3 | equity without W41, calibrated r95 | 0.66% | 0.68% | +3.0% |
| tally-3 | equity without W41, E-S2 bounds r95 | 1.10% | 1.10% | 0 |
| tally-3 | equity E-S2 bounds r95 | 0.22% | 0.22% | 0 |
| tally-4 | equity main IR95 / IR90 (eleven, headline) | 0.262 / 0.220 | **0.265** / 0.224 | +1.1% / +1.8% |
| tally-4 | equity E-S1 / E-S2 IR95 | 0.326 / 0.355 | 0.326 / 0.355 | 0 |
| tally-4 | equity without W41 IR95 | 0.288 | 0.291 | +1.0% |
| tally-4 | bond J2 IR95 / IR90 | 0.393 / 0.350 | **0.401** / 0.352 | +2.0% / +0.6% |
| tally-4 | bond independent IR95 | 0.419 | 0.429 | +2.4% |
| tally-4 | W41 single-gate IR95 | 0.671 | 0.670 | -0.1% |
| tally-5 | equity with additions IR95 / IR90 | 0.223 / 0.184 | **0.227** / 0.188 | +1.8% / +2.2% |
| tally-5 | equity with additions E-S2 / without W41 IR95 | 0.351 / 0.245 | 0.351 / 0.249 | 0 / +1.6% |
| tally-5 | bond with W74 IR95 / IR90 (headline) | 0.376 / 0.336 | **0.380** / 0.338 | +1.1% / +0.6% |
| tally-5 | equity main IR95 on A1 / A3 | 0.271 / 0.257 | 0.275 / 0.261 | +1.5% / +1.6% |
| tally-5 | bond J2 IR95 on A1 / A2 / A3 | 0.390 / 0.414 / 0.386 | 0.400 / 0.422 / 0.396 | +2.6% / +1.9% / +2.6% |
| tally-joint-1 | J3 main r95 / r90 (headline) | 0.84% / 0.65% | 0.84% / 0.65% | 0 |
| tally-joint-1 | side reading (W41n in the JST draw, W50) r95 | 0.66% | 0.67% | +1.5% |

Of the 148 readings compared (every r90 / r95 / IR90 / IR95 and per-gate IR95 in the four
reports), **one moves by more than 10%** (bond J, above), two by 5-6% (tally-3
equity as carded, +5.6%, one step of the 0.01% grid; bond J r90 +5.4%), the rest by 0-5%. The
E-S2 bounds do not move (they take the JST group's minimum, which W41n does not set). The
headline map range of tally-5's lead call becomes equity 0.261-0.275 (from 0.257-0.271) and bond
0.396-0.422 (from 0.386-0.414). tally-joint-1's headline does not move (W41n's outcome does not
enter W38 / W39's draws), as the card expected. Leave one out (read separately on the new draws):
equity main 0.265, largest W39 0.320 (+21%), W41 0.291 (+10%); bond J2 0.401, largest W76 0.463
(+15%); bond with W74 0.380, largest W76 0.441 (+16%); equity with additions 0.227, largest W39
0.263 (+16%). No reading is carried by one gate (the 25% rule) on the new draws either. tally-4's
S4 bootstrap: equity IR95 0.260-0.270, bond 0.384-0.421.

## Reading (post hoc throughout)

1. **The fix matters little for the readings but was real for two gates.** On the correct side
   the nine gates are, on average, about 2 points less powerful at r 1%, W41n 6 points and W66
   3 points (7 at r 2%); the failed-panel lines therefore move up (weaker) by 0-6%.
2. **Proposed headlines (taken by the lead, see "Lead's calls" above):** bond partial R^2
   **about 1.7%** stays (J2 1.73%, S4 1.60-1.84%, J 1.75%; range 1.6-1.8%); equity IR **about
   0.26** stays (0.265; 0.23 with the additions, optimistic); bond IR **about 0.38** with W74
   stays (0.380), 0.40 without W74; the equity "about 0.6-0.7% without W41" stays (0.64%,
   calibrated 0.68%).
3. **What it does not say:** nothing about any one mechanism; no verdict, count or rule changes.
   The mirror-side numbers are kept in the records as history with a correction note.

## Guess against result

S1-S3 pass (**right**); bond gates within 2 MC SE (**mostly right**: W66 2.5 SE at r 2%); bond J2
r95 moves < 5% (**right**, +4.2%), bond IR95s < 5% (**right**, +1-2%); W41 the largest move with
IR95 moving 5-20% (**wrong**: W41 does not move at all, saturated; W41n moves most); W41n a few
points (**right**, -6 at r 1%); W50 within noise (**right**); equity without W41 and tally-4
equity IR95 < 5% (**right**, +3.2% / +1.1%); tally-3 equity as carded < 10% (**right**, +5.6%);
tally-joint-1 headline unchanged and side < 5% (**right**); no headline > 10% (**right**, but one
sensitivity reading, bond J, +10.1%, not foreseen). Not foreseen: the correct side being
*weaker* on average.

## Limits

- **Post hoc** in every sense: the bug was found after the readings; every gate is a known fail.
- The per-gate differences are paired on the same draws, so their SE is small, but 9 gates x 5 r
  values are 45 comparisons: two beyond 2.5 SE is about what chance plus a modest real asymmetry
  gives; the skew reading is descriptive.
- tally-joint-1's J3s8 variant (a fallback reading) still holds W41n's mirror-side J3s8 draws;
  it is not a headline and was not re-run (follow-up).
- Inherits tally-1's to tally-5's limits (rule (d) as a uniform yardstick, the PS error model,
  lag-0 linear plant, the bond draw's conditioning on fixed outcomes, the grid top at 4%).

## Do not redo

tally-3's equity PS (W41, W41n, W50) and joint bond J2 / J runs on the correct side, 1,000 draws
each, same seeds (cache `tally-6/`); tally-joint-1's W41n J3 on the correct side; the re-reading
of every tally-3 / tally-4 / tally-5 / tally-joint-1 r / IR reading on them.

## Follow-ups (not run)

- **DEEPER (small):** re-run tally-joint-1's W41n J3s8 draws on the correct side (fallback
  reading only).
- **DEEPER (general):** any other lane that reused `tally3.load` or copied its adapter pattern
  (tally-5's own four additions use the stated convention; checked) should state its flip and
  test it with a known-effect toy, as here.

## Rows in `tries.md`

Two `note` rows (the fix, checks and per-gate runs; the re-read headlines), none counted as a
try of a strategy or gate.
