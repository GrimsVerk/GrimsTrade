# tally-11-open: without W50 and W53-W55, on open-built inputs and draws only, every equity reading loosens or stays; none tightens. Horizon-matched common r without W41 0.47% -> 0.63%, J3 0.58% -> 0.70%, equity IR95 0.224 -> 0.249 (with additions 0.213 -> 0.237); E-S2 and the reading with W41 unchanged

**Verdict: the custody re-tally loosens the equity "ruled out" lines by about 10-35%, and no
reading tightens.** With W50 and W53-W55 out (bound by the P8 custody rule, not by evidence),
W56 and W59 on rebuilt open draws, and every gate on one yardstick (R117, W115 and R114 on the
per-calendar adapter): horizon-matched common r without W41 **0.63%** (tally-9 0.47%, +34%),
J3 **0.70%** (0.58%, +21%), equity IR95 **0.249** (0.224, +11%), with tally-5's additions
**0.237** (0.213, +11%). E-S2 (1.52% / 0.474) and the reading with W41 (0.10%) do not move.
The custody drop alone gives the same numbers to the shown digits: the per-calendar R117 /
W115 draws and R114 change nothing (they sit inside Frechet minima set by other gates).
**This is a post hoc re-reading forced by a data-custody rule, not a new test.**

Meta lane `tally-11-open`, 2026-12-09 (UTC; CoS ruling 13:27 UTC; lead amendment after #546).
Branch `tally-11-open`, PR #545. Research only: no strategy, no new gate, **nothing
re-scored, no verdict or count change, no mechanism resurrected, nothing adopted**. No download
(0 bytes, no network). New per-draw summaries of the pair (160 batches, a few MB) and small
JSON files are in the local cache (`tally-11-open/`). GRIMSTRADE_P8_REPRODUCE unset in every
run; p8-slip-2 (#542) is not on main, so every run used this lane's own audit hook
(`tally11open.guard`), which refuses any P8 path (#542's rule plus the denies in the card).

- Card [`cards/tally-11-open.md`](cards/tally-11-open.md), pushed before any number (c933661f);
  amendment (one yardstick, R114 in) pushed before any reading (63aae898).
- Code: `research/lib/tally11open.py` (audit hook, open loader of W56 / W59, the pair's J and J3
  draws, checks), `research/lib/tally11open_report.py` (trace, check E on open doses,
  readings); offline tests `tests/test_tally11open.py` (8).
- Checks and trace: [`results/tally-11-open-check.md`](results/tally-11-open-check.md) (before
  any reading). Tables: [`results/tally-11-open.md`](results/tally-11-open.md); every number in
  `results/tally-11-open.json`.
- Compute: 2 processes x 1 BLAS thread; the pair's 4 x 1,000 draws took about 6 minutes.

## In plain words

The tally asks how big a common true effect could be before so many failed gates in a row
become unlikely. Four of those gates (W50, W53, W54, W55) were built from data we may now use
only to re-check their own results, so they leave the tally. Their recorded fails still stand;
we just cannot use their simulations. Two more gates (W56, W59) used open data but had been
simulated together with the four, so their simulations were redone from the open data alone.
With fewer failed gates the allowed effect is larger: about a third larger on the common-r
yardstick and about a tenth larger on the IR yardstick. Nothing got tighter.

## Gate set

| Gate | status | why |
|---|---|---|
| W50 | **out (bound)** | patent counts, P14 via P8; no open copy (#541) |
| W53, W54, W55 | **out (bound)** | BIS series via P8's dated vintages; no open vintage archive (#541) |
| W56 | in, **rebuilt draws** | dose open (Dallas Fed IHPD, Ken French returns); every stored draw touched P8 (tally-2's union calendar spans W53-W55, tally-joint-1 fills it from their doses, the old loader `panelcycle1.load_gates` loads W53-W55 first) |
| W59 | in, **rebuilt draws** | dose open (IHPD real disposable income); its only stored draws are joint with W53-W56 |
| R117, W115 | in, per-calendar draws (#546) | one yardstick (lead) |
| R114 | in, own per-calendar draws (tally-r114) | one yardstick (lead); added last, as tally-r114's reading B |
| W38, W39, W57, W41, W41n, R106b, R106, R111, W121, W125; R53, W64, R64 (additions) | in, stored draws | traced below |

## Checks (before any reading; all pass)

- **Open designs of the pair** (no W53-W55 loader called): W56 t -2.237796 (own fit gap 0;
  record -2.24; #541's twelve-decimal -2.237795940432), 2,615 rows; W59 t -0.229419 (gap
  3e-16; record -0.23), 3,030 rows.
- **Dependence kept** (pooled W56-W59 dose correlation, real +0.033): J draws +0.018, J3 draws
  +0.017 (within 0.10). Union calendar 196 quarters, 18 markets.
- **Years on tally-4's map:** W56 37.75, W59 45.25, equal to tally-4's recorded values.
- **Check E on open doses:** every pair tally-7, tally-9 and tally-r114 recorded is
  recomputed and **equals its record** to the shown digits. **W115 stays bound with W56**
  (+0.201 on 232 cells; with W59 -0.137, independent), so tally-7's fixed factor min(F5, W115)
  becomes min(F2, W115). Cross-calendar bindings kept: R111-W115 (+0.45), W121-W56 (+0.22),
  R117-R106 (+0.23); R114 with R117 (+0.574), R111 (-0.313), W39 (+0.377), R53 (-0.285); W125
  with R53 (+0.23). Every pair with W50 / W53-W55 is gone. tally-8's stored bindings hold no
  pair with them (checked in code).

## Trace of every draw set read

The full table, with globs, is in `results/tally-11-open-check.md`; per-file sha256 in the
cache's `manifest-read.jsonl`. "Inputs" = the cache folders the gate's design loader opened
when run in a fresh process under the audit hook. No loader touched a refused path.

| Gate set | draw files | files | set sha256 | design built by | inputs opened |
|---|---|---:|---|---|---|
| W56, W59 (rebuilt) | tally-11-open/q2-W5[69]-J-*, -J3-* | 160 | `5024f02c8d15d4de` | tally11open.open_designs | data-long-4/french, french/2026-11-12, house-value-1/raw |
| W38 | tally-1/W38-PS-*, tally-joint-1/W38-J3-*, tally-5/A-W38 | 81 | `ed5facb42f39d7c0` | tally1.load | data-long-4/jst |
| W39 | panel-power-1/W39-PS-*, tally-joint-1/W39-J3-*, tally-5/A-W39 | 81 | `5dcbb420b38093ee` | panelpower1.load | data-long-4/jst |
| W57 | tally-1/W57-PS-*, tally-5/A-W57 | 41 | `34726ae86f2aa0e0` | tally1.load (W57 branch) | data-long-4/french, wide-33/wb |
| W41 | tally-6/W41-PS-*, tally-5/A-W41 | 41 | `a95d070c3ab6a02e` | tally3.load | data-long-4/french, wide-25/parlgov |
| W41n | tally-6/W41n-PS-*, -J3-*, tally-5/A-W41n | 81 | `3299cf7e86390829` | tally3.load | data-long-4/jst, wide-25/parlgov |
| W115 | tally-calendar-adapters/W115-*, A-W115 | 41 | `7d60868cf0bb8578` | tallycaladapt.build_w115 | data-wide-3/jkp, french/2026-11-12, lending-standards-1 |
| W115, k = 0 (decomposition only) | tally-7/W115-*, A-W115 | 41 | `f08bde519c6d96f0` | tally7.load_w115 | as above |
| R106b | tally-7/R106b-*, A-R106b | 41 | `5acddc7f1977b22b` | tally7.load_r106b | data-long-4/jst, inputs-wide-1 |
| R106 | tally-8/R106-*, A-, dose- | 42 | `b1c68492bc99be5a` | tally8.load_new | data-long-4/jst |
| R111 | tally-8/R111-*, A-, dose- | 42 | `7af1f710a232b055` | tally8.load_new | data-wide-3/jkp, r111-1 |
| R117 | tally-calendar-adapters/R117-*, A-; tally-8/dose-R117 | 42 | `499973b4125f1cc6` | tallycaladapt.build_r117 | data-wide-3/jkp, inputs-wide-1, sentiment-eu-1, sentiment-eu-rep-1 |
| R117, k = 0 (decomposition only) | tally-8/R117-*, A- | 41 | `4dea11d6312f2a2a` | tally8.load_new | as above |
| R114 | tally-r114/R114-*, A-; tally-8/dose-R114 | 42 | `31e8650aeaac5bba` | tallyr114.build | as R117 |
| W121 | tally-8/W121-*, A-, dose- | 42 | `86bcee9dd218237e` | tally8.load_new | data-long-4/french, wide-25/parlgov |
| W125 | tally-9/W125-*, A-, dose- | 42 | `8256215f8414c480` | tally9.load_w125 | data-long-4/jst |
| R53 | tally-5/R53-*, A- | 41 | `b517e696d836f0d5` | tally5.src_r53 | data-long-4/jst |
| W64 | tally-5/W64-*, A- | 41 | `57d1c86dd980cdc9` | tally5.src_w64 | data-long-4/jst |
| R64 | tally-5/R64-*, A- | 41 | `7ac0a9d204f0c819` | tally5.src_r64 | insure-2/raw-2026-11-18, reversal-3rd-1/bis |
| shared | tally-8/check-ok.json, tally-5/check-ok.json, tally-9/hmap.json | 3 | `b94f96e904cadc98` | - | - |

Not read: the tally-2 cache, tally-joint-1's quarterly-cluster files, any file named after
W50 / W53-W56 / W59 outside this lane's `q2-` files, tally-9's `check-E.json`,
tally-r114's `check-E-cross.json`, `results/tally-1.json`, `tally-2.json`,
`tally-joint-1.json`. The report run opened only these cache folders: data-long-4, french,
house-value-1, panel-power-1, tally-1, tally-5, tally-6, tally-7, tally-8, tally-9,
tally-11-open, tally-calendar-adapters, tally-joint-1, tally-r114.

## Before / after (95%; 90% and every variant in `results/tally-11-open.md`)

tally-9's numbers are its recorded ones (provisional under the P8 rule). "Custody drop alone" =
the same set with tally-9's k = 0 draws for R117 / W115 and no R114.

| Reading | tally-9 | **tally-11-open** | change | tightens? | custody drop alone |
|---|---:|---:|---:|---|---:|
| equity common r without W41, horizon-matched (SUMMARY's working figure) | 0.47% | **0.63%** | **+34%** | no | 0.63% |
| same, cross-calendar links ignored (tally-9's lower end, post hoc) | 0.33% | **0.41%** | +24% | no | 0.41% |
| same, ordinary (no horizon map) | 0.47% | 0.56% | +19% | no | 0.56% |
| same, new gates without R111 (post hoc) | 0.47% | 0.57% | +21% | no | 0.57% |
| without W41, calibrated | 0.50% | 0.65% | +30% | no | 0.65% |
| without W41, E-S2 bounds | 1.52% | 1.52% | 0% | no | 1.52% |
| as carded (with W41) | 0.10% | 0.10% | 0% | no | 0.10% |
| **J3 main** | 0.58% | **0.70%** | **+21%** | no | 0.70% |
| J3 main, links ignored (post hoc) | 0.41% | 0.48% | +17% | no | 0.48% |
| J3 S1 (W57 bounded with the pair) | 0.65% | 0.80% | +23% | no | 0.80% |
| tally-2's calibrated set (now six) | 0.58% | 0.61% | +5% | no | 0.61% |
| **equity IR95 "eleven"** (now seven of the eleven, plus W115 / R106b / new gates) | 0.224 | **0.249** | **+11%** | no | 0.249 |
| equity IR95 without W41 | 0.244 | 0.271 | +11% | no | 0.271 |
| **equity IR95 with additions** | 0.213 | **0.237** | **+11%** | no | 0.237 |
| IR95 with additions, without W41 | 0.232 | 0.258 | +11% | no | 0.258 |
| IR95 with additions, E-S2 | 0.474 | 0.474 | 0% | no | 0.474 |
| bond (not touched) | 1.73% / 0.380 / 0.401 | not re-read | - | - | - |

**No reading tightens** (the code flags any fall of a ruled-out level; none, in the main set and
in the custody-only set).

**Monte Carlo error** (2,000 resamples of the rebuilt pair's J and J3 draws and of R106, R111,
R117, W121, W125, R114, W115; the rest fixed; 5% / median / 95%): horizon-matched common r
without W41 0.62 / 0.63 / 0.65% (tally-9 0.46 / 0.47 / 0.48); ordinary 0.55 / 0.56 / 0.58%;
J3 main 0.68 / 0.70 / 0.71% (0.57 / 0.58 / 0.59); IR eleven 0.246 / 0.249 / 0.252 (0.222 /
0.224 / 0.226); IR with additions 0.234 / 0.237 / 0.239 (0.212 / 0.213 / 0.215). The moves
are far outside the Monte Carlo error.

**Leave one out** (25% line): the horizon-matched common r without W41 (0.63%) is **carried by
W125** alone (+41% when left out; tally-9: the joint five and W125). The pair +10%, W57 +14%,
W39 +11%, the rest under 10%; R106, R111, R117, W121, W115, R114 0% (inside the chained
minimum). IR eleven: no single gate (largest W125 +16%, W41 +9%); IR with additions: no single gate
(largest W39 and W41 +9%).

## Reading (post hoc throughout)

1. **The removed gates carried a real share of the equity tally.** Without them the common-r
   line loosens by a third and J3 by a fifth. The IR line moves less (+11%); this lane does not
   decompose why.
2. **The direction is as expected, and nothing tightens.** E-S2 (both yardsticks) does not
   move: the removed gates did not set its minima. The reading with W41 does not move at 95%
   (0.10%) and loosens at 90% (0.07% -> 0.08%).
3. **The yardstick change is neutral here.** R117 and W115 on the per-calendar adapter and R114
   in change no reading to the shown digits: all three sit inside minima set by stronger gates
   (R111-W115-F2 chain; R114 below R117 at small r). The custody drop accounts for the whole
   move.
4. **W125 now carries the horizon-matched headline alone.** The rebuilt pair (all-fail 0.32 at r 1%)
   replaces the joint five, so the reading leans
   more on one gate. Without W125 the headline would be about 40% looser (0.89%).
5. **What it does not say:** nothing about any mechanism; W50 and W53-W55's recorded fails stand.
   No verdict, count or rule change.

## Review re-run under #542's guard (2026-12-09)

After p8-slip-2 (#542) merged, origin/main was merged into this branch and `checkE`, `report` and
`check` were re-run in fresh processes with `snaps.p8_guard` active and GRIMSTRADE_P8_REPRODUCE
unset: `check-E-open.json`, `check-ok.json` and `results/tally-11-open.json` are byte-identical
(the results page differs only in its time stamp). An independent rebuild of W56 / W59 under a
separate audit hook and call profiler called no W53-W55 loader, opened only data-long-4, french
and house-value-1, and gave t -2.237796 (2,615 rows) and -0.229419 (3,030 rows); J batch 7 of W56
and J3 batch 11 of W59 regenerate identically; every trace set sha256 matches the files on disk.

SUMMARY now quotes this re-tally in the CoS's wording: IR95 about 0.25 (with additions about
0.24); common r without W41 about 0.4 to 0.65%, headline 0.63%; J3 about 0.5 to 0.7%.

## Proposed SUMMARY wording (the lead decides; SUMMARY quotes only this re-tally once it merges)

"Equity tally on open-built gates only (tally-11-open, post hoc custody re-tally: W50 and
W53-W55 out under the P8 rule, W56 / W59 re-simulated from open data, every gate on one
yardstick): equity IR95 **about 0.25 (0.249)**, with tally-5's additions **about 0.24
(0.237)**. For comparison, equity common r without W41 on one yearly scale **about 0.4-0.6%**
(0.41% with the cross-calendar links ignored, 0.63% with them bounded); J3 **about 0.5-0.7%**
(0.48% / 0.70%). These replace tally-9's 0.22 / 0.21, 0.33-0.47% and 0.41-0.58%, which rested
on P8-built draws. Bond unchanged (about 1.7%, IR 0.38 / 0.40; its P8 yields are a separate
item)."

## Guess against result

Designs reproduce (**right**); dependence within 0.10 (**right**); W115 stays bound with W56
(**right**, +0.201); horizon-matched common r 0.55-0.70% (**right**, 0.63%); J3 0.70-0.90%
(**right**, at the edge: 0.70%); IR eleven 0.24-0.28 (**right**, 0.249); IR with additions
0.23-0.26 (**right**, 0.237); E-S2 moves least (**right**, 0); no reading tightens (**right**).

## Limits

- Post hoc in every sense: known gates, known readings; only the set changed, by a custody rule.
- The stored draws of the kept gates are traced by what their current loaders open, not by
  re-generating every draw; their earlier lanes checked each draw set against its loader
  (check A0 and the stored S draws). The audit hook matches P8 paths by folder name and by
  #542's file-name rule; a P8-built file stored under an unrelated name in an unlisted folder
  would not be caught by the hook (the trace's loader inputs show none).
- The pair's J draws are on the pair's own union calendar (196 quarters), so they are not the
  five's draws minus three; the J / J3 marginals of W56 differ (41% against 34% at r 1%), as
  tally-2's check 5 found for the five. CAL now calibrates to the J3 (own-span) marginals,
  because tally-1's own runs of W56 / W59 are not read.
- Inherits tally-9's limits (Frechet chain as an upper bound, PS plant, horizon map, grid top 4%).

## Do not redo

The open loader of W56 / W59, their 1,000 J and 1,000 J3 draws each (tally-2's / tally-joint-1's
seeds on the pair's calendar), check E on open doses (every kept pair), the trace.

## Follow-ups (not run)

- **DEEPER:** if an open, vintage-faithful copy of the BIS series appears (#541), W53-W55 could
  re-enter on open draws; until then they stay out.
- **DEEPER:** tally-9's joint simulation of the cross-calendar linked gates (now: the pair,
  W115, R111, W121; R117 with R106) would replace the chained bound by an estimate.
- **WIDER:** bond family custody (its P8 ten-year yields) after the hand-download item of #541.

## Rows in `tries.md`

One `note` row (the custody re-tally), not a try of a strategy or gate. No gate row, no count
change.

## Correction 2026-12-09 (tally-12-joint, #553): W121-W56 binding

Check E here inherited tally-9's two-letter market codes for W56 / W59 (only US and JP were
mapped to ISO3, and W121 has no US market), so W121-W56 was measured on Japan cells only (+0.22
on 143). With every
market keyed by ISO3 it is **+0.030 on 2,406 cells** and does not bind; every other kept pair
reproduces, and no new pair binds (`research/tally-12-joint.md`). With only that binding
corrected, this record's chain gives horizon-matched common r without W41 0.46%, J3 0.50%, IR95
0.232 / 0.221 (a post hoc decomposition, not carded). The readings above stay as recorded, and
SUMMARY keeps relying on them (CoS ruling 2026-12-09 19:30 UTC); no decision, guard or bar may
use the tighter figures.
