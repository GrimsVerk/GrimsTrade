# Card tally-11-open: tally-9's equity readings (and J3) re-tallied without W50 and W53-W55, on open-built inputs and draws only

Lane `tally-11-open` (2026-12-09, UTC; meta lane, descriptive; CoS ruling 2026-12-09 13:27 UTC,
after p8-slip-2 (#542) and p8-resource-2 (#541)). **Card written and pushed before any number of
this lane is computed.**

**What this is.** A **post hoc re-reading forced by a data-custody rule, not a new test.** The
CoS ruling of 2026-12-09 08:55 UTC (P8-origin data) allows raw P8-origin files, and designs,
panels and cached draws built from them, to be read only to re-run that same gate. Every equity
reading of tally-7, -8, -9 rests on cached null draws of W50 and W53-W55 (tally-2's joint five,
tally-3 / tally-6's W50 runs, tally-5's A-files, tally-joint-1's quarterly cluster), so tally-9's
recorded readings are provisional. This lane computes the same readings on the gates whose
inputs and null draws are open-built. No strategy, no new gate, **nothing re-scored, no verdict
or count change, no mechanism resurrected, nothing adopted.** Every gate in it is a known result
and the readings are known (tally-9); only the gate set changes, and that change is chosen by
the custody rule, not by the numbers.

Known before the card (records only, no number of this lane): tally-9's record and results
(horizon-matched common r without W41 0.47%, J3 0.58%, equity IR 0.224 eleven / 0.213 with
additions, E-S2 1.52% / 0.474), tally-7 / tally-8 / tally-r114, tally-calendar-adapters (#540,
draft), p8-resource-2 (#541: W56's dose is the Dallas Fed IHPD; W53-W55's as-known vintages and
W50's patent counts stay P8-only), p8-slip-2 (#542, draft: `snaps.p8_guard`; names W56 too,
because its cached draws were made jointly with W53-W55). tally-7's recorded check E: W115 with
W56 +0.201 on 232 cells (bound), with W59 -0.137 (independent).

## Gate set (decided here)

- **Out, "bound" (custody, not evidence):** W50 (patent counts, P14 via P8), W53, W54, W55 (BIS
  series via P8 vintages). Their recorded results (t, pass or fail) stand; their draws and
  designs are not read. Every reading that held them loses them; nothing replaces them.
- **W56: in, with rebuilt draws.** Its dose is open (Dallas Fed IHPD releases, house-value-1's
  cache; returns from the open Ken French library), but **every stored W56 null draw touched P8
  files**: tally-2's joint draws put W56 on a union calendar whose length comes from W53-W55's
  spans, tally-joint-1's J3 cluster fills W56's undefined cells from W53-W55's real doses, and
  tally-1 / panel-dk-size-1 built W56's design through `panelcycle1.load_gates`, which loads
  W53-W55 first. So W56's draws are **rebuilt from the open series** (allowed by the ruling),
  and none of the stored ones is read.
- **W59: in, with rebuilt draws** (same reason: its only stored draws are joint with W53-W56;
  dose = IHPD real disposable income, open).
- **In on their stored draws** (each traced before any number, see below): W38, W39, W57, W41,
  W41n, W115, R106b, R106, R111, R117, W121, W125; tally-5's additions R53, W64, R64;
  tally-joint-1's JST cluster (W38, W39 on J3 draws). If the trace finds any of these built from
  a P8 file, it leaves with the reason in the record (or is rebuilt from open inputs if that is
  possible within the lane).
- tally-calendar-adapters' (#540) per-calendar R117 / W115 draws are **not** used in the main
  readings (tally-9 used the k = 0 adapter; the comparison must change one thing only). Shown as
  a side row if their cache is clean and present.

## Part A: open rebuild of the quarterly pair (W56, W59)

- **Design loader** (new, `tally11open.open_designs`): W56 and W59 exactly as
  `panelcycle1.load_gates` and `paneldksize1.load_gate` build them (IHPD releases via
  `houseval1` / `wide34`, French returns via `hhcredit1.load_rets` and `houseval1.restrict`,
  `hhcredit1.base_rows`, `paneldksize1.build_panel`, `hhcredit1.LAGS` / `SHIFTS`), **without
  calling the W53-W55 loaders**. Checks (before any rate): real t of each design (vectorised DK,
  as tally-2's check 2) equals the recorded t (W56 -2.238, W59 -0.229) to 1e-3 and the gate's own
  fit (`hhcredit1.fit`) to 1e-9; rows equal the record. A failed check stops the lane for that
  gate.
- **J draws (tally-2's construction on the pair):** the two gates' grids stacked on their own
  union calendar, one shared Fourier phase per frequency (zero fill, tally-2's main variant J),
  rank-remapped and demeaned per gate; panel-power-1's PS fitter unchanged, rule (d), grid
  {0, 0.25, 0.5, 0.75, 1, 1.25, 1.5, 2, 3, 4}%. **1,000 draws** (40 batches of 25), tally-2's
  seeds (SEED 3622, phase stream [3622, 1, batch], IAAFT [3622, gi, batch, 1], nested S
  [3622, gi, batch, 2], gi = tally-2's index: W56 3, W59 4). The union calendar is the pair's
  own, so the draws differ from tally-2's. Check: pooled dose correlation of the pair, real
  against the mean of the first 200 draws, within 0.10 (tally-2's check 3).
- **J3 draws (tally-joint-1's construction on the pair):** the quarterly cluster with the pair
  only (filled stack from the pair's own real correlation, union phases [3622, 1, batch], each
  gate's own-span shared-phase surrogate), tally-joint-1's seeds (SEED 3625, gi W56 3, W59 4),
  1,000 draws. These give J3 and the pair's own-run marginals.
- Cache `tally-11-open/` (files prefixed `q2-`); per-draw summaries only; no download.
- At most 3 worker processes, BLAS threads 1 (day mode).

## Part B: trace before any number

A table in the record, one line per gate set read: draw files (cache folder and glob, count),
the sha256 of the sorted list of each file's sha256 (full per-file list in the cache manifest),
and origin: the module that builds the gate's design and the input folders that build opens,
**recorded by running the design loader under an audit hook** that logs every file opened under
the cache root. The same hook **fails on any P8 path** for the whole run (p8-slip-2 is not on
main, so this is the lane's own open-audit hook, with #542's rule: `<P8>` / `<P8V>` folders and
cached files named after W50 or W53-W56), and also on: the tally-2 cache, tally-joint-1's
quarterly-cluster files, panel-dk-size-1 / panel-power-1 / tally-1 / tally-5 files of W53-W56 and
W59, tally-3 / tally-6 W50 files, tally-9's `check-E.json` (it holds pairs with W50 / W53-W55),
and `results/tally-2.json` / `results/tally-joint-1.json` (their curves hold the five).
GRIMSTRADE_P8_REPRODUCE is unset in every run. If #542 lands before the lane ends, its guard is
merged in and the run repeated.

## Part C: the readings (tally-9's code paths, set changed)

- The joint five **F5 becomes the quarterly pair F2** (all-fail of W56 and W59 on the J draws);
  **CAL** (tally-2's calibration) becomes F2 calibrated to the pair's own-span marginals (the J3
  draws: tally-1's own runs of W56 / W59 are not read); **J3** = pair on J3 draws x JST cluster
  (W38, W39, J3 draws) x W57 (S1: W57 bounded with the pair).
- **W50 leaves** every reading (common r bases, E-S2's group, the IR's independent list).
- **Check E recomputed from open doses** for every pair tally-9 used among the kept gates (same
  rules: |rho| >= 0.20 on >= 30 cells binds; tally-9's cross-calendar aggregation and
  sensitivities), plus **W115 against W56 and W59**: the fixed factor min(F5, W115) becomes
  min(F2, W115) if W115 binds with W56 or W59, else W115 enters as an independent factor.
  tally-8's same-calendar bindings are read from its stored check (verified first to hold no
  pair with W50 or W53-W55). Recomputed pairs that tally-9 recorded must match its values (a
  check of the open doses).
- Horizon map: tally-9's stored parameters (R111, W115, W41; built from those gates' own
  designs).
- **IR:** the pair's mixes from its J draws on tally-4's map T4 (rho 1, years = distinct
  quarters / 4 from the design, checked against tally-4's recorded years), as tally-5 did for
  the five; F2 = joint fail of the pair.
- **Readings:** horizon-matched common r without W41 (**headline**), with W41, calibrated, E-S2,
  without R111; J3 main, J3 S1, tally-2's calibrated set; equity IR95 "eleven" (now eight: the
  pair, W38, W39, W57, W41, W41n, plus W115 / R106b / new gates as tally-9), with additions,
  without W41, E-S2; 90% levels in the results file.
- **Monte Carlo error:** 2,000 resamples of the draws of R106, R111, R117, W121, W125 (as
  tally-9) **and the rebuilt pair** (J and J3 draws, resampled by draw), the rest fixed; 5% /
  median / 95% of each headline.
- **Leave one out** (25% line): horizon-matched common r without W41 and both IR headlines.
- **Before / after table** against tally-9's recorded numbers (provisional): reading, tally-9,
  this lane, change. Direction expected: looser. **Any reading that tightens is flagged in the
  verdict line.**
- Bond: not touched (its P8 yields are a separate item).

## Guesses (before any number)

- W56 and W59 reproduce their recorded t on the open loader; the J draws keep the pair's dose
  correlation within 0.10.
- W115 stays bound (with W56, as tally-7's +0.201), so min(F2, W115) stays.
- Horizon-matched common r without W41: 0.47% -> 0.55-0.70%. J3: 0.58% -> 0.70-0.90%. IR eleven
  0.224 -> 0.24-0.28; IR with additions 0.213 -> 0.23-0.26. E-S2 moves least (its F5 group is a
  minimum already). No reading tightens.

## Tests (offline)

`tests/test_tally11open.py`: the audit-hook rule (P8 folder names, P8-named files and the
lane's extra denies refused; the lane's own `q2-` files and other gates' files allowed); the
reading trees with F2 and without W50 (no leaf W50 / W53-W55 anywhere; W115 placed by the
binding flag); the before / after change and tighten flag.

## Record

`research/tally-11-open.md` (plain verdict line, trace table, before / after table, proposed
SUMMARY wording: SUMMARY quotes only this re-tally once it merges), `results/tally-11-open.md` /
`.json` and `results/tally-11-open-check.md`, one `note` row in `tries.md` (eleven cells), **no
gate row, no count change.**

## Amendment (lead, 2026-12-09, after #546 merged; written before any reading of this lane)

tally-calendar-adapters merged to main as #546 while the pair's draws were being made (only the
design checks and the pair's draws existed then; no reading had been computed). By the lead's
instruction, **every gate is now on one yardstick**: the three gates that re-scale their dose on
every comparison calendar use the per-calendar adapter.

- **R117 and W115** use their per-calendar draws from `tally-calendar-adapters/` (1,000 PS draws
  each, the same seeds as before; `tallycaladapt.passes`), not tally-7 / tally-8's k = 0-scaled
  draws. This replaces the card's "not used in the main readings" line above.
- **R114 enters** on its own per-calendar draws (`tally-r114/`, SEED 3628, gate index 24), added
  last to the Frechet order as tally-r114's reading B did, in J3 (one-year outcome). Its check E
  is **recomputed here from open doses** (same calendar against R111, R117, W121, W41; across
  calendars against the kept quarterly and annual gates), because tally-r114's stored
  cross-calendar file holds pairs with W50 / W53-W55; recomputed values must match tally-r114's
  recorded ones (R117 +0.574 on 5,534 cells, R111 -0.313 on 272, W39 +0.377 on 34, R53 -0.285 on
  36).
- The horizon map keeps tally-9's stored parameters (W115's k = 0 design and real dose are the
  same on either adapter).
- Monte Carlo error resamples W115 and R114 as well (their draws are new to the readings).
- Consequence for the before / after table: it now moves three things at once against tally-9's
  recorded numbers (the custody drop, the per-calendar adapter of R117 / W115, R114 in). The
  record shows the custody drop alone where it can (the same set with R117 / W115 on tally-9's
  k = 0 draws and no R114) as a decomposition column, so the custody effect stays visible.
- Trace: the `tally-calendar-adapters/` and `tally-r114/` draw files join the trace table.
