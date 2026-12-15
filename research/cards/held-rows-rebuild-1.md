# Card: held-rows-rebuild-1 (open routes for the 14 held gate-power rows; rebuilt power rows)

Meta lane `held-rows-rebuild-1`, 2026-12-09 (UTC). Follows gate-power-custody (#550: 14 rows
held, R36 withdrawn) and gate-power-cure-1 (#554: W82 does not reproduce on the open quarterly
vintages; lead's ruling 1: W82 and W90 stay held, rebuilt rows are a later lane, outside the
aggregates). This is that lane. Descriptive and post hoc; **no new gate, no re-score, no verdict
change, no count change**. Committed and pushed **before** any rebuilt t and before any power
number of this lane.

## What a rebuilt row is

A rebuilt row is a **new, separately labelled row**: the held gate's own design (rows, outcome,
controls, lags, shift family, predicted side, all from the gate's own code, unchanged) with the
dose built from an **open copy** of the input that the recorded row read through P8. It is **not a
cure**: the open dose differs from the recorded one, so the recorded row stays held exactly as
#550 / #554 left it, with its figures and its mark. A rebuilt row:

- has its own label, `<gate>-rb` (W82-rb, W83-rb, W90-rb), and its own seed;
- stays **outside every aggregate** (gate-power-2's and -3's medians, classes, expected passes,
  re-test guard uses) and is reported only in this lane's separate table, beside the held
  recorded row's figures as recorded (`results/gate-power.json`; recorded results may be used,
  lane-common P8 rule);
- prints its own t on the open dose only to identify the fit; that t is not a gate result, scores
  nothing and changes no verdict (W82, W83, W90 all failed and stay failed as recorded).

## Found before any number (no statistic)

- Open copies on disk: W82's unemployment vintages (`gate-power-cure-1/phil/2026-12-09/rucQvMd.xlsx`,
  quarterly vintages from 1965Q4) and W90's CPI vintages (`dose-rebuild-1/phil/2026-12-08/pcpiMvMd.xlsx`,
  monthly vintages from 1998-11).
- W83's dose (12-month log growth of as-known total industrial production) has an open copy at
  the same publisher: the Real-Time Data Set's total industrial production index, **monthly
  vintages** (`iptMvMd.xlsx`). This lane fetched it (`research/lib/heldrebuild1_fetch.py`; one
  file, 2,875,448 bytes, `<cache>/held-rows-rebuild-1/phil/2026-12-09/`, manifest line with
  sha256): 769 vintage columns `IPT62M11` .. `IPT26M11`. Same host and path as the RTDS files
  fetched before (wide-59, wide-61, dose-rebuild-1, gate-power-cure-1); robots.txt (copy of
  2026-12-08, inputs-wide-1) disallows only `/api/`, error and search pages; source ruled open
  (P6 -> open, CoS 2026-12-08 05:42 UTC); the site's terms (as quoted by money-growth-1): "may be
  used for informational, educational, and research purposes only", no clause on scripts.
  Generic User-Agent. Files never committed.
- The other 11 held rows have no open copy on disk; section "Open routes" lists them.

## The three rebuilt rows (designs fixed here)

All three use the gate's own module functions unchanged; only the vintage loader differs.

- **W82-rb** (wide-51 W82 `serial-test-exit`, predicted b < 0). Dose and rows:
  `gpcure1.w82_design(gpcure1.load_open_ur(root), ...)`, gate-power-cure-1's loader (each RTDS
  column `RUCyyQq` dated the 15th of the middle month of its quarter, real-time period to the day
  before the next vintage), then wide-51's `asknown_dose(.., gap12)`, `build(.., SPEC82)` and the
  trend-negative rows. Fit `wide28.fit(rows, u, SPEC82, k)`; shifts `wide51.SHIFTS` (25 .. 103,
  step 2). Market inputs: wide-51's pinned French files.
- **W83-rb** (wide-51 W83 `slow-variance-load`, predicted b < 0). Dose: the RTDS IP vintages
  parsed by `doserebuild1.parse_rtds(rows, "IPT")`, each vintage dated the **15th of its vintage
  month** (the RTDS's "middle of the month", as dose-rebuild-1 dated W90's CPI vintages), real-time
  period to the day before the next vintage, as a `wide51.Vint`; then wide-51's own
  `asknown_dose(ip, 1927-01, LAST_DOSE, growth12)`, rows `subset(build_var(mkt, daily, SPEC83),
  m in lag_g)` (as in `wide51.main`). Months before the first RTDS vintage enter only as
  placebo-shift doses (wide-51's rule), so W83-rb's rows start later than the recorded row's
  (recorded: 1,020 rows from 1940-07, P8 vintages from much earlier).
- **W90-rb** (wide-55 W90 `hoard-cost`, predicted b > 0). Dose exactly as dose-rebuild-1 built
  its publisher dose: H.15 10-year yield (`macro.market_records("H.15 RIFLGFCY10_N.B")`, the
  Board's copy) minus CPI y/y from the RTDS CPI vintages through
  `macro.vintage_records("BLS CUSR0000SA0", raw=doserebuild1.rtds_raw(...))` and `macro.yoy`,
  months 1966-06 .. 2025-08; rows `wide55.gold_rows(gold, 1975-01, 2025-08)`; spec h 1, NW 2,
  controls c1, c12, v12; shifts `wide55.SHIFTS90`.

If any of these opens a P8-origin path, the run stops (audit hook) and the row is reported as not
rebuilt, with the reason.

## Power computation (gate-power-2's method, unchanged)

1. **Capture**: the gate's own fit (`wide28.fit`, which calls `gatepower.dk_fit`) is run once at
   k = 0 and once at each of the gate's own shifts, with `gatepower.dk_fit` wrapped exactly as in
   `gatepower2_capture` (records x, y, period, lags, dose column, t). The surrogate fits of
   `run_gate` are not needed by the adapter and are not run. Network blocked in-process.
2. **True fit** = the k = 0 call (there is no record t to match; the open-dose t is the row's own).
3. **Adapter and shift recovery**: `gatepower2.build(label, true, calls, sign)` unchanged (adapter
   t equal to the captured t within 1e-6; a recovered shift kept only if its adapter t equals the
   gate's own placebo t within 0.01).
4. **Draws**: `panelpower1` via gate-power-2's `design_of` / `stats_b` / `batch_stats` unchanged:
   shared-phase surrogates of the row's own dose grid, real outcome as noise, planted partial R^2
   r on the predicted side, r 0 / 0.5 / 1 / 2 / 4%, 1,000 draws (40 batches of 25), the same
   draws for every r, seed [4417, crc32(label)] with label `W82-rb` etc. Rule (b) (main if at
   least 20 shifts recovered, else rule (a), as gate-power-2) and rule (d) as a second pass.
   Draws go to `<cache>/held-rows-rebuild-1/draws-{b,d}/` (never under `gate-power-2/`).
5. **Report**, per rebuilt row, gate-power-2's columns: N, T, M, N_eff, K/need, power at each r
   (main rule), rule (d) at r 0 / 1 / 4%, share of draws with t past 3.19 at r 1 / 4%, IR at 1%
   (tally-4's yardstick, years from the DK periods), r50, r80, class; plus the rebuilt t and rows,
   and beside it the held recorded row's figures as recorded.
6. **Secondary (only for a rebuilt row whose step 3 recovers fewer than 20 shifts)**: the
   recorded W82 row recovered none (its trend-negative rows sit in sparse spells, so the value
   matching finds too few overlaps), and W82-rb has the same rows design. For such a row a
   labelled secondary `<label>-kf` ("known family") builds the grid from the full open dose (every
   month with a dose value) and takes the gate's own 40 shifts directly; each shift is kept only
   if the adapter t equals the gate's own placebo t within 0.01 (as step 3), and k = 0 must
   equal the captured t within 1e-6. Rule (b) with need max(1, floor(0.05 (K + 1))), same draws
   scheme, seed [4417, crc32(`<label>-kf`)]. Reported beside the main figure, never instead of it.

CPU: at most 3 worker processes at once; one BLAS thread each.

## P8 rule

Every step runs under the audit hook (`uv run python -I research/lib/p8audit.py
research/lib/heldrebuild1.py ...`), with `GRIMSTRADE_P8_REPRODUCE` unset. No P8-origin file is
opened or listed; nothing under `gate-power-2/` is read (the code gate refuses the held rows'
draws there anyway). The recorded rows' comparisons (rows in common etc.) are quoted from the
records (gate-power-cure-1, dose-rebuild-1), not recomputed.

## Open routes (list for every held row)

For each of the 14 held rows: the open copy (file and host), whether it is on disk, whether the
repo's rules let a lane fetch it (robots AND terms; tier rules; licence silence = private), and
otherwise what would cure or rebuild it (exact file and host, a CoS browser item, or an owner hand
item). No fetch from a host that is not already cleared (the Philadelphia Fed RTDS only).

## Not done

No new gate, no re-score, no verdict change, no count change. No aggregate changes (#550 /
#554's figures stand: 65 gate-power-2 rows, median 46.3% at r 1%; 84 kept rows 41.5%). No P8
read. No cure claimed: a rebuilt row never replaces a held row. One note row in `tries.md` at the
end.
