# reentry-lean-1: does the half year after a trend re-entry pay more per unit of risk on data the origin never used?

Lane `reentry-lean-1` (DEEPER; follow-up of ownvol-invested-1's post hoc table, #271),
2026-12-02 (UTC). Branch `reentry-lean-1`, PR #276. Research only: fake money, cached keyless
data, no download (the e4-indep-1 / ownvol-indep-1 pre-1927 files, pooled-2's data-long-3
bonds, rates and currencies, datahub gold and the French country files, all already in the
cache), no change to the gym, the daily runner, the scoreboard, the workflows, the live
strategies or the `own_vol_70` paper book. Nothing after 2025-10-31 read; the held-out year
untouched. Card (pushed at 18:07 UTC before any number on these data, clock line fixed at 18:07
before any code): [`cards/reentry-lean-1.md`](cards/reentry-lean-1.md). Tables:
[`results/reentry-lean-1.md`](results/reentry-lean-1.md) (test A) and
[`results/reentry-lean-1-b.md`](results/reentry-lean-1-b.md) (test B), each with a `.json`.
Code: `lib/reentrylean1.py` (A), `lib/reentrylean1_b.py` (B; written after A replicated, as
the card allows, and pushed before B ran); tests `tests/test_reentrylean1.py`.

**What is new.** ownvol-invested-1 found, post hoc, that the `tsmom12` sleeve earned about
twice its usual return per unit of risk in the 182 days after a re-entry (pooled-1's 41
markets, US 1930-1993). That idea came from those data, so it was not judged on them. Nobody had
looked at the re-entry phase on other data, and no lane had tested an explicit re-entry lean
(a search of `tries.md`, `ideas.md`, `next-steps.md`; fast-reentry, reentry-reconcile-1 and
e4-anatomy-1 are about *when* to re-enter, not about sizing after re-entry).

## The answer on one screen

**The pattern replicates on independent data by the card's descriptive rule (one-sided z >=
1.645 on J25; P4 only 2 of 4; the project bar is z 4.70), but it is not universal and not
separated from a plain rebound. The explicit lean book passes its kill rules as carded, but about
a third of its gain is extra exposure and the rest is below z 1.645 (post hoc).** On J25 (four
pre-1927 stock markets + pooled-2's 21 bonds and currencies) the sleeve's Sharpe in the half
year after a re-entry is 0.62 against 0.34 on its other invested time: **gap +0.28 (SE 0.14,
z 1.99), positive in 17 of 25 series** (card: replicates). The explicit lean book (full slot at
the monthly resets in that half year, own-vol otherwise) beats its own-vol twin under rule X by
**+0.023 Sharpe a series (SE 0.011, z 2.18; 18 of 25 ahead)** and passes all three kill rules
as carded. But it holds more on average (mean share 0.74 against 0.68). Against a
share-matched twin (post hoc, review-requested) the lead is **+0.015 (SE 0.0105, z 1.42, 17 of
25)**. B also does not follow A's phase gap series by series (correlation +0.39): it gains most
on the commodity currencies, where A's gap is negative, so part of B is "less own-vol" rather
than "more re-entry". The stock part (P4) is weak (A +0.18, z 0.59, 2 of 4; book +0.011, z
0.47). The commodities run the other way (A -0.26; book **-0.075, z -3.05, 1 of 8 ahead**,
drawdown per unit share x1.34). Matching on drawdown depth leaves +0.23 of the +0.25 mean gap
but at z 1.44. That fits neither of the card's two confound readings; the code's third label,
"in between", was not on the card (see "Card against run").

| Test A: Sharpe phase minus other invested time | N | phase / other | D | SE (cluster) | z | > 0 |
|---|---:|---|---:|---|---:|---:|
| **J25 (deciding)** | 25 | 0.62 / 0.34 | **+0.282** | 0.142 (0.094) | **+1.99** | 17/25 |
| P4 pre-1927 stocks (judged part) | 4 | 0.70 / 0.52 | +0.178 | 0.300 (0.308) | +0.59 | 2/4 |
| B21 bonds + currencies (judged part) | 21 | 0.60 / 0.30 | +0.302 | 0.159 (0.099) | +1.89 | 15/21 |
| COM8 commodity spot (shown) | 8 | 0.29 / 0.56 | -0.264 | 0.169 | -1.57 | 2/8 |
| N5 Nordic/Irish stocks 1975-2025 (shown) | 5 | 0.98 / 0.63 | +0.350 | 0.264 | +1.32 | 4/5 |

| Test A, confound (J25) | D | SE | z |
|---|---:|---:|---:|
| g_raw: (phase mean - other mean) / invested sd | +0.252 | 0.137 | +1.84 |
| g_dep: the same within drawdown-depth bins | +0.229 | 0.159 | +1.44 |
| asset's own Sharpe in phase windows minus outside (buy-and-hold) | +0.358 | 0.109 | +3.29 |

| Test B: lean minus twin, rule X (rule C beside) | N | Sharpe twin / lean | D | SE | z | ahead | mean share twin / lean | KB3 ratio |
|---|---:|---|---:|---:|---:|---:|---|---:|
| **J25 (deciding)** | 25 | 0.293 / 0.317 | **+0.023** | 0.011 | **+2.18** | 18/25 (C 18/25) | 0.68 / 0.74 | 0.970 (C 1.006) |
| P4 | 4 | 0.412 / 0.422 | +0.011 | 0.023 | +0.47 | 3/4 | 0.67 / 0.74 | 0.979 |
| B21 | 21 | 0.271 / 0.297 | +0.026 | 0.012 | +2.16 | 15/21 | 0.68 / 0.74 | 0.970 |
| COM8 (shown) | 8 | 0.421 / 0.346 | -0.075 | 0.025 | -3.05 | 1/8 | 0.59 / 0.68 | 1.336 |
| N5 (shown) | 5 | 0.574 / 0.597 | +0.022 | 0.022 | +1.04 | 4/5 | 0.68 / 0.76 | 0.912 |
| J25 under rule C (shown) | 25 | 0.309 / 0.331 | +0.022 | 0.011 | +2.08 | 18/25 | 0.68 / 0.75 | 1.006 |

Kill rules (card): KB1 z >= 1.645 on J25: **passes** (2.18). KB2 D > 0 on P4 and on B21:
**passes** (+0.011, +0.026), but P4 only just. KB3 median drawdown-per-unit-share ratio <= 1.10:
**passes** (0.970; rule C 1.006). The count of series ahead is 18 of 25 under both k rules.

### Post hoc, review-requested (uncarded; `results/reentry-lean-1-posthoc.md`)

| Lean (rule X, 0.66) minus a share-matched twin (rule X, target 0.74) | N | D | SE | z | ahead | mean share lean / twin |
|---|---:|---:|---:|---:|---:|---|
| J25 | 25 | +0.015 | 0.0105 | +1.42 | 17/25 | 0.74 / 0.75 |
| P4 | 4 | +0.009 | 0.022 | +0.40 | 3/4 | 0.74 / 0.75 |
| B21 | 21 | +0.016 | 0.012 | +1.37 | 14/21 | 0.74 / 0.75 |
| COM8 (shown) | 8 | -0.073 | 0.025 | -2.92 | 1/8 | 0.68 / 0.67 |
| N5 (shown) | 5 | +0.013 | 0.020 | +0.67 | 4/5 | 0.76 / 0.76 |

| Sub-group | N | A: mean phase gap a | B: mean d (twin 0.66) |
|---|---:|---:|---:|
| US bonds | 3 | +0.330 | +0.019 |
| foreign bonds | 9 | +0.606 | +0.019 |
| currencies | 9 | -0.011 | +0.034 |
| of which CAD, AUD, NZD, NOK | 4 | -0.255 | +0.062 |
| P4 | 4 | +0.178 | +0.011 |
| COM8 | 8 | -0.264 | -0.075 |

Correlation of a_i and d_i over J25: +0.39. The reviewer of #276 also ran a placebo with the
phase mask rolled by 100 offsets (J25 mean -0.004, sd 0.010; the actual lean beat all 100). It
was not share-matched, so it does not separate timing from exposure; shown, not checked here.

## Reading

- **What replicates.** On bonds and currencies, never used by the origin, the first half year
  of a new uptrend has paid about twice the late trend per unit of risk (0.60 against 0.30),
  close to the origin's stock ratio (0.82 against 0.48). Foreign government bonds carry it
  (9 of 9 positive); the commodity currencies (CAD, AUD, NZD, NOK), JPY and the 2-year US note
  are negative. The
  pre-1927 stocks are split: US and FR positive, GB and DE negative, so the stock evidence
  outside pooled-1 is not there (4 series, SE 0.30).
- **Not universal.** On commodity spot series (smoothed PPI and gold, not judged, as pooled-2
  kept them apart) the sign flips in A and B; gold's phase Sharpe is 0.01 against 1.07. A
  mechanism that only works in some asset classes needs a reason before anyone leans on it.
- **The confound.** The phase is a rebound window: buy-and-hold also earns far more there
  (+0.36 Sharpe, z 3.29, larger than the sleeve's gap). Within the same drawdown-depth bins
  the sleeve's gap barely shrinks (+0.229 against +0.252), so depth alone does not explain it;
  but g_dep's SE is larger and its z (1.44) is below the card's 1.645. The card had two
  readings, "beyond depth" (z >= 1.645 and g_dep >= g_raw / 2) and "not separated" (g_dep <
  g_raw / 2 or z < 1.0); z 1.44 at a ratio of 0.91 fits neither. So: not shown to be beyond a
  rebound effect, and not explained by depth either. The bins
  are coarse (four, by drawdown / invested sd); time since the trough and the size of the
  prior fall were not matched.
- **The book.** The lean book's +0.023 against the 0.66 twin passes the card's kills as
  carded. It is not a like-for-like comparison of timing, though. Sharpe is *not* scale-free
  here: the share is capped at 1 (min(1, k / sigma)), and the 0.66 twin trails the raw sleeve
  on J25 (by 0.016 Sharpe a series, the reviewer's figure, not recomputed here), so any move of the share toward 1 adds Sharpe. The lean book holds 0.74
  on average against the twin's 0.68. Against a twin at the same mean share (target 0.74, post
  hoc) the lead is +0.015 (z 1.42): about a third of the +0.023 is extra exposure, and the
  rest is below the card's 1.645. KB3 is per unit of share, so the drawdown condition is
  exposure-fair.
- **B does not follow A.** If the book's gain came from the phase gap, it would be largest
  where the gap is largest. It is not: the foreign bonds have the largest gap (+0.61) and gain
  +0.019; the currencies have no gap (-0.01) and gain +0.034; the commodity currencies have a
  negative gap (-0.26) and gain the most (+0.062). The correlation over J25 is +0.39. This
  matches pooled-2 (#159): own-vol costs Sharpe on the commodity currencies and helps on
  commodity spot. A lean that sets the share to 1 for a third of invested time is partly "less
  own-vol". That fits B's gain on the commodity currencies and its loss on COM8 (-0.075).
- **What was knowable before the card.** pooled-2's per-group own-vol results were in the
  records when the card was written. Judging on B21 and showing COM8 apart followed pooled-2's
  own split, but it also left out the pool where own-vol was known to help (so where a step
  away from own-vol was likely to cost) and kept one where own-vol was known to cost. The card
  did not say so; it should have.
- **For own-vol.** This is consistent with ownvol-invested-1's conclusion that sigma52's
  flat-week zeros, which raise the share after re-entries, are not a defect to remove. It does
  not show that an explicit lean adds anything beyond exposure and beyond "less own-vol", and
  it does not argue for changing the live `own_vol_70` book. It is **a lead for a carded
  follow-up, not a rule**, far below the project bar (`register/BAR.md`, z >= 4.70).

## Card against run (deviations and disclosures)

- None in the data, phase definitions, statistics, bootstrap, k rules or kill rules, with one
  exception in the confound reading: the card defined two readings ("beyond depth"; "not
  separated from a rebound-after-depth effect") and no third. The code (`verdict()` in
  `lib/reentrylean1.py`, commit 91267c3, pushed before the run) added "in between" for the gap
  the card left open (g_dep >= g_raw / 2 and 1.0 <= z < 1.645), and the result fell there.
  The record now says that it fits neither carded reading; the label "in between" in
  `results/reentry-lean-1.md` and the A rows of `tries.md` is the code's, not the card's.
- The `tries.md` A rows for P4, B21, COM8 and N5 say "verdict A replicates": that is J25's
  verdict, repeated on each row, not a verdict for that pool.
- Post hoc, after the verdict, at the reviewer's request (uncarded, two `note` rows): the
  share-matched twin and the A/B alignment table above (`lib/reentrylean1_posthoc.py`).
- Clock: the test A `tries.md` rows carry 18:11; the run was at about 18:10 UTC (commit a2c079a
  at 18:10 holds its output). The row stamp was typed by hand before the run.
- Test A ran twice on identical code and seed: the second run only captured the `tries.md`
  rows (deterministic; same numbers). Test B ran twice: the first run printed the results;
  the second, after a fix to the date span written into the `tries.md` rows only (all rows had
  1868..2025), wrote the same numbers. Nothing in the statistics changed between them.
- Test B's code was pushed before B ran (push log: ab8c5e0 "test B code ... before its run",
  then a91896a with the run).
- Monthly re-entries use ">= 1 flat month" for the daily data's ">= 4 flat weeks", as carded;
  P4 and N5 segments (wars, data breaks) are booked separately and concatenated, as
  ownvol-indep-1 did; each segment has its own k.
- The B twin is rule X at target 0.66 with pooled-2's frozen sigma forms (36 monthly returns /
  `sigma52_skip` skip 1), not pooled-2's own `vt-own-70-x` (target 0.70, k including the current
  sigma); its Sharpe is therefore not pooled-2's printed number.

## Counts

18 rows in `tries.md`: 2 post hoc `note` rows (share-matched twin, A/B alignment), 5 `note` rows for test A (J25, P4, B21, COM8, N5; descriptive, not
selectable), 1 `variant` (`reentry-lean@J25`, rule X), 1 `baseline` (`own-vol-twin-X@J25`),
9 `robustness` (rule C on J25; X and C on P4, B21, COM8, N5). The project bar is not approached;
`register/BAR.md` not edited.

## Caveats

- **Few independent episodes.** About 25-35 re-entries a series, but they share calendars
  (the 1970s-80s rate peaks, 2008, 2020-22 for bonds; the dollar cycle for currencies). The
  joint 12-month block bootstrap keeps that; the market-cluster SE (0.094) is smaller and
  ignores it.
- **Rebuilt series.** Constant-maturity bonds, monthly-average foreign yields (smoothed, half a
  month late), interbank carry (pooled-2's caveats); pre-1927 price indices with patched and
  unweighted parts (e4-indep-1's caveats); cash at 0 on P4 and N5, at the bill on B21.
- **Phase definition** (>= 4 flat weeks / >= 1 flat month, 182 days / 6 months) is the
  origin's and was not varied; neither was the lean's size (full slot) or its timing (next
  monthly reset).
- **The A gap and the B gain are different sizes** because the twin already leans into
  re-entries through sigma's flat-week zeros, and the phase is about a third of invested time.

## Do not redo

The `tsmom12` sleeve's Sharpe in the half year after a re-entry (>= 4 flat weeks / >= 1 flat
month) against its other invested time, on P4 (pre-1927 US, GB, DE, FR), pooled-2's 21 bonds and
currencies, COM8 and N5, with a depth-binned control; and the lean book (full slot at monthly
resets in that half year, own-vol rule X / C at 0.66 otherwise) against the plain own-vol twin on
the same series: A replicates (J25 +0.28, z 1.99; P4 +0.18, z 0.59; COM8 -0.26), depth
control fits neither carded reading (g_dep +0.23, z 1.44); B passes KB1-KB3 as carded (J25
+0.023, z 2.18; P4 +0.011; COM8 -0.075, z -3.05); against a share-matched twin (post hoc)
+0.015 (z 1.42).

## Follow-ups (not run)

- DEEPER: a placebo for the lean, carded: the same full-slot lean placed at depth-matched
  invested dates *without* a re-entry (and at random invested dates of the same count), on J25,
  every book against a share-matched twin (the comparison this lane ran only post hoc).
  If the placebo earns as much, the book's gain is "more share in rebounds", not a re-entry
  effect; the A depth bins could not settle that (z 1.44).
- WIDER: why the sign flips on commodities and commodity currencies. A carded split of A by
  the size of the fall before the exit (or by the asset's skew) on pooled-2's 29 series plus
  N5, to see whether the phase pays only after deep falls in assets that rebound (bonds,
  stocks) and not in assets whose falls persist (commodities).
