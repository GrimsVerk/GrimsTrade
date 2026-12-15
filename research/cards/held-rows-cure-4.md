# Card: held-rows-cure-4 (cure check for held rows W97 and W102 on BEA's release-archive files)

Meta lane `held-rows-cure-4`, lead 4, 2026-12-15 (UTC). Follows held-rows-rebuild-3 (#589: the
method, W96 cured; W97 and W102 not cured on BEA's interactive tables) and held-rows-p8look-1
(#603: both misses come from the interactive tables' rounding to 0.1 billion, plus a stale
government capital stock in 2021-2024 for W102; a cure needs BEA's figures to the million).
Descriptive and post hoc: **no new gate, no new test, no re-score, no verdict change, no change
to mechanisms, gates or the bar**. Committed and pushed **before** any number of this lane (no
dose built, no fit run on these files before this card; only the sheets' titles, headers, line
numbers and labels were looked at to write the mapping below).

## The three files (fixed here; used in this order)

Fetched by the CoS in a browser from BEA's release archive (robots-closed to scripts; no script
of this lane touches that host), 2026-12-15, into `<cache root>/manual-2026-12-15/bea-histdata/`.
Their checksums are verified against the folder's `SHA256SUMS` before use, and the code refuses a
file whose sha256 differs from the one below. Opened read-only (`openpyxl`, `read_only=True`,
`data_only=True`, `python -I`). Every cell used is a whole number of millions of dollars.

| Order | File (local name; the server's name is the part from `Section`) | sha256 | Sheet | Release |
|---|---|---|---|---|
| 1 | `NIPA_2026Q3_Second_November-25-2026_Section2all_xls.xlsx` | `2c6816e9810aa272d81ded2291c9a0f17df23b3fd95b665fa9efb3b4067cc447` | `T20405-A` (Table 2.4.5, annual 1929-2025, millions) | NIPA, 2026Q3 second estimate, published 2026-11-25 |
| 2 | `NIPA_2026Q3_Second_November-25-2026_Section3all_xls.xlsx` | `86657cdb1cc48f172e910db529dade2cfa9a12bf50ac243f4d841ca573a6b46a` | `T30905-Q` (Table 3.9.5, quarterly 1947Q1-2026Q3, millions, SAAR) | NIPA, 2026Q3 second estimate, published 2026-11-25 |
| 3 | `FA_2024_AnnualUpdate_September-26-2025_Section7all_xls.xlsx` | `e67f534560f111575d5314bab8fe4d62dd696c2e49f421eaa2fa73f25dea12ae` | `FAAt701-A` (Table 7.1, current-cost net stock, yearend, 1925-2024, millions) | Fixed Assets annual update of 2025-09-26 (file created 2025-09-15) |

## Which row and vintage stands in for which held input

| Row | Held input (the gate's P8 copy, as its code names it) | Stands in (file, sheet, line, label, BEA code) | Vintage | Mapping |
|---|---|---|---|---|
| W97 `shelter-share` | `BEA DHSGRC annual` (PCE housing) | file 1, `T20405-A`, line 50 "Housing", DHSGRC | 2026-11-25 | year `YYYY` -> 1 January of YYYY (`heldrebuild3.period_date`); value / 1,000 (millions -> billions, the copy's unit) |
| W97 | `BEA DPCERC annual` (total PCE) | file 1, `T20405-A`, line 1 "Personal consumption expenditures", DPCERC | 2026-11-25 | same |
| W102 `public-capital` | `BEA A782RC quarterly` (gross government investment) | file 2, `T30905-Q`, line 3 "Gross investment\2\", A782RC | 2026-11-25 | quarter `YYYYQn` -> first day of the quarter; value / 1,000 (millions -> billions, the copy's unit) |
| W102 | `BEA government net capital stock annual` | file 3, `FAAt701-A`, line 1 "Government fixed assets \1\", k1gtotl1es00 | 2025-09-26, **every year 1925-2024 from this file** (no splice with the 2026 update) | year -> stock key; value as printed, in millions (the copy's unit; `STOCK_SCALE` 1, not held-rows-rebuild-3's 1,000) |

The lines are checked by label and BEA code when read; a mismatch stops the run. Division by
1,000 is exact before IEEE rounding, so it gives the same double as reading the copy's
three-decimal billions, if the copy holds the same number of millions.

Everything else is the gate's own code, unchanged, through `heldrebuild3.design_w97` and
`design_w102`: rows, outcome (French Mkt-RF m+2, the pinned French files), controls c12, c1, rv,
NW 2, dose rule (`wide59.shelter_dose`; `wide61.rate_over_stock`, `quarter_dose(stock=True)`),
40 shifts, surrogate family, seed, predicted side (W97 b < 0, W102 b > 0).

## The pass criterion ("reproduces" = cured); fixed, CoS

- **Cured** if and only if the run gives **the same row months** as the recorded run and
  **|t_open - t_recorded| < 1e-10**, t_recorded the full-precision capture in
  `results/gate-power.json`: W97 **-1.415555777886991** (n 944), W102 **-0.051964389667443996**
  (n 832). A miss by any margin is a miss (W48 missed by 2.8e-11 above the bar and stayed held).
  Same sign, or t within the record's decimals, is not enough.
- **Same rows**, without reading P8: held-rows-rebuild-3's flagged reproductions found its open
  run's rows equal to the recorded run's rows (W97 944 common, W102 832 common, none only in
  one). This lane's row set is compared with that open design's row set (rebuilt here from
  bea-fetch-1's cache, open) and n with the recorded n; equal sets on both counts = same rows.
- Ranks and pass flag are reported beside the recorded ones; they do not decide.
- Also reported (open against open, no P8): how many rows' doses differ from held-rows-rebuild-3's
  open dose and the largest difference (expected: every row, by up to the rounding gap).

**If not cured**: the record gives both t's, the gap, the row counts and, to say why, at most one
flagged reproduction per row (`GRIMSTRADE_P8_REPRODUCE=<gate>`, under the audit hook, the
gate's own reader; it must give the recorded t within 1e-10 first), from which only counts are
kept: rows whose dose differs from the P8 copy's dose by more than 1e-12, and the largest such
difference rounded to 3 significant figures. No P8 value printed or stored. The row stays held.

**If cured** (each row on its own), #589's steps:
1. Label the row "open copy, held-rows-cure-4 (BEA release-archive files, NIPA 2026-11-25 /
   Fixed Assets 2025-09-26)".
2. Switch the gate's loader for these two inputs (`wide59` W97: housing and total PCE annual;
   `wide61` W102: investment and stock) to the archive files; the P8 copies stay behind the flag
   for the gates' other cells, as `wide58` after #589.
3. gate-power-2's capture (`heldrebuild1.capture`, dk_fit wrapper) and draws on the open copy,
   adapter and draws unchanged: main rule as recorded (rule (b)) and rule (d), r 0 / 0.5 / 1 / 2 /
   4%, 1,000 draws, seed [4417, crc32(gid)], into `<cache>/held-rows-cure-4/`. The row's figures
   are compared with the recorded ones.
4. gate-power-2's aggregates recomputed once (`gpcustody_recompute.summary`): **before** = #589's
   "after" (#550's kept rows plus W96's open row), **after** = the same plus the cured rows; for
   gate-power-2's rows and for all kept rows (with gate-power-3's), as #589's section 3.
5. `snaps.GP2_HELD` and `gpcustody_recompute.HELD` stay as recorded (gate-power-2's P8-built
   files stay refused); a comment names the cured row, as for W96.
If the draws do not fit in this lane, they go to a named follow-up and the row stays held until
done. SUMMARY and BAR are not edited.

## Tries

One note row in `tries.md` (no gate, nothing re-scored), naming each row's result.

## Not done

No download (the CoS's three files only). No new gate, no as-known dose. Raw BEA cells are never
printed or committed; only our statistics. Cite: U.S. Bureau of Economic Analysis, NIPA Tables
2.4.5 and 3.9.5 (release of 2026-11-25) and Fixed Assets Table 7.1 (annual update of
2025-09-26), from BEA's release archive (accessed 2026-12-15). BEA has not reviewed or endorsed
this work.
