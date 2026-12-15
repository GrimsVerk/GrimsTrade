# Card panel-episodes-1: are the leaning shifted nulls of W53/W54/W55 carried by a few shared episodes?

Lane `panel-episodes-1` (2026-12-02, UTC; DEEPER methods lane, **descriptive only**). No
strategy, no backtest, no gate, no new verdict, no count change, no adoption decision.
**Card written and pushed before any number of this lane is computed.**

## Question

Three cross-country BIS panel gates share W53's design (21 markets, 100 x twelve-month relative
USD log return after decision quarter d, controls c12/c36, market dummies, DK by quarter, 6
lags; earlier-dose family k = 13..52 quarters): W53 `hh-credit` (passed, t -2.71, killed by
R53), W54 `corp-credit` (fails, t -1.20), W55 `house-price` (fails, t -1.37, PR #261). All three
shifted families leaned toward the predicted b < 0 (medians -0.91, -1.21, -0.74), and
gate-null-5 (#259) showed the lean is not an echo of the true dose (rho_k near 0 at the leaning
k). gate-null-5's reading, not tested: the relative-return panel has a few slow country busts
that sit 6-12 years after booms in the same markets, so any slow dose large in those markets
then fits. **Is the "boom 6-12 years ago, relative bust now" alignment carried by one shared set
of outcome episodes?**

## Episodes, fixed here from the literature before any look

Systemic banking crises and asset-price busts in the 21 markets, after Laeven and Valencia
(2013, 2018, systemic banking crises database) and Reinhart and Rogoff (2009). Calendar years
of the outcome (the relative return being explained):

| Id | Episode | Markets | Outcome years |
|---|---|---|---|
| E1 | Nordic banking crises | FI, NO, SE | 1990-1993 |
| E2 | Japan bubble bust and banking crisis | JP | 1990-1998 |
| E3 | Asian crisis | HK, SG | 1997-1998 |
| E4 | Euro-area periphery banking and sovereign crisis | IE, ES, IT | 2008-2012 |
| E5 | GFC in the two core systemic crisis markets | US, GB | 2007-2009 |

(Malaysia, Korea, Thailand, Portugal and Greece are not among the 21 markets.) No episode is
added, removed or re-dated after the first number.

**Dropping an episode**: a row (market i, decision quarter d) is dropped when i is one of the
episode's markets and the row's twelve-month outcome window (months after the end of d) overlaps
any month of the episode's years. Only outcome rows are dropped; doses are untouched (a shifted
placebo still reads D(i, d - k) from any year). The true fit and all 40 shifted fits are then
recomputed on the kept rows, exactly as each gate's code does (rows whose shifted dose is
undefined drop out at that k).

## Cells, per gate

For each of W53, W54 and W55 (W55 only if its cached P8 vintage inputs are in the local cache under
`house-price-1/<P8V>/2026-12-02`; else skipped and said so):

1. Base (reproduction: must match each record's b, t, rows, shifted median and SD).
2. Drop all five episodes together.
3. Drop one episode at a time (E1..E5): five cells.

Shown per cell: rows, b, true t, shifted median, SD, 5/95%, lean (median / SD), -t rank among
the 41. No surrogate family (not part of the question).

W55's dose is rebuilt in this lane's code from its cached files with `hhcredit1`'s functions
(three-year 100 x log change of BIS real residential property prices, BIS key Q.<cc>.R.628 (P8 copy), as-known from 2014Q2, first vintage
2014-06-08 with L = d - 3 before), since PR #261 is not merged; it must reproduce W55's record
(t -1.37, shifted median -0.74, rank 5, 2,500 rows) or W55 is reported as not reproduced and
skipped.

## Benchmark: random pseudo-episodes

Dropping rows changes the shifted median by chance alone. For the drop-all cell, 200 random
pseudo-episode sets (seed 5656): for each of E1..E5, the same number of markets drawn at random
from the 21 and the same number of consecutive outcome years placed at a random start year
within 1979-2024; rows dropped by the same rule. Shown: where the real drop-all change of the
shifted median (toward zero) and of the true t falls among the 200 random drops (percentile).
Same benchmark for the single episode that moves the median most (its own size, 200 draws).

## Reading rule (descriptive, fixed now)

- **Carried by the shared episodes** for a gate: dropping all five moves the shifted median at
  least half-way to zero (|median| falls by >= 50%) AND that fall is beyond the 90th percentile
  of the random pseudo-episode drops.
- **Carried by one episode**: one episode alone moves the median at least half-way to zero, and
  beyond the 90th percentile of its own random benchmark.
- **Not carried**: the drop-all fall is < 50% or within the random band.
- **Shared** across the gates: the same verdict (and, for one episode, the same episode) in at
  least two of the gates. With W53 and W54 driven by co-moving credit booms, two of three
  is weak evidence and will be said so.
- The true t's move is shown beside it, read the same way (does the true t move with the
  shifted median, toward zero, or not).

None of this changes any verdict: W53 stays killed by R53, W54 and W55 stay failed.

## The rho_k helper

A small reusable module `research/lib/panelnull.py` with tests: for a panel dose
D(i, d) and rows (i, d, ...), per shift k, rho_k = corr(D(i, d), D(i, d - k)) over the rows
kept at k, **pooled** (gate-null-5's definition) and **within-market** (both series demeaned per
market over the kept rows, then pooled), with the number of rows. Shown for W53 and W54 (and
W55 if reproduced) beside t_k. Also the generic episode-drop and shifted-family helpers used
here.

## Data and code

No download. Cached inputs only: hh-credit-1 and corp-credit-1 P8 vintage files and the French
international returns via `hhcredit1` / `gatenull5` (imported, never edited), W55's P8 vintage files
from the house-price-1 cache. Code `research/lib/panelepisodes1.py`, `research/lib/panelnull.py`,
tests `tests/test_panelnull.py`. At most one heavy process. Results
`research/results/panel-episodes-1.md`, record `research/panel-episodes-1.md`, tries.md note rows.
