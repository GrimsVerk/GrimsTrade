# Card: inputs-map-1 (a map of input classes, tested and untested)

Lane `inputs-map-1`, 2026-12-08 (UTC). Meta lane, research only. Brief (via the lead): broaden
the KINDS of input fed to a rule, not only the amount of price data; build one table of every
input class with what was tested and what was not, then rank the untested classes and sketch
the top 3-5 lanes.

Written before the map. **This lane computes no statistic on any data**: no price, return or
dose is loaded; cache directories are only listed to say whether a free source is already on
disk. So there is no "number of a new test" to protect; the card fixes the scoring rule instead,
so the ranking cannot be bent to a favourite after the table is written.

## Sources read

`research/tries.md` (rows and idea names), every gate record named in `research/gate-null.md`
(W1-W102) and its "Count after" notes, `research/wide-*.md`, `research/ideas.md`,
`research/SUMMARY.md` ("What we know now" and the verdict sections), `research/register/BAR.md`,
and the screens and surveys that cover inputs (`macro-1`, `info-1`, `slow-1`, `rl-1`, `rl-2`,
`invest-1`, `ecy-parts-1`, `panic-words-1`, `survey-8`, `wide-20`, `wide-49`, `data-wide-1`).

## Input classes (at least these)

Prices and their transforms; macro levels and vintages; money and credit aggregates;
yield-curve shape and term premium; market-implied policy expectations; central-bank text;
news text and counts; survey expectations; positioning (CFTC COT); flows; options-implied
measures; fundamentals; cross-asset signals; calendar/event; on-chain crypto.

## What each row states

What was tested (gate ids, strategy ideas, screens), the verdict, the independent observations
a free source offers, and what is honestly untested. "Tested" means a pre-registered gate, a
strategy try or a logged screen; "filtered" (a card's F1/F2 filter or a power verdict before
any data) and "listed" are NOT tested and are reported as untested.

Independent observations: for an event design, the number of events; for a persistent monthly
or quarterly dose, the gate records' own effective counts where they exist, otherwise
T x (1 - rho) / (1 + rho) with rho the dose's lag-1 autocorrelation as a record reports it, or a
plain order of magnitude marked as such. Figures from memory are marked `[memory]`.

## Scoring rule for the untested classes (fixed now)

- **P, prior after the haircut (0-3).** 0: no published predictive claim for asset-class returns
  at a weekly-or-slower horizon (contemporaneous fits do not count). 1: one paper or mixed
  evidence. 2: several papers or an out-of-sample claim. 3: a claim that held up after
  publication. survey-7b's haircut (a published effect keeps 0-30% of its paper size out of
  sample) applies to every class alike, so it lowers P by at most one step where the only
  evidence is the original in-sample paper.
- **O, independent observations available free (0-3).** 0: under 30; 1: 30-100; 2: 100-300;
  3: over 300; counted on data the source papers did not use where that matters.
- **Score = P x O.** Ties broken by (a) distance from a dead try (a disguise of a dead gate ranks
  lower), then (b) whether the free data are already in the cache.
- Text and news classes must state their look-ahead fix: a dictionary or count measure fixed on
  the card, or timestamped text read by a model whose training cut-off precedes the test period.

## Counts

None change: no mechanism is gated or tested here. One `note` row in `tries.md` (no Sharpe, not
selectable, does not move N). Project counts are quoted from `gate-null.md` on `main` at merge.
