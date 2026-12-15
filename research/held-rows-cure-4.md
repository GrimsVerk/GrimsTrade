# held-rows-cure-4: W97 and W102 are cured on BEA's release-archive files (same rows, t equal to the last digit, power rows equal to the recorded ones) and return to the gate-power aggregates

**Verdict, plainly:**
- **W97 `shelter-share`: cured.** Its original design, re-run with PCE housing and total PCE from
  BEA's archive file of the 2026-11-25 NIPA release (Table 2.4.5, to the million), gives the same
  944 row months and the recorded t exactly: **t = t_recorded = -1.415555777886991** (gap
  **0.0**; bar 1e-10). Ranks 41 shifted / 4 phase (gating) / 8 iaaft, FAIL, as recorded.
- **W102 `public-capital`: cured.** With gross government investment from the same release's
  Table 3.9.5 (quarterly, to the million) and the government net capital stock from the Fixed
  Assets annual update of **2025-09-26** (Table 7.1, millions, every year from that file), it
  gives the same 832 row months and **t = t_recorded = -0.051964389667443996** (gap **0.0**).
  Ranks 4 / 18 (gating) / 24, FAIL, as recorded.
- So held-rows-p8look-1's diagnosis holds: the P8 copies were BEA's own numbers at million
  precision, W102's stock from the release before the 2026 Fixed Assets update.
- **Power rows.** Re-captured and re-drawn on the open copies with gate-power-2's method
  unchanged, both rows equal the recorded rows in every figure (section 2). They return to the
  gate-power aggregates with W96: gate-power-2's rows **66 to 68**, median power at r 1%
  **46.3% to 47.55%**; all kept rows **85 to 87**, **42.2% to 42.3%** (section 3). These are
  #589's per-row aggregates only: the R1-scale figures (power-floor-1's synthetic floor over 73
  kept rows, gate-power-4's per-row aggregate) still leave W97 and W102 out (follow-up).
- **Counts.** Mechanisms, gates and the bar do not change (no gate, no re-score). Only the
  gate-power aggregates change. SUMMARY and BAR are not edited.

Meta lane `held-rows-cure-4`, lead 4, 2026-12-15 (UTC). Brief: cure W97 and W102 with the three
BEA archive files the CoS fetched by hand (#603 section 3). Card
[`cards/held-rows-cure-4.md`](cards/held-rows-cure-4.md), pushed before any number (9efae321):
it fixes the three files (names, sha256), their order, and which sheet line and vintage stands in
for which held input. Code: `research/lib/heldcure4.py`; `wide59` (W97) and `wide61` (W102) now
read the archive files for these inputs; offline tests `tests/test_heldcure4.py` (made-up
numbers). Results: `results/held-rows-cure-4-open.json` (the cure check), `-power.json` (the
power designs, rows and aggregates).

**P8 rule.** Every run of this lane (the cure check, the two captures, four draw runs, the
report) ran under the open audit (`research/lib/p8audit.py`) with `GRIMSTRADE_P8_REPRODUCE`
unset: exit 0 each time, no P8-origin path opened. No flagged reproduction was needed: the "same
rows" check compares with held-rows-rebuild-3's open design (rebuilt here from bea-fetch-1's
cache), whose rows that lane's flagged runs had shown to equal the recorded rows. Nothing under
`gate-power-2/` was read.

**Data.** No download by this lane. The three files were fetched by the CoS in a browser
(BEA's archive paths are closed to scripts) into `<cache root>/manual-2026-12-15/bea-histdata/`;
checksums verified against the folder's `SHA256SUMS`, and the code refuses a file whose sha256
differs from the card's. Opened with `openpyxl` read-only, values only, under `python -I`. Raw
cells never printed or committed; only our statistics. BEA's information is public domain
(bea-histdatacore-1). Cite: U.S. Bureau of Economic Analysis, NIPA "Table 2.4.5. Personal
Consumption Expenditures by Type of Product" and "Table 3.9.5. Government Consumption
Expenditures and Gross Investment" (release of 2026-11-25), Fixed Assets "Table 7.1. Current-Cost
Net Stock of Government Fixed Assets" (annual update of 2025-09-26), BEA release archive
(accessed 2026-12-15). BEA has not reviewed or endorsed this work.

## 1. The cure check (card)

| Row | File, sheet, lines | t recorded | t here | gap | rows here / recorded | rows = rebuild-3's open rows | ranks recorded / here | Cured? |
|---|---|---:|---:|---:|---|---|---|---|
| **W97** | 1, `T20405-A`, lines 50 (DHSGRC) and 1 (DPCERC), / 1,000 | -1.415555777886991 | -1.415555777886991 | **0.0** | 944 / 944 (1947-01 .. 2025-08) | yes | 41 / 4 / 8, FAIL both | **yes** |
| **W102** | 2, `T30905-Q`, line 3 (A782RC), / 1,000; 3, `FAAt701-A`, line 1 | -0.051964389667443996 | -0.051964389667443996 | **0.0** | 832 / 832 (1956-05 .. 2025-08) | yes | 4 / 18 / 24, FAIL both | **yes** |

Against held-rows-rebuild-3's open dose (the interactive tables, 0.1 billion), the dose here
differs on every row, by at most 0.00315 (W97) and 0.0158 (W102): exactly the gaps #589 found
against the P8 copies, as #603's diagnosis predicted. The P8 copies themselves were not read.

## 2. The power rows on the open copies (card step 3)

`heldrebuild1.capture` (the dk_fit wrapper) on each cured design, then `gatepower2.build`,
`design_of` and the draw loop unchanged (1,000 draws, seed [4417, crc32(gid)], rule (b) and
rule (d)), into `<cache>/held-rows-cure-4/`. Every figure equals the recorded row in
`results/gate-power.json` (t, n, K, N_eff, placebo gap, panel months, main rule, power, rule (d),
class, r50, r80, IR):

| Row | t (capture), n, K, N_eff | rule (b) power r 0 / 0.5 / 1 / 2 / 4% | rule (d) | r50, r80, class |
|---|---|---|---|---|
| W97 | -1.4155558, 944, 40, 5.15 | 2.8 / 38.2 / 57.3 / 76.0 / 86.7 | 1.4 / 27.1 / 46.0 / 69.3 / 85.1 | 0.81%, 2.75%, realistic |
| W102 | -0.0519644, 832, 40, 5.10 | 1.1 / 43.2 / 70.3 / 89.6 / 98.1 | 1.1 / 36.5 / 63.8 / 88.1 / 98.0 | 0.63%, 1.50%, realistic |

These are per-row IR figures; ruling R1 (the power guard uses the pooled per-year IR, simulated)
marks such per-row tables as overstating power. They are given to show that the cured rows equal
the recorded ones.

## 3. Aggregates: before (#589's after, W96 in) and after (W97, W102 back in)

`gpcustody_recompute.summary` over gate-power-2's / -3's rows as recorded (#550's held, withdrawn
and p8-slip-3 lists out), plus W96's open row (held-rows-rebuild-3's draws), then the same plus
the two cured rows. The "before" columns equal #589's "after" columns in every figure.

| | gate-power-2 before | after | all kept rows before | after |
|---|---:|---:|---:|---:|
| rows | 66 | **68** | 85 | **87** |
| median power at r 0.5 / 1 / 2 / 4% | 29.3 / 46.3 / 69.6 / 91.7 | 30.15 / **47.55** / 73.5 / 91.7 | 28.0 / 42.2 / 63.9 / 88.6 | 28.4 / **42.3** / 65.8 / 88.6 |
| median size (r 0) | 4.05 | 3.95 | 4.2 | 4.1 |
| realistic / moderate / large only | 30 / 10 / 26 | **32** / 10 / 26 | 34 / 16 / 35 | **36** / 16 / 35 |
| expected passes at r 1% | 31.28 | 32.55 | 39.23 | 40.51 |
| rule (d) median at r 1% (rows) | 29.15 (64) | 30.85 (66) | 27.2 (75) | 27.6 (77) |
| rows reaching IR 0.5 (of them >= 50%) | 50 (36) | 52 (38) | 56 (41) | 58 (43) |

The held lists (`gpcustody_recompute.HELD`, `snaps.GP2_HELD`) stay as recorded: gate-power-2's
P8-built files for W97 and W102 stay refused; the cured rows are this lane's open-copy rows
(comments added). No re-test guard use changes.

Not recomputed here (not in #589's steps): the R1-scale columns (power-floor-1's synthetic floor
over 73 kept rows, gate-power-4's 91-row per-row aggregate), which were built with W96 back in but
without W97 and W102.

## 4. Loader switch (card step 2)

`wide59.main` reads W97's housing and total PCE, and `wide61.main` W102's investment and stock,
through `heldcure4.archive_series`. `openpyxl` is not a project dependency (adding one would
change `pyproject.toml` and `uv.lock`, which the runner uses), so `main` of either file, like
`heldcure4.py`, must be run with `uv run --with openpyxl`; without it the import fails. The P8 copies of
these four inputs are read only by flagged reproductions (`heldrebuild3.p8_design`). The gates'
other cells still read P8 copies (W97's shown cells 4 and 6: housing and utilities, quarterly
PCE; W101's inputs), so `main` of either file still needs the flag to run whole; the reader
allow sets in `snaps.P8_READERS` are unchanged. The gate part of the switched code is the code
the cure check ran (`heldrebuild3.design_w97` / `design_w102` are the gates' own steps); `main`
itself was not re-run (it would open those other P8 copies).

## Follow-ups

- Summary lanes: gate-power aggregates with W96, W97 and W102 in (section 3).
- WIDER (small): the R1-scale columns with W97 and W102 in (power-floor-1's `c_syn` for the two
  open-copy designs, then the 73-row R1 column and gate-power-4's per-row aggregate), if wanted.
- W48 stays held by the lead's ruling (bar fixed before the number); nothing here changes that.

## Rows in `tries.md`

One note row (no gate, nothing re-scored), as held-rows-rebuild-3.

## Dated note 2026-12-15 (gate-power-5, #615)

The WIDER follow-up above is done: on R1's scale W97 has 31.6% and W102 24.2% at pooled IR 0.30
(mean-t reading alone); power-floor-1's R1 column goes from 73 rows (median 2.0%, 4.2 expected
passes) to 75 (2.2%, 4.8), and gate-power-4's per-row line from 91 rows (42.3% at r 1%) to 93
(43.1%). See [`gate-power-5.md`](gate-power-5.md).
