# Card: gate-power-cure-1 (cure W82 on an open copy; gate five more gate-power-2 draw sets)

Meta lane `gate-power-cure-1`, 2026-12-09 (UTC). Ruling: CoS "prefer cure to withdrawal", after
gate-power-custody (PR #550, in review; this branch is based on its branch
`gate-power-custody-2` because #550 is not on `main` yet). Descriptive and post hoc; no new gate,
no verdict, no count change. Committed and pushed **before** W82's open-copy t and before any
power number.

## Found before any number (no statistic)

- The brief expected the open copy on disk as `philly-rtdsm/2026-11-12/ruc_qvmd.xlsx`. That file
  is the Philadelphia Fed site's 404 page (its folder's NOTE.txt, dose-rebuild-1), so there was
  no open copy on disk. This lane fetched one file from the Real-Time Data Set's own file names
  (`research/lib/gpcure1_fetch.py`; robots.txt allows the path; source open, P6 ruled open
  2026-12-08; files never committed): `rucQvMd.xlsx` (579,372 bytes, manifest line with sha256)
  into `gate-power-cure-1/phil/2026-12-09/`. The monthly-vintage name `rucMvMd.xlsx` is not
  served (404 page, not kept). So the open copy has **quarterly vintages** (1965Q4 on, 245
  columns), monthly observations from 1947-01, coarser than the P8 vintages, which change on
  each release day.

## Step 1: does W82's recorded t come out on the open copy? (fixed here)

- **Recorded number**: gate-power-2's capture of W82's true fit, t = +0.4254265723420973 (record
  +0.43), 176 rows (24 spells 1960-03 .. 2023-02), `results/gate-power.json`.
- **Loader** (`research/lib/gpcure1.py`, file pinned in `snaps` as `GPCURE1_RTDS_UR_PIN`): each
  RTDS column `RUCyyQq` becomes one vintage, read as dated the 15th of the middle month of its
  quarter (the RTDS's "middle of the quarter" convention); its real-time period runs to the day
  before the next vintage (the last one open-ended). Observations are the numeric cells only.
  The result is a `wide51.Vint`, so wide-51's own code does the rest unchanged:
  `asknown_dose(ur, 1949-01, 2025-09, gap12)`, `build(mkt, daily, SPEC82)`, rows in
  trend-negative months whose dose is as-known, `wide28.fit`.
- **Same rows**: W82's recorded rows and dose come from one re-run of W82 on its P8 path with
  `GRIMSTRADE_P8_REPRODUCE=W82` (reader `wide51`; the re-run must give the recorded t within
  1e-10 first). Only counts, t and the dose comparison below are kept; no P8 value is printed.
- **Reproduced** if and only if the open copy gives the same row months as the recorded run and
  |t_open - t_recorded| < 1e-10.
- If **not reproduced**: the record gives both t's, both row counts, rows in common, rows only in
  one, the number of common rows whose dose differs (> 1e-12), the largest dose difference, and
  t_open on the common rows; **no switch**: W82 stays held, no capture, no draw, no power number,
  the aggregates of #550 stand.
- If **reproduced**: `wide51.load` reads the open copy for W82's unemployment vintages; the P8
  path stays behind the reproduction flag (W83's industrial production stays P8, held). Then
  gate-power-2's capture of wide-51 is re-run on the open copy into
  `<cache>/gate-power-cure-1/capture/`, gate-power-2's adapter (`gatepower2.build`) and draws
  unchanged (main rule as recorded, rule (d), r 0 / 0.5 / 1 / 2 / 4%, 1,000 draws, seed
  [4417, crc32("W82")]) into `<cache>/gate-power-cure-1/draws-*`, and the aggregates are
  recomputed once with W82 back in (labelled "open copy, gate-power-cure-1"), against #550's
  figures: 61 rows, median at r 1% 43.1%, all kept rows 80 at 40.0%, expected passes at r 1%
  36.4.

## Step 2: refuse five more cached draw sets (code only, no numbers)

The gate-power-2 draws of W58, W74, W91, W98 and W108 come from runs that also read P8 copies
beside the row (gate-power-custody, section 1). `snaps.p8_origin` already refuses W74's; it is
extended to W58, W91, W98 and W108 the same way as W56's and W74's: only files under
`gate-power-2/` (their other caches pass). W82's own gate-power-2 draws are built from the P8
vintages directly and are refused too. Tests in `tests/test_p8guard.py`.

## Step 3: list only

Which other held rows (gate-power-custody, section 2) could be cured from files already on disk,
with no new download: a list with the file and what is still missing; nothing cured.

## Not done

No new gate, no re-score, no verdict change, no count change. No P8 fetch. No read of a P8-origin
file outside W82's one reproduction re-run.
