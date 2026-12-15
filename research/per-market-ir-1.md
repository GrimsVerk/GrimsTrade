# per-market-ir-1: results withdrawn under p8-exit-1

**Withdrawn 2026-12-09 (lane `p8-slip-2`).** This record's results and readings are withdrawn under
p8-exit-1; nothing of them is quoted here or in SUMMARY. What stays is what was attempted.

DEEPER meta lane `per-market-ir-1`, 2026-12-09, PR #527 (tally-9's DEEPER follow-up; descriptive,
post hoc by construction). **What it attempted:** a per-market information ratio for the failed
equity panels, without cross-market breadth. For each gate of tally-9's equity family it worked
out an effective number of independent markets B from the gate's own residualised dose and
outcome, divided the gate's IR map by sqrt(B), and set the result beside tally-9's horizon-matched
common r. The card ([`cards/per-market-ir-1.md`](cards/per-market-ir-1.md), pushed before any
number) stays as the record of the design.

**The slip.** After p8-exit-1 (PR #406, merged 2026-12-08 10:21 UTC; DECISIONS 2026-12-08), this
lane rebuilt the W50 and W53-W56 designs from P8-origin files (through `panelcycle1.load_gates`,
`hhcredit1.load_vintages`, `gatenull5.load_w54`, `panelepisodes1.load_w55` and
`patentgate1.load_counts`) and read tally-9's cached null draws, which rest on them. Every
per-market reading combines all gates' scales, those gates included, so the P8-origin inputs are
the substance of the result, not one cell. **Results withdrawn under p8-exit-1** (CoS ruling
2026-12-09 08:49 UTC): the results files (`results/per-market-ir-1.md`, `.json`), the code
(`research/lib/permarketir1.py`) and its tests are removed; the figures are kept only in a private
note marked "one-off, not to be repeated". The tries row of 2026-12-09 08:10 stays (append-only);
a note row records the withdrawal. Recorded gate results (t, counts, pass or fail) are not
affected. A per-market reading may be redone only on gates whose designs do not rest on P8-origin
files, under a new card.
