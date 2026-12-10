# gate-power-custody: 15 more gate-power rows read P8-origin copies on their own path after #406; 14 held, R36 withdrawn; on the 84 kept rows the median power at r 1% is 41.5% (gate-power-2's kept 65: 46.3%, as recorded), and no re-test guard changes

**Verdict, plainly:**
- A run-time audit of the 32 listed rows (plus W74, W36 and R123 as checks) found **15 whose power capture
  read a P8-origin copy after #406 on the row's own path**. 14 have an open route (a copy from
  the publisher) that is not on disk yet: **held** (out of every aggregate, figures kept with a
  mark). R36 has none (publisher D's series, private): **withdrawn**. The other listed rows are
  **untouched**: their runs opened no P8-origin file, or opened one only for another gate's
  inputs or cells (after the row's own fits, or before them but off the row's path).
- **Corrected at review (#550):** the first version held W95, W99, W100 and W101 too. Review
  (and, for W95, gate-power-cure-1) found that their runs' P8 open at call 0 was another gate's
  input (W102's dose; the H.8 vintages that feed only W99 / W100's shown cells; W96's BEA copy,
  read before W95's run because wide-58 builds both gates first). Rebuilt alone from the as-run
  code with every P8-origin open blocked, all four reproduce their true-fit t (section 1), so they
  are untouched. The card's
  rule did not change; the audit was applied wrongly to them in the first version.
- Recomputed once over the kept rows, the reading does not change: gate-power-2's median rule
  (b) power at r 1% is 46.3% over 65 rows (46.3% over 83 as recorded), rule (d) 28.6% (31.8%),
  about 20% at IR 0.15 either way; all 84 kept rows of both lanes 41.5% (42.2% over 103).
- **Re-test guard:** no past use changes. W125 still qualifies (W101's simulated 12.8% stands, W48
  falls back to its card's analytic 2.9%: 0.83 >= 2 x 12.8%); top-share-xc-1-step1's guard still
  fails on both readings.
- No cure was run in this lane: only W82 has its open copy on disk, and its cure needs a new
  vintage loader (follow-up).

Meta lane `gate-power-custody`, 2026-12-09 (UTC). Ruling: CoS plan 14:25 UTC, after p8-slip-3
(#547). Card [`cards/gate-power-custody.md`](cards/gate-power-custody.md), pushed before any
number (193fa3ec). Step 1 (marks) is PR #549. No draw, no gate, nothing re-scored, **no count
change**, no download. Code: `research/lib/gpcustody_audit.py` (audit),
`research/lib/gpcustody_recompute.py` (recompute; output `research/results/gate-power-custody.json`;
it reads both result files as recorded at gate-power-3's merge, `778929d7`, because p8-slip-3
later removed W50 and W53-W55 from `gate-power.json` and this lane removed R36 from
`gate-power-3.json`: a plain re-run on today's files would give a "before" of 79 rows); audit outputs
`research/results/gate-power-custody-audit.json`.

## 1. The audit (step 2; no numbers)

**Method.** For each listed row, the capture step was re-run in a fresh process from a checkout
of the code as it ran (gate-power-2's captures: `5c810d8e`, 2026-12-08 22:01 UTC; gate-power-3's:
`02cc8680`, 2026-12-09 04:19 UTC), with the same wrapping as `gatepower2_capture` (shared fits
recorded, network blocked, repo writes to a sink, at most 400 calls) and the same inputs (cache
root, the held P0 bars as a link folder, earliest dated copy first; the gitignored macro config).
An audit hook blocked every open of a P8-origin path (`snaps.p8_origin` of today's tree) before a
byte was read, and noted P8 folder listings. Per recorded call only t, rows, columns, lags and
dose column were kept. A row is reached "before the first P8 open" when a call with its
gate-power t (within 1e-6) was recorded before the hook first blocked. Where the module's run
stops at another gate's P8 read before the row's fit, the row was also rebuilt alone
(`gpcustody_audit.py --rebuild`: the as-run module's own lines for that one gate, then its
`run_gate`) under the same hook; done for W95, W98, W99, W100 and W101 after review, the W95,
W99 and W100 rebuilds also under the permanent audit hook of p8-audit-ci (#551,
`research/lib/p8audit.py`: no refusal, exit 0). Series are named by their
public key or in plain words; P8's own names are never printed.

| Rows | Capture opened a P8-origin path? | Series read through P8 | Open route | Treatment |
|---|---|---|---|---|
| W32, R32, W33 (parked-gates-1) | no (the run read the p8sub copies) | - | - | untouched |
| W34 (panic-words-1) | no | - | - | untouched |
| W60 (wide-35), W61 (wide-35 w61) | no | - | - | untouched |
| W86, W87 (wide-53) | no | - | - | untouched |
| W123, R123 (news-pessimism) | no | - | - | untouched |
| W36 (wide-22, control) | no | - | - | untouched |
| W58 (wide-33b) | yes, after the row: true fit at call 0 and 83 same-design calls before the first P8 open (call 87) | US 10-year Treasury yield (H.15), another cell | - | untouched |
| W108 (strike-idleness-1) | yes, after the row: true fit at call 0, 122 same-design calls before the first P8 open (call 129) | `BLS LNS14000000`, another cell | - | untouched |
| W74 (affine-tp-1) | yes, at call 0 (`inflmemxc1.load`), but no P8 value reaches its t (bond-resource-1, #544: same t and rows with every P8 read failing) | publisher A rates, unused | - | untouched |
| W91 (wide-55) | yes, before its fit: W90's inputs load first; W91's own inputs are H.4.1, Treasury debt files and held bars only (as-run code) | - | - | untouched |
| W98 (wide-59) | yes, before its fit: W97's inputs load first; W98's own dose is the Philadelphia Fed real-time starts vintages. Rebuilt alone: 0 P8 opens, true fit t equal within 1e-6, 120 same-design calls | - | - | untouched |
| W99, W100 (wide-60) | yes, before their fits: the run first reads the H.8 as-known vintages, which feed only shown cells and the dose head; the gate doses are the Board's own H.8 package (`p8sub.read_copy`). Rebuilt alone: 0 P8 opens, true fit t equal within 1e-6, 120 same-design calls each | - | - | untouched (review) |
| W95 (wide-58) | yes, before its fit: wide-58 builds W95 and W96 first, and W96's BEA copy is opened before W95's run (the audit label read "P8 folder listing"). W95's own inputs are publisher B's gold holdings files under the lane's `wide-58/` folder, the gold price and French factors. Rebuilt alone: 0 P8 opens, true fit t equal within 1e-6, 120 same-design calls (its 41st recovered shift, k -1, is a shown cell on the same open dose) | - | - | untouched (review) |
| W101 (wide-61) | yes, before its fit: the file opened is W102's dose; W101's dose is the Philadelphia Fed real-time investment and output vintages. Rebuilt alone: 0 P8 opens, true fit t equal within 1e-6, 120 same-design calls | - | - | untouched (review) |
| W48 (wide-31 w48) | **yes**, at call 0 | BEA real manufacturing and trade inventories | BEA (public domain); its scriptable paths are robots-disallowed or keyed: hand download | **held** |
| W51 (wide-32) | **yes**, at call 0 | Board G.19 consumer credit, as-known vintages | Board G.19 release archive (public domain); not fetched | **held** |
| W73, R73 (wide-45) | **yes**, at call 0 | unemployment rates of 21 markets (publisher A, vintages from 2013-06) | publisher A, open with attribution, hand download only; US: BLS flat file | **held** |
| W82 (wide-51) | **yes**, at call 0 | US unemployment rate vintages (`BLS LNS14000000`) | Philadelphia Fed real-time unemployment vintages, **on disk** | **held, cure follow-up** |
| W83 (wide-51) | **yes**, at call 0 | US industrial production vintages (`G.17 IP.B50001.S`) | Philadelphia Fed real-time or Board G.17 archive; not on disk | **held** |
| W90 (wide-55) | **yes**, at call 0 | CPI vintages (`BLS CUSR0000SA0`) | Philadelphia Fed real-time CPI (the monthly file is not on disk) | **held** |
| W96 (wide-58) | **yes** | BEA wages and PCE (labour share via p8sub) | BEA hand download | **held** |
| W97 (wide-59) | **yes**, at call 0 | BEA housing and total PCE, annual (`BEA DHSGRC annual`) | BEA hand download | **held** |
| W102 (wide-61) | **yes**, at call 0 | BEA government investment and capital stock (`BEA A782RC quarterly` first) | BEA hand download | **held** |
| R99 (r99-1) | **yes**, at call 0 | publisher B Canada Treasury bill rate | publisher B hand download (Bank of Canada from 2005) | **held** |
| W63 (infl-memory-xc-1), W66 (wide-39), W78 (tp-rt-gate-1) | **yes**, at call 0 | publisher A ten-year yields | publisher A hand download (bond-resource-1's loader waits for it) | **held** |
| R36 (wide-22 r36, gate-power-3) | **yes**, at call 0 | publisher D electric power output (P15 via P8) | none: P15 stays private and unfetched | **withdrawn** |

Counts: 32 listed rows audited: 17 untouched (W32, R32, W33, W34, W58, W60, W61, W86, W87, W91,
W95, W98, W99, W100, W101, W108, W123), 14 held, 1 withdrawn; the checks W74, W36 and R123 are
untouched too. For W91 the "untouched" call rests on the as-run code's loaders (H.4.1, Treasury
debt files, held bars), as W56's did in p8-slip-3; W95 and W98-W101 were also rebuilt (above).

**Custody note on W95's inputs.** Publisher B's gold holdings files (P13) behind W95 were fetched
by script on 2026-12-07 by wide-58, before the CoS ruling that publisher B data is downloaded by
hand only (2026-12-08 11:28 UTC), and they have no line in the manual-download manifest. They
are not P8-origin, so W95 is untouched under this lane's rule; whether those held copies stay in
use is a separate custody question for the lead. Nothing was fetched here.

## 2. Treatment

- **Withdrawn: R36.** Its rows in `gate-power-3.md`, `results/gate-power.md` (table, class list,
  IR table) and `results/gate-power-3.json` now read "withdrawn (P8-origin, p8-exit-1)". The
  originals are only in the private note, under "gate-power-custody, one-off, not to be repeated".
  R36's recorded gate result (t -0.32, rank 13; W36 killed) is untouched.
- **Held: 14 rows.** Their figures stay in the tables; the heads of `gate-power-2.md`,
  `gate-power-3.md` and `results/gate-power.md` list them as held, and they are out of every
  aggregate below. A cure lane rebuilds each one when its open copy is on disk (card, step 1).
- **Untouched rows** keep their figures. The cached gate-power-2 draws of W58, W74, W91, W95, W98,
  W99, W100, W101 and W108 come from runs that also read P8 copies (after or beside the row), like W56's; whether the
  code gate should refuse them is for the lead (they were not read here).

## 3. Recompute (once; before = as recorded, after = kept rows)

Corrected at review: the first version's "after" left out W95, W99, W100 and W101 as well (61
rows, median 43.1%); the table below is the one recompute with the corrected held set. "Before" is
over the result files as recorded (`778929d7`), 83 + 20 rows.

gate-power-2 (rule (b) / (a) main rule; W39 stays in the counts as its "not used" row):

| Figure | before (83 rows) | after (65 rows) |
|---|---:|---:|
| size at r 0: median; rows above 6% | 4.0%; 23 of 83 | 4.1%; 17 of 65 |
| median power r 0 / 0.5 / 1 / 2 / 4% | 4.0 / 29.4 / **46.3** / 72.2 / 91.5% | 4.1 / 29.2 / **46.3** / 67.0 / 91.5% |
| median at r 1% without W39 | 47.6% | 45.1% |
| classes realistic / moderate / large only | 39 / 11 / 33 | 29 / 10 / 26 |
| expected passes r 0 / 0.5 / 1 / 2 / 4% | 4.1 / 27.0 / 38.6 / 52.6 / 64.4 | 3.1 / 21.7 / 30.7 / 41.2 / 50.2 |
| expected passes at r 1% without W39 | 38.2 | 30.2 |
| rule (d): median at r 1% (rows) | 31.8% (81) | 28.6% (63) |
| rule (d): expected passes r 0 / r 1% | 1.6 / 27.7 | 1.3 / 22.1 |
| IR 0.15: rows >= 50% / median | 1 of 83 / 20.2% | 1 of 65 / 19.8% |
| IR 0.30: rows >= 50% / median | 11 of 75 / 37.8% | 9 of 59 / 36.6% |
| IR 0.50: rows >= 50% / median | 46 of 61 / 67.8% | 35 of 49 / 62.8% |
| kill-only passes among the rows | 7 (W32, W36, W45, W53, W73, W99, W111) | 5 (W32, W36, W45, W99, W111) |

gate-power-3 and both lanes:

| Figure | before | after |
|---|---:|---:|
| gate-power-3 rows; median at r 1% | 20; 36.0% | 19; 36.0% |
| gate-power-3 classes | 4 / 7 / 9 | 4 / 6 / 9 |
| gate-power-3 expected passes r 0 / r 1% / r 4% | 1.5 / 8.4 / 14.7 | 1.5 / 8.0 / 13.8 |
| all rows; median at r 1% | 103; 42.2% | 84; 41.5% |
| all rows: expected passes r 0 / r 1% | 5.6 / 47.0 | 4.7 / 38.6 |

Reading: the median at r 1% does not move (46.3%); without W39 it falls from 47.6% to 45.1%;
the conclusion of gate-power-2 and -3 stands: the record
is good evidence against large effects and weak evidence against small ones (post hoc, as
before). Five kill-only passes among the 65 kept rows against about 3 expected from size alone.

The provisional marks of #549 are replaced by these figures in `SUMMARY.md` (three passages),
`INDEX.md` (two rows), the layman's guide, and the heads of the two records and the results table.

## 4. Re-test guard (step 4)

| Use of the guard | Rows it cites from gate-power-2 / -3 | Held or withdrawn | With them out | Changes? |
|---|---|---|---|---|
| W125 invest-rate-xc-1 (card, record) | W48 18.8%, W101 12.8% at IR 0.30 | W48 held (W101 untouched) | W101's simulated 12.8% stands; W48 falls back to the card's analytic 2.9%; 0.83 >= 0.70 and >= 2 x 12.8% | no: still qualifies; noted in card and record |
| top-share-xc-1-step1 (stopped; idea later counted new as W128) | W38, W59, W71, W73, R73, W77, W82 | W73, R73, W82 held | best simulated still W77 34% (twice 0.68 > 0.47); analytic best still W59 1.00 | no: fails on both readings as before; noted |
| W126 policy-rate-xc-1 | none (analytic, earlier strategy tests; R106 analytic) | - | - | no |
| turnover-xc-1-step1 | none (analytic) | - | - | no |
| trilemma-shock-xc-1 | R106 (gate-power-3) | R106 is not on the list (JST data, no P8 path) | - | no |
| ideas-triage-3 (analogues, no guard) | W99, W100, R99, W101 among others | R99 held (W99, W100, W101 untouched) | - | analogues only; noted |

No past re-test would have failed to qualify. W125's and W126's results stand and count in N.

## Follow-ups

- DEEPER: cure W82 on the Philadelphia Fed real-time unemployment vintages (on disk): a vintage
  loader for wide-51, then gate-power-2's capture, adapter and draws unchanged; its row comes back
  labelled with the source.
- WIDER (needs files): the held rows come back as their open copies land: publisher A (W63, W66,
  W73, R73, W78; bond-resource-1's hand-download item), BEA hand downloads (W48, W96, W97, W102),
  Board release archives for G.19 and G.17 vintages (W51, W83; scriptable, public domain), the
  Philadelphia Fed monthly CPI vintages (W90), publisher B (R99).
- For the lead: whether the code gate (`snaps.p8_guard`) should also refuse the cached
  gate-power-2 draws of W58, W74, W91, W95, W98, W99, W100, W101 and W108 (runs that read P8
  copies beside the row), as it refuses W56's; whether held figures should stay visible with the mark (this lane's reading
  of the plan) or be withdrawn until cured.
- The detached audit checkouts (`grimstrade-lanes/gpc-old-*`) are scratch; removable once merged.

## Rows in `tries.md`

Two note rows (no gate, no count change): the first version's (14:40) and the review
correction's; the first stays as written (append-only).

## Scale note (power-scale-recompute-1, 2026-12-09)

**Which IR scale the IR columns here are on, read from the code: the pooled per-period scale,
not per row.** `research/lib/gatepower2.py`: `ir_at` divides the mean planted shift of the gate's
DK t (predicted side, paired within draws) by `sqrt(years)`, and `years_of` is the calendar years
spanned by the gate's DK periods; the number of markets or rows never enters. gate-power-3
(`gatepower3.report`, `ir_power`) and the custody recompute (`gpcustody_recompute.ir_of`) reuse
these two functions unchanged. This is tally-4's yardstick: the annual IR of the gate's pooled
position as its DK t sees it (mean t = IR x sqrt(years)), the scale of the 0.15 / 0.30 anchors
and of the CoS ruling R1 of 2026-12-09 (`docs/DECISIONS.md`, power-calib-1, #575). So these
columns do **not** overstate power on the pooled scale the way a per-row reading would. One
caveat from #575's review: on 22-24 periods the DK-t yardstick runs about 15% above the true
Sharpe of the pooled position, so on short panels an IR read here is a slightly high reading of
the true pooled Sharpe (power at a true pooled IR is a little lower than the column says).
The per-row (market-year) scale belongs to the cards' analytic guard formula. What the
columns give is the gate's kill-only rule (|t| >= 2 with the rank, an upper
bound), not power at the bar. Power at pooled IR 0.15 / 0.30 at the bar (3.209) and against
each design's own null critical value from 20,000 real shared-phase surrogates (R1 (b)'s
real-null value; R1's synthetic value is a floor under it, not computed there), for the kept rows:
`research/power-scale-recompute-1.md`. On the direct per-year Sharpe of the implied portfolio (the lead's clarification of R1, a
dated note under R1 in `docs/DECISIONS.md`) the mean-t yardstick reads far high for sparse event
and single-series rows (IR at r 1%: W40 8.09 against 0.49, W18 8.99 against 1.46, W118 0.60
against 0.10; the weekly W84, W85, W87) and low for the survey panels (W114, R114, W117, R117);
median power at the bar at pooled IR 0.30 falls from 15.9% to 12.8% on the lower of the two
readings (`research/power-scale-recompute-1.md`, section 2b). Nothing here is re-scored; counts unchanged.
