# tally-12-joint: drawn jointly, the linked gates of tally-11-open's open set come out near independent (common r 0.35%), but re-pairing under-reaches five links and every reading depends on which links are bounded: 0.35% to 0.70%. Post hoc; SUMMARY relies on the most cautious reading (every link bounded: common r 0.70%, IR95 0.275 / 0.321; J3 tally-11-open's chain 0.70%)

**Verdict (corrected after review, post hoc, descriptive): the tighter numbers are not to be
relied on.** On tally-11-open's open gate set (W50 and W53-W55 out, bound by the P8 custody rule),
the linked gates' own stored draws were re-paired so that their surrogate doses keep the real dose
correlations, in place of the chained Frechet bound. The plain joint reading sits next to the
independent product (horizon-matched equity common r without W41 **0.35%**, J3 0.44%, IR95 0.192 /
0.175), but five links are under-reached by re-pairing. With them bounded (review-corrected
variant) the readings are **common r 0.45% (ordinary scale 0.39%), J3 0.51%, IR95 eleven 0.251,
with additions 0.292**. A separate keying error is real: tally-11-open's check E inherited
tally-9's two-letter market codes for W56 / W59, so W121-W56 was measured on Japan cells only
(+0.219 on 143; only US and JP were mapped, and W121 has no US market); on all common markets it is **+0.030 on 2,406 cells** and binds nothing;
tally-11-open's own chain with only that corrected gives common r 0.46%, J3 0.50%, IR 0.232 / 0.221
(a decomposition, **not carded**, post hoc).

**Joint-simulation figure quoted (post hoc; the looser of the ISO3-keyed chain and the bounded
variant):** horizon-matched equity common r without W41 **0.46%**, J3 **0.51%**. It is not the
most cautious reading: bounding every link (no joint part) gives **0.70%** (ordinary 0.70%; IR95
0.275, with additions 0.321), looser than tally-11-open's own chain (0.63%; 0.249 / 0.237),
because that chain multiplies some linked gates as independent (Reading 3, second review of
#553). For J3, bounding every link gives 0.64%, below the chain's 0.70%.
**Use (CoS ruling R2, 2026-12-09, replacing the 19:30 UTC ruling):** SUMMARY relies on the
**most cautious** reading: every one of the 13 links bounded by Frechet (this lane's code,
`allfrechet`, post hoc): horizon-matched common r without W41 **about 0.70%**, equity IR95 **about
0.275 (with additions about 0.32)**. For J3 the all-Frechet reading (0.64%) is below
tally-11-open's chain, so J3 relies on the chain's **0.70%**. Beside them, each named:
tally-11-open's chain (0.63%; IR 0.249 / 0.237) and the joint simulation (0.46%; J3 0.51%).
**No decision, guard or bar may use the tighter figures** (anything below the relied-on reading:
the chain, the joint, the bounded and the ISO3-chain readings of this lane). No gate, no count change, nothing re-scored.

DEEPER meta lane `tally-12-joint`, 2026-12-09 (UTC; tally-11-open's DEEPER follow-up, the redo of
the withdrawn tally-10-joint on the open gate set). Branch `tally-12-joint`, PR #553. Research
only: no strategy, no new gate, **nothing re-scored, no verdict or count change, no mechanism
resurrected, nothing adopted**. No download (0 bytes, no network). The cache (`tally-12-joint/`)
holds computed cell values of the surrogate doses, the pairings, check E on ISO3 keys, the trace
and a read manifest.

- Card [`cards/tally-12-joint.md`](cards/tally-12-joint.md), pushed before any number (15912b26).
- Code: `research/lib/tally12joint.py` (open real doses by ISO3, regeneration and check R, cells,
  constrained re-pairing, bounded variant with `bound_inner`, audit hook),
  `research/lib/tally12joint_report.py` (trace, baseline, readings, checks); offline tests
  `tests/test_tally12joint.py` (11).
- Trace and checks: [`results/tally-12-joint-check.md`](results/tally-12-joint-check.md). Tables:
  [`results/tally-12-joint.md`](results/tally-12-joint.md); every number in
  `results/tally-12-joint.json`.
- Runs: every command under the lane's own audit hook (tally-11-open's rule plus the withdrawn
  `tally-10-joint/` cache); after #551 (`research/lib/p8audit.py`) merged during the lane, the
  whole chain (checkE, prep, match, trace, report) was re-run under `p8audit.py` as well (nothing
  refused): check E, the pairings, every hash and every reading identical. After the review fix
  the report was re-run once more under `p8audit.py` (2026-12-09 19:27 UTC, nothing refused);
  results committed are that run's. GRIMSTRADE_P8_REPRODUCE unset throughout.
- Compute: regeneration 4 processes x 1 BLAS thread (a few minutes); matching seconds; the report
  (2,000 bootstrap resamples) about 25 minutes in one process.

## What changed since e94dedb4 (review verdict OVERSTATED)

1. **Code (the reviewer's, in e94dedb4):** the bounded variant missed failed edges inside a joint
   part. R114-R117 and R106-W39 failed check A, but both ends of each sat in one part joined by
   passed edges (R114-R111-R117; R106-R117-R111-R114-W39), so they stayed joint. `tj.bound_inner`
   now also chains the passed edges at the ends of such an edge until no failed edge lies inside
   a part; test `test_bounded_variant_bounds_a_failed_edge_inside_a_passed_part`.
2. **Re-run (this step):** `uv run python -I research/lib/p8audit.py research/lib/tally12joint.py
   report` (one process, BLAS threads 1, nothing refused). Only the bounded column and its Monte
   Carlo error move; joint, product, random pairing, ISO3 chain, every check, the trace and leave
   one out are identical to the earlier run. The reviewer's readings are confirmed exactly: HM
   common r 0.35% -> **0.45%**, ordinary 0.32% -> **0.39%**, J3 **0.51%** (unchanged), IR95 eleven
   0.196 -> **0.251**, with additions 0.197 -> **0.292**.
3. **Results table:** the ISO3-chain column is labelled "not carded, post hoc"; the review's
   other-cuts check prints none, with the reason (below, check A). The single-edge cuts and the
   all-Frechet reading were read in the second review of #553 and then by this lane's
   `allfrechet` command (figures below).
4. **Record and verdict rewritten:** the earlier verdict ("every re-read reading tightens; honest
   range joint to bounded, both below tally-11-open") is withdrawn. With the fix, the bounded IR
   readings are above tally-11-open's chain, and the joint figures quoted (0.46%, J3 0.51%) are
   the ISO3 chain's and the bounded variant's, not the plain joint's.
5. **SUMMARY** relies on the most cautious reading (CoS ruling R2, above) and names the chain
   and the joint figures beside it. After the second review: the all-Frechet reading and the
   single-edge cuts are computed by this lane's own `allfrechet` command under `p8audit.py`
   (nothing refused; `results/tally-12-joint-allfrechet.json`), equal to the reviewer's figures;
   J3 is added there (all-Frechet 0.64%, below the chain's 0.70%). Dated
   correction lines on W121-W56 appended to `tally-11-open.md` and `tally-9.md` (old lines
   untouched). `tries.md` is append-only: this lane's first note row stays as logged, and a
   second `note` row (the review correction) is appended after it.

## In plain words

The tally asks how large one common effect could be before so many failed gates in a row become
unlikely. When two gates' doses move together, their fails are not fully independent evidence.
tally-11-open handled this with a chained bound: for linked gates it takes the minimum of their
fail chances, but it multiplies some linked gates as if independent before taking that minimum
(for example min(W39 x W64 x R106b, R106), and min(R53, W125) multiplied into the factor R114
joins). Several moderate links then chained most of the strong gates into one minimum. It is not
the most cautious reading of its own links: bounding every link gives a looser number. This lane
estimates the dependence instead: each gate keeps its own 1,000 simulated draws, and the draws are
paired across gates so that paired doses are as correlated as the real doses. The fails then turn
out nearly independent where the pairing reaches the real link, but for five links no pairing
of the stored draws is as correlated as the real doses, so those links are left too weak. Bounding
them the cautious way again gives common r 0.45% and J3 0.51%, and for the IR yardstick the result
is even looser than the old chain. One of the old links was also a coding slip (two-letter market
codes); fixing only that gives 0.46%. Bounding every link gives 0.70%, looser than the old chain,
because the old chain treated some linked gates as independent. So the summary relies on that most
cautious number and shows the chain and the joint estimate beside it. This is a re-reading of known fails, chosen after the
chained numbers were seen.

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
  **except W56-W121: +0.030 on 2,406 cells** (recorded +0.219 on 143, Japan only). The other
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
  **Review fix (e94dedb4):** in part A two failed edges (R114-R117, R106-W39) have both ends in
  one part joined by passed edges, so the first bounded variant left them joint. `bound_inner`
  now also chains every passed edge at an end of such an edge, until no failed edge lies inside a
  part: part A chains R114-R117, R106-W39, R106-W64, R106-R106b, W125-R53 **plus** R111-R117,
  R117-R106, R114-R111, R114-W39, R114-R53; part B is unchanged (R114-R117, R106-JST3,
  R106-R106b). The review's check of other cuts (minimal pairs of passed part-A edges) finds
  none, because a **single** passed edge already does it: cutting only R111-R117, or only
  R114-R111, leaves no failed edge inside a part. Those single cuts chain fewer edges than the
  end rule; their readings are in Reading 3 (`allfrechet`, post hoc).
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
corrected (a decomposition; **not carded, post hoc**). "Bounded" = the post hoc variant with
check-A-failed edges chained by Frechet over joint parts, **review-corrected** (`bound_inner`).
"All bounded" = every edge of the part bounded by Frechet, no joint part (`allfrechet`, post
hoc, after the second review). "Most cautious" = the larger of tally-11-open's chain and "all
bounded": the reading SUMMARY relies on (CoS ruling R2).

| Reading | tally-11-open chain | chain, ISO3 bindings (not carded) | product | joint | MC 5-95% (joint) | **bounded** | MC 5-95% (bounded) | all bounded | most cautious (relied on) | joint vs chain | bounded vs chain |
|---|---:|---:|---:|---:|---|---:|---|---:|---:|---:|---:|
| **equity common r without W41, horizon-matched** | 0.63% | 0.46% | 0.34% | 0.35% | 0.33-0.37% | **0.45%** | 0.43-0.47% | 0.70% | **0.70%** | -44% | -29% |
| same, ordinary scale | 0.56% | 0.43% | 0.31% | 0.32% | 0.30-0.33% | **0.39%** | 0.37-0.40% | 0.70% | 0.70% | -43% | -30% |
| as carded (with W41), HM | 0.10% | 0.10% | 0.08% | 0.09% | | 0.10% | | 0.11% | 0.11% | -10% | 0% |
| without W41, new gates without R111 (post hoc), HM | 0.57% | 0.46% | 0.39% | 0.40% | | 0.46% | | 0.60% | 0.60% | -30% | -19% |
| **J3 main** | 0.70% | 0.50% | 0.42% | 0.44% | 0.42-0.45% | **0.51%** | 0.49-0.53% | 0.64% | **0.70%** (chain) | -37% | -27% |
| J3 S1 | 0.80% | 0.55% | 0.46% | 0.48% | | 0.57% | | 0.64% | 0.80% (chain) | -40% | -29% |
| **equity IR95 eleven** | 0.249 | 0.232 | 0.189 | 0.192 | 0.187-0.196 | **0.251** | 0.246-0.255 | 0.275 | **0.275** | -23% | +1% |
| equity IR95 ten (without W41) | 0.271 | 0.253 | 0.204 | 0.206 | | 0.277 | | 0.301 | 0.301 | -24% | +2% |
| **equity IR95 with additions** | 0.237 | 0.221 | 0.170 | 0.175 | 0.170-0.180 | **0.292** | 0.287-0.296 | 0.321 | **0.321** | -26% | +23% |
| IR95 with additions, without W41 | 0.258 | 0.241 | 0.182 | 0.188 | | 0.326 | | 0.354 | 0.354 | -27% | +26% |

90% (same order): chain 0.48% / 0.43% / 0.08% / 0.44% / 0.54% / 0.62% / 0.212 / 0.235 / 0.200 /
0.222; bounded 0.34% / 0.30% / 0.07% / 0.35% / 0.39% / 0.43% / 0.209 / 0.235 / 0.246 / 0.283;
all bounded 0.55% / 0.54% / 0.09% / 0.46% / 0.50% / 0.50% / 0.239 / 0.265 / 0.280 / 0.317.
tally-11-open's MC (0.62-0.65%, J3 0.68-0.71%, IR 0.246-0.252 / 0.234-0.239) does not overlap the
joint or bounded common r / J3 intervals; on IR eleven the bounded interval (0.246-0.255) overlaps
it.

**Not re-read** (tally-11-open's values stand): the calibrated readings (0.65%; tally-2's set
0.61%), E-S2 (1.52% / 0.474). Bond untouched.

**Leave one out** (25% line), joint HM common r without W41 (0.35%): carried by **W121** (+29%,
now an independent strong fail) and by the linked component as a whole (dropping all twelve
nodes: 2.52%); W125 +20%, F2 +17%, R111 +14%, the rest under 10%. IR eleven (0.192): no single
gate (largest W125 and W39 +10%). Leave one out was not run on the bounded variant.

## Reading (post hoc throughout)

1. **The tighter figures are not relied on.** Every reading here is a re-reading of known fails,
   chosen after the chained numbers were seen, on a method (selection among stored draws) that
   cannot reach five of the real links. The plain joint reading (0.35%) is therefore a floor of
   what this method says, not an estimate to quote alone. No decision, guard or bar may use any
   reading tighter than the relied-on one (CoS ruling R2: all edges bounded, common r 0.70%, IR95
   0.275 / 0.321; J3 the chain's 0.70%).
2. **Two separate causes, one of them a plain error.** (a) A keying error: W121-W56 was a
   Japan-only artefact of two-letter codes, inherited by tally-11-open's check E; correcting only that
   moves the chain from 0.63% to 0.46% (J3 0.70% to 0.50%; IR 0.249 / 0.237 to 0.232 / 0.221).
   The error itself is certain; the corrected chain is a post hoc decomposition, not carded.
   (b) The joint draw: with the under-reached links bounded, common r 0.45% and J3 0.51%, about
   the corrected chain's level; only the links that re-pairing does reach move nearer
   independence.
3. **The bounded IR readings are looser than tally-11-open's chain** (0.251 against 0.249; with
   additions 0.292 against 0.237), and the reason is that **tally-11-open's chain is not the most
   cautious reading of its own links**. Its chain multiplies some linked gates as independent
   before taking the minimum: min(W39 x W64 x R106b, R106), and min(R53, W125) multiplied into the
   factor that R114 joins. The second review of #553 read the alternatives in its own run; this
   lane's `allfrechet` command reproduces them under `p8audit.py` (post hoc;
   `results/tally-12-joint-allfrechet.json`):
   - **all 13 edges bounded by Frechet** (lane placement order): HM common r without W41 0.70%,
     ordinary 0.70%, IR95 eleven 0.275, with additions 0.321: looser than tally-11-open's chain on
     the same 13 edges (0.63%, 0.56%, 0.249, 0.237). J3 (part B's 6 edges all bounded): 0.64%,
     J3 S1 0.64%, **below** the chain's 0.70% / 0.80%, so for J3 the chain stays the most cautious;
   - **single-edge cuts** in place of the end rule, R111-R117 / R114-R111: HM common r 0.40% /
     0.39%, ordinary 0.35% / 0.34%, IR95 eleven 0.214 / 0.217, with additions 0.217 / 0.244.

   So every reading between the plain joint (0.35%) and the all-Frechet one (0.70%) depends on
   which links are bounded and how the factors are grouped; none of these choices was carded. The
   figures SUMMARY relies on are a CoS ruling (R2: the most cautious of these readings), not a
   result of this lane.
4. **What it does not say:** nothing about any mechanism; no verdict, count or rule change.

## Guess against result

Check R passes (**right**); check A fails on the R106 edges, W125-R53 and the R114 edges (**partly
right**: R114-R117 fails, R114's other three pass); W121-W56 falls to about +0.03 (**right**,
+0.030); joint HM common r 0.40-0.48% (**wrong**, 0.35%, lower); bounded 0.45-0.55% (**right**
after the review fix, 0.45%; the first run's 0.35% was the bug); J3 0.50-0.58% (**wrong** for the
joint, 0.44%; bounded 0.51%); IR eleven 0.21-0.23 (**wrong**: joint 0.192, bounded 0.251); IR with
additions 0.20-0.22 (**wrong**: 0.175 / 0.292); most readings tighten (**right** for the joint;
for the bounded variant common r and J3 tighten, IR does not); MC width under 0.03 points
(**wrong**, narrowly: 0.04 points).

## Limits

- Post hoc in every sense: known gates, known readings, the method chosen after the chain was seen.
- Re-pairing selects among existing draws; it cannot create a pair more correlated than any that
  exists. Five edges are under-reached (above); the bounded variant is the guard, itself post hoc,
  and its cut (the end rule of `bound_inner`) is one of several possible: the single-edge cuts
  (R111-R117 or R114-R111) chain fewer edges and give lower readings (Reading 3).
- The bounded variant and tally-11-open's chain are different Frechet structures, not nested;
  neither bounds the other. tally-11-open's chain multiplies some linked gates as independent, so
  it is not the most cautious reading of its own links (all edges bounded: 0.70%, IR 0.275 /
  0.321).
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
- **DEEPER:** a carded rule for which links a tally bounds and how factors are grouped (the
  readings here run from 0.35% to 0.70% on that choice alone; review of #553), so that the next
  tally does not pick its bound after seeing the numbers.
- **WIDER:** W121's carrying role (it now counts as an independent strong fail): a leave-W121-out
  sensitivity is in the results; a review of W121's own null may be worth a look.

## Rows in `tries.md`

Two `note` rows: the joint re-reading as first logged, and the review correction appended after
it (append-only). Not a try of a strategy or gate. No gate row, no count change.
