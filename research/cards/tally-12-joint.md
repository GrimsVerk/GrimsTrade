# Card tally-12-joint: a joint simulation of the linked gates on tally-11-open's open gate set, in place of the chained Frechet bound

Lane `tally-12-joint` (2026-12-09, UTC; DEEPER meta lane, descriptive; brief from desktop lead
2: tally-11-open's DEEPER follow-up, the redo of the withdrawn tally-10-joint). **Card written and
pushed before any number of this lane is computed.** No strategy, no new gate, **nothing
re-scored, no verdict or count change, no mechanism resurrected, nothing adopted.**

**Post hoc and descriptive by construction.** Every gate is a known result. tally-11-open's
readings are known (horizon-matched equity common r without W41 0.63%, links ignored 0.41%; J3
0.70% / 0.48%; equity IR95 0.249 eleven, 0.237 with additions). tally-10-joint's method, and its
withheld finding that tally-9's check E keyed the joint five's markets by two-letter codes (only US
and JP mapped to ISO3), are known as text (its stub record and the branch history); none of its
numbers is used, and its cache (`tally-10-joint/`) is not read. The joint reading is chosen after
the chained readings were seen.

## Question

tally-11-open, like tally-9, binds gate pairs whose real doses correlate (abs(rho) >= 0.20 on
>= 30 cells) and replaces each bound pair by min(P(fail a), P(fail b)), the worst dependence the
pair allows. Chained over the links this puts most linked gates into one minimum. What is the joint
fail rate if the linked gates' draws are paired so that their surrogate doses keep the **real**
dose correlations?

## Gate set (tally-11-open's, unchanged)

- **Out, bound by the P8 custody rule (not by evidence):** W50, W53, W54, W55. Their recorded
  results stand; no design, dose, draw or curve of them is read, and no pair with them enters.
- **The quarterly pair** W56, W59 on tally-11-open's rebuilt open draws (cache `tally-11-open/`,
  files `q2-W5[69]-J-*.npz` and `q2-W5[69]-J3-*.npz`; origin: `tally11open.open_designs`, IHPD and
  French returns, traced in #545), one node "F2".
- **On their stored draws, as tally-11-open traced them** (#545's trace table; this lane re-hashes
  every file it reads, below): W38, W39, W57, W41, W41n, R106b, R106, R111, W121, W125; R117 and
  W115 on the per-calendar draws (`tally-calendar-adapters/`), R114 (`tally-r114/`); additions
  R53, W64, R64 (`tally-5/`); the JST J3 cluster (W38, W39; `tally-joint-1/W3[89]-J3-*`).

## Real doses, rebuilt (before any number)

Each gate's real dose is rebuilt **without `tally9_report.all_doses`** (which builds W50 and the
five through P8 paths) and keyed by **ISO3 market**:

- annual JST-cell gates (W38, W39, W41n, R106b, R53, W64, R64) and W41: `tally8.old_doses`
  (JST, ParlGov, French; open loaders traced by #545);
- monthly gates R106 (annual file), R111, R117, W121, R114: tally-8's computed `dose-<g>.json`
  (read directly); W125: tally-9's `dose-W125.json` (JST cell = key + 1); W57: `tally7.jst_dose`;
- the pair: `tally11open.open_designs`, every two-letter market code mapped to ISO3 by a full
  table (not `tally7.iso3`, which maps only US and JP), periods on lendstd1's quarter index;
- W115: `tally7.load_w115` (its own dose dict).

Each design's grid column is keyed by its **own market name** (mapped to ISO3) and a period offset
found by exact match of the real grid with that market's real dose (no search across markets).

## Edges (bindings)

Edges = every pair of in-set gates that is **bound** in tally-11-open's check E (its
`check-E-open.json` and tally-8's stored bindings, as tally-11-open used them: R106 with W39 /
W64 / R106b, R111-R117, W125-R53, R114 with R111 / R117 / W39 / R53, R111-W115, R117-R106,
W121-W56, and the fixed W115-W56 factor) **or** bound on the ISO3-corrected open doses (this lane
recomputes check E for every monthly gate against W56 / W59 on all common markets, tally-9's main
aggregation). The **target** of an edge is its real correlation on the ISO3-corrected cells through
this lane's code. An edge whose corrected value no longer binds is still matched, to its corrected
value (so it is in effect independent); the record names it.

## Method: constrained re-pairing of the stored draws (tally-10-joint's card, steps 1-4)

Every gate keeps its **own stored draws exactly**; only which draw of one gate goes with which
draw of another is chosen.

1. **Regenerate** each node's surrogate doses from its own stream (the pair: `tally11open.Pair`
   batch J / J3; W39: `panelpower1.outer_batches` PS; R117 / W115: tally-calendar-adapters'
   streams; R114: tally-r114's; the rest: their lanes' `outer_batches` on their design; JST J3:
   `tallyjoint1.Cluster("J").batch(bi, "J3")`). Check R below.
2. Put each surrogate dose on the check-E cells (ISO3; a monthly dose averaged to the quarter or
   year in which the outcome starts, all 3 months / at least 9 of 12: `tally9.to_period`, main
   variant).
3. Per edge, C_e[i, j] = pooled dose correlation (each market demeaned over its common cells) of
   draw i of one end and draw j of the other, all n x n pairs.
4. **Main:** nodes are placed one at a time in a fixed order; a new node's draws are assigned to
   the existing tuples by the permutation minimising sum over tuples of sum over its edges to
   already placed nodes of |C_e - rho_e| (Hungarian). Every draw is used once, so **every
   marginal fail curve is exactly the gate's own** (check M).
   - Part A order (one component; R114 joins everything): F2, W115, W121, R111, R117, R114,
     R106, W39, R106b, W64, R53, W125.
   - Part B (J3) order: JST3 (W38 / W39 J3 draws, one node), R106, R106b, R117, R114; and a
     second component Q3 (the pair's J3 draws), W121. R111, W64, R53 are not in the J3 readings;
     W125's only partner (R53) is absent there, so W125 stays independent in J3.
5. **Independence end (check I):** a random permutation and the product of marginals.

n = the smallest stored draw count among the nodes of a component (each truncated to its first n).
No "spread kept" sensitivity in this lane (follow-up if wanted).

## Readings (tally-11-open's, re-read)

The linked members present in a reading form one joint factor: the mean over the n tuples of the
product of the members' per-draw fail curves (fine grid; horizon-matched per draw with tally-9's
maps, which are linear in the curve). Members absent from a reading are left out of the product.
Every other gate is an independent factor, as in tally-11-open. IR: tally-4's per-draw mixed pass
weights (as tally-11-open), fail weight 1 - mix, same product.

- equity common r **without W41, horizon-matched (headline)** and ordinary; as carded (with W41),
  HM; without W41, new gates without R111 (post hoc, as tally-9), HM;
- **J3 main** and **J3 S1** (S1: W57 bounded with the pair: min(joint(Q3, W121), q_W57 x q_W121)
  in place of the Q3 x W121 factor; the JST component unchanged);
- equity **IR95 eleven**, ten (without W41), **with additions**, with additions without W41.
- Not re-read (printed unchanged from tally-11-open): the calibrated readings (no per-draw form),
  E-S2 (a bound by design), tally-2's calibrated set.

**Post hoc variant, required by the brief: A-failed edges bounded.** Edges that fail check A
(below) are not trusted to carry their dependence. In this variant the passed edges form joint
sub-components (tuples as in the main run); the sub-components and the free gates are then
chained by tally-9's Frechet rule (`tally9.add_gate`) over the failed edges only, in the placement
order. The record states which edges were bounded.

r95 / r90 as `tally7_report.r_of`, IR95 / IR90 as `ir_of`.

## Checks (before any reading)

- **Trace:** every draw, dose and design file this lane reads is listed with its origin (lane and
  builder) and sha256, and the per-file hashes are compared to tally-11-open's
  `manifest-read.jsonl` where it lists the file; a mismatch stops the lane.
- **Audit hook:** every run installs an open-audit hook. PR #551 (`research/lib/p8audit.py`) is
  not on main when this card is written, so the lane's own hook is used: tally-11-open's rule
  (`tally11open.denied`: P8 copy folders, files named after W50 / W53-W56 / W59 other than the
  rebuilt `q2-` files, the `tally-2/` folder, tally-9's `check-E.json`, the results holding the
  five) **plus** the `tally-10-joint/` cache folder. GRIMSTRADE_P8_REPRODUCE must be unset (the
  hook refuses to start otherwise). If #551 lands on main before the run, its hook is used as
  well.
- **Baseline:** this lane's loading of the marginal curves, put through tally-11-open's own
  reading trees (`tally11open_report.common_bases` / `j3_bases` / `ir_bases` with its bindings),
  reproduces every re-read value in `results/tally-11-open.json` exactly; else nothing is
  reported until explained.
- **R (regeneration):** per gate, the regenerated doses give the stored t at r 0 to 1e-8 (max over
  the n draws). A gate failing R leaves the joint factor; its edges fall back to the Frechet rule,
  named in the record.
- **K (target):** per edge, the ISO3 real rho against tally-11-open's recorded value (shown;
  abs gap > 0.05 named, with the reason).
- **A (dependence reached):** per edge, matched C_e mean within 0.05 of rho_e and at least 80% of
  the n pairs within +-0.10. A failed edge is named and bounded in the variant above; the main
  reading is still shown, labelled.
- **M (marginals):** each node's marginal fail curve from the tuples equals its stored curve
  (gap < 1e-12).
- **I (independence):** a random permutation agrees with the product of marginals within its Monte
  Carlo error.
- Per edge: t correlation at r 0 across matched pairs (shown).

## Errors and comparison

- **Monte Carlo error:** 2,000 bootstrap resamples of whole joint tuples (every other gate fixed):
  5% / median / 95% of every headline reading, main and bounded variant.
- **Leave one out** (25% line) on the joint headline: each gate, and the joint component as one.
- **Change table:** per reading, tally-11-open's chain (recorded) / its links-ignored column
  (recorded, common r and J3) / product (this code) / random pairing / **joint (main)** / A-failed
  edges bounded / MC 5-95% / change of joint against the chain. **Any fall of a ruled-out level
  against tally-11-open is flagged "TIGHTENS"** in the table and stated in the verdict.

## Guesses (before any number)

- Check R passes for every gate; check A fails on the R106 edges, W125-R53 and the R114 edges
  (many shared annual cells, or one tight monthly link), passes elsewhere.
- On the ISO3-corrected cells W121-W56 falls below the binding rule (about +0.03); R111-W56 /
  W59 stay below it.
- Joint headline (HM common r without W41) 0.40-0.48%: much nearer the independent end (0.41%)
  than the chain (0.63%); with A-failed edges bounded 0.45-0.55%. J3 main 0.50-0.58%. IR eleven
  0.21-0.23, with additions 0.20-0.22.
- So most readings **tighten** against tally-11-open's chain; if so, no SUMMARY wording is
  proposed here (the lead decides).
- MC 5-95% width under 0.03 points on the common r.

## Tests (offline)

`tests/test_tally12joint.py`: the full two-letter-to-ISO3 table (every pair market, no code left
two-letter); market keying by own name, offset by exact match; cost / assignment on a toy (matched
correlation reaches the target; marginals unchanged); the joint factor under a random pairing
equals the product of marginals in expectation (simulated); per-draw fine curves average to the
stored curve exactly; the bounded variant equals the joint where no edge failed and the Frechet
chain where every edge failed; the audit hook refuses `tally-10-joint/` and P8 names.

## Record

`research/tally-12-joint.md` (plain verdict line, trace table, change table, post hoc marked;
no SUMMARY wording if any reading tightens), `results/tally-12-joint-check.md`,
`results/tally-12-joint.md` / `.json`, one `note` row in `tries.md` (eleven cells), no gate row,
no count change. Cache `tally-12-joint/` (cell values of surrogate doses, pairings, a read
manifest; no download). At most 4 worker processes, BLAS threads 1.
