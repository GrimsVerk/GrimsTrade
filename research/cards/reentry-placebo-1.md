# reentry-placebo-1: does the re-entry lean beat the same lean placed at other invested dates?

Lane `reentry-placebo-1` (DEEPER; follow-up (d1)/(d2) of reentry-lean-1, #276, next-steps item
11), card written 2026-12-02, first pushed 18:38 UTC (commit 1514003), **before any number of this lane is computed** (no
placebo book, share-matched twin or placebo window has been built or printed). Research only:
fake money, cached keyless data, no download, no change to the gym, the daily runner, the
scoreboard, the workflows, the live strategies or the `own_vol_70` paper book. Nothing after
2025-10-31 is read; the held-out year stays untouched.

## The data are not fresh (stated before the run)

J25 (P4 + B21), COM8 and N5 were all used by #276, whose test B and post hoc results are known:
lean minus twin at 0.66 +0.023 (z 2.18); lean minus a twin at target 0.74 +0.015 (z 1.42, post
hoc); B does not follow A (corr +0.39); COM8 -0.075. This test was designed after those numbers,
so it is **a check on seen data, not a replication**. A pass here can only send the lean to new
data; it can never by itself justify any change to a book. A fail here is enough to drop the
lean (the check is one-sided in that sense).

## Question

#276's lean book (full slot at the monthly resets in the half year after a trend re-entry,
own-vol rule X at 0.66 otherwise) beat its own-vol twin, but part of that was extra exposure and
part looked like "less own-vol" rather than re-entry timing. The open question: **is there
anything special about the re-entry half year, or does the same lean placed at other invested
dates of the same drawdown depth earn as much?**

- H (re-entry effect): the lean at re-entries gains more (against a share-matched twin) than
  the same lean at depth-matched invested dates without a re-entry.
- H0a (rebound / depth): the depth-matched placebo gains as much: the lean is "more share when
  the asset is down", not a re-entry effect.
- H0b (no timing value at all): even random invested dates gain as much: the lean is exposure
  or "less own-vol", nothing about timing.

Prior: low. #276's share-matched gain was +0.015 at z 1.42, so the real lean alone is already
below 1.645 before any placebo is subtracted.

## Data (fixed, #276's loaders unchanged)

- **J25 = P4 + B21, deciding**, equal weight per series: P4 = the four pre-1927 stock markets
  (US, GB, DE, FR; `e4indep1.PRIMARY` segments, each booked separately and concatenated as
  #276); B21 = pooled-2's judged bonds and currencies.
- **Shown, not judged**: COM8 (pooled-2's commodity spot series) and N5 (DK, FI, IE, NO, SE,
  1975-2025).
- Sleeve, re-entry definition (>= 4 flat weeks / >= 1 flat month), phase length (182 days / 6
  months), monthly resets, frozen sigma forms, costs and scoring: all as
  `research/lib/reentrylean1_b.py` (`Sleeve`, `book`, `k_rule_x`, `run_books`' weekly / monthly
  scoring). Only series that #276 counted (>= 2 re-entries) enter.

## Books (fixed)

All books use **rule X** (docs/DECISIONS.md 2026-12-02: k re-solved at each monthly reset from
the sigmas of strictly earlier resets, one year of warm-up at the target) **at target 0.66**;
a lean book differs from the plain book only in that a reset falling inside one of its lean
windows sets the share to 1 (`reentrylean1_b.book` with the window mask replaced).

1. **RE (the real lean)**: windows = the re-entry phases (#276's `window` mask). One window
   per re-entry; its **effective length** is 182 days (6 months) cut where the next re-entry's
   window starts, so the union of windows is the phase mask.
2. **DEP (depth-matched placebo)**: per series and per segment, the same number of windows
   with the same effective lengths as RE, each placed at a start that is **not a re-entry**:
   the Monday of an invested week (weekly engine; invested = held on any step of the week) or
   an invested month (monthly), such that the window does not overlap any re-entry phase or
   another placebo window of the same draw and lies inside the segment's scored span. Depth
   = the asset's drawdown at the start step (level / running max - 1 from the scored start, as
   #276's test A) divided by the series' annualised sd of invested sleeve returns (A's scale).
   For each real re-entry (in a random order per draw), the placebo start is drawn uniformly
   from the **10 eligible starts nearest in depth** to that re-entry's depth (fewer if fewer
   are eligible; a re-entry with no eligible start left gets no placebo window in that draw,
   and the count is reported).
3. **RND (random placebo)**: as DEP, but each start drawn uniformly from all eligible starts.
4. **Twins (share-matched by design)**: for each lean book L, a rule-X plain own-vol twin
   whose target reproduces L's **mean share on invested steps** (steps where the sleeve is
   held; share = the planned share `book` returns, mean over the series' steps in all
   segments). Built from a grid of rule-X plain books at targets 0.50, 0.51, ..., 0.99: the
   twin is the mix of the two adjacent grid books whose mean invested shares bracket L's, with
   the weight that reproduces L's mean invested share exactly (a mix of two rule-X books 0.01
   apart in target, itself a tradable book). If L's share lies outside the grid's range, the
   nearest grid book is used and the series is flagged.
   Shown, not judged: the same with all-step mean share (#276's post hoc convention).

Placebo draws: **R = 100 draws per placebo type per series** (numpy `default_rng(1)`; DEP and
RND drawn independently).

## Statistics (fixed)

- Per series i and book L: **G_L,i = Sharpe(L) - Sharpe(twin of L)** on the scored weekly /
  monthly returns (as #276's test B; annualised x 52 / x 12). For DEP and RND, G is the mean
  over the R draws.
- **Quantity of interest: Q_dep = mean over J25 of (G_RE,i - G_DEP,i)**. Also Q_rnd (RND) and
  G_RE itself (the real lean against a share-matched twin by design), each per pool (J25, P4,
  B21; COM8, N5 shown).
- **SE**: #276's joint circular bootstrap of 12-month calendar blocks over one monthly calendar
  (2,000 draws, seed 0, `reentrylean1.draws_counts`), every book's Sharpe recomputed in each
  draw (placebo G averaged over its R draws within each bootstrap draw), D = nanmean over the
  pool's series in each draw. z = point / SE. Market-cluster SE shown beside it.

## Kill rule (fixed)

**The re-entry lean is dead unless Q_dep on J25 has z >= 1.645 AND Q_dep > 0 on P4 AND on B21.**

Readings (stated now, not kills):

- Q_dep passes: the re-entry half year carries something a depth-matched lean does not; still
  only a lead, on seen data, that needs new data (and the project bar, z >= 4.70) before any
  book change.
- Q_dep fails, Q_rnd z >= 1.645: the lean's timing value is "more share when the asset is down"
  (rebound), not re-entry.
- Both fail: no timing value beyond exposure shown; the lean is closed on these data.
- G_RE is reported with its z: if G_RE z < 1.645, the real lean does not beat a share-matched
  twin by design (#276's post hoc +0.015, z 1.42, redone per series by design).
- Depth-match quality (stated, not a kill): mean depth of RE starts against DEP starts per pool;
  if the J25 mean depth gap exceeds 0.25 (one of A's bins), the record says the match is poor
  and DEP's reading is weakened in that direction.

## Checks before the verdict (fixed)

- Reproduction: RE against #276's plain twin at 0.66 must give #276's J25 test B D (+0.023 to
  three decimals); if it does not, stop and find out why before any placebo number is read.
- Twin matching: the mean |share(L) - share(twin)| on invested steps over all books < 0.001.

## Tries

One `variant` row (`reentry-lean-vs-depth-placebo@J25`, Q_dep), `robustness` rows for Q_dep on
P4, B21, COM8, N5, `note` rows for Q_rnd and G_RE per pool (descriptive). Placebo books are not
strategies and get no rows of their own. Per-series numbers in `results/reentry-placebo-1.md`
(+ `.json`). Record: `research/reentry-placebo-1.md`.
