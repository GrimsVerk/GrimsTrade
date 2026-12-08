# Card p1-joint-null-1: do the P1 crash-insurance timing verdicts survive a null that draws all countries jointly?

Lane `p1-joint-null-1`, written 2026-12-08 (UTC) **before any statistic of this test was
computed** (no joint-null world was drawn; the only runs before this card loaded the cached pools
and timed five worlds of the existing per-segment null, values not read). Research only: fake money,
data already in the local cache, no download, no change to the gym, the daily runner or the live
strategies. Train data only (everything is before 1927).

**Data.** Private dataset P1 (never named in this public repo; file locations from the private
registry via `private_dir`): the sovereign bond pool of `p1-bonds-1` (PR #399) and the equity pool
of `p1-stocks-1` (PR #415), rebuilt by their own code, unchanged. Non-commercial research use; raw
files never committed or redistributed; only statistics leave the cache.

## Why

Both records draw their null worlds (AR1 and block bootstrap, BB) **one segment at a time**, so in
a null world the countries (bonds) or sector groups (stocks) move independently and falls rarely
come together. The real falls come in linked clusters (bonds: 41 falls in 13 clusters, two of them
hold 23 falls; stocks: 27 falls in 10 clusters, one holds 9). A null without that co-movement is
too narrow for statistics that pool falls, and the cluster-level statistic G_cl is measured on far
fewer independent units than its null assumes. `p1-bonds-1`'s review put its cluster-level margin
at p 0.01-0.05 and queued this check as "the deciding check" (next-steps, DEEPER FIRST).

**This is a robustness check of existing verdicts, kill-only:** it can weaken a verdict or its
wording, never strengthen it. A joint p smaller than the card's p changes nothing.

## Statistics (unchanged from the two records)

Per world and observed, by the records' own code (`insure1709.timing`, `p1stocks1.cluster_gap`):

- **G** = mean over falls of (S of the rule minus the mean S over 200 rotations of its positions),
  the fall-weighted timing gap.
- **G_cl** = mean over linked clusters of the cluster's mean per-fall gap (each cluster weight 1),
  each world's G_cl on its own linked clusters.
- p = share of 1,000 worlds with a statistic at least the observed one (NaN worlds dropped).

Observed values are the records' (bonds G +0.286; stocks G +0.280, G_cl +0.224), recomputed here
as a plumbing check; bonds G_cl is computed the same way (the review's per-cluster gaps).

## The two joint nulls (new; same draws for every segment of a pool)

Segments, warm-up months, per-segment parameters (mean, sd, lag-1 acf clipped to +-0.9) and the
return pools are `p1bonds1.raws_of` / `attach_raw`, unchanged. A segment's months stay its own;
only the way their returns are drawn changes.

- **Eras.** The union of all segments' return months splits into maximal runs of consecutive
  calendar months (data-defined, no choice: P1's bond file has no prices 1908-1914, the equity
  file none 1914-08..12). Each era is drawn on its own.
- **JBB, joint stationary block bootstrap** (the joint analogue of BB). Per world and era, one
  shared source-month path tau over the era's calendar months: a stationary bootstrap of mean
  block 3 months (`insure1709.BLOCK`), circular in the era. Every segment's return at month t is
  its own observed return at month tau(t), so all segments present at tau(t) take the same
  calendar month and falls keep their co-movement. A segment with no return at tau(t) (its span
  is shorter than the era) takes its own return at the month tau(t) wrapped into its own span
  (span start + ((tau(t) - span start) mod span length)); such months are not joint. The share of
  segment-months drawn jointly is reported.
- **JAR1, joint Gaussian AR(1)** (the joint analogue of AR1). Each segment's AR(1) as in the
  card (own mean, sd, clipped lag-1 acf), with the innovations correlated across segments in the
  same calendar month: R = pairwise correlation of the segments' standardised AR(1) residuals over
  overlapping months (0 when fewer than 24 overlap), eigenvalues floored at 1e-6 and rescaled to
  a unit diagonal; per world one draw of N(0, R) for every calendar month.
- Seeds: JAR1 20, JBB 21 (both pools). Rotations inside a world as in the records (200 per world,
  same generator). 1,000 worlds per null per run.
- **Validity check (decided before the numbers):** the joint nulls exist to reproduce clustering.
  Reported per null: median falls per linked cluster and median share of falls in the largest
  cluster, for JBB / JAR1 and for the records' BB / AR1 (re-run with seeds 0 / 1, which also
  reproduces the records' p as a plumbing check). If JBB's median falls per cluster is not above
  BB's, the construction failed its purpose: the record says so and no wording changes.

p_J = the larger of p(JAR1) and p(JBB) on G; p_J_cl the same on G_cl (the records' "larger of the
two" rule).

## Runs

Deciding: each pool's primary (bonds d 20%, 54 segments; stocks d 25%, 39 segments).
Description (same nulls, 1,000 worlds, no verdict change by themselves): bonds check 2 (price
only, own rung 15%) and check 7 (signal one month older); stocks check 6a (d 20%, the rung that
read "timing") and check 7 (signal one month older).

## Verdicts (kill-only: final = the weaker of the record's verdict and the joint verdict)

Each card's own rule with the joint nulls in place of AR1 / BB, insurance tests and p_boot_cl
unchanged (they do not use a null world):

| Pool | Record's verdict | Joint verdict rule |
|---|---|---|
| Bonds (p1-bonds-1 card, G only) | Holds, timing beyond autocorrelation (p_null 0.000) | "Holds, timing" if p_J < 0.05; "In between" if p_J < 0.10; else "Holds only as lower exposure" |
| Stocks (p1-stocks-1 card, G and G_cl) | Holds only as lower exposure (p_null 0.018, p_null_cl 0.108) | cannot get stronger; only the wording below can change |

**Wording outcomes, written now.** Bonds SUMMARY line today: "on 1870-1926 sovereign credit
slides (private dataset P1, 13 clusters) trend shows timing beyond autocorrelation, handed back in
the rebound (#399)". The cluster-level reading decides the wording (the lead's framing):

- (A) p_J < 0.05 **and** p_J_cl < 0.05 (and the record's p_boot_cl < 0.05): wording stands, with
  "(also with countries drawn jointly, p_J x / p_J_cl y)".
- (B) not (A), but p_J < 0.10 and p_J_cl < 0.10: "... trend lost less in 12 of 13 clusters; timing
  beyond autocorrelation is in between once countries are drawn jointly (p x / y)".
- (C) otherwise: "... trend lost less in 12 of 13 clusters; timing beyond autocorrelation is not
  shown once countries are drawn jointly (p x / y): insurance as lower exposure, as on stocks".
  The record's headline verdict becomes the joint verdict ("In between" or "Holds only as lower
  exposure") with a note that the record's own nulls passed.

Stocks SUMMARY wording today: "trend lost less in 10/10 clusters; timing beats autocorrelated
worlds per fall but not per cluster (p 0.11): timing not shown". If p_J >= 0.05 the "per fall"
clause goes: "timing beats autocorrelated worlds neither per fall nor per cluster once groups are
drawn jointly (p x / y)". Otherwise unchanged. The cluster p quoted stays 0.11 unless p_J_cl is
larger. If stocks check 6a's joint p_J or p_J_cl is >= 0.05, the record's "fragile both ways"
sentence gets "(the d 20% timing reading does not survive joint draws)".

The insurance counts (12 of 13, 10 of 10 clusters), S against the fixed exposure and the
rebound readings use no null world and are not touched.

## Rows and counts

A re-scoring with a different null, no new backtest: the records' convention is that null worlds
get no rows. One `note` row per pool in `tries.md` (idea `p1-joint-null-1`) with the joint p and
the verdict. No new mechanism, no gate; counts unchanged (main at branch start: 141 mechanisms,
bar 0.10 / 141 = 0.00071). Code `research/lib/p1jointnull1.py`, tests
`tests/test_p1jointnull1.py`, tables `research/results/p1-joint-null-1.md`, record
`research/p1-joint-null-1.md`.
