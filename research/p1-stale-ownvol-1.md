# p1-stale-ownvol-1: is the P1 equity index smooth because of stale prices, and own-vol on it?

Lane `p1-stale-ownvol-1`, 2026-12-09 (UTC), PR #571. Research only: fake money, data already in
the local cache (no download), no change to the gym, the daily runner, the scoreboard, the
workflows or the live strategies. Card: [`cards/p1-stale-ownvol-1.md`](cards/p1-stale-ownvol-1.md)
(commit de71e968, after a counts-only data step, before any return). Tables:
[`results/p1-stale-ownvol-1.md`](results/p1-stale-ownvol-1.md) (smoothness, before scoring),
`results/p1-stale-ownvol-1-part1-{robust,base,end}.md` (the scored indices),
`results/p1-stale-ownvol-1-part1-{base-d0.20,robust-d0.25}.md` (post hoc), data step
[`results/p1-stale-ownvol-1-data.md`](results/p1-stale-ownvol-1-data.md). Code:
`lib/p1staleownvol1.py` (reuses `p1stocks1`, `p1bonds1`, `insure1709` unchanged, plus a
`first_zero` option in `p1stocks1.index_levels` whose default keeps #415's numbers), tests
`tests/test_p1staleownvol1.py`. Every run under the open-audit hook (`p8audit.py`), 0 refusals.

**Data: private dataset P1**, "London equities 1869-1926 (private dataset P1)": not named here;
file paths from the private registry; raw files never committed; agents saw counts and
statistics only, never raw rows.

## The answer on one screen

**Part 1: the smoothness is not mainly stale prices; part 2 (own-vol) stops by the card.** Keeping
only pairs whose start and end months show trading (the month's high above its low) drops
18-40% of the pairs but leaves the group indices about as autocorrelated as before: median
segment lag-1 acf **+0.200** against +0.231 unfiltered (group-level Delta -0.015; 16 of 19
groups lower, sign p 0.002, but well short of the card's -0.05 for "moves"). The pooled index's
lag-1 acf falls from +0.41 to +0.36 and its volatility rises from 5.4% to 6.9% a year, so stale
quotes do damp the index, but most of the autocorrelation stays. +0.200 is above the card's
smoothness line (+0.15), so **no own-vol number was computed**. (Its power would have been low
anyway: 0.21 at the 41's +0.022, 0.73 at #110's +0.06; expected SE 0.026 from 19 groups with
mean pairwise correlation +0.34.)

**The timing verdict does move, and in the direction of timing.** On the robust index the card's
primary (p1-stocks-1's test, 1,000 AR1 and BB worlds) reads **"Holds, timing beyond
autocorrelation"**: 44 falls in 13 linked clusters at d = 20% (its own ladder choice), trend lost
less in 13 of 13 clusters and 44 of 44 falls, G_cl **+0.269** against AR1 / BB medians +0.066 /
+0.073, **p_null_cl 0.001 / 0.001**, p_boot_cl 0.000. The unfiltered control with the same A4
change (base-A4z) reproduces #415's verdict "Holds only as lower exposure" (d = 25%, 10 clusters,
G_cl +0.224, p_null_cl 0.093 / 0.105). By the card's rule the timing gap moves. Post hoc, to
separate the filter from the rung: at the same rung the filter still raises G_cl by about
+0.045 and lowers p (d 25%: +0.224 to +0.270, p_cl 0.105 to 0.015; d 20%: +0.225 to +0.269,
p_cl 0.035 to 0.001). **The rise does not come from a larger gap in the same falls** (review of
#571, checked here, `results/p1-stale-ownvol-1-clusters.md`, post hoc). At d 20%, in the 7
clusters both indices share, the robust gap is lower in 4 (1872-79 -0.11, 1890-93 -0.08,
1895-97 -0.08, 1918-22 -0.02) and slightly higher in 3 (1880-85 +0.04, 1888-89 +0.01, 1916-18
+0.01); mean change -0.034. G_cl rises through re-clustering: base's single 1897-1910 cluster
(g_c +0.239) becomes four on the robust index (+0.474, +0.212, +0.342, +0.321), and 1923-25
(+0.268) splits in two (+0.235, +0.629). With 13 equal-weighted clusters instead of 9 the null
also changes (AR1 median G_cl +0.066 against +0.097; BB 5-95% width 0.22 against 0.26; the
base-20% nulls have 200 worlds), which is part of the fall from p_cl 0.035 to 0.001. At d 25%
the filter merges base's only negative cluster (1888-89, -0.288) into one 1888-93 cluster
(+0.136). The unfiltered index already reads timing one rung lower (#415 check 6a, d 20%,
p_cl 0.035, 9 clusters).

**It is not a clean "timing shown" on old stocks.** P1 equities have now been scored about 16
ways (#415: primary and checks 2-10, 10 verdicts plus check 1 without one; this lane: 5): timing
5 (#415 check 6a; here base at 20%, robust at 20% and 25%, end-only), in between 1 (#415 check
7), lower exposure 7-8 (#415 primary and checks 2, 3, 4, 5, 10; here base-A4z at 25%; check 1
counted with them gives 8), too few falls 2 (#415 checks 8a, 8b). These are one data set looked
at many ways, not independent tests. SUMMARY line (the lead's ruling, applied in
`research/SUMMARY.md`): timing on the filtered index and on the unfiltered index one rung lower,
not at the unfiltered index's own threshold; the filter splits the same fall windows into more,
shorter clusters rather than raising the gap in the same falls; fragile, threshold- and
construction-dependent; own-vol not run.

| Index (A4z fill) | d | Falls / clusters | Clusters I > 0 | S rule / fixed | G (p AR1 / BB) | G_cl | AR1 / BB median G_cl | p_null_cl AR1 / BB | Verdict |
|---|---:|---|---|---|---|---:|---|---|---|
| **robust, both ends traded (card primary)** | 20% | 44 / 13 | 13 of 13 | 0.59 / 0.33 | +0.277 (0.000 / 0.000) | **+0.269** | +0.066 / +0.073 | **0.001 / 0.001** | **Holds, timing beyond autocorrelation** |
| base-A4z, unfiltered (control) | 25% | 27 / 10 | 10 of 10 | 0.59 / 0.32 | +0.280 (0.010 / 0.017) | +0.224 | +0.133 / +0.127 | 0.093 / 0.105 | Holds only as lower exposure |
| end-only (check, 200 worlds) | 20% | 44 / 10 | 10 of 10 | 0.62 / 0.34 | +0.298 (0.000 / 0.000) | +0.252 | +0.066 / +0.074 | 0.000 / 0.000 | Holds, timing beyond autocorrelation |
| post hoc: base-A4z at 20% (200) | 20% | 34 / 9 | 9 of 9 | 0.59 / 0.32 | +0.278 (0.000 / 0.000) | +0.225 | +0.097 / +0.072 | 0.010 / 0.035 | Holds, timing beyond autocorrelation |
| post hoc: robust at 25% (200) | 25% | 30 / 9 | 9 of 9 | 0.60 / 0.33 | +0.289 (0.000 / 0.010) | +0.270 | +0.116 / +0.127 | 0.005 / 0.015 | Holds, timing beyond autocorrelation |

All rows: insurance at the claimed strength, kept, cheaper than holding less. Base-A4z at 20%
gives the same numbers as #415's check 6a (G_cl +0.225, p 0.010 / 0.035): the A4z change does
not matter, as the lead's review note found. The post hoc rows at d 20% / 25% have 9 clusters,
below the ladder rule's 10.

| Smoothness (before scoring) | Segment acf median (range) | Above noise line | Pooled acf | Pooled vol a year |
|---|---|---:|---:|---:|
| robust (both ends) | +0.200 (-0.05 to +0.51) | 29 of 39 | +0.357 | 6.9% |
| base-A4z | +0.231 (-0.06 to +0.56) | 30 of 39 | +0.412 | 5.4% |
| end-only | +0.245 (-0.09 to +0.57) | 31 of 39 | +0.410 | 6.9% |

## Reading

- **Why the acf hardly moves.** The filter removes pairs without evidence of a trade, but an
  equal-weighted mean of hundreds of late prices is also smoothed by prices that traded early in
  the month and by slow news diffusion across a sector; neither is removed by a month-level
  filter. Groups with high acf stay high (breweries +0.42, other Misc +0.37, Indian railways
  +0.38). A monthly index built from this source cannot be made as rough as a modern traded
  sector index with this filter: own-vol's 36-month sigma would size on smoothed risk, which is
  the reason the card stops part 2.
- **Why the timing verdict moves anyway.** Not because the rule avoids more of the same falls:
  in shared clusters the robust gap is a little lower on average (-0.034). The filter changes
  which falls cross the threshold and how they link: long multi-group episodes break into
  shorter clusters, several with large gaps, and each cluster weighs the same in G_cl. The null
  worlds' cluster gap is also lower (median +0.07 against +0.13 at each index's own rung). The
  verdict therefore rests on the cluster layout as much as on the rule's behaviour in a fall.
- **Caveats.** The trade-evidence column changes meaning around 1890 (before: a non-traded
  security has no high/low; after: an equal high and low), so the filter is stricter after 1890
  (keeps 0.60-0.68 of pairs against 0.77-0.82 before). The source's last-business column is a
  price, not a date, so the brief's "last-trade date in the month" alternative does not exist.
  End-only (stale start prices allowed) is smoother than the unfiltered index (+0.245) and still
  reads timing; the timing reading does not need the both-ends rule, but its strength varies.
- **Own-vol on P1 stays unspent and probably should stay so.** With the power above (0.21 at the
  41's size) and the smoothness, a run would most likely end "not confirmed, not contradicted".

## Card against run (deviations)

- None in the filter, statistics or verdict rules. The filter (both ends) was chosen by the
  card's counts rule (0.96 of group-months, 19 groups).
- One smoke run of the robust primary with 2 worlds per null (code path test, same
  configuration; its point estimates G and G_cl equal the logged run's) before the logged run.
  Its output file was replaced by the logged run.
- The two "post hoc" fixed-rung rows were added after the primary and control were read, to
  separate the rung from the filter; labelled post hoc in the tables. Their `tries.md` rows do
  not say so in the row itself; an appended note row (after review) says so.
- After review (post hoc, no null): the per-cluster gaps of base-A4z and robust at d 25% and 20%
  (`p1staleownvol1.py clusters`, `results/p1-stale-ownvol-1-clusters.md`).
- The base-A4z control's first launch failed at start (it ran from the wrong folder and could not
  find the script; no number produced) and was relaunched unchanged.

## Rows and counts

`research/tries.md` (idea `p1-stale-ownvol-1`): 1 before-scoring `note` row, 1 after-review
`note` row (the two fixed-rung rows are post hoc), 6 `insure-check`
rows (robust group book and pooled robust index; base-A4z and end-only group books; the two post
hoc fixed-rung group books, whose book statistics equal their index's own row since the rung
does not change the book). No `variant` or `baseline` row: part 2 did not run. **Counting
proposal (the lead decides):** no new mechanism and no gate (`tsmom12` is the bar strategy,
already counted); mechanism, gate and bar counts unchanged.

## Follow-ups

- DEEPER: the same robust filter on p1-bonds-1's sovereign pool and on p1-credit-bonds-1's
  corporate pool (both rest on the same source's late prices): does their timing gap also rise
  when stale quotes are removed? Card first.
- DEEPER: #456's joint (calendar-month) resampling null on the robust index, as p1-bonds-1's
  joint draws: does the timing survive drawing groups jointly?
- DEEPER: a smoothness-free timing test for old monthly indices: score the rule with a signal
  that skips the most recent month (#415's check 7 form) on the robust index, so the part of the
  gap that comes from month-to-month carry-over is removed by design, not by the null.
- Own-vol on P1: not recommended (index too smooth for a sigma-sized rule; power 0.21 at
  +0.022). Left unspent rather than spent at low power.
- SUMMARY: the P1 stock line is replaced by the lead's ruling (applied in this PR); the other
  pre-1966 samples (#192, #212, #220) are unchanged.

Verdict date: 2026-12-09.
