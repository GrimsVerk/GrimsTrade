# tally-12-joint: drawn jointly, the linked gates of tally-11-open's open set behave almost as if independent, and EVERY re-read equity reading TIGHTENS against tally-11-open's chain: horizon-matched common r without W41 0.63% -> 0.35%, J3 0.70% -> 0.44%, equity IR95 0.249 -> 0.192 (with additions 0.237 -> 0.175). Post hoc

**Verdict: every re-read reading tightens (post hoc, descriptive).** On tally-11-open's open gate set
(W50 and W53-W55 out, bound by the P8 custody rule), the linked gates' own stored draws were
re-paired so that their surrogate doses keep the real dose correlations, in place of the chained
Frechet bound. The joint fail rate sits next to the independent product. Horizon-matched equity
common r without W41 **0.35%** (tally-11-open's chain 0.63%, -44%; Monte Carlo 5-95% 0.33-0.37%),
J3 main **0.44%** (0.70%, -37%), equity IR95 eleven **0.192** (0.249, -23%), with additions
**0.175** (0.237, -26%). With the edges that re-pairing cannot reach bounded instead (post hoc):
0.35%, 0.51%, 0.196, 0.197; **still tighter on every reading**. About 40% of the common-r move
is a keying error, not the joint draw: tally-11-open's check E inherited tally-9's two-letter
market codes for W56 / W59, so W121-W56 was measured on US and Japan cells only (+0.219 on 143);
on all common markets it is **+0.030 on 2,406 cells** and binds nothing. The chain with that one
binding corrected already gives 0.46% (J3 0.50%, IR 0.232 / 0.221). **Per the brief, no SUMMARY
wording is proposed here: the lead decides.** No gate, no count change, nothing re-scored.

DEEPER meta lane `tally-12-joint`, 2026-12-09 (UTC; tally-11-open's DEEPER follow-up, the redo of
the withdrawn tally-10-joint on the open gate set). Branch `tally-12-joint`, PR #553. Research
only: no strategy, no new gate, **nothing re-scored, no verdict or count change, no mechanism
resurrected, nothing adopted**. No download (0 bytes, no network). The cache (`tally-12-joint/`)
holds computed cell values of the surrogate doses, the pairings, check E on ISO3 keys, the trace
and a read manifest.

- Card [`cards/tally-12-joint.md`](cards/tally-12-joint.md), pushed before any number (15912b26).
- Code: `research/lib/tally12joint.py` (open real doses by ISO3, regeneration and check R, cells,
  constrained re-pairing, audit hook), `research/lib/tally12joint_report.py` (trace, baseline,
  readings, checks); offline tests `tests/test_tally12joint.py` (10).
- Trace and checks: [`results/tally-12-joint-check.md`](results/tally-12-joint-check.md). Tables:
  [`results/tally-12-joint.md`](results/tally-12-joint.md); every number in
  `results/tally-12-joint.json`.
- Runs: every command under the lane's own audit hook (tally-11-open's rule plus the withdrawn
  `tally-10-joint/` cache); after #551 (`research/lib/p8audit.py`) merged during the lane, the
  whole chain (checkE, prep, match, trace, report) was re-run under `p8audit.py` as well (nothing
  refused): check E, the pairings, every hash and every reading are identical; only the per-run
  lists of opened input folders differ (the nodes ran in different process groups). The results
  committed are this second run's. GRIMSTRADE_P8_REPRODUCE unset throughout.
- Compute: regeneration 4 processes x 1 BLAS thread (a few minutes); matching seconds; the report
  (2,000 bootstrap resamples) about 25 minutes in one process.

## In plain words

The tally asks how large one common effect could be before so many failed gates in a row become
unlikely. When two gates' doses move together, their fails are not fully independent evidence.
tally-11-open handled this with the most cautious rule: for linked gates, count only the strongest
one. Several moderate links then chained most of the strong gates into one minimum. This lane
estimates the dependence instead: each gate keeps its own 1,000 simulated draws, and the draws are
paired across gates so that paired doses are as correlated as the real doses. The fails then turn
out nearly independent: correlated doses alone do not make the gates' test statistics co-move
much, because each statistic also depends on its own outcome and its own markets. One of the links
was also a coding slip (two-letter market codes). So the allowed common effect comes down a lot.
This is a re-reading of known fails, chosen after the chained numbers were seen.

## Trace (before any number)

Full table in `results/tally-12-joint-check.md`; per-file sha256 in the cache's
`tally-12-joint/manifest-read.jsonl`. **Every draw, dose and curve file read is byte-identical
to tally-11-open's manifest** (#545); two files not in that manifest (tally-11-open's own
`check-E-open.json`, `check-ok.json`) are hashed here. Nothing from W50 / W53-W55, `tally-2/`,
`tally-10-joint/`, tally-9's `check-E.json` or `results/tally-1.json` / `tally-2.json` /
`tally-joint-1.json` is read (the hook refuses them).

| Node | stored draws read (cache file; origin) | set sha256 | real dose rebuilt from (open loader) |
|---|---|---|---|
| F2 (W56, W59, J) | `tally-11-open/q2-W5[69]-J-NNN.npz` (tally11open.open_designs: IHPD, French returns; #545) | `5024f02c8d15d4de` (with J3) | `tally11open.open_designs`, ISO3 by full table |
| Q3 (W56, W59, J3) | `tally-11-open/q2-W5[69]-J3-NNN.npz` (same) | (with J) | same |
| W115 | `tally-calendar-adapters/W115-NNN.npz` (tallycaladapt.build_w115, lendstd1) | `7d60868cf0bb8578` | `tally7.load_w115` dose |
| R111, R106, W121 | `tally-8/<g>-NNN.npz` (tally8.load_new) | `7af1f710a232b055`, `b1c68492bc99be5a`, `86bcee9dd218237e` | `tally-8/dose-<g>.json` |
| R117 | `tally-calendar-adapters/R117-NNN.npz` (tallycaladapt.build_r117) | `499973b4125f1cc6` | `tally-8/dose-R117.json` |
| R114 | `tally-r114/R114-NNN.npz` (tallyr114.build) | `31e8650aeaac5bba` | `tally-8/dose-R114.json` |
| W39 (PS) | `panel-power-1/W39-PS-NNN.npz` (panelpower1.load, JST) | `5dcbb420b38093ee` (with J3) | `tally7.jst_dose` |
| JST3 (W38, W39, J3) | `tally-joint-1/W3[89]-J3-NNN.npz` (tallyjoint1 JST cluster) | in W38 / W39 sets | `tally7.jst_dose` |
| R106b | `tally-7/R106b-NNN.npz` (tally7.load_r106b) | `5acddc7f1977b22b` | `tally7.load_r106b` dose |
| W125 | `tally-9/W125-NNN.npz` (tally9.load_w125, JST) | `8256215f8414c480` | `tally-9/dose-W125.json` |
| R53, W64 | `tally-5/<g>-NNN.npz` (tally5.src_r53 / src_w64, JST) | `b517e696d836f0d5`, `57d1c86dd980cdc9` | `tally5.src_r53` / `src_w64` dose |
| marginals only (W38 PS, W57, W41, W41n, R64, k = 0 W115 / R117, A-files, hmap) | as tally-11-open's trace | all equal | - |

Input folders opened by the regeneration runs (designs and open real doses): data-long-4/jst,
data-long-4/french, french/2026-11-12, house-value-1/raw, data-wide-3/jkp, inputs-wide-1,
lending-standards-1, r111-1, sentiment-eu-1, sentiment-eu-rep-1, wide-25/parlgov. No P8 folder.

**Real doses** are rebuilt without `tally9_report.all_doses`; every market is keyed by ISO3
through one table (`tally12joint.ISO2_3`; three-letter codes upper-cased), and each design column
is keyed by its own market name with one exact period offset (no search across markets).

## Checks (before any reading; all pass except A on five edges, as guessed in part)

- **Baseline:** tally-11-open's own reading trees on this lane's inputs reproduce every value in
  `results/tally-11-open.json`, **largest gap 0**.
- **R (regeneration):** every node's regenerated surrogate doses give its stored t at r 0 to
  7e-15 (17 gate draw sets, 1,000 draws each).
- **Check E on ISO3 keys:** every edge of tally-11-open reproduces its recorded rho exactly
  **except W56-W121: +0.030 on 2,406 cells** (recorded +0.219 on 143, US / Japan only). The other
  monthly gates against the pair: R111-W56 +0.072 (977 cells), R111-W59 +0.031 (979), W121-W59
  +0.008 (3,000); R117 / R114 share no cell with the pair. **No new binding.** W56-W121 stays a
  matched edge at its corrected target (+0.03, in effect independent), as carded.
- **K:** each edge's target (cell code) equals its check-E value (dict code) to the shown digits.
- **A** (matched mean within 0.05 of the target, >= 80% of pairs within 0.10): passes on 8 of 13
  part-A edges. **Fails on R114-R117 (+0.28 against +0.57), R106-W39 (+0.14 / +0.30), R106-W64
  (-0.13 / -0.28), R106-R106b (+0.21 / +0.38) and W125-R53 (+0.17 / +0.23).** For all five **the
  real correlation lies beyond the most extreme pair that exists among the 1,000 x 1,000 draw
  pairs** (R114-R117 best pair +0.46, R106-W39 +0.27, R106-W64 -0.21, R106-R106b +0.31, W125-R53
  +0.30 with only 88% of pairs in band): these pairs share many cells, so random-pair correlations
  are tight (sd 0.05-0.12) and re-pairing cannot reach the real value. **These edges are
  under-represented in the joint reading and are bounded in the post hoc variant.** Part B (J3):
  the same R114-R117, R106-W39 (JST J3 draws), R106-R106b fail; the rest pass.
- **M:** every node's marginal from the tuples equals its own curve (gaps <= 6e-15). The IR mixes
  index the same stored draws (t gap 0).
- **I:** a random pairing gives the product within the Monte Carlo error (HM common r 0.35% / 0.34%,
  IR 0.191 / 0.189, with additions 0.169 / 0.170).
- **Matched t correlation at r 0** (part A): small for most edges; larger R114-R117 +0.37,
  R106-R106b +0.27, W125-R53 +0.25, R111-R117 +0.22, R106-W39 +0.21, and **W115-R111 -0.36**
  (positively correlated doses, negatively correlated t: the two gates predict opposite signs,
  so their fails tend not to coincide).

## Before / after (95%; 90% and every column in `results/tally-12-joint.md` / `.json`)

"Chain, ISO3 bindings" = tally-11-open's own Frechet chain with only the W121-W56 binding
corrected (a decomposition). "Bounded" = the post hoc variant with check-A-failed edges chained by
Frechet over joint parts.

| Reading | tally-11-open chain | chain, ISO3 bindings | product | **joint** | MC 5-95% | joint, A-failed edges bounded | joint vs chain | tightens? |
|---|---:|---:|---:|---:|---|---:|---:|---|
| **equity common r without W41, horizon-matched** | 0.63% | 0.46% | 0.34% | **0.35%** | 0.33-0.37% | 0.35% | **-44%** | **YES** |
| same, ordinary scale | 0.56% | 0.43% | 0.31% | 0.32% | 0.30-0.33% | 0.32% | -43% | **YES** |
| as carded (with W41), HM | 0.10% | 0.10% | 0.08% | 0.09% | | 0.09% | -10% | **YES** |
| without W41, new gates without R111 (post hoc), HM | 0.57% | 0.46% | 0.39% | 0.40% | | 0.46% | -30% | **YES** |
| **J3 main** | 0.70% | 0.50% | 0.42% | **0.44%** | 0.42-0.45% | 0.51% | **-37%** | **YES** |
| J3 S1 | 0.80% | 0.55% | 0.46% | 0.48% | | 0.57% | -40% | **YES** |
| **equity IR95 eleven** | 0.249 | 0.232 | 0.189 | **0.192** | 0.187-0.196 | 0.196 | **-23%** | **YES** |
| equity IR95 ten (without W41) | 0.271 | 0.253 | 0.204 | 0.206 | | 0.211 | -24% | **YES** |
| **equity IR95 with additions** | 0.237 | 0.221 | 0.170 | **0.175** | 0.170-0.180 | 0.197 | **-26%** | **YES** |
| IR95 with additions, without W41 | 0.258 | 0.241 | 0.182 | 0.188 | | 0.214 | -27% | **YES** |

MC of the bounded variant: HM common r 0.34-0.37%, J3 0.49-0.53%, IR eleven 0.191-0.200, with
additions 0.192-0.202. Every 90% reading tightens too. tally-11-open's MC (0.62-0.65%, J3
0.68-0.71%, IR 0.246-0.252 / 0.234-0.239) does not overlap any joint or bounded interval.

**Not re-read** (tally-11-open's values stand): the calibrated readings (0.65%; tally-2's set
0.61%), E-S2 (1.52% / 0.474). Bond untouched.

**Leave one out** (25% line), joint HM common r without W41 (0.35%): carried by **W121** (+29%,
now an independent strong fail) and by the linked component as a whole (dropping all twelve
nodes: 2.52%); W125 +20%, F2 +17%, R111 +14%, the rest under 10%. IR eleven (0.192): no single
gate (largest W125 and W39 +10%).

## Reading (post hoc throughout)

1. **Every re-read reading tightens against tally-11-open.** This is stated plainly, as the brief
   asks. It is a re-reading of known fails, chosen after the chained numbers were seen, on a
   method (selection among stored draws) whose dependence is partly under-reached (five edges).
2. **Two separate causes.** (a) A keying error: W121-W56 was a US / Japan artefact of two-letter
   codes, inherited by tally-11-open's check E; correcting only that moves the chain from 0.63%
   to 0.46% (J3 0.70% to 0.50%). (b) The joint draw: replacing the remaining Frechet minima by the
   re-paired joint fail rate moves 0.46% to 0.35% (J3 0.50% to 0.44%; IR 0.232 to 0.192).
3. **The under-reached edges matter little for common r, more for J3 and IR with additions.**
   Bounding them instead leaves the HM common r at 0.35% but puts J3 at 0.51% and IR with additions
   at 0.197, because R106's links (W39, W64, R106b) and W125-R53 sit in those readings. The
   honest range on this method is therefore joint to bounded: common r 0.35%, J3 0.44-0.51%, IR
   eleven 0.192-0.196, IR with additions 0.175-0.197. Both ends are below tally-11-open.
4. **What it does not say:** nothing about any mechanism; no verdict, count or rule change.
   Whether SUMMARY should quote the chain, the joint or a range is for the lead.

## Guess against result

Check R passes (**right**); check A fails on the R106 edges, W125-R53 and the R114 edges (**partly
right**: R114-R117 fails, R114's other three pass); W121-W56 falls to about +0.03 (**right**,
+0.030); joint HM common r 0.40-0.48% (**wrong**, 0.35%, lower); bounded 0.45-0.55% (**wrong**,
0.35%); J3 0.50-0.58% (**wrong**, 0.44%); IR eleven 0.21-0.23 (**wrong**, 0.192); IR with
additions 0.20-0.22 (**wrong**, 0.175); most readings tighten (**right**: all do); MC width under
0.03 points (**wrong**, narrowly: 0.04 points, 0.33-0.37%).

## Limits

- Post hoc in every sense: known gates, known readings, the method chosen after the chain was seen.
- Re-pairing selects among existing draws; it cannot create a pair more correlated than any that
  exists. Five edges are under-reached (above); the bounded variant is the guard, itself post hoc.
- Matching on dose correlation is a proxy for joint draws of the gates' data; the t dependence it
  induces is shown per edge but not validated against a true joint simulation here (no open joint
  draw exists for these cross-calendar pairs).
- Inherits tally-11-open's limits (horizon map, grid top 4%, the pair's own union calendar) and
  its custody drop (W50, W53-W55 out).
- The audit hooks match P8 paths by folder and file name; the trace's loader inputs show no P8
  folder.

## Do not redo

The ISO3 check E of the open set, the regeneration and cells of the twelve part-A and five part-B
nodes (cache `tally-12-joint/prep-*`), the pairings (`match-*.json`).

## Follow-ups (not run)

- **DEEPER:** a true joint simulation (shared phases across calendars) for the five under-reached
  edges, so the bounded variant can be dropped or confirmed.
- **WIDER:** W121's carrying role (it now counts as an independent strong fail): a leave-W121-out
  sensitivity is in the results; a review of W121's own null may be worth a look.
- tally-9's and tally-11-open's records carry the W121-W56 artefact; a one-line correction note
  there is for the lead.

## Rows in `tries.md`

One `note` row (the joint re-reading), not a try of a strategy or gate. No gate row, no count
change.
