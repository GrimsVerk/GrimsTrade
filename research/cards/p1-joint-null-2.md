# Card p1-joint-null-2: does the timing on the stale-filtered P1 equity index survive drawing groups jointly?

Lane `p1-joint-null-2` (briefed as `p1-joint-null-1`; that name is #456's, so the branch, idea and
files use `-2`), written 2026-12-15 (UTC) **before any statistic of this test was computed**: no
joint-null world has been drawn on the filtered index, and no new number of any kind has been
computed in this lane. Research only: fake money, data already in the local cache (no download),
no change to the gym, the daily runner, the scoreboard, the workflows or the live strategies.
Train data only (everything is before 1927). DEEPER follow-up listed by p1-stale-ownvol-1 (#571)
and in lead 3's hand-over ("Run #456's joint-draw null on the stale-filtered P1 index").

**Data.** Private dataset P1, "London equities 1869-1926 (private dataset P1)": never named in
this public repo; file paths from the private registry via `private_dir`; non-commercial research
use; raw files never committed or redistributed; agents see counts and statistics only, never raw
rows. The index is rebuilt by #571's own code, unchanged.

## What had been seen when this was written

- #456 (p1-joint-null-1): card, record, results and code (`p1jointnull1.py`). Its stocks primary
  (unfiltered index, d 25%) read G p_J 0.028, G_cl p_J 0.092; check 6a (unfiltered, d 20%)
  0.002 / 0.013. Its caveat: the joint worlds cluster only a little more than the per-segment
  worlds (stocks median falls a linked cluster: observed 2.70, BB 1.83, JBB 2.00).
- #571 (p1-stale-ownvol-1): card, record, results (all public). On the robust index (both ends
  traded, A4z fill) at d 20%: 44 falls in 13 linked clusters, G +0.277 (p AR1 / BB 0.000 /
  0.000), G_cl +0.269 (p_null_cl 0.001 / 0.001), p_boot_cl 0.000, record verdict "Holds, timing
  beyond autocorrelation (not exposure only)". Post hoc rows: robust at d 25% (30 / 9, G_cl
  +0.270, p_cl 0.005 / 0.015); base-A4z at d 20% (34 / 9, G_cl +0.225, p_cl 0.010 / 0.035).
  The record (and SUMMARY) call the reading fragile: the rise in G_cl comes from re-clustering
  (base's 1897-1910 cluster splits into four, 1923-25 into two), not from larger gaps in the
  same falls.
- #577 (p1-railway-issuer-1): how a joint null is applied as a kill-only check to an insurance
  verdict (final verdict = the weaker of the card verdict and the joint verdict; #456's wording
  outcome A / B / C), and its fix of the verdict comparison (the record verdict's "(not exposure
  only)" tail is stripped before comparing).
- DECISIONS R1 / R2 (2026-12-09) and the re-test rule (2026-12-09); protocol.md "Counting tries".

## Why

#571's timing reading on the filtered index rests on 13 equal-weighted linked clusters, measured
against per-segment null worlds in which the 19 sector groups move independently. Real falls come
in linked multi-group episodes (one cluster holds 15 of the 44 falls and 14 groups). #456 built
nulls that keep same-month co-movement across segments; on the unfiltered index they changed
little. This card asks whether the filtered index's timing survives them too. Because the
filtered reading rests on the cluster layout, the cluster-level p is the one to watch.

**Kill-only robustness check of an existing verdict.** It can weaken the verdict or its wording,
never strengthen it. A joint p smaller than the record's changes nothing.

## The index (fixed now, #571's, unchanged)

`p1staleownvol1.setup()`, pairs kept by mode `"both"` (a pair counts only if its start and end
months both show trading: the month's high above its low), group levels by
`p1staleownvol1.levels_of` (`p1stocks1.index_levels` with `first_zero=True`, the A4z fill),
segments by `p1staleownvol1.segs_of` (`p1bonds1.pool_segs`, 1869-01..1926-12), raw returns by
`p1bonds1.attach_raw(segs, levels, 0)`. Rung d = 20%, #571's own ladder choice (`p1bonds1.choose`
on the robust fall counts); the run asserts that the ladder still picks 20% and stops if not.

## The nulls (exactly #456's, unchanged code)

`p1jointnull1.draw(run, kind, 1000)`, `p1jointnull1.world_stats`, statistics by the records' own
code (`insure1709.timing`, `p1stocks1.cluster_gap`):

- **JBB** (seed 21): per world and era (maximal runs of consecutive calendar months in the union
  of the segments' months), one shared stationary block-bootstrap path of source calendar months,
  mean block 3 months, circular in the era; every segment takes its own observed return at the
  shared month, or, where its span lacks that month, at the month wrapped into its own span. The
  share of segment-months drawn jointly is reported.
- **JAR1** (seed 20): each segment's Gaussian AR(1) (own mean, sd, lag-1 acf clipped to +-0.9),
  innovations correlated across segments in the same calendar month (pairwise correlation of the
  standardised AR(1) residuals over overlaps of at least 24 months, else 0; eigenvalues floored at
  1e-6 and rescaled to a unit diagonal).
- **Plumbing check:** the record's AR1 (seed 0) and BB (seed 1) worlds, 1,000 each, through the
  same `draw`; they must reproduce #571's p_null 0.000 / 0.000 and p_null_cl 0.001 / 0.001 and
  the observed G +0.277, G_cl +0.269 and p_boot_cl 0.000. A mismatch stops the lane before any
  joint p is read.
- 200 rotations per world (`p1bonds1.WORLD_ROT`), as the records. p = share of worlds with a
  statistic at least the observed one (NaN worlds dropped). **p_J = the larger of p(JAR1) and
  p(JBB) on G; p_J_cl the same on G_cl.**
- **Validity check (as #456):** median falls per linked cluster and median share of falls in the
  largest cluster, for JBB / JAR1 and for BB / AR1, against the observed. If JBB's median falls
  per cluster is not above BB's, the construction failed its purpose on this index: the record
  says so and no wording changes.

3 worker processes (`--workers 3`), every run under the open-audit hook
(`uv run python -I research/lib/p8audit.py research/lib/p1jointnull2.py ...`). One configuration,
run once. Before the logged run, at most one timing run of 2 worlds per null whose outputs are not
printed or read (code path and run time only).

## Runs

- **Deciding:** robust index, d 20% (#571's card primary): AR1, BB (plumbing), JAR1, JBB.
- **Description (no verdict change by themselves), JAR1 and JBB only:**
  - robust index at d 25% (#571's post hoc rung; the unfiltered primary's rung);
  - base-A4z (unfiltered, mode `"all"`) at d 20%, the same-rung control. #456's check 6a is the
    same index and rung on `p1stocks1`'s own levels (0.002 / 0.013); #571 found the A4z change
    does not move it, so this row is also a second plumbing check.
- Not run (left for their own cards): a signal one month older on the robust index (#571's
  "smoothness-free timing" follow-up; running it here would spend that test's first look), the
  end-only index, any crisis-calendar null.

## Verdict and wording (kill-only; fixed now)

**Joint verdict** by p1-stocks-1's card rule with the joint nulls in place of AR1 / BB
(`p1jointnull1.stock_verdict`; the insurance tests, S against the fixed exposure and p_boot_cl use
no null world and stay as #571 recorded):

- "Holds, timing beyond autocorrelation" if p_J < 0.05 and p_J_cl < 0.05 and p_boot_cl < 0.05;
- "In between" if not that, but p_J < 0.10 and p_J_cl < 0.10;
- else "Holds only as lower exposure".

**Final verdict = the weaker of the record's verdict ("Holds, timing beyond autocorrelation") and
the joint verdict** (comparison on the verdict text without its "(not exposure only)" tail, as
#577 fixed it).

**Wording outcome (#456 / #577, same thresholds):** (A) p_J < 0.05 and p_J_cl < 0.05 and
p_boot_cl < 0.05; (B) not (A), but p_J < 0.10 and p_J_cl < 0.10; (C) otherwise. Proposed SUMMARY
text for the summary lane (this lane does not edit SUMMARY), today's P1 equities line begins
"timing beyond autocorrelation on a stale-price-filtered index (p_cl 0.001, 13 clusters)":

- (A): "... (p_cl 0.001, 13 clusters; also with groups drawn jointly, p_J x / p_J_cl y, which
  rules out same-month co-movement but not the crisis calendar itself)". Rest unchanged.
- (B): "on a stale-price-filtered index timing beyond autocorrelation per fall, but only in
  between per cluster once groups are drawn jointly (p_J x / p_J_cl y; per-segment p_cl 0.001,
  13 clusters)". Rest unchanged.
- (C): "on a stale-price-filtered index timing beats per-segment worlds (p_cl 0.001, 13
  clusters) but is not shown once groups are drawn jointly (p_J x / p_J_cl y): lower exposure,
  as at the unfiltered index's own threshold". Rest unchanged.

The description rows change no wording, with one exception fixed now: if robust at d 25% gives
p_J or p_J_cl >= 0.05, the record adds "(at d 25% the filtered timing does not survive joint
draws)" to the fragility sentence it proposes, as #456 did for check 6a.

## Rows and counts

**Not a re-test and not a gate.** The re-test rule (DECISIONS 2026-12-09) covers a dead
mechanism re-tested in a gate; this re-scores an existing insurance verdict with a different
null: no new backtest, no new configuration of the rule, no outcome selectable. R1 (power guards)
does not bind: no gate id, no power guard, no pass that counts (as #577). By the records'
convention (#456, #577) null worlds get no rows: **one `note` row** in `tries.md` (idea
`p1-joint-null-2`, eleven cells) with G, p_J, G_cl, p_J_cl, the joint and final verdicts and the
wording outcome. **Counts unchanged:** 150 mechanisms / 30 tested by a strategy / 132 gates / ten
kill-only passes (`ledgerconsistency1.py` on main at branch start, 3cdc0cc5), bar 0.10 / 150 =
0.000667. Nothing here counts toward N.

Code `research/lib/p1jointnull2.py` (imports `p1jointnull1`, `p1staleownvol1`, `p1bonds1`,
`p1stocks1`, `insure1709` unchanged), tests `tests/test_p1jointnull2.py` (synthetic data only),
tables `research/results/p1-joint-null-2.md`, record `research/p1-joint-null-2.md`. World
statistics (our own numbers, not data) cached under the cache root,
`p1-joint-null-2/worlds.json`, sha256 in `MANIFEST.sha256` beside it.

## Limitations stated now

- #456's caveat carries over: joint 3-month blocks and same-month correlation keep the
  co-movement of single months, not of multi-month slides, so the check answers "does same-month
  co-movement explain the timing?", not "does the crisis calendar explain it?".
- The filtered index has 13 clusters, several of them single falls; G_cl in joint worlds is
  measured on each world's own clusters, whose number varies. The p_J_cl is about the cluster
  layout as much as about the rule.
- P1 equities have been scored about 16 ways (#571's tally); this adds re-scorings, not
  independent evidence.
