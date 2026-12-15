# held-rows-rebuild-3: W96 is cured on BEA's own table (same 577 rows, t equal to the last digit, power row equal to the recorded one) and returns to the gate-power aggregates; W97, W102 and W48 do not reproduce and stay held (W48 misses the 1e-10 bar by 2.8e-11)

**Verdict, plainly:**
- **W96 `wage-cover`: cured.** Re-run with its original design on BEA NIPA table 2.6 (lines 3
  and 29, bea-fetch-1's cache), it gives the same 577 row months, the same dose on every row
  (largest difference 0.0) and the recorded t exactly: **t_open = t_recorded =
  -0.0016578225555174805** (gap 0.0; bar 1e-10). Its gate-power row, re-captured and re-drawn on
  the open copy with gate-power-2's method unchanged, equals the recorded row in every figure
  (rule (b) power 3.5 / 37.9 / 58.7 / 83.2 / 97.5% at r 0 / 0.5 / 1 / 2 / 4%, rule (d) 47.5% at
  r 1%, N_eff 10.24, class realistic). `wide58` now reads BEA's table; the P8 copy is read only by
  this lane's flagged reproduction.
- **W97 `shelter-share`: not cured.** Same 944 rows, but the dose differs on all 944 (largest
  0.0031 in ln): t_open **-1.41598** against t_recorded **-1.41556** (gap 4.3e-4). Ranks equal
  (41 shifted, 4 phase, 8 iaaft), FAIL either way. Stays held.
- **W102 `public-capital`: not cured.** Same 832 rows, dose differs on all 832 (largest 0.0158
  in ln): t_open **-0.0654** against **-0.0520** (gap 0.0134). Ranks 4 / 17 / 24 against
  4 / 18 / 24, FAIL either way. Stays held.
- **W48 `inventory-build`: not cured, by a hair.** With the card's splice (ratio-link at
  1997-01) the same 403 rows come out, the dose differs on 140 of them by at most **8.6e-10**,
  and t_open **+0.5810431110549** against **+0.5810431111826**: gap **1.28e-10**, just above the
  1e-10 bar. The card fixed the bar, so W48 stays held. The size of the differences says the P8
  copy joined the two BEA pieces the same way and rounded the rescaled SIC months (the shown
  splice at 1997-12 gives t +0.533, far off). Whether a rounding-level miss like this should count
  as a reproduction was put to the lead (below); this lane does not move the bar after seeing
  the number. **Lead's ruling:** see section 4.
- **Counts.** Mechanisms, gates and the bar do not change (no gate, no re-score). Only the
  gate-power aggregates change, by W96 coming back (section 3). SUMMARY and BAR are not edited.

Meta lane `held-rows-rebuild-3`, 2026-12-15 (UTC). Brief: lead 4, CURE lane (rebuild held rows
on an open route so they can return to the aggregates), after bea-fetch-1 (#583). Card
[`cards/held-rows-rebuild-3.md`](cards/held-rows-rebuild-3.md), pushed before any number
(563e8d9a). Code: `research/lib/heldrebuild3.py`; `research/lib/wide58.py` (W96's loader switched
to BEA's table); tests `tests/test_heldrebuild3.py`. Results:
`results/held-rows-rebuild-3-open.json` (open runs), `-p8.json` (flagged comparisons: counts and
t only), `-power.json` (W96's power design, figures and the aggregates).

**P8 rule.** The open runs, W96's capture, draws and report ran under the open audit
(`research/lib/p8audit.py`) with `GRIMSTRADE_P8_REPRODUCE` unset: exit 0 each time, no P8-origin
path opened. The four P8 re-runs ran one gate at a time with the flag naming that gate only
(W96, W97, W102, W48), each reproducing its recorded t exactly (gap 0.0) before the comparison;
from them only row counts, t's and dose-difference counts and maxima were kept. No P8 value was
printed or stored. Nothing under `gate-power-2/` was read.

**Data.** No new download. BEA tables from bea-fetch-1's cache (today's vintage: NIPA revised
2026-11-25, Fixed Assets 2026-09-30, 1AU2 2023-09-28; the gates' P8 copies were fetched
2026-12-02 / 2026-12-07, after those dates, so the same BEA vintage). Raw rows never printed or
committed. Cite: U.S. Bureau of Economic Analysis, "Table 2.6. Personal Income and Its
Disposition, Monthly", "Table 2.4.5. Personal Consumption Expenditures by Type of Product",
"Table 3.9.5. Government Consumption Expenditures and Gross Investment", Fixed Assets "Table 7.1.
Current-Cost Net Stock of Government Fixed Assets", Underlying Detail 1AU2 and 1BU,
https://apps.bea.gov/iTable/ (accessed 2026-12-09). BEA has not reviewed or endorsed this work.

## 1. The re-runs (card: per row)

Each gate's own code (rows, outcome, controls, lags, dose rule, 40 shifts, surrogate family,
seed, predicted side), inputs from BEA's tables as the card maps them (W102's stock x 1,000 to the
P8 copy's millions; W48 ratio-linked at 1997-01).

| Row | t recorded | t open | gap | rows rec / open / common | dose differs (> 1e-12) | largest dose diff | ranks recorded | ranks open | pass | Cured? |
|---|---:|---:|---:|---|---:|---:|---|---|---|---|
| **W96** | -0.0016578225555 | -0.0016578225555 | **0.0** | 577 / 577 / 577 | 0 | 0.0 | 20 / 24 / 17 | 20 / 24 / 17 | FAIL / FAIL | **yes** |
| W97 | -1.4155557779 | -1.4159846550 | 4.3e-4 | 944 / 944 / 944 | 944 | 3.1e-3 | 41 / 4 / 8 | 41 / 4 / 8 | FAIL / FAIL | no |
| W102 | -0.0519643897 | -0.0654010390 | 1.3e-2 | 832 / 832 / 832 | 832 | 1.6e-2 | 4 / 18 / 24 | 4 / 17 / 24 | FAIL / FAIL | no |
| W48 | +0.5810431111826 | +0.5810431110549 | **1.28e-10** | 403 / 403 / 403 | 140 | 8.6e-10 | 26 / 29 | 26 / 29 | FAIL / FAIL | no (bar 1e-10) |
| W48, splice 1997-12 (shown, not deciding) | +0.5810 | +0.5335 | 4.8e-2 | 403 open | | | 26 / 29 | 26 / 27 | FAIL | |

Ranks: shifted / gating surrogates / other surrogates (W48: shifted / phase surrogates). Rows
are the same sets in every row, so t_open on the common rows equals t_open. The recorded t's are
gate-power-2's captures (`results/gate-power.json`), which equal the gate records' rounded t's.

Why W97 and W102 differ is not known here: the P8 values were not read beyond the counts above
(the P8 rule). Both are the same BEA vintage by date, so the P8 copies must have carried other
numbers for these lines (another rounding, another aggregation of the annual or stock series, or
a copy older than its fetch date). Only a flagged look at the P8 copies could tell, and that would
explain the difference, not cure it.

## 2. W96's power row on the open copy

`heldrebuild1.capture` (the dk_fit wrapper of gate-power-2) on the open design, then
`gatepower2.build`, `design_of` and the draw loop unchanged (1,000 draws, seed [4417,
crc32("W96")], rule (b) and rule (d)), into `<cache>/held-rows-rebuild-3/`.

| Figure | Recorded (P8 copy) | Open copy (BEA 2.6) |
|---|---|---|
| t (capture), n, K, N_eff | -0.0016578, 577, 40, 10.237 | same to the last digit |
| placebo gap, panel months | 1.79e-13, 23731 .. 24307 | same |
| rule (b) power r 0 / 0.5 / 1 / 2 / 4% | 3.5 / 37.9 / 58.7 / 83.2 / 97.5 | same |
| rule (d) power | 2.6 / 27.6 / 47.5 / 76.1 / 96.2 | same |
| r50, r80, class | 0.79%, 1.87%, realistic | same |
| IR at each r | 0 / 0.26 / 0.37 / 0.52 / 0.75 | same |

These are per-row IR figures; ruling R1 (the power guard uses the pooled per-year IR, simulated)
marks such per-row tables as overstating power. They are given here only to show the cured row
equals the recorded one.

## 3. Aggregates: before (#550's kept rows) and after (W96 back in)

`gpcustody_recompute.summary` over gate-power-2's / -3's rows as recorded (#550's held,
withdrawn and p8-slip-3 lists out), then the same plus the cured W96 row (labelled "open copy,
held-rows-rebuild-3").

| | gate-power-2 before | after | all kept rows before | after |
|---|---:|---:|---:|---:|
| rows | 65 | **66** | 84 | **85** |
| median power at r 0.5 / 1 / 2 / 4% | 29.2 / 46.3 / 67.0 / 91.5 | 29.3 / **46.3** / 69.6 / 91.7 | 27.95 / 41.55 / 63.65 / 87.9 | 28.0 / **42.2** / 63.9 / 88.6 |
| median size (r 0) | 4.1 | 4.05 | 4.2 | 4.2 |
| realistic / moderate / large only | 29 / 10 / 26 | **30** / 10 / 26 | 33 / 16 / 35 | **34** / 16 / 35 |
| expected passes at r 1% | 30.69 | 31.28 | 38.65 | 39.23 |
| rule (d) median at r 1% | 28.6 | 29.15 | 27.0 | 27.2 |
| rows reaching IR 0.5 (of them >= 50%) | 49 (35) | 50 (36) | 55 (40) | 56 (41) |

The "before" columns equal the figures #550 / #554 and held-rows-rebuild-1 quote (65 rows, median
46.3% at r 1%; 84 rows 41.5%). The held list in `gpcustody_recompute.py` and `snaps` (GP2_HELD,
which refuses gate-power-2's P8-built draws of W96) is left as recorded: those files stay
P8-built and refused; the cured row is this lane's open-copy row. No re-test guard use changes.

## 4. For the lead

- **W48's rounding-level miss.** Gap 1.28e-10 on t, dose differences at most 8.6e-10 on 140 of
  403 rows, everything else equal. The 1e-10 bar (DECISIONS 2026-12-09) was set for "the same
  dose"; here the dose is the same up to the P8 copy's rounding of the rescaled SIC months. If the
  lead rules that a gap explained by input rounding below, say, 1e-8 on the dose counts as a
  reproduction, W48 is cured with the same steps as W96 (switch `wide31`'s loader, capture,
  draws, aggregates) in a short follow-up. Until then it stays held.
  **Ruling.** Lead 4, 2026-12-15: W48 stays NOT cured. The cure bar (t gap < 1e-10) was fixed on the card before any number; the 1.28e-10 miss is at rounding level but loosening the bar after seeing the result would be post hoc. A future change to the cure bar must be made prospectively in DECISIONS and apply only to rebuilds carded after it.
- **Summary lanes**: gate-power aggregates with W96 back in, as in section 3.

## Follow-ups

- ~~DEEPER (lead's call first): W48 cure steps if the lead accepts the rounding-level miss.~~
  Closed by the lead's ruling (section 4): W48 stays not cured.
- WIDER (small): why W97's and W102's P8 copies differ from BEA's table of the same vintage
  (needs a flagged look at the P8 copies; it would not cure them). Rebuilt rows W97-rb and
  W102-rb on the BEA tables (held-rows-rebuild-1's method, outside every aggregate) are possible
  if anyone wants their power on the open dose.
- WIDER (from bea-fetch-1): BEA's release archive for as-known doses (none of the four rows had
  one).

## Rows in `tries.md`

One note row (no gate, nothing re-scored).
