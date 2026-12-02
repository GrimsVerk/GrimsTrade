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

**The pattern replicates on independent data, but it is not universal and only partly
separated from a plain rebound.** On J25 (four pre-1927 stock markets + pooled-2's 21 bonds and
currencies) the sleeve's Sharpe in the half year after a re-entry is 0.62 against 0.34 on its
other invested time: **gap +0.28 (SE 0.14, z 1.99), positive in 17 of 25 series** (card:
replicates). The explicit lean book (full slot at the monthly resets in that half year,
own-vol otherwise) beats its own-vol twin under rule X by **+0.023 Sharpe a series (SE 0.011,
z 2.18; 18 of 25 ahead)** and passes all three kill rules. But: the stock part (P4) is weak
(+0.18, z 0.59, 2 of 4; book +0.011, z 0.47), the commodities run the other way (gap -0.26;
book **-0.075, z -3.05, 1 of 8 ahead**, drawdown per unit share x1.34), and matching on
drawdown depth leaves +0.23 of the +0.25 mean gap but at z 1.44 (card reading "in between").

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
  but g_dep's SE is larger and its z (1.44) is below the card's 1.645, so by the card it is
  "in between": not separated from a rebound effect, not explained by depth either. The bins
  are coarse (four, by drawdown / invested sd); time since the trough and the size of the
  prior fall were not matched.
- **The book.** The lean book's +0.023 is the size of own-vol's own pooled-41 lead (+0.022,
  #142) and of the kfair-1 same-rule differences (up to 0.026). It raises the mean share
  (0.68 to 0.74), but Sharpe is scale-free and KB3 is per unit of share. It passes the card's
  kills; it is **a lead for a carded follow-up, not a rule**. It is far below the project bar
  (`register/BAR.md`, z >= 4.70), and the commodity result (z -3.05 the wrong way) says the
  sign depends on the asset class.
- **For own-vol.** This supports ownvol-invested-1's conclusion that sigma52's flat-week zeros,
  which raise the share after re-entries, are not a defect to remove: on bonds and currencies
  the same lean, made explicit, adds a little more. It does not argue for changing the live
  `own_vol_70` book.

## Card against run (deviations and disclosures)

- None in the data, phase definitions, statistics, bootstrap, k rules or kill rules.
- Clock: the test A `tries.md` rows carry 18:11; the run was at about 18:10 UTC (commit a2c079a
  at 18:10 holds its output). The row stamp was typed by hand before the run.
- Test A ran twice on identical code and seed: the second run only captured the `tries.md`
  rows (deterministic; same numbers). Test B ran twice: the first run printed the results;
  the second, after a fix to the date span written into the `tries.md` rows only (all rows had
  1868..2025), wrote the same numbers. Nothing in the statistics changed between them.
- Test B's code was written after A's verdict (as the card's "run only if A replicates" implied)
  and pushed before B ran (commit "test B code ... before its run").
- Monthly re-entries use ">= 1 flat month" for the daily data's ">= 4 flat weeks", as carded;
  P4 and N5 segments (wars, data breaks) are booked separately and concatenated, as
  ownvol-indep-1 did; each segment has its own k.
- The B twin is rule X at target 0.66 with pooled-2's frozen sigma forms (36 monthly returns /
  `sigma52_skip` skip 1), not pooled-2's own `vt-own-70-x` (target 0.70, k including the current
  sigma); its Sharpe is therefore not pooled-2's printed number.

## Counts

16 rows in `tries.md`: 5 `note` rows for test A (J25, P4, B21, COM8, N5; descriptive, not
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
the same series: A replicates (J25 +0.28, z 1.99; P4 +0.18, z 0.59; COM8 -0.26), depth reading
in between (g_dep +0.23, z 1.44); B passes KB1-KB3 (J25 +0.023, z 2.18; P4 +0.011; COM8 -0.075,
z -3.05).

## Follow-ups (not run)

- DEEPER: a placebo for the lean, carded: the same full-slot lean placed at depth-matched
  invested dates *without* a re-entry (and at random invested dates of the same count), on J25.
  If the placebo earns as much, the book's gain is "more share in rebounds", not a re-entry
  effect; the A depth bins could not settle that (z 1.44).
- WIDER: why the sign flips on commodities and commodity currencies. A carded split of A by
  the size of the fall before the exit (or by the asset's skew) on pooled-2's 29 series plus
  N5, to see whether the phase pays only after deep falls in assets that rebound (bonds,
  stocks) and not in assets whose falls persist (commodities).
