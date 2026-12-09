# Card tally-10-joint: a joint simulation of tally-9's linked gates in place of the chained Frechet bound

Lane `tally-10-joint` (2026-12-09, UTC; DEEPER meta lane, descriptive; brief from desktop lead
2, tally-9's first DEEPER follow-up). Branch `tally-10-joint`, based on `tally-9` (PR #519, not
merged when this lane started). **Card written and pushed before any number of this lane is
computed.** No strategy, no new gate, **nothing re-scored, no verdict or count change, no
mechanism resurrected, nothing adopted. Post hoc by construction:** every gate is a known
result, and the joint reading is chosen after tally-9's numbers were seen (tally-9: horizon-
matched equity common r without W41 0.33% with the links ignored, 0.47% with the Frechet chain;
J3 0.41% / 0.58%; equity IR 0.199 / 0.224 (eleven), 0.189 / 0.213 (with additions)).

## Question

tally-9's check E binds gate pairs whose real doses correlate (|rho| >= 0.20 on >= 30 cells).
The tally's Frechet rule replaces a bound pair by min(P(fail a), P(fail b)): the worst
dependence the pair allows. Chained over tally-9's links this puts the joint five, W115, R111,
R117, R106, W39, R106b and W121 into one minimum. What is the joint fail rate if the linked
gates' doses are drawn **with** their real correlation, instead of bounded?

## The linked set (tally-7 / tally-8 / tally-9 bindings, unchanged)

Edges (real pooled dose correlation, from the records): F5-W115 through W53 (+0.29), W54 (+0.32),
W56 (+0.20) (tally-7); W115-R111 (+0.45, monthly -> quarterly), W56-W121 (+0.22, monthly ->
quarterly), R117-R106 (+0.23, monthly -> annual; tally-9); R111-R117 (-0.44), R106-W39 (+0.30),
R106-W64 (-0.28), R106-R106b (+0.38) (tally-8); W125-R53 (+0.23; tally-9). With the joint five as
one node (tally-2's J draws, which already carry their own dependence) this is a **tree**:

    F5 -- W115 -- R111 -- R117 -- R106 -- {W39, R106b, W64}
    F5 (W56) -- W121                     W125 -- R53 (separate)

Every other pair stays independent, as in tally-9 (no new binding, no binding dropped).

## Method: joint permutation of the stored draws (constrained re-pairing)

Every gate keeps its **own stored PS draws exactly** (the five: tally-2's J draws; W39:
panel-power-1's PS draws; W115, R106b: tally-7's; R106, R111, R117, W121: tally-8's; W125:
tally-9's; R53, W64: tally-5's). Only which draw of one gate goes with which draw of another is
chosen:

1. **Regenerate** each gate's surrogate doses from its own stream (`panelpower1.outer_batches`
   on the gate's design; the five from `tally2.Joint.batch(bi, "J")`; R53 / W64 from
   `tally5.added_source`). Check R below.
2. Map each surrogate dose to tally-9's check-E cells (market by ISO3; monthly doses aggregated to
   the quarterly or annual cell by when the outcome starts, mean over the period's months, all 3
   months for a quarter, at least 9 of 12 for a year: `tally9.to_period`, main variant only).
3. For each edge e (parent node, child gate) compute C_e[i, j] = the pooled dose correlation
   (`tally3.dict_corr` convention: each market demeaned over its common cells) of parent draw i
   and child draw j, for all 1,000 x 1,000 pairs. The **target** rho_e is the same statistic on
   the two gates' **real** grids through the same code (check K compares it to the stored
   record value; the code's own value is the target, so draws and target are on one footing).
4. **Main (constrained):** the child's draws are assigned to the parent's by the permutation
   minimising sum over i of sum over e of |C_e[i, pi(i)] - rho_e| (Hungarian,
   `scipy.optimize.linear_sum_assignment`; for F5-W115 the three edges' costs are summed). Along
   the tree from the root F5 (and W125 for its pair), each child is matched to its parent's
   already placed draws. Every gate's draws are used once each, so **every marginal fail curve
   is exactly the gate's own**; the dependence follows from the doses (a matched pair has
   surrogate doses as correlated as the real ones; their t's then co-move through the shared
   outcome cells, as in a joint draw). This is the constrained-realisation surrogate idea
   (surrogates required to keep the observed cross-correlation as well as each own law),
   implemented by selection among existing draws.
5. **Sensitivity (pre-stated, shown, does not decide): spread kept.** Target per parent draw
   rho_e + eps_i, eps_i drawn (SEED 3630) from the centred distribution of C_e over random
   pairs, so matched correlations scatter around the real one as much as independent pairs
   scatter around 0.
6. **Independence end (check I):** a random permutation (SEED 3630) and the product of marginals.

**Number of draws:** n = the smallest stored count among the linked nodes (each node truncated
to its first n draws, as tally-4 truncates the five to n5).

## Readings

The linked component's members present in a reading form **one joint factor**: the mean over
the n joint tuples of the product of the members' per-draw fail curves; every other factor as in
tally-9 (independent). A member absent from a reading is left out of the product (its
neighbours keep the dependence the tree gave them). Per-draw fail curve on the fine grid: 1 -
`tally2.on_fine` of the draw's rule (d) pass booleans on its own r grid (the five: the product
over the five of their fail booleans at each grid r, then on the fine grid, as tally-2's F5);
horizon map: tally-9's `carry` per draw with tally-9's stored S, Q, VR (R111, W115). IR: per-draw
fail weights 1 - tally-4's mixed pass weights (`tally7_report.ir_mixes`), product per tuple,
mean.

Re-read (joint main, spread-kept, independent, tally-9's Frechet chain side by side):
- equity common r **without W41, horizon-matched (headline of this lane)** and ordinary; as
  carded (with W41) horizon-matched; without R111 (post hoc, as tally-9);
- equity IR eleven, ten (without W41), with additions, with additions without W41;
- **J3 main and S1** (part B, after part A): the J3 cluster draws of tally-joint-1 (Q cluster
  for the five, JST cluster for W38 / W39 / W41n), regenerated by `tallyjoint1.Cluster.batch(bi,
  "J3")`; tree: Q(W56)-W121, JST(W39)-R106-{R106b, R117}. If part B is not reached in this
  lane's budget it is listed as a follow-up (no choice on results).
- Not re-read (printed unchanged from tally-9): the calibrated readings (no per-draw form) and
  E-S2 (a bound by design).

r95 / r90 as `tally7_report.r_of`, IR95 / IR90 as `ir_of`.

## Checks (before any reading)

- **Baseline:** this lane's code calling tally-9's report reproduces every value in
  `results/tally-9.json` readings with **gap 0**; else nothing is reported until explained.
- **R (regeneration):** for every node, the regenerated doses give the stored t at r 0 (k = 0,
  same design) to 1e-8 (max over the n draws). A gate failing R leaves the joint factor; its
  edges fall back to tally-9's Frechet rule, named in the record.
- **K (target):** grid-based real rho per edge against the record's value (shown; |gap| > 0.05
  named).
- **A (dependence achieved):** per edge, matched C_e mean within 0.05 of rho_e and at least 80%
  of the n pairs within +-0.10. Failed: the readings are still shown, labelled "check A failed".
- **M (marginals):** each node's marginal fail curve from the tuples equals its stored curve
  (gap < 1e-12).
- **I (independence):** the product of marginals with every link of the tree ignored is printed
  beside tally-9's "links ignored" figures (the HM common r 0.33%, J3 0.41%, IR 0.199 / 0.189;
  tally-9's columns still bound tally-8's pairs, so small differences are expected and shown);
  the random permutation agrees with the product of marginals within its Monte Carlo error.
- **V (validation, shown, does not decide):** W55-W56 and W53-W56 (inside the five, where a real
  joint draw exists): their own-run PS draws (panel-power-1, if cached for both) matched by this
  method to tally-2's real rho, against the J joint draws: t correlation at r 0 across draws and
  P(both fail) at r 1%. J is not the truth (its W56 marginal is off, tally-joint-1), so this only
  shows whether matching on dose correlation reproduces the size of the t dependence.
- Per edge: t correlation at r 0 across matched pairs (shown).

## Errors and comparison

- **Monte Carlo error:** 2,000 bootstrap resamples of the joint tuples (whole tuples; the W125-R53
  tuples too), all other gates fixed: 5% / median / 95% of every joint reading (SEED 3630).
- **Change table:** per reading, tally-9 independent ("links ignored") / tally-9 Frechet chain /
  **joint (main)** / spread kept / joint MC 5-95%; change of joint against tally-9's Frechet.
  "A headline moves" = more than 10% or a change in SUMMARY's quoted rounding (as tally-8 / 9).
- Leave one out (25% line) on the joint headline (every top-level factor; the joint component as
  one, then each member in turn set to "never fails").

## Guesses (before any number)

- Check R passes for every gate; check A passes for every edge except perhaps F5-W115 (three
  constraints at once) and R117-R106 (35 cells: wide spread).
- Matched t correlations at r 0: R111-W115 +0.2 to +0.4, the others under +0.15 in size.
- Joint headline (HM common r without W41) 0.34-0.38%, much nearer the independent 0.33% than
  the Frechet 0.47%; J3 main 0.42-0.46%; IR eleven 0.20-0.21, IR with additions 0.19-0.20.
- MC 5-95% width under 0.03 points on the common r.

## Tests (offline)

`tests/test_tally10joint.py`: the cost / assignment on a toy (matched correlation hits the
target; marginals unchanged: every draw used once); tree matching order; the joint factor equals
the product of marginals under an independent pairing in expectation (simulated); per-draw
fine curves average to the stored curve exactly; the period mapping of a monthly grid to quarter /
year cells equals `tally9.to_period`.

## Record

`research/tally-10-joint.md` (plain verdict line, change table, proposed SUMMARY wording, post hoc
marked), `results/tally-10-joint-check.md`, `results/tally-10-joint.md` / `.json`, one `note` row
in `tries.md` (eleven cells), no gate row, no count change. Cache `tally-10-joint/` (pairings and
per-draw summaries only; no download). At most 4 worker processes, BLAS threads 1.
