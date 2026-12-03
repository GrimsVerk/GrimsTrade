# Card outcome-swap-1: is the shared-phase null excess of W50 and W63 outcome-panel driven or dose driven, as for W38?

Lane `outcome-swap-1` (2026-12-03, UTC; WIDER methods lane, **descriptive only**; next-steps
summary-18 follow-up "WIDER (w38-anatomy-2): the same outcome swap (S vs SI, iid vs real outcome)
for W50 and W63"). No strategy, no backtest, no gate, no re-scoring, no verdict change, no count
change, no adoption decision. **W50 and W63 stay failed** (patent-gate-1; infl-memory-xc-1).
**Card written and pushed before any number of this lane is computed.** (Read to write it: the
records of w38-anatomy-2, panel-snull-2, dk-smallt-1; the row layout of both gates, their loaders
and fits; one call of each gate's own fit on its own dose to time it. No null draw has been run.)

## Question

Under 1,000 shared-phase (S) surrogates of their own doses (panel-snull-2, #305), the DK t of
W50 (`patent-surge`, 21 markets, 534 annual rows 1993-2020, DK 1 lag) and of W63
(`inflation-memory`, 7 markets, 2,461 monthly rows 1991-2024, 12-month overlapping outcomes, DK
18 lags) is past |2| in 11.0% of draws each (MC SE 1.0), just over panel-snull-2's 10% line. For
W38 (w38-anatomy-2, #308) the S excess (18.8%) needed both the real outcome panel and a dose
whose markets keep their common timing: on an iid outcome the S doses gave 9.0% (the short-panel
DK floor), and on the real outcome independent phases per market (SI) gave 10.1%. Is the same
true for W50 and W63, or is their (smaller) excess the dose and design alone?

## Data and code

Cached files only (no download): each gate rebuilt with `panelsnull2.load_gate` (imported, its
own rows, controls, dummies, DK lags, fit). New code `research/lib/outcomeswap1.py` (imports
`panelsnull2`, `paneldksize1`, `patentgate1`, `inflmemxc1`, `wide25`; copies nothing), offline
tests `tests/test_outcomeswap1.py` for the pure helpers. Run with `python -I` (untrusted
downloads in the cache).

## Cells (per gate; 1,000 draws per cell, no subsampling; draw j of each dose column meets
outcome draw j)

Dose columns (all on the gate's dose grid, demeaned by period as the gate's dose and as
panel-snull-2's S draws):

- **S**: panel-snull-2's 1,000 S draws, regenerated exactly (`paneldksize1.shared_phase`,
  `demeaned=True`, rng `[1442, gate index, 1]`, batches of 25). Check before any other cell: the
  regenerated draws on the real outcome give panel-snull-2's stored t's (cache
  `panel-snull-2/W50-S.npz`, `W63-S.npz`) to 1e-12 and 11.0%. If not, no cell is run for that
  gate.
- **SI**: the same generator with `shared=False` (an independent random phase per market and
  frequency: each market keeps its own spectrum and values, the common timing goes).
- **iid**: iid N(0, 1) at every defined (market, period) cell of the dose grid, demeaned by
  period (the floor: no persistence, no common timing).

Outcome rows (the controls c12, c36 stay the real ones in every cell, as in w38-anatomy-2):

- **O0 real**: the gate's own rows.
- **O1 iid**: iid normal monthly returns per market, with each market's real monthly SD (of the
  log return for W50, of the monthly bond excess for W63) on the market's real defined months,
  passed through the gate's own outcome construction: W50 `wide25.excess` (minus the other
  markets' mean) then the 12-month window sum from July of t + 1; W63 `inflmemxc1.relative`
  (minus the other six) then the window sum over m+3..m+14. So O1 keeps each gate's overlap and
  relative-return construction and drops all real return structure.

Six cells per gate: {S, SI, iid} x {O0, O1}. Reported per cell: P(|t| >= 2) in % (MC SE), P(t <=
-2) / P(t >= 2), SD of t, 95% |t|.

## Reading rule (fixed now)

Line: 10% ("oversized" at or above, panel-snull-2's and w38-anatomy-2's line). "Clearly over"
the line: 10.95% or more (over by more than one MC SE at 10% with 1,000 draws, as
`panelsnull2.vs_line`).

Per gate, one label:

- **R1 (dose)**: S x O1 >= 10% -> **"dose driven"** (the dose with the gate's design is oversized
  on an outcome with no real structure).
- else **R2 (timing)**: SI x O0 clearly over the line (>= 10.95%) -> **"outcome-panel driven, not
  common timing"** (the real outcome oversizes any dose with this spectrum, shared timing or
  not).
- else -> **"outcome-panel x common-timing driven, like W38"**. (W38 under this rule: S x O1
  9.0%, SI x O0 10.1%, not clearly over: this label.)

Qualifier, appended to any label: **"(weak)"** when S x O0 minus S x O1 is less than 2 SE of the
difference (2 x sqrt(SE0^2 + SE1^2), about 2.8 points): the S excess is then too small against
the iid-outcome cell to attribute.

Floor, shown not read: iid x O1 (the design's own DK size with no structure on either side;
dk-smallt-1 found W38's at 8.4%).

## Guesses (before any number)

- S x O1: W50 8-10% (60%), W63 8-10% (55%); W63's 18 DK lags on 403 months with a 12-month overlap
  may sit lower (5-8%, 30%).
- Labels: W50 "outcome-panel x common-timing, like W38 (weak)" 40%, "dose driven" 30%,
  "outcome-panel, not common timing" 30%. W63 the same order, 35 / 35 / 30%.
- "(weak)" on both gates: 65% (their S excess is only 1 point over the line).

## Limits (known now)

- One real outcome path per gate. O1 is Gaussian with per-market SD; no fat tails, no common
  factor, no volatility clustering (w38-anatomy-2 had these; this lane keeps the two cells asked
  for, given the time box).
- With 1,000 draws the MC SE is about 1 point, the same size as the excess to explain; the
  weak qualifier is there for this.

## Rows in `tries.md`

One `note` row per gate (not a try of a strategy or gate); nothing in `ledger/tries.jsonl` (no
strategy).
