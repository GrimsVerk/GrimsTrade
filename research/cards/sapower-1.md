# Card sapower-1: size-adjusted power of W73's rule variants on W73's design

Lane `sapower-1` (2026-12-03, UTC; DEEPER methods lane, simulation, descriptive). From the first
follow-up of w73-power-1 (#322). Methodology study: no strategy, no backtest, no new gate, **no
verdict or count change, nothing adopted**. **Card written and pushed before any number of this
lane is computed** (w73-power-1's raw rates are known and quoted below).

## Question

w73-power-1 found that at a planted tau = 3 the IAAFT rank costs about 18 points of raw power
against "t >= 2 alone", the S kill 6-9 points. But "t alone" is oversized (9.8 / 11.8% at
tau = 0 in PS / PI) and the other variants are undersized (1.6-4.7%), so raw costs mix the size
correction with power loss. At equal size (5% under each cell's own null), how much power does
each component cost?

## Data (reused, no new draws)

w73-power-1's cached per-draw statistics: `w73-power-1/PS_nin1000.npz` and `PI_nin1000.npz` in
the data cache (1,000 outer draws each; per draw and tau in {0, 1, 2, 3, 4}: b, k = 0 t, the 40
shifted t, the 40 IAAFT t, the nested S 95% |t| (N_IN = 1,000), plus acf1 and r0). If a cache is
missing it is regenerated exactly with `research/lib/w73power1.py run <cell> 1000` (same seeds)
and checked against w73-power-1's raw table before use. No fit is rerun otherwise. New code:
`research/lib/sapower1.py` (reads the npz, computes thresholds and rates), offline tests
`tests/test_sapower1.py`.

## Rule variants (as w73-power-1's `rules`, predicted side)

tok = b > 0 and t >= 2; rs = shifted rank <= 2/41; ri = IAAFT rank <= 2/41 or acf1 < 0.8;
sk = t > S 95% |t|.

- (a) t alone: tok
- (b) t + IAAFT: tok & ri
- (c) t + IAAFT + S: tok & ri & sk
- (h) t + S: tok & sk (equals w73-power-1's (g) where S 95% >= 2 in every draw)
- (e) full rule: tok & rs & ri & sk
- (d) t + both ranks: tok & rs & ri (shown, for the S cost (d) - (e))

## Size adjustment (fixed now)

One continuous margin per rule, delta, shifts every t-based threshold of the rule by the same
amount; the rank parts are pass/fail per draw and are not moved (a rank cut can only move in
steps of 1/41, too coarse to size):

  rule_delta = (b > 0) & (t >= 2 + delta) & [t > S 95% + delta, if the rule has S] & [ranks]

For "t alone" this is exactly t >= its own null critical value (2 + delta = the tau = 0 t value
that 5% of draws reach). Per cell (PS, PI: each is its own null) and rule, delta_5 is set on the
tau = 0 draws as the smallest delta (over the observed breakpoints) with at most 50 of 1,000
draws passing (size <= 5.0%, as close to 5% from below as the draws allow). If even the most
permissive delta (2 + delta -> 0+, S line -> -infinity, i.e. only b > 0 and the ranks left)
passes fewer than 50 draws, the rule cannot reach 5% by its t margin; delta is then that most
permissive value and the achieved size is reported beside it.

- **SA (main, "equal size"):** each rule at its delta_5 (both directions: oversized rules get
  stricter, undersized rules looser). Size-adjusted power at tau 1-4 = rate of rule_delta_5 on
  the planted draws of that tau (same draws, paired).
- **SO (secondary, "oversize only", the usual convention):** delta = max(0, delta_5): only
  rules oversized at tau = 0 are made stricter; undersized rules keep t >= 2 and the S 95%.

## Cells and reported numbers

PS and PI (w73-power-1's main cells; PB is one world, no rate, not used). Per cell: delta_5,
2 + delta_5 and achieved size per rule; SA and SO power (%) at tau 1, 2, 3, 4 with MC SE; raw
power (w73-power-1's, recomputed from the same cache) beside them.

**Size-adjusted costs** (points, at each tau):
- IAAFT cost: (a) - (b); and on top of S: (h) - (c)
- S cost: (a) - (h); (b) - (c); (d) - (e)
- shifted cost: (c) - (e)
- the size share of a raw cost: raw cost - SA cost.

**MC SE of a cost:** (1) the paired SE (SD of the per-draw difference / sqrt(1,000)) with the
thresholds held fixed; (2) a bootstrap SE that also carries the threshold's own noise: 1,000
resamples of the 1,000 draw indices (tau = 0 and tau > 0 resampled jointly, since they share the
dose draws), delta_5 re-set on each resample, cost recomputed; seed 7900. The bootstrap SE is the
one read.

**Holdout check (out of sample thresholds):** delta_5 set on draws 0-499, SA power and costs
read on draws 500-999 (and the reverse), averaged; shown beside the in-sample SA costs.

## Labels and reading rule (descriptive, fixed now; w73-power-1's thresholds)

At tau = 3 (main reading; tau 1, 2, 4 shown), SA costs, in PS and PI; if they disagree, the
record says so and reads the larger:

- A component's SA cost is **cheap** if <= 5 points, **moderate** if > 5 and <= 10, **expensive**
  if > 10.
- **IAAFT rank:** read by (a) - (b). If cheap, the raw 18 points were mainly t alone's oversize
  ("size correction"); if moderate or expensive, the IAAFT rank loses power beyond its size
  correction. (h) - (c) (on top of S) is shown and labelled the same way.
- **S kill:** read by (b) - (c) (the full rule's S cost (d) - (e) shown); same labels.
- **shifted family:** (c) - (e), same labels (raw was 0.5, cheap).
- **Full rule at equal size:** weak (< 50%), adequate (50-80%), strong (> 80%) at tau = 3, SA.
- **Best sized variant:** the variant with the highest SA power at tau = 3 among (b), (c), (h),
  (e), and whether it beats the full rule by more than 2 bootstrap SEs of the paired difference.
  Shown only; no rule is proposed for adoption on this one design. (A proposal, if any, is a
  follow-up line, not adopted.)
- If a rule cannot reach 5% by its t margin, its SA power is read at its achieved (lower) size
  and the record says the comparison favours the others.

## Guess (before any number)

t alone's 5% critical value about 2.4-2.6; the IAAFT rank's SA cost moderate (5-10 points at
tau = 3: half of the raw 18 is size correction); the S kill's SA cost moderate to expensive
(t + S needs t above about 3.1, a much stricter line than t alone's sized 2.5); shifted family
cheap (< 1 point); full rule SA power about 35-45% (weak); t + S best sized variant but within
2 SE of the full rule.

## Limits (known before)

One design, one real outcome, lag-0 linear link, tau on the real B's SE (mean t about 0.8 tau
on the surrogate doses), as in w73-power-1. delta_5 is set on the same draws it is read on (the
bootstrap and the holdout check cover that). The rank cuts are not size-adjusted.
