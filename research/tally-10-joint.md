# tally-10-joint: drawn jointly, tally-9's linked gates behave almost as if independent; the equity common r without W41 (one yearly scale) is 0.29% (Frechet chain 0.47%), equity IR 0.181 / 0.162; one of tally-9's three cross-calendar links was a market-code error

**Verdict: tally-9's Frechet chain was far too cautious. When the linked gates' draws are paired so
that their surrogate doses keep the real correlations, the joint fail rate sits close to the
independent product. The horizon-matched equity common r without W41 is 0.29% (Monte Carlo 5-95%
0.28-0.31%), against 0.47% for tally-9's chain and 0.28% for the plain product. Equity IR: 0.181
(eleven) and 0.162 (with additions), against 0.224 / 0.213 for the chain. Three edges at R106 and
the W125-R53 pair could not reach their real correlation by re-pairing (check A failed). With those
edges bounded instead (post hoc), the readings are 0.31%, IR 0.190 / 0.181. Found at the check:
tally-9's check E coded the joint five's markets by two-letter codes, so monthly gates met them on
US and Japan cells only. On all markets W121-W56 is +0.03, not +0.22: that link does not exist.
Post hoc throughout, descriptive; no gate, no count change.**

DEEPER meta lane `tally-10-joint`, 2026-12-09 (UTC; tally-9's first DEEPER follow-up; desktop
cache). Branch `tally-10-joint` (from `tally-9`, PR #519, merged meanwhile; `main` merged in), PR
#529. Research only: no strategy, no new gate, **nothing re-scored, no verdict or count change, no
mechanism resurrected, nothing adopted**. No download (0 bytes, no network). The cache
(`tally-10-joint/`) holds computed cell values of the surrogate doses and the pairings only.

- Card [`cards/tally-10-joint.md`](cards/tally-10-joint.md), pushed before any number (25983956).
- Code: `research/lib/tally10joint.py` (regeneration, cells, constrained re-pairing),
  `research/lib/tally10joint_report.py` (readings, checks); offline tests
  `tests/test_tally10joint.py` (8).
- Checks: [`results/tally-10-joint-check.md`](results/tally-10-joint-check.md). Tables:
  [`results/tally-10-joint.md`](results/tally-10-joint.md), every number in
  `results/tally-10-joint.json`.
- Compute: 3 processes x 1 BLAS thread for the regeneration (a few minutes); the matching took
  seconds; the report took about 15 minutes in one process (tally-9's baseline report included).

## In plain words

The tally asks how large one common effect could be before so many failed gates in a row become
unlikely. When two gates' doses move together, their fails are not fully independent evidence.
tally-9 handled this with the most cautious rule: for linked gates, count only the strongest one.
Three moderate links then chained most of the strong gates into one, and the allowed effect rose
from 0.33% to 0.47%. This lane estimates the dependence instead of bounding it. Each gate keeps its
own 1,000 simulated draws, and the draws are paired across gates so that paired doses are as
correlated as the real doses. The fails then turn out to be nearly independent. Correlated doses
alone do not make the test statistics co-move much, because each gate's statistic also depends on
its own outcome and its own markets. The allowed effect comes back down to 0.29%, below tally-8's
0.35%.

## Method (the card's)

- **Linked set:** the card's tree of bindings (tally-7: W115 with W53 / W54 / W56 of the joint
  five; tally-8: R111-R117, R106 with W39 / W64 / R106b; tally-9: W115-R111, W56-W121, R117-R106,
  W125-R53). The joint five are one node (tally-2's J draws).
- **Constrained re-pairing:** each gate's surrogate doses are regenerated from its own stream
  (check R). They are put on tally-9's check-E cells (monthly doses averaged to the quarter or
  year in which the outcome starts). For each edge, the pooled dose correlation of every pair of
  draws gives a 1,000 x 1,000 matrix. Gates are placed one at a time along the tree. A new gate's
  draws are assigned to the existing tuples by the permutation that minimises the summed distance
  of the matched correlations to the real ones (Hungarian algorithm). Every draw is used once, so
  every gate's marginal fail curve is exactly its own (check M, gaps < 1e-14).
- **Readings:** the linked gates in a reading form one factor, the mean over the 1,000 tuples of
  the product of their per-draw fail curves (horizon-matched per draw with tally-9's maps for R111
  and W115). Every other gate is independent, as in tally-9. IR: tally-4's per-draw fail weights,
  same product.

## Checks

- **Baseline:** tally-9's own report through this checkout reproduces `results/tally-9.json`,
  **largest gap 0**.
- **R:** the regenerated doses give every stored t at r 0 to 7e-15 (15 gates, 1,000 draws each).
- **K, and found at the check:** with markets coded correctly (ISO3), every edge's real
  correlation equals the record except **W56-W121: +0.030 on 2,406 cells**, against tally-9's
  +0.219 on 143. tally-9's `all_doses` keyed the five's markets by two-letter code and mapped only
  US and JP, so a monthly gate met the five on US / Japan cells only. On all markets, none of the
  15 monthly-gate x five pairs binds (largest |rho| 0.125, R111-W55; R117 shares no cell with the
  five). The R111-W115 link (W115 is a US + Japan gate) is unaffected. **W121 is therefore not
  linked to anything.** The card's procedure covers this without a change: the target is the
  code's own real correlation, so W121 is matched to +0.03, which is in effect independent.
- **A (matched correlation reached):** passes for 7 edges (the five-W115 edges, W115-R111,
  W56-W121, R117-R106, R111-R117; matched means within 0.04 of the target). **It fails for R106-W39
  (+0.19 against +0.31), R106-W64 (-0.14 against -0.28), R106-R106b (+0.21 against +0.38) and
  W125-R53 (+0.17 against +0.23).** These pairs share many annual cells (408-1,839), so the
  correlation of random draw pairs is tight (sd 0.05-0.08). The real value lies 4-5 sd out, and
  1,000 draws hold no pairs that close. Re-pairing then understates these four links. My guess
  had expected the failures elsewhere (F5-W115, R117-R106).
- **Matched t correlation at r 0:** small for most edges (|r| <= 0.12 for the five-W115 edges and
  R117-R106). The larger ones are R106-W39 +0.37, R106-R106b +0.27, W125-R53 +0.25, R111-R117
  +0.18, and **W115-R111 -0.36**. Positively correlated doses go with negatively correlated t's
  there, which is possible when the two gates predict opposite signs. Their fails then tend not
  to coincide, and the joint rate falls below the product.

## Change table (95%)

"tally-9 links ignored" is tally-9's + W125 column, which still bounds tally-8's pairs. "Product"
ignores every link.

| Reading | tally-9 links ignored | product | **joint (main)** | MC 5-95% | spread kept | A-failed edges bounded (post hoc) | tally-9 Frechet | joint vs Frechet |
|---|---:|---:|---:|---|---:|---:|---:|---:|
| **equity common r without W41, horizon-matched** (SUMMARY's working figure) | 0.33% | 0.28% | **0.29%** | 0.28-0.31% | 0.30% | 0.31% | 0.47% | **-38%** |
| same, ordinary scale | 0.30% | 0.27% | 0.27% | 0.26-0.28% | 0.28% | 0.29% | 0.47% | -43% |
| as carded (with W41), horizon-matched | 0.08% | 0.08% | 0.08% | | 0.08% | 0.08% | 0.10% | -20% |
| without W41, new gates without R111 (post hoc), HM | 0.35% | 0.32% | 0.33% | | 0.33% | 0.35% | 0.47% | -30% |
| **equity IR, eleven** | 0.199 | 0.175 | **0.181** | 0.176-0.185 | 0.182 | 0.190 | 0.224 | **-19%** |
| equity IR, ten (without W41) | 0.216 | 0.189 | 0.195 | | 0.196 | 0.206 | 0.244 | -20% |
| **equity IR, with additions** | 0.189 | 0.155 | **0.162** | 0.157-0.167 | 0.160 | 0.181 | 0.213 | **-24%** |
| equity IR, with additions, without W41 | 0.206 | 0.169 | 0.176 | | 0.175 | 0.196 | 0.232 | -24% |

MC of the bounded variant: HM common r 0.30-0.32%, IR eleven 0.186-0.193, IR with additions
0.178-0.184. A random pairing gives the product within MC error (0.28%, 0.173, 0.154).
Not re-read (as carded): J3 and tally-2's calibrated eight (part B, not reached: follow-up), the
calibrated readings, E-S2. Bond: no new gate, unchanged (1.73%, IR 0.401 / 0.380).

**Leave one out** (joint HM common r without W41, 0.29%; 25% line): **carried by the joint five
(+38%) and by W121 (+28%)**, which is now an independent strong fail. W125 +21%, R111 +14%, W39
+10%, the rest at most 7%. With the whole linked set dropped the reading is 0.94%.

## Post hoc: R114 (after #528)

#528 (tally-r114) put R114 into the equity family while this lane ran. The card's gate set was
fixed before, so **R114 stays out of the headline**. It is shown here as a post hoc cell. Its four
links from tally-r114's check E (R117 +0.57 on 5,534 cells, R111 -0.31, W39 +0.38 on 34, R53 -0.29
on 36) are re-paired on top of the main tuples, which stay unchanged. This merges the W125-R53
pair into the linked set. **Check A fails on all four R114 edges**: R114-R117 reaches only +0.18
against +0.57. R114's regenerated doses reproduce its stored t (gap 0).

| Reading | joint main (without R114) | with R114, joint (A failed) | with R114, product |
|---|---:|---:|---:|
| equity common r without W41, horizon-matched | 0.29% | 0.29% | 0.28% |
| equity IR, eleven | 0.181 | 0.181 | 0.173 |
| equity IR, with additions | 0.162 | 0.161 | 0.153 |

Bounded instead, R114 changes nothing (its fail rate is above R117's at every r, as tally-r114
found), so the readings are those without R114. Either way R114 moves no joint reading by more
than 0.001.

## Reading (post hoc throughout)

1. **The Frechet chain was the expensive assumption.** Most of tally-9's loosening (0.33% ->
   0.47%) came from treating moderate dose correlations as possibly complete dependence. Drawn
   jointly, the fails of the linked gates are close to independent (joint 0.29% against product
   0.28%). Even with the four under-reached edges bounded, the reading stays at 0.31%.
2. **One of the three cross-calendar links was an artefact.** W121-W56 (+0.22) existed only on US
   / Japan cells, because of the market-code mismatch. On all common markets it is +0.03. No other
   monthly x five pair binds on the full cells either. R111-W115 and R117-R106 stand.
3. **The new joint figures sit below tally-8's** (common r 0.35% per period / 0.39% yearly; IR
   0.223 / 0.193). The reason is W125 plus gates that are now counted as near-independent evidence
   (W121, R111, W115, R106 and R117 no longer sit inside a minimum). It is a re-reading of known
   fails, chosen after tally-9's numbers. The method has limits (below), and the joint estimate
   leans low wherever dependence was under-reached.
4. **Proposed for SUMMARY (the lead decides):** equity IR **about 0.18-0.19** (joint 0.181;
   0.190 with the under-reached links bounded), with tally-5's additions **about 0.16-0.18** (0.162
   / 0.181). Beside it, equity common r without W41 on one yearly scale **about 0.29-0.31%** (joint
   / bounded variant). That replaces tally-9's range 0.33-0.47%, whose top end was the Frechet
   chain plus the W121-W56 artefact. J3 still carries tally-9's range until part B is run. Bond
   unchanged.
5. **What it does not say:** nothing about any one mechanism. No verdict, count or rule change.

## Guess against result

Check R passes (**right**). Check A fails at most on F5-W115 / R117-R106 (**wrong**: those pass;
R106's three edges and W125-R53 fail). Matched t correlations R111-W115 +0.2 to +0.4 (**wrong**:
-0.36), the others under 0.15 in size (**wrong** for R106-W39 +0.37, R106-R106b +0.27, W125-R53
+0.25, R111-R117 +0.18). Joint headline 0.34-0.38% (**wrong**: 0.29%, even nearer the product than
guessed). J3 0.42-0.46% (not run). IR eleven 0.20-0.21 (**wrong**: 0.181), with additions
0.19-0.20 (**wrong**: 0.162). MC 5-95% width under 0.03 points (**right** at the edge: 0.03).

## Limits

- **Check A failed on four edges.** Re-pairing can only select among existing draws: it reached
  about half to three quarters of the real correlation on R106's three annual links and W125-R53.
  The bounded variant (post hoc) covers this from above (0.31%, IR 0.190 / 0.181).
- The constrained draw fixes each matched pair's dose correlation near the real value (the
  spread-kept sensitivity scatters it instead and changes the readings by at most 0.01 points / 0.002).
  It conditions on one statistic (lag-0 pooled correlation on common cells). Lead-lag structure
  across gates is not imposed.
- **Check V (validation against a real joint draw inside the five) was not run** (budget). So the
  method's ability to reproduce t dependence is shown only indirectly: the five's own J draws and
  their links to W115 behave as expected, and the random pairing returns the product.
- The tree follows the carded bindings. Pairs under the 0.20 line stay independent, as in every
  tally.
- Inherits the earlier tallies' limits (rule (d) as a uniform yardstick, PS error model, lag-0
  plant, horizon map, grid top 4%).

## Do not redo

The regeneration of the 15 gates' surrogate doses (check R), the constrained re-pairing on the
card's tree (main and spread kept), the check-E correction for the five's market codes (15
monthly x five pairs on all markets), and the readings above.

## Follow-ups (not run)

- R114 (post hoc cell above): its links could not be re-paired to their real correlation;
  a fresh joint draw would be needed there too.
- **DEEPER, part B:** J3 and tally-2's calibrated eight with the same re-pairing (tallyjoint1's J3
  cluster draws; tree Q(W56)-W121 is now void, JST(W39)-R106-{R106b, R117}).
- **DEEPER:** check V (W55-W56 / W53-W56 own runs re-paired against tally-2's J joint draws).
- **DEEPER:** fresh joint draws for R106's annual group (a joint shared-phase draw of R106, W39,
  R106b, W64 on their common JST calendar), so that check A can pass where re-pairing cannot.
- **Fix in tally-9's code (for the next tally):** `tally9_report.all_doses` should map the five's
  markets to ISO3 (`tally10joint.ISO2_3`). tally-9's results are kept as published, and this
  record carries the correction.

## Rows in `tries.md`

One `note` row (the joint re-pairing, checks and readings), not counted as a try of a strategy
or gate. No gate row.
