# Card lomo-null-1: is "the true t rests on one or two markets" unusual for these panels?

Lane `lomo-null-1` (2026-12-02, UTC; DEEPER methods lane, **descriptive only**; the DEEPER
follow-up named by panel-tdrop-1, PR #293, next-steps item 14). No strategy, no backtest, no gate,
no new verdict, no count change, no adoption decision. **Card written and pushed before any number
of this lane is computed.** (panel-tdrop-1's published true-fit numbers, quoted in its record, were
read to write it.)

## Question

panel-tdrop-1 found that 1- or 2-market drops halve the true t of most past panel gates (W38
Sweden, W54 Ireland, W55 New Zealand, ...), and that W53, W56 and W57 are not halved by any 1- or
2-drop. It did not say whether that is unusual: with |t| about 1-3, 13-21 unequal markets and the
Driscoll-Kraay t, a halving pair may be what any fit of that size looks like. Here: for each gate,
fits from the gate's **own null family** (earlier-dose shifts and IAAFT / shared-phase surrogates)
whose |t| is near the true |t| get the same drop table; where does the true fit sit among them?

## Gates (fixed now)

The panel gates of panel-tdrop-1 with |t_true| >= 1.2 whose null family is earlier-dose shifts
plus IAAFT or shared-phase surrogates, rebuilt with each gate's own loader, fit, shifts and
surrogate generator (imported, not edited; the loaders as in panel-tdrop-1's `load_gate`, copied
with attribution while #293 is not merged):

| Gate | true t (record) | markets | shifts (gate's own) | surrogates (gate's own generator, own seed) |
|---|---:|---:|---|---|
| W38 `consumption-cycle` | -1.88 | 14 | k 4..23 years (20) | `jstgates1.phase_panel` shared-phase, seed 381 |
| W53 `hh-credit` | -2.71 | 21 | k 13..52 quarters (40) | `hhcredit1.surrogates` IAAFT, seed 5353 |
| W54 `corp-credit` | -1.20 | 21 | k 13..52 quarters (40) | same, seed 5454 |
| W55 `house-price` | -1.37 | 21 | k 13..52 quarters (40) | same, seed 5555 |
| W56 `house-value` | -2.24 | 18 | k 13..52 quarters (40) | same, seed 5656 |
| W57 `deficit-premium` | +1.91 | 21 | k 2..21 years (20) | `patentgate1.surrogates` IAAFT, seed 5757 |
| W66 `inflation-uncertainty` | -1.59 | 7 | k 25..103 months, step 2 (40) | `hhcredit1.surrogates` IAAFT, seed 6666 |

A gate is reproduced when its true t is within 0.006 of the record and the row count is exact;
otherwise it is not run and the record says so.

**Skipped, and why** (fixed now): W41 (its surrogates are random event months, not IAAFT or
shared-phase), W41n (shifts only, no surrogate family), the weak t's W39, W50, W59, W63, W64 and
R53 (|t| < 1: the halving rule then needs a move of less than 0.5 in t; panel-tdrop-1 already
labels their line "weak t"), W40, W18, W62, W65 and single-series gates (as panel-tdrop-1).

## Null pool and matching (fixed now)

- **No real-aligned fits.** The pool holds only (a) the gate's own earlier-dose shifts (k > 0, the
  dose of k periods before, as the gates used; no k = 0 and no later-dose shift) and (b) surrogate
  doses: the gate's own 40 (own seed) plus 360 more from the same generator with this lane's seed
  7171 (to have enough fits near the true |t|). Rows, outcomes, controls and the fit are the
  gate's own; only the dose column changes.
- **Window:** a pool fit is matched when |t| is within a factor 1.25 of |t_true|:
  |t_true| / 1.25 <= |t| <= 1.25 |t_true|, either sign.
- **Cap:** at most 60 matched fits per gate; if more match, a fixed-seed sample (seed 7171) of 60.
  Fewer than 10 matched: the gate's cells are reported as "too few", no percentile.

## Drops and statistics per fit (fixed now)

For the true fit and every matched null fit, with the same drop rule as panel-tdrop-1 (a dropped
market's outcome rows go; the dose and the other markets' relative outcomes stay as built) and
the halving rule taken against **that fit's own t** (s = its sign: halves when
s x t_drop <= |t| / 2; undefined drops are "not computable", never halving):

- **h1, h2**: share of single and of pair drops that halve (all of them, exact).
- **h3**: share of triple drops that halve: exact when C(n, 3) <= 300, else the same fixed-seed
  sample (seed 7171) of 300 triples for the true fit and all its null fits (the true fit's exact
  share from panel-tdrop-1 is shown beside it).
- **few**: "rests on <= 2 markets" (panel-tdrop-1's line): some single or pair drop halves it.
- **fwl**: the largest single market share of the fit's b (FWL split, % of b; checked to sum to
  b), as panel-tdrop-1's "largest single share".

Per gate: matched count (shifts / surrogates) and median |t|; the null rate of **few** and of
"some single halves"; null median of h2, h3, fwl; and the **percentile of the true fit** among the
matched null fits for h2, h3 and fwl (share strictly below, ties counted half,
`panelnull.percentile`).

## Summary rule (fixed now)

Per gate, on h2 (share of pair drops that halve) as the primary statistic:

- true percentile >= 90: "**more concentrated than its null**" (fewer markets carry it than for
  matched null fits);
- <= 10: "**less concentrated than its null**";
- otherwise "**ordinary for its null**".

Shown beside it, not part of the line: the null rate of "rests on <= 2 markets" against the true
fit's own few (yes/no), and the h3 and fwl percentiles. Across gates: how many gates in each
class. Answer to the question: "unusual" for a gate only if the line is "more concentrated".

None of this changes a verdict: every gate keeps its record. Counts unchanged. No method is
adopted.

## Guess (before any number)

- Most gates (5 of 7 or more, 60%) are "ordinary for its null".
- The null rate of "rests on <= 2 markets" is above 50% for the middle t's W38, W54, W55, W66
  (55%) and below 30% for W53 and W56 (50%).
- W53 is "less concentrated than its null" (35%); W54 (Ireland 67% of b) is "more concentrated"
  (35%).

## Data and code

No download (0 bytes): cached files through the gates' own loaders. Code
`research/lib/lomonull1.py` (pushed before its first run; panel-tdrop-1's loaders, halving rule
and FWL split copied with attribution while #293 is open), tests `tests/test_lomonull1.py`
(offline: the window, the cap sample, the label capture, the percentile). Processes: at most
three light processes in parallel (one per gate group), each < 2 GB. Results
`research/results/lomo-null-1.md`, record `research/lomo-null-1.md`, `tries.md` note rows,
next-steps item 14 note.
