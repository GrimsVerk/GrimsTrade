# tally-7: of the eight gates landed since tally-6, two enter the equity tally (W115, R106b); no headline moves by more than 10%, the equity figures tighten 3-8% (common r without W41 0.64% -> 0.61%, IR with additions 0.227 -> 0.220); bond unchanged

**Readings provisional: rests on null draws built from a source copy now held for reproduction only; a re-tally without those gates is pending; direction of the correction: looser (conservative).** (p8-slip-2; see the note at the end.)

**Verdict: no SUMMARY headline moves by more than 10%. Only the equity family takes new gates
(W115 and R106b; W115 adds nothing to the main readings because its dose moves with two of the
quarterly five, so R106b makes the whole change). The equity readings tighten by 3-8%: common r
without W41 0.64% -> 0.61%, tally-2's eight plus R106b 0.84% -> 0.79%, equity IR 0.265 -> 0.256
(still "about 0.26"), with tally-5's additions 0.227 -> 0.220. The bond family takes no new gate
and does not move (1.73%, IR 0.380 / 0.401). Counting the two kill-only passes W114 / W117 as
passes (sensitivity) loosens the equity readings a lot (common r 0.58% -> 1.36%).**

WIDER / meta lane `tally-7`, 2026-12-08 (UTC; descriptive, **post hoc by construction**;
desktop cache). Branch `tally-7` (from `main` 7733302c, `main` merged after #482), PR #490.
Research only: no strategy, no new gate, **nothing re-scored, no verdict or count change, no
mechanism resurrected, nothing adopted**. No download (0 bytes, no network); new per-draw
summaries 1.4 MB in the local cache (`tally-7/`).

- Card [`cards/tally-7.md`](cards/tally-7.md), pushed before any number (cf681303).
- Code: `research/lib/tally7.py` (family table, adapters, checks, draws),
  `research/lib/tally7_report.py` (readings); offline tests `tests/test_tally7.py` (5).
- Checks: [`results/tally-7-check.md`](results/tally-7-check.md) (before any rate). Tables:
  [`results/tally-7.md`](results/tally-7.md), every number in `results/tally-7.json`.
- Compute: 2 processes x 1 BLAS thread, under 20 s per gate for 1,000 draws (only draws whose
  t passes need IAAFT / nested S); report about 1.5 minutes, one process.
- Merge state used: W112-W117 and R106b on `main`; **W117 (#482) and W118 (#475, 21:56 UTC)
  merged during the lane** (both merged into this branch); **W119 (#477) not merged: shown as
  pending only**, never in a number. W118 and W119 would not enter by the rules either way.

## In plain words

The tally asks: if every failed gate in a family had the same true effect, how big could that
effect be before so many fails in a row become unlikely? Eight new gate results have come in
since the last tally. Most of them do not belong in a tally family: four are single-market
(US-only) tests, one predicts market variance rather than returns, and two are passes, not
fails. Two new fails fit the equity family. Adding them makes the "ruled out" lines a little
tighter (3-8%), mostly through R106b; W115 tells us little new because its dose moves with two
of the older gates' doses. The bond family is untouched.

## Which family takes which gate (the families' own rules, card)

| Gate | Design | Result | Family |
|---|---|---|---|
| W112 cfo-survey | US only | FAIL | none (single market) |
| W113 survey-mfg | US only | FAIL | none (single market) |
| W114 sentiment-eu | 11-market panel, 12-month return | kill-only PASS | equity, as a pass (sensitivity only) |
| **W115** lending standards | US + Japan panel, next-quarter return, DK 2 | FAIL | **equity (enters)** |
| W116 maturity wall | US only | FAIL | none (single market) |
| W117 EC industry | W114's design, other dose | kill-only PASS | equity, as a pass (sensitivity only) |
| W118 ip-asknown (merged during the lane) | 17-market panel, outcome log realised variance | FAIL | none (variance outcome) |
| W119 fraud-revelation (pending) | US only | FAIL | none (single market); pending |
| **R106b** money as-known | 15-market JST outcome panel, one-year return, DK 2 | clean kill | **equity (enters)** |

No "survey / sentiment" family: the rules group by outcome class and panel design, not by dose
type, and a common effect across a US annual survey gate, a European country panel and a
variance outcome has no shared outcome or unit.

## Adapters and checks (before any rate)

- **Both adapters reproduce** the gate's own fit (W115 t -1.314568, gap 3e-15, 243 rows; R106b
  -2.677586 in gate orientation, gap 4e-16, 416 rows), every shifted calendar to 2e-14 with equal
  rows (W115's 40, R106b's 8 shown shifts), and the **side check** (adapter t on the fitter's side
  equal to -(predicted sign x record t): W115 -1.315 against -1.31, R106b +2.678 against +2.68),
  which does not go through any flip code.
- **W115's stated deviation:** its own calendars re-scale each country's shifted dose; the PS
  fitter shifts the k = 0-scaled dose. Gap between the two calendar sets at most 0.041 in t
  (median 0.009); the real t ranks 2 of 41 under both.
- **R106b on rule (d')** (its shifts were shown, not gating): its power is an upper bound, which
  leans every reading with R106b low (too tight).
- **Check E:** R106b with W39 +0.12 (431 cells: independent); no common cells with W38 or W41n
  (their spans end 1947 / 1958). **W115 with W56 +0.20** (232 US / Japan cells;
  with W53 and W54 the correlations are withdrawn, P8-origin, p8-exit-1; p8-slip-2): W115 enters
  by **min(F_five, q_W115)** (Frechet bound with the joint five), which stays as the conservative
  default; W55 withdrawn likewise, W59 -0.14. Since F_five is far below W115's own fail rate at
  every r, the bound means **W115 changes no main reading**; its independent value is shown in
  the sensitivity's "at most 0" column.

## Result 1: the two new gates (rule (d) / (d') power, %, 1,000 PS draws)

| Gate | rule | rows | Y | r 0 | r 0.5% | **r 1%** | r 2% | r 4% | r50 | IR at r 1% |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| W115 | d | 243 | 35.5 | 2.0 | 10.1 | **15.5** | 30.3 | 57.3 | 3.45% | 0.255 |
| R106b | d' | 416 | 33.0 | 1.9 | 12.7 | **21.0** | 38.6 | 69.0 | 2.71% | 0.305 |

Both keep their size (2.0 / 1.9% at r 0). Both are weak alone (single-gate r95 above the 4%
grid top); check A0 (per-draw V reproduces the cached t at r 0 and 1%) gap 0 for both.

## Result 2: every affected reading, current against new

Baseline: this lane's code without the new gates reproduces every current value (tally-6's
corrected readings, tally-joint-1's J3) exactly (largest gap 0).

| Family / record | Reading (95%; 90% in brackets) | current | **with W115, R106b** | change |
|---|---|---:|---:|---:|
| equity, common r (tally-3) | **without W41** (SUMMARY's working figure) | 0.64% (0.48%) | **0.61%** (0.45%) | -4.7% |
| | without W41, calibrated | 0.68% | 0.64% | -5.9% |
| | as carded (with W41) | 0.19% | 0.18% | -5.3% |
| | without W41, E-S2 bounds | 1.10% | 1.10% | 0 |
| equity, common r (tally-joint-1 / tally-2) | **J3 main, tally-2's eight x R106b** | 0.84% (0.65%) | **0.79%** (0.60%) | -6.0% |
| | tally-2's calibrated eight x R106b | 0.89% | 0.82% | -7.9% |
| | J3 S1 (W57 bounded with the five) x R106b | 1.00% | 0.93% | -7.0% |
| equity, IR (tally-4 / tally-5) | **eleven + the two** (SUMMARY's 0.26) | 0.265 (0.224) | **0.256** (0.215) | -3.4% |
| | **with tally-5's additions + the two** | 0.227 (0.188) | **0.220** (0.181) | -3.1% |
| | with additions, without W41 | 0.249 | 0.241 | -3.2% |
| | without W41 (ten + the two) | 0.291 | 0.281 | -3.4% |
| | with additions, E-S2 | 0.351 | 0.351 | 0 |
| bond (no new gate) | J2 joint r95 / r90 | 1.73% / 1.37% | 1.73% / 1.37% | 0 |
| | IR95 J2 six / with W74 | 0.401 / 0.380 | 0.401 / 0.380 | 0 |

R106b joins the J3 reading because it is a one-year panel gate in tally-1's sense; W115's
quarterly outcome keeps it out of J3. The E-S2 readings do not move (R106b joins the JST bounded
group, whose minimum it does not set; W115 the five's bounded block). **Monte Carlo error** of
the new readings (2,000 resamples of the two new gates' draws, the rest fixed): common r without
W41 0.60-0.61%, J3 x R106b 0.78-0.79%, IR with additions 0.219-0.221. **Leave one out** (25%
line): no single gate carries either IR reading (largest W39 +19% / +15%, W41 +10%, R53 +10%;
R106b +4% / +3%, W115 0%).

**Headline moves (card: more than 10%, or a change in the quoted rounding):** none by more than
10% (largest -7.9%). In the quoted rounding: equity common r without W41 0.64% -> **0.61%**;
tally-2's eight "about 0.84-0.91%" -> with R106b **about 0.79-0.82%**; equity IR "about 0.26"
stays (0.256); with additions 0.23 -> **0.22**. Bond "about 1.7%", IR "about 0.38 with W74, 0.40
without" stay.

## Result 3: the two passes counted (sensitivity, tally-1's S2 form)

P(at most k passes) with every gate outside the joint five independent (W115 too; "at most 0"
is then the all-fail reading):

| Reading (95%) | at most 0 | at most 1 | **at most 2** |
|---|---:|---:|---:|
| common r, without W41 + the two | 0.58% | 0.98% | **1.36%** |
| IR, with additions + the two | 0.213 | 0.290 | **0.345** |
| IR, eleven + the two | 0.247 | 0.330 | **0.397** |

Counting W114 and W117 as two passes in the same family more than doubles the common-r line
(0.58% -> 1.36%) and raises the IR line by about 60%. They are not independent (doses +0.65, same
outcome panel), so "at most 1" (0.98%, 0.290) is the fairer reading of one piece of evidence.
Both still await their replication (R114, #480; vintage check, #484); if R114 kills W114, the
main reading (all fails) is the right one again for that pair.

## Landed on `main` during the lane (not in any number here)

While this lane ran, `main` took more gates. They are outside the brief and in no number above;
by the same rules (assessed from the gate-null rows only):

- **R117** (#491, replication of W117 on 16 new EC survey countries, 12-month return panel):
  fails, **W117 is dead**. R117 would enter the equity family as a fail; W117 leaves the passes.
- **W114**: sentiment-eu-vintage-1 (#484) calls its own result "now moot" after a failed
  replication (R114, PR #480, open at the time of writing). If R114 stands, W114 leaves the
  passes too and R114 would enter the equity family as a fail.
- **W121 partisan-xc** (18-market panel, 12-month USD return, DK t; fails): would enter equity.
- **W120 fed-record-tone** (US bond excess return over trading days): outside (single market,
  day-level outcome).

So the passes sensitivity (Result 3) is largely superseded: with W117 killed (and W114 likely),
the all-fail readings of Result 2 are the right ones, and three to four more equity fails (R117,
W121, R114 if merged) are waiting for a catch-up tally that would tighten the equity lines
further.

**Lead's note (review, 2026-12-08, after the lane's numbers; changes no number above).** Since the
lane started, R114 (#480) killed W114 and R117 (#491) killed W117, so **both kill-only passes are
dead and the pass sensitivity (Result 3) is superseded**: the all-fail readings of Result 2 are
the ones to quote. W121 partisan-xc (#493, equity panel, fail), R117 and R114 belong to **tally-8**
and are in none of this lane's numbers. W122 tankan-xc (#492) is Japan only (single market): no
tally family.

## Reading (post hoc throughout)

1. **Small tightening, no headline change beyond 10%.** One more fail with about 21% power at r
   1% (R106b) lowers the equity lines by 3-8%, as expected from one weak gate. W115's dose moves
   with W56's (+0.20; its W53 / W54 correlations are withdrawn under p8-exit-1), so by the card's
   dependence rule it is bound with the quarterly five and adds no information beyond them.
2. **Proposed for SUMMARY (the lead decides):** equity common r without W41 **about 0.6%
   (0.61%)**; tally-2's eight with R106b **about 0.79-0.82%** (the eight alone stay 0.84-0.91%);
   equity IR **about 0.26 (0.256)**, with additions **0.22**; bond unchanged. Beside them: two
   kill-only passes in the equity family (W114, W117) are not in these numbers; counted as passes
   they loosen the equity line to about 1.0-1.4% (common r) or 0.29-0.35 (IR).
3. **What it does not say:** nothing about any one mechanism; no verdict, count or rule change.
   R106b's rule (d') power is an upper bound (no shift condition), so the R106b-driven moves lean
   low. R106 (same mechanism, JST, a fail) is not in any tally; adding it would tighten further
   but double-count one mechanism's evidence across overlapping data.

## Guess against result

Both adapters reproduce, W115's re-scale gap under 0.1 with the same rank (**right**: 0.041, rank
2 both); W115 power at r 1% 10-25% (**right**, 15.5%); R106b under 15% (**wrong**, 21.0%: the PS
draw replaces the real dose, so the real outcome's wrong-sign lean does not carry into the
draws); check E R106b under 0.20 (**right**, +0.12 / no overlap); W115 under 0.20 with the five
(**wrong**: +0.20 with W56; the W53 / W54 values withdrawn, P8-origin, p8-exit-1); without W41 0.58-0.63% (**right**,
0.61%); IR with additions 0.21-0.225 (**right**, 0.220); eleven 0.24-0.26 (**right**, 0.256); no
move above 10% (**right**); passes raise the readings by 15-40% (**wrong**: +62% IR, +134% common
r at "at most 2"); bond unchanged (**right**).

## Limits

- Post hoc in every sense (known results, a set defined after them).
- Check E uses W115's US / Japan cells only against the quarterly five's demeaned doses; the
  bound is conservative (it can only make the reading looser).
- New gates enter as independent factors of the other blocks except where check E binds;
  R106b's outcome panel overlaps W39's (JST years 1967-1999); its dose correlation with W39 is
  +0.12 but the shared outcome is not drawn jointly (as tally-3 did for W41n / W50).
- Only the brief's gates: panel fails landed between tally-5 and W112 (for example R106, R111,
  pooled gates among W99-W111) are not added; their family membership is not assessed here.
- Inherits the earlier tallies' limits (rule (d) as a uniform yardstick, PS error model, lag-0
  linear plant, grid top 4%).

## Do not redo

W115's and R106b's 1,000 PS draws (SEED 3627, gate index 20 / 21) and per-draw V; the equity
readings with them; the family assignment of W112-W119 and R106b.

## Follow-ups (not run)

- **WIDER (catch-up, tally-8):** assign every panel gate landed between tally-5 and W112 (R106,
  R111, W99 / R99, W105-W111 where pooled) and those landed during this lane (R117, W121, R114
  once merged) to a family by the same rules and re-read the equity tally; drop W117 (and W114 if
  R114 stands) from the passes.
- **When W119 merges:** nothing to do for the tallies (single market).

## Rows in `tries.md`

One `note` row (family assignment, the two gates' draws, the re-read readings), not counted as a
try of a strategy or gate. No gate row.

## Note 2026-12-09 (p8-slip-2): P8-origin inputs read after p8-exit-1

After p8-exit-1 (PR #406, merged 2026-12-08 10:21 UTC; the rule: no lane reads a P8-origin file) this lane read P8-origin files: it rebuilt the W53-W55 designs for check E (through `panelcycle1.load_gates`). The W115 cells with W53, W54 and W55 are withdrawn (P8-origin, p8-exit-1) and kept only in a private note; W115 stays bound with the five (the conservative default), so no reading changes through check E. W115-W56 stands: W56's dose is the open Dallas Fed IHPD series (`research/p8-slip-2.md`). The headline readings were computed before 08:55 UTC 2026-12-09 from cached null draws that include W50 and W53-W55's (built from P8-origin designs): they stay as recorded, marked provisional (CoS ruling 2026-12-09 13:27 UTC); nothing new may build on them and no decision may cite them; the bond readings are provisional too (W63, re-sourcing pending).
