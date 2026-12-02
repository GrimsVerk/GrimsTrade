# kfair-1: how much does an in-sample constant k flatter own-vol books and their comparisons?

Lane `kfair-1` (DEEPER, methods check), card written 2026-12-02 ~16:55 UTC **before any number
of this lane was computed** (no trial run of any book below; the commit time is the record).
Seen before writing: the records, cards and code of fastcap-1 (#253), reshare-1 (#256),
conformal-1 (#251), vol-reset-1 (#263, branch `vol-reset-1`, open), fastcap-stocks-1 (#266,
branch `fastcap-stocks-1`, open) and pooled-1 (#142), and their published numbers. Both open
branches are merged into this branch (unchanged) so their code can be imported. Research only:
fake money, cached keyless data, no download (the six's price cache is a local copy of the
git-ignored `research/data/` of an older lane worktree, 32 MB; French daily files from the cache
snapshot `french/2026-11-12`; pooled-1's index files from the cache), no change to the gym, the
daily runner, the scoreboard, the workflows, the live strategies or the `own_vol_70` paper book.
Nothing after 2025-10-31 is read; the held-out year is not touched. **Everything here is a
methods check of earlier verdicts: no new idea, no variant that could be selected.**

## Why

Own-vol sizing sets the `tsmom12` sleeve's share to min(1, k / sigma). Several lanes compared
books with **one constant k per book solved over the whole scored window** so that the book's
mean daily share hits a target ("rule C"; reshare-1's rule, also the slow twins of fastcap-1 and
conformal-1). That k uses every future sigma, so it is not tradable. vol-reset-1 split
fastcap-1's +0.047 side note and found +0.035 of it was this constant k on the six (US
1930-1993: about +0.005). Nobody has measured how much rule C moves (a) a book's own Sharpe and
(b) the Sharpe **difference** between two books, which is what the kill rules use, or whether
any kill or pass outcome rests on it.

## The two k rules

- **C (as the lanes ran it):** one constant k per book, solved by bisection so the book's mean
  daily share over the scored window equals the target T (or the other book's realised share
  where a lane matched to that). Imported unchanged (`reshare1.match`, `fastcap1.match_k`,
  `conformal1.match_k`).
- **X (tradable, this lane's convention for the re-score):** k is re-solved at the **first
  decision step of each calendar month** (the 1st on calendar-day frames; the first session of
  the month on session data) with `fastcap1.solve_k` on **every finite, positive sigma of the
  book's own forecast at steps strictly before it** (every day on day frames, every session on
  session data), for a mean of min(1, k / sigma) equal to T; k is held between re-solves.
  **Warm-up:** no k until the re-solve date is at least 365 calendar days after the book's first
  finite sigma; until then the book's target share is T. On a calendar-day frame with T = 0.70
  this is fastcap-1's `expanding_k` exactly (an offline test checks it); the new function also
  runs on session arrays, which `expanding_k` (calendar 1sts) cannot.
- Everything else (forecast, decision days, lag 2 or the lane's lag, band, costs, overlay,
  scored window, crash windows, measures) is the lane's own, imported. Expanding books keep each
  lane's scored window; their warm-up months inside it count at share T.

## What is re-scored (fixed here; each lane's own deciding pair and kill or pass rule)

| Lane | Pair (book against twin) | Lane's k rule | X re-score | T | Lane's rule re-applied |
|---|---|---|---|---|---|
| fastcap-1 | `fc-ewma10`, `fc-range10` (six) against sigma52 daily twin | book X (0.70), twin C matched to the book's share | both X | 0.70 | K1-K3, six deciding; US-A (EWMA only) confirmation |
| reshare-1 | `rs-42`, `fc-ewma10` against `slow-d` | all C, T 0.66; rs-42 a C scale on both k's | all X; rs-42 = the state machine on the two X shares (no scale) | 0.66 | K1-K3, six deciding; US-A shown |
| conformal-1 | `aci-main` against weekly own-vol twin | aci has no k; twin C matched to aci's share | twin X | aci-main's realised mean share in the window (the lane's matching number; the one in-sample number left) | K1 breaches, K2 drawdown, K3 Sharpe; six, then US-A |
| vol-reset-1 | `ov-d`, `ov-w` against `ov-m` | all C, T 0.66 | all X | 0.66 | P1 US-A d/SE >= 1, P2 pooled-41 z >= 1, P3 six d > 0 |
| fastcap-stocks-1 | `fc-ewma10`, `rs-42` against `slow-d`, 23 non-US indices | all C per market, T 0.66 | all X per market | 0.66 | K1-K4 pooled on `nonus23` |

Frames: the six 1997-02-01..2025-10-31, US-A 1930-07-01..1993-12-31 (fastcap-1's frames;
conformal-1's own data objects and windows for its pair), pooled-1's 41 markets on session data
(vol-reset-1's `market_books`) and fastcap-stocks-1's 23 non-US calendar frames. US-B is not
re-scored.

**Reproduction gate:** every rule-C book is rebuilt here and must reproduce its lane's published
Sharpe to 3 decimals (pooled: the lane's D to 4 decimals); otherwise the lane stops and reports
the gap before any X number is read.

## Measures (all descriptive)

- **(a) Own-Sharpe flattery** of each book type (sigma52 daily `slow-d`, `ov-w`, `ov-m`,
  `fc-ewma10`, `fc-range10`, `rs-42`, weekly own-vol `ownvol-w`): Sharpe(C) minus Sharpe(X) at
  the same T, paired stationary bootstrap SE (block 20 days, 2,000 draws, seed 0) on the frames;
  on pooled sets the mean per-market difference with the lane's joint bootstrap.
- **(b) Difference flattery** for each pair: d_C minus d_X (d = book minus twin), SE from the
  same bootstrap draws (the four series resampled together).
- Realised mean shares of every C and X book (X does not hit T exactly), and for K1 the crash
  loss per unit of mean share (shown, not part of any rule).
- **Outcome table:** for each lane verdict, every kill or pass condition under the lane's own
  rule and under X; "changes" = the condition or the overall verdict flips.

## Expectation and what counts as an answer

No pass or kill here: this lane answers a size question. Stated expectation (before numbers):
rule C flatters a slow book's own Sharpe by a few hundredths on the six (vol-reset-1: +0.035 for
`ov-m`) and less on US-A; it flatters differences less when both books use C, more when only
the twin does (fastcap-1, conformal-1), and I expect **no verdict to flip** (the kills had
margins of 1.2-2.5 SE on K3 and, on the six, K1/K2 margins far larger than an exposure shift of
a few points). A flip of any verdict is reported as the headline.

## Proposal (not adopted here)

From the numbers the record proposes one convention for future own-vol comparisons (expected:
"every book's k is rule X with the same T; rule C only as a labelled check"). The proposal goes
to `next-steps.md` for the lead; `protocol.md` is not edited.

## Counting

Rows in `tries.md` (one run): every X book on each frame or pooled set, `robustness`, labelled
`methods check` in the name; no `variant` rows (nothing here can be selected). Rule-C books
rebuilt for the reproduction gate are the lanes' own rows and are not logged again.
