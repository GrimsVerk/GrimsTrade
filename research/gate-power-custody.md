# gate-power-custody: which gate-power-2 / -3 rows read P8-origin files at run time (in progress)

Meta lane `gate-power-custody`, 2026-12-09 (UTC). Ruling: CoS 14:25 UTC, after p8-slip-3 (#547).
No statistic computed so far, nothing re-scored, no count change, no download.

## Step 1: marks (this commit)

gate-power-2 (#489) ran its captures on 2026-12-08 22:01 UTC, after p8-exit-1 (#406, merged
10:21 UTC); gate-power-3 (#518) ran on 2026-12-09 before 05 UTC. A static code search
(p8-slip-3) lists the rows whose gate code can read a P8 copy on some path:

- gate-power-2: W32, R32, W33, W34, W48, W51, W58, W60, W73, R73, W82, W83, W86, W87, W90, W91,
  W95-W102, R99, W108, and the bond rows W63, W66, W78 (W74's values are clean, p8-slip-3);
- gate-power-3: R36, W61, W123;
- W50 and W53-W55 are withdrawn by p8-slip-3 (#547).

Until the audit below is done, every place that quotes gate-power-2's or gate-power-3's
aggregates (83 gates, median 46.3% at r 1%, 23 of 83 above 6% at r 0, the classes, the expected
passes, the rule (d) median 32%, the IR table, gate-power-3's all-103 median 42% and its expected
passes) carries the mark "provisional: may include rows built from P8-origin reads after #406;
audit pending". Marked: `research/SUMMARY.md` (three passages), `research/INDEX.md` (two rows),
`docs/guide-for-a-layman.md`, the heads of `research/gate-power-2.md`, `research/gate-power-3.md`
and `research/results/gate-power.md`, and the guard or analogue tables that cite rows on the list:
`research/top-share-xc-1-step1.md` (W73, R73, W82), `research/cards/invest-rate-xc-1.md` and
`research/invest-rate-xc-1.md` (W48, W101), `research/ideas-triage-3.md` (W99, W100, R99, W101).
No number was changed.

## Next (pending)

2. Audit, no numbers: for each listed row, whether the capture opened a P8-origin path at run
   time, which series, and whether an open route exists.
3. Card, then cure (rebuild on the open copy) or withdraw, and one recompute of the aggregates.
4. Re-check of the re-test guard uses with the corrected rows.
