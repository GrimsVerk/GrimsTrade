# pass-size-check-2 (methods; no count change, no verdict change): p1-joint-null-1 and p1-railway-issuer-1, the two rows #625 left "not simulated (time)": both flagged by #625's card rule (p1-joint-null-1 on stale, 10.4% as a point estimate at the line; p1-railway-issuer-1 on Gaussian 12.5% and t(4) 12.5%, 3 of 24 each, at the line, and on stale 41.7%, 10 of 24); sizes are upper bounds on the full rules, and the stale cell (monthly lag-1 autocorrelation 0.30) is not measured against the real quotes

Methods lane `pass-size-check-2`, 2026-12-15 (UTC), lead 4, PR #629, branched from #625
(`pass-size-check-1`, head 0338195d) to reuse its code. Run under **#625's card unchanged**:
[`cards/pass-size-check-1.md`](cards/pass-size-check-1.md) (commit 4d1d4aaf), rows 4 and 5: same
noise cells (Gaussian, t(4), slow20 as the stress cell, stale), same flag rule (size above 2 x
nominal in a non-stress cell), same form. Simulation only; **no data file loaded** (no P1 row read: custody not engaged); no gate,
nothing re-scored, **no verdict, count or SUMMARY figure changed**, no download.

## Pre-run note (committed before any size was computed)

- **p1-joint-null-1** (card row 4): p1-bonds-1's synthetic design exactly as #625 built it (54
  segments, 10,795 scored months 1870-1926, monthly sd 0.025, d 20%, 50 rotations a gap). The
  condition simulated is the joint reading that carried the bond PASS: **the larger of the JAR1
  and JBB p of G < 0.05** (#456's bond rule, G only), with the record's own `p1jointnull1.draw`
  (JAR1 fitted on each synthetic world's own segments; JBB on the world's one era). The final
  verdict also needed the record's own AR(1)/BB condition (#625's p1-bonds-1 row) and the
  insurance condition; neither is joined here, so this size bounds the full rule from above.
- **p1-railway-issuer-1** (card row 5): 311 synthetic segments, 46,400 scored issuer-months, in
  two eras around the exchange closure (1869-01 to 1914-07; 90 restarted segments in 1916-03 to
  1926-12, the 311 - 223 = 88 extra segments of the record rounded): lengths and starts are a
  design guess from the record's counts, not its spans. Monthly sd 0.022, set from fall counts
  only (4 Gaussian worlds each at 0.020 / 0.022 / 0.025: mean 94 / 124 / 176 falls at 20%; the
  record has 120), before any size. d 20% (the record's rung; its ladder is not run, as #625).
  Condition: **the larger of the AR(1) and 3-month stationary-bootstrap p < 0.05 and rule S above
  fixed S** (#625's p1-bonds-1 condition, the record's card timing condition). Not joined: the
  joint nulls (kill-only, final = weaker), the 8-linked-clusters-with-I != 0 count and the
  insurance condition. On synthetic worlds single linkage chains the evenly spread falls into 2-4
  linked clusters (calibration worlds), so the cluster count would fail almost every world: that
  is an artefact of the synthetic calendar, which is why it is left out and the size is an upper
  bound on the full rule.
- Budget (time, 75-minute lane): jointnull 48 outer worlds a cell, 60 null worlds per null;
  railway 24 outer worlds a cell, 40 null worlds per null (record: 1,000). Seeds 4000+ and 5000+.
  3 worker processes, one BLAS thread each, under `research/lib/p8audit.py` with the P8 flag unset.

## Post hoc second batch (decided after the first batch's table, before its numbers)

The first railway batch was oversized already under Gaussian noise (below), and the per-segment
AR(1)/BB nulls draw segments independently while the worlds carry a 0.40 common share; the
record's final verdict also needed the joint nulls. So a second railway batch was run **after**
seeing the first: fresh seeds (offset 100), 24 outer worlds a cell, 40 null worlds per null, with
the joint nulls (JAR1, JBB) added per world (`RAIL_JOINT=1`). It is post hoc and reported as
such; the card's flag rests on the first batch.

## Result

Size in %, binomial Monte Carlo SE in brackets (floor 0.25/n). Tables from `passsizecheck2.py
report <out dir>` (first batch) and `... report <out dir> -b2` (second batch). Every run under
`research/lib/p8audit.py` with the P8 flag unset, exit 0, no refusal; 3 worker processes. Before
the pre-run note was pushed, one timing probe ran one Gaussian world per row with 10 null worlds
per null; it printed run time, falls and clusters only, no p and no size. Within a batch the null
draws reuse each null kind's fixed seed in every outer world, as #625 and the records do; the
outer worlds differ.

First batch (the card's form; the flag rests on it):

| row | nominal | Gaussian | t(4) | stale | slow20 (stress) | x own Gaussian: t(4) / stale / slow20 | flagged (non-stress > 2 x nominal) |
|---|---:|---:|---:|---:|---:|---|---|
| p1-joint-null-1 (bonds, p_J G < 0.05) | 5.000 | 4.17 (2.88) | 4.17 (2.88) | 10.42 (4.41) | 100.00 (1.04) | 1.0 / 2.5 / 24.0 | yes |
| p1-railway-issuer-1 (timing: AR1/BB p < 0.05, S above fixed) | 5.000 | 12.50 (6.75) | 12.50 (6.75) | 41.67 (10.06) | 100.00 (2.08) | 1.0 / 3.3 / 8.0 | yes |

Second railway batch (post hoc, fresh seeds; see the note above):

| row | nominal | Gaussian | t(4) | stale | slow20 (stress) | above 2 x nominal in a non-stress cell (post hoc, shown only) |
|---|---:|---:|---:|---:|---:|---|
| p1-railway-issuer-1 (timing: AR1/BB p < 0.05, S above fixed) | 5.000 | 0.00 (2.08) | 20.83 (8.29) | 33.33 (9.62) | 100.00 (2.08) | yes |
| p1-railway-issuer-1 (timing and joint p_J G < 0.05: the record's final rule, less clusters and insurance) | 5.000 | 0.00 (2.08) | 12.50 (6.75) | 20.83 (8.29) | 100.00 (2.08) | yes |
| timing condition, both batches pooled (48 worlds a cell) | 5.000 | 6.25 (3.49) | 16.67 (5.38) | 37.50 (6.99) | 100.00 (1.04) | yes |

(Second batch per null, share of worlds with p < 0.05: Gaussian 0% for all four nulls; t(4) AR1
21%, BB 21%, JAR1 13%, JBB 17%; stale AR1 33%, BB 50%, JAR1 21%, JBB 42%; slow20 100% for all.)

Per null, share of worlds with that null's p < 0.05 (first batch; diagnostic, not a rule):

| row, cell | JAR1 | JBB | AR1 | BB | S rule above fixed | median falls / linked clusters |
|---|---:|---:|---:|---:|---:|---|
| joint-null, Gaussian | 4.2% | 16.7% | - | - | 62% | 44 / 3 |
| joint-null, t(4) | 4.2% | 6.2% | - | - | 52% | 41 / 3 |
| joint-null, stale | 10.4% | 20.8% | - | - | 100% | 77 / 3 |
| joint-null, slow20 | 100% | 100% | - | - | 100% | 53 / 3 |
| railway, Gaussian | - | - | 16.7% | 20.8% | 96% | 126 / 2 |
| railway, t(4) | - | - | 16.7% | 12.5% | 79% | 113 / 3 |
| railway, stale | - | - | 41.7% | 54.2% | 100% | 230 / 3 |
| railway, slow20 | - | - | 100% | 100% | 100% | 176 / 2 |

- **p1-joint-null-1** (the bond reading of #456: the larger of the JAR1 and JBB p of G < 0.05;
  p1-bonds-1's synthetic design; 48 worlds a cell, 60 null worlds per null). Gaussian and t(4)
  hold the nominal size (4.2%, 2 of 48 worlds). **Flagged by the card's rule, on stale, as a
  point estimate at the line: 10.4%** (5 of 48, SE 4.4; 2.5 x its own Gaussian size), just above
  the 10% line and well inside its SE (P(>= 5 of 48 at 5%) = 0.09): with 48 worlds this flag
  could go either way. The stale cell has a monthly lag-1 autocorrelation of 0.30, not measured
  against the real quotes (see below). **slow20
  (stress): 100%** (24 x its Gaussian size): as for p1-bonds-1 in #625, a year-long slow part
  makes the 12-month trend rule time the falls by construction, and joint nulls with 3-month
  blocks or a one-lag AR(1) do not carry it. JBB alone is oversized under Gaussian noise (16.7%,
  8 of 48); the larger-of rule with JAR1 brings it back to 4.2%.
- **p1-railway-issuer-1** (the record's card timing condition: the larger of the per-segment
  AR(1) and 3-month stationary-bootstrap p < 0.05 and rule S above fixed S; 311 synthetic
  segments, d 20%; 24 worlds a cell, 40 null worlds per null). **Flagged by the card's rule on
  three non-stress cells: Gaussian 12.5%, t(4) 12.5% (3 of 24 each, SE 6.8) and stale 41.7%**
  (10 of 24, SE 10.1). 3 of 24 cannot carry an oversizing claim (P(>= 3 of 24 at 5%) = 0.12), so
  the Gaussian and t(4) flags sit at the line; by the card's attribution a row above 2 x nominal
  under Gaussian noise is a short-sample effect, not a slow part, and stale is 3.3 x the row's own
  Gaussian size. The stale cell has a monthly lag-1 autocorrelation of 0.30, not measured against
  the real quotes (see below). Shown, post hoc: the second batch (fresh seeds) did not repeat the
  Gaussian excess (0 of 24; pooled 6.3%, SE 3.5) but did repeat stale (33.3%; pooled 37.5%, SE 7.0, 6.0 x the pooled own
  Gaussian size) and t(4) (20.8%; pooled 16.7%, SE 5.4, above 2 x nominal too; why heavy tails
  would oversize these nulls is not tested here, and 48 worlds is thin). **With the record's
  joint nulls added** (its final verdict was the weaker of the card and joint readings), shown,
  post hoc: with the joint nulls the stale point estimate stays above 2 x nominal (**20.8%**, 5 of
  24, SE 8.3), and t(4) is 12.5%. slow20 (stress): 100% in both batches, with or without the joint nulls.
- **Upper bounds, not measurements.** Each simulated condition is one part of a fuller rule:
  p1-joint-null-1's final bond verdict also needed the per-segment AR(1)/BB condition and the
  insurance condition; p1-railway-issuer-1's final verdict also needed the joint nulls (second
  batch), at least 8 linked clusters with I != 0 and the insurance condition. The synthetic
  calendars give only 2-5 linked clusters a world (the real pools: 13 and 10), so the cluster
  count would fail nearly every synthetic world; that is an artefact of the synthetic calendar,
  which is why it is left out. So each size here bounds the full rule's size from above.
- **The stale cell's realism.** stale (the same cell as #618 and #628; see pass-size-check-1,
  "Stale cell against #618 and #628") is 60% of the variance in an AR(1) with monthly
  autocorrelation 0.5: a monthly lag-1 autocorrelation of 0.30 and 0.15 at lag 2. For
  quotes of 1870-1926 (sovereign bonds; railway debentures, many thinly traded, with the record's
  two-month gaps filled) stale quotes of some size are plausible, unlike the modern markets of
  #625's other rows, but whether the real segments reach 0.30 is not measured here (no file
  loaded; the records' AR(1) nulls fit each segment's own lag-1 autocorrelation, which a
  design-only read of those fits would show). The per-segment and JAR1 nulls fit one lag, so they
  carry a stale part whose memory decays as fitted, but not the slower decay of this cell's mix
  nor the co-movement in the per-segment case.

## What this does not say

- It does not say either pass is false: the worlds are synthetic, the samples are small (48 and
  24 outer worlds a cell, 40-60 null worlds a null), the designs are approximations from the
  records' counts, and each pass needed further conditions. It says the short-memory nulls these
  two rules rest on may not hold their size if the outcome carries stale-quote or year-long
  memory of this kind (railway stale 10 of 24 clearly; joint-null stale at the line).
- No verdict, count or SUMMARY figure changes. CoS ruling of 2026-12-15 (docs/DECISIONS.md):
  gate-size-persist-1 and its follow-ups flag only and change no verdict; a flagged PASS needs a
  replication before anyone leans on it. That applies to both flags here. A replication could
  measure the real segments' own short-lag autocorrelation and co-movement (design only) and use
  a null that keeps both (AR of the right order, joint), or a long-block null with its own
  trend-absorption control (p1-joint-null-1's follow-up).

## Follow-ups

- DEEPER: why heavy tails oversize the railway rule's per-segment nulls: t(4) pooled 8 of 48
  (P(>= 8 of 48 at 5%) = 0.002), the strongest non-stale signal here, post hoc and unexplained.
- DEEPER: more worlds for both rows (the flags sit within one or two SE of the line); the real
  segments' lag-1 to lag-3 autocorrelation from the records' fits, to place the stale cell; the
  railway rule with the insurance condition and a cluster rule that does not chain on synthetic
  calendars.
