# pass-size-check-2 (methods; no count change, no verdict change): p1-joint-null-1 and p1-railway-issuer-1, the two rows #625 left "not simulated (time)"

Methods lane `pass-size-check-2`, 2026-12-15 (UTC), lead 4, PR #629, branched from #625
(`pass-size-check-1`, head 0338195d) to reuse its code. Run under **#625's card unchanged**:
[`cards/pass-size-check-1.md`](cards/pass-size-check-1.md) (commit 4d1d4aaf), rows 4 and 5: same
noise cells (Gaussian, t(4), slow20 as the stress cell, stale), same flag rule (size above 2 x
nominal in a non-stress cell), same form. Simulation only; **no data file loaded**; no gate,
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

## Result (WIP: first batch done, second railway batch running)

| row | nominal | Gaussian | t(4) | stale | slow20 (stress) | x own Gaussian: t(4) / stale / slow20 | flagged (non-stress > 2 x nominal) |
|---|---:|---:|---:|---:|---:|---|---|
| p1-joint-null-1 (bonds, p_J G < 0.05) | 5.000 | 4.17 (2.88) | 4.17 (2.88) | 10.42 (4.41) | 100.00 (1.04) | 1.0 / 2.5 / 24.0 | yes |
