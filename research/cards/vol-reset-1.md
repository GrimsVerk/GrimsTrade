# vol-reset-1: does own-vol's reset frequency matter (daily or weekly against monthly)?

Lane `vol-reset-1` (DEEPER, risk sizing), card written 2026-12-02 ~16:30 UTC **before any
number of this lane was computed** (no trial run of any book below; the commit time is the
record). Seen before writing: fastcap-1 (#253, its side note), conformal-1 (#251, its side note),
reshare-1 (#256), pooled-1 (#142), their records, cards and code; `next-steps.md` item 11(a).
Research only: fake money, cached keyless data, no download (the six's price cache is a local
copy of the git-ignored `research/data/` of an older lane worktree, 32 MB; French daily files
from the cache snapshot `french/2026-11-12`; pooled-1's index files from the cache
`insure-2/raw-2026-11-18/yahoo/`), no change to the gym, the daily runner, the scoreboard, the
workflows, the live strategies or the `own_vol_70` paper book. Nothing after 2025-10-31 is read;
the held-out year is not touched.

## What was seen before, and what is new here

- fastcap-1 (side note, post hoc): daily sigma52 own-vol (constant in-sample k, lag 2, band
  0.05) against the frozen monthly `own_vol_70` (expanding k, lag 1, no band) at about the same
  share: d +0.047 (SE 0.022) on the six, +0.014 (0.034) on US 1930-1993, +0.014 (0.026) on US
  1994-2025.
- conformal-1 (side note): weekly own-vol at share 0.77 against `own_vol_70` at 0.66: +0.045
  (SE 0.029) on the six, -0.013 (0.032) on US-A.
- Both comparisons mix the reset frequency with the k rule (constant in-sample against
  expanding), the fill lag, the band and (conformal-1) the exposure. Nobody has compared reset
  frequencies with everything else held equal, and nobody has looked on independent data beyond
  those two US side notes. That is this lane. The six are the **original sighting only**, not a
  test.

## Hypothesis

With the same sigma estimator, the same k rule and mean share, the same lag, band and costs,
resetting own-vol's share **daily** (primary) or **weekly** (secondary) instead of **monthly**
raises the `tsmom12` sleeve's Sharpe. One direction. Prior: low (the US side notes are near
zero). Even a pass is a lead, not a pick: no live change; anything selectable must clear
`research/register/BAR.md` (z >= 4.70), which this cannot.

## Mechanism note (stated before the run)

sigma52 (sum of the sleeve's excess returns per Monday-Sunday week, std over the last 52
complete weeks, x sqrt 52; fastcap-1's `sig52_series`, own-vol's estimator) changes only once a
week. So a daily book's target changes weekly; the daily book differs from the weekly one only
by trading back to target whenever the drifted share leaves the 0.05 band. Monthly against
weekly is the real difference in information (the sigma a monthly book uses is up to 4 weeks
older).

## Books (all: the `tsmom12` sleeve x share + bills; fastcap-1's `overlay`, imported)

Share target = min(1, k / sigma52_D) on decision days D, applied from D + 2 (information through
D's close, fill on D + 1; fastcap-1's `LAG`), no-trade band 0.05, 5 bps a reset on |change| x
the sleeve's gross; drift between resets. **k: a constant solved in-sample, per book and data
set, so the book's realised mean daily share over the scored window is T = 0.66** (reshare-1's
symmetric rule; the same for every book, favours none).

- `ov-d`: decision every calendar day (on the six and US frames this is reshare-1's `slow-d`;
  recomputed as a tie-back and baseline, not logged again as a new try).
- `ov-w`: decision every Friday.
- `ov-m`: decision on the 1st of each month.
- Tie-back only: `own_vol_70` (frozen, fastcap-1's `frozen_ownvol`), shown.

Sensitivity (shown, never deciding), each for d, w, m: `-c15` (15 bps a reset), `-c30`
(30 bps), `-b0` (no band), `-x` (tradable form: k re-solved on each 1st from all sigmas seen so
far for mean share 0.70, fastcap-1's `expanding_k`, warm-up share 0.70).

## Data sets

1. **US-A (primary independent test):** Ken French's daily US market, conformal-1's paper
   `tsmom12` sleeve (`fastcap1.us()`), scored **1930-07-01..1993-12-31**. US-B
   (1994-01-01..2025-10-31) shown, not deciding (it overlaps the six's calendar).
2. **pooled-41 (second independent test):** pooled-1's 41 markets (10 US industries since 1927,
   13 developed and 10 other stock indices, 8 ETFs; `pooled1.load_all`), each market's
   `tsmom12` from `pooled1_core.run_market` (Friday decisions, fill one session late, 2 bps a
   side, cash 0). Own-vol books per market on its **sessions**: sigma52 as `pooled1_core.sigma52`
   (weeks complete before the session), decided at a session's close, applied from two sessions
   later (same lag as above), band 0.05, 5 bps; daily = every session, weekly = the last session
   of each calendar week, monthly = the first session of each month. k per market and book for
   a mean share of 0.66 over that market's scored sessions (from the first session where sigma52
   exists + 2). Per market d = weekly Sharpe (sqrt 52) of the book minus `ov-m`'s; pooled D =
   mean over markets, SE from pooled-1's joint circular block bootstrap of calendar weeks
   (52-week blocks, 2,000 draws, seed 0, `pooled1_core.bootstrap`). Shown: the before-1994 subset
   as pooled-1 defines it, and the four groups.
3. **The six (sighting only):** fastcap-1's `six()`, scored 1997-02-01..2025-10-31.

d on single frames: Sharpe difference (daily excess, sqrt 365), paired stationary bootstrap
(block 20, 2,000 draws; fastcap-1's `sharpe_diff`).

## Pass rule (fixed here)

Primary contrast `ov-d` minus `ov-m`. **Pass** (reset frequency is a lead worth one more look)
only if **all** hold:

- P1: US-A d / SE >= 1;
- P2: pooled-41 D / SE >= 1;
- P3: d > 0 on the six (same sign as the sighting).

Otherwise **not confirmed**: daily resets are closed as a Sharpe lever on own-vol (do-not-redo).
If P1-P3 fail for `ov-d` but all hold for `ov-w` minus `ov-m`, it is reported as a secondary
pass that needs another independent look (two contrasts were looked at), not a lead.
Turnover, reset cost a year, worst drawdown and the cost sensitivity are reported for every book;
if a pass disappears at 15 bps a reset on US-A or pooled-41, that is said next to the verdict.

## Logging

`tries.md`: one row per new book and data set (`variant`: `ov-d@pooled-41`, `ov-w@pooled-41`;
`baseline`: `ov-m` books; `robustness`: everything else). Record `research/vol-reset-1.md`,
tables `research/results/vol-reset-1.md` (+ `.json`), code `research/lib/volreset1.py`
(imports fastcap-1, reshare-1 and pooled-1 code, edits none), offline tests
`tests/test_volreset1.py`.
