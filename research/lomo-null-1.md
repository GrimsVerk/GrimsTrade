# lomo-null-1: "the true t rests on one or two markets" is what matched null fits look like in 6 of 7 gates; W38 (Sweden) is "more concentrated" by the card's rule, just (91st percentile; 79th-86th in narrower windows, post hoc)

Lane `lomo-null-1` (2026-12-02, UTC; DEEPER methods lane, **descriptive only**; next-steps item 14,
the DEEPER follow-up named by panel-tdrop-1, PR #293). No strategy, no backtest, no gate, no new
verdict, no count change, no adoption decision. Card:
[`cards/lomo-null-1.md`](cards/lomo-null-1.md) (pushed before any number, 6452b85). Code:
`research/lib/lomonull1.py` (pushed before the first run, 9b038f8; at the run, panel-tdrop-1's
loaders, halving rule, FWL split and design capture were copied with attribution from branch
`panel-tdrop-1`; after #293 merged, the halving rule, drop sets, triple sample and FWL split are
imported from `paneltdrop1.py` and the copies deleted, the rerun gave identical numbers; the
card's "copied while #293 is not merged" no longer applies; the card stays frozen), tests `tests/test_lomonull1.py` (6, offline: the halving rule, the window, the
cap and triple samples, the row-label capture with the FWL split summing to b, the summary line).
Results: [`results/lomo-null-1.md`](results/lomo-null-1.md) (the card's run, 22:28 UTC; rerun at
22:47 UTC after the refactor with identical numbers, file kept; a
first launch stopped at load because the worktree lacked the gitignored local config, before any
number). No download (0 bytes). **All seven gates reproduce their records** (t within 0.006, rows
exact) and panel-tdrop-1's single and pair counts (checked by hand against its record).

**Question.** panel-tdrop-1 found that a 1- or 2-market drop halves the true t of most past panel
gates (W38 Sweden, W54 Ireland, W55 New Zealand, W66 Germany) but of none of W53, W56, W57. Is that
unusual, or what any |t| near 1-3 on 7-21 unequal markets looks like? For each gate, fits from
its **own** null family with |t| within a factor 1.25 of the true |t| got the same drop table:

- **No real-aligned fits.** The pool is the gate's own earlier-dose shifts only (k > 0: W38 k
  4-23 years, W53-W56 k 13-52 quarters, W57 k 2-21 years, W66 k 25-103 months) plus surrogate
  doses from the gate's own generator (IAAFT; W38 shared-phase): its own 40 (own seed) and 360
  more (seed 7171). Rows, outcomes, controls and fit are the gate's own.
- Matched fits (either sign) capped at 60 by a fixed-seed sample; the same 300 sampled triples
  (or all, W66) for the true fit and its null fits; halving against each fit's own t
  (s x t_drop <= |t| / 2); drop rule as panel-tdrop-1 (outcome rows only).
- Card's rule on h2 (the share of pair drops that halve): true percentile among matched null
  fits >= 90 "more concentrated", <= 10 "less concentrated", else "ordinary".

## Answer in five lines

1. **Ordinary in 6 of 7 gates; W38 is "more concentrated than its null", just:** h2 8.8% at the
   91st percentile; 54 of 60 null fits below, 1 tie: one more null fit at or above would make it
   "ordinary"; post hoc, a narrower window (x1.10 / x1.15) puts it at the 79th / 86th percentile
   (below). Triples 83rd, largest FWL share (Sweden 51%) 87th. Its matched null rests on <= 2
   markets in 58% of fits (35 of 60).
2. **For the middle t's, resting on <= 2 markets is near universal:** among matched null fits,
   93% (W54), 95% (W55) and 97% (W66) are halved by some single or pair drop, and about half by a
   single drop (48% / 53% / 58%). W54's Ireland share of b (67%) is at the 72nd percentile of the
   null's largest single shares (median 56%); W55's NZ 39% at the 18th; W66's DE 38% at the 12th.
3. **W53, W56 and W57 (not halved by any 1- or 2-drop):** their true h2 is 0, the floor. W56
   and W57 beat 75% of their matched null fits (45 of 60 have h2 > 0) and tie with 25% (15 of
   60 at 0); W53 beats 12 of 27 (44%) and ties with 15 (56%). The labels are set by the (carded)
   tie convention: for W56/W57 the half-tie rule gives the 12.5th percentile ("ordinary"),
   strictly-below would give 0 ("less concentrated"), at-or-below 25. The card's 10/90 rule is not
   symmetric for h2: "less concentrated" is out of reach for a true 0 when 20% or more of null
   fits are 0 too. The null rests on <= 2 markets in 44% (W53), 75% (W56) and 75% (W57) of fits.
   Their largest FWL shares are among the most spread: 7th, 7th and 22nd percentile (W53 IE 21%
   against a null median of 31%; W56 FI 28% against 39%).
4. So **"rests on one or two markets" says little by itself** for these panels at |t| about
   1.2-1.9: most null fits of that size do the same. The one gate where it says more is W38
   (Sweden), and only just (one null fit from "ordinary"; 79th-86th percentile in narrower
   windows, post hoc).
5. Within the gates, the earlier-dose shifts near the true |t| rest on <= 2 markets more often
   than the surrogates (W53 5 of 5 vs 7 of 22, W57 4 of 4 vs 41 of 56; W56 5 of 10 vs 40 of 50,
   the exception), as panel-lomo-2 found for the leaning bands (one or two markets each); only
   3-14 shifts per gate fall in the window, so this is a hint, not a measured difference.

Nothing here changes a verdict: W53 stays killed by R53; all others stay failed; counts
unchanged.

## Summary table

| Gate | true t | matched (used; shifts among used) | true rests on <= 2 | null rate rests on <= 2 | null rate single halves | true h2 | pct h2 | pct h3 | true largest FWL share (pct) | line (card) |
|---|---:|---|---|---:|---:|---:|---:|---:|---|---|
| W38 `consumption-cycle` | -1.88 | 82 (60; 3) | yes | 58% | 10% | 8.8% | 91 | 83 | SWE 51% (87) | **more concentrated** |
| W53 `hh-credit` | -2.71 | 27 (27; 5) | no | 44% | 0% | 0.0% | 28 | 17 | IE 21% (7) | ordinary |
| W54 `corp-credit` | -1.20 | 101 (60; 3) | yes | 93% | 48% | 6.7% | 55 | 44 | IE 67% (72) | ordinary |
| W55 `house-price` | -1.37 | 84 (60; 3) | yes | 95% | 53% | 3.3% | 23 | 42 | NZ 39% (18) | ordinary |
| W56 `house-value` | -2.24 | 78 (60; 10) | no | 75% | 10% | 0.0% | 12 | 30 | FI 28% (7) | ordinary |
| W57 `deficit-premium` | +1.91 | 61 (60; 4) | no | 75% | 13% | 0.0% | 12 | 16 | MY 33% (22) | ordinary |
| W66 `inflation-uncertainty` | -1.59 | 64 (60; 4) | yes | 97% | 58% | 14.3% | 28 | 33 | DE 38% (12) | ordinary |

Matched null |t| medians (true |t|): W38 1.75 (1.88), W53 2.52 (2.71), W54 1.16 (1.20), W55 1.37
(1.37), W56 2.17 (2.24), W57 1.79 (1.91), W66 1.57 (1.59). Null medians of h2: W38 2%, W53 0%,
W54 5%, W55 7%, W56 2%, W57 1%, W66 24%; of h3: 6%, 1%, 10%, 12%, 6%, 4%, 34%. True h3 on the
300-triple sample vs panel-tdrop-1's exact share: W38 12.0% (12.1%), W53 0.0% (0.0%), W54 10.0%
(9.2%), W55 10.0% (8.4%), W56 2.3% (3.1%), W57 0.3% (0.5%), W66 28.6% (exact, 28.6%).

## Reading

- panel-tdrop-1's line "true t rests on <= 2 markets" is the norm, not a warning, for a
  Driscoll-Kraay t of 1.2-1.9 on these panels: the null fits share it 58-97% of the time. A drop
  table of the true t alone cannot tell concentration from ordinary sampling spread; beside its
  own matched null it can. W38 is the one gate past the card's line, and only just (91st
  percentile; 54 of 60 null fits below, 1 tie: one more null fit at or above would make it
  "ordinary"; post hoc, a narrower window x1.10 / x1.15 puts it at the 79th / 86th percentile).
- W53 (no triple halves it; IE 21% of b): its h2 of 0 beats 12 of 27 matched null fits (44%) and
  ties with the other 15 (56%): the carded half-tie rule gives the 28th percentile ("ordinary"),
  strictly-below would give 0, at-or-below 56, so here too the tie convention sets the label;
  its FWL share is more spread than the null's (7th percentile).
  As before, what killed W53 is its replication R53 on other years, not market concentration.
- Ireland's 67% of W54's b, the most striking single share in panel-tdrop-1, is ordinary for a
  W54-sized fit on this panel (72nd percentile; null 90th percentile 93%).
- Method suggestion (not adopted; the lead decides): if a k-market-drop column of the true t is
  ever shown beside a panel gate, show its matched-null percentile with it; the raw "rests on
  <= 2" line is uninformative at these t's. Cost here: under four minutes for seven gates.

## Guess against result

The card guessed: 5 of 7 or more "ordinary" (60%; **yes**, 6 of 7). Null rate of "rests on <= 2"
above 50% for W38, W54, W55, W66 (55%; **yes**: 58%, 93%, 95%, 97%) and below 30% for W53 and W56
(50%; **no**: 44% and 75%). W53 "less concentrated" (35%; **no**, ordinary at pct 28, though its
FWL share is at the 7th). W54 "more concentrated" (35%; **no**, pct 55).

## Limits

- The matched null's |t| median sits a little below the true |t| in W38, W53, W56 and W57 (by
  0.07-0.19). Which way that moves the percentiles was not measured on the card's run. **Post hoc**
  (after the lead's review; same code, `--factor=`, results
  [`results/lomo-null-1-posthoc-x110-w38-w56-w57.md`](results/lomo-null-1-posthoc-x110-w38-w56-w57.md)
  and [`-x115-`](results/lomo-null-1-posthoc-x115-w38-w56-w57.md); not carded, no label rests on
  them): narrower windows put W38's h2 at the 86th percentile at x1.15 (46 matched; 39 below, 1
  tie, 6 above; null |t| median 1.85) and the 79th at x1.10 (26; 20 / 1 / 5; null median 1.88, the
  true |t|), both "ordinary" by the card's lines. W56 and W57 stay at h2 percentile 14 / 14 (x1.15)
  and 10.8 / 10.7 (x1.10; 8 of 37 and 6 of 28 null fits tie at 0, none below). The reviewer's own
  post hoc numbers agree.
- Matched fits are mostly surrogates (shifts 3-10 of the used fits); earlier-dose shifts and
  IAAFT/shared-phase surrogates are different nulls (the shifts keep each market's own dose
  path, the surrogates shuffle it), pooled here as the card fixed.
- h2 is a coarse statistic with many ties at 0 for the strong t's; with ties counted half, a
  true 0 cannot reach the 10% line when about 20% or more of null fits are 0 too.
- W53 has 27 matched fits (no cap needed), the others 60 of 61-101.
- One drop rule (outcome rows only), the DK t's known oversizing on slow panel doses
  (panel-cycle-1) applies to true and null fits alike; the percentiles compare like with like,
  not significance.
- Skipped (card): W41 (random event-month surrogates), W41n (shifts only), the weak t's (W39, W50,
  W59, W63, W64, R53), W40, W18, W62, W65.

## Size and data

No download (0 bytes): cached files through the gates' own loaders. Run time about 3 minutes for
all seven gates (one process, light): about 61 fits x 531 drops per 21-market gate. Code: after
#293 merged, `lomonull1.py` imports `halves`, `drop_sets`, `fwl_split` and `sample_sets` (as
`triple_sets`) from `paneltdrop1.py`; the design capture and the loaders stay local because
they take the dose and the shift k as arguments. The card's "copied while #293 is not merged"
no longer applies (card frozen).

## Rows in `tries.md`

Seven `note` rows (one per gate, the card's run) and one post hoc row (the narrower windows),
none counted as a try of a strategy or gate.

## Next

1. **Do not redo**: the matched-null percentile of the true t's 1/2/3-market drop table (h1, h2,
   h3, largest FWL share) for W38, W53-W57, W66 against their own shifts and IAAFT/shared-phase
   surrogates (this lane).
2. **DEEPER** (lane w38-sweden-1 is running it): W38's Sweden: is it the dose (Sweden's consumption path 1904-1947) or the
   outcome? Swap Sweden's dose with a surrogate while keeping the rest, and see whether its drop
   effect on the true t stays (one cell, descriptive).
3. **WIDER**: the same matched null for W41 and W41n with their own nulls (random event months;
   shifts only), which this card skipped.
