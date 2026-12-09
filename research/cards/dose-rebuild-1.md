# dose-rebuild-1: W81, W90 and W100 doses rebuilt from their publishers

Design note (data compliance, follows p8-exit-1 #406 and p8-resource-1 #414). Pushed before any
rebuilt dose or gate number is computed. No new mechanism, no new gate, no re-gating: the three
gates' frozen cards and code paths are run once more with publisher inputs in place of the P8
copies, and the result is compared with the published one. **Verdicts are not re-decided**: a
verdict that would change is reported to the lead as a finding; `research/gate-null.md` is not
edited. Each re-run is logged as one `note` row in `research/tries.md` ("dose rebuild re-run, not
a new gate"), eleven cells, no vertical bar.

## What came from P8 in each gate (from the code)

- **W81 `capacity-drop`** (wide-50, `research/lib/wide50.py`): the gating dose is the
  Philadelphia Fed Real-Time Data Set's capacity-utilisation vintages (open; never P8). P8 fed
  only shown cells 9 (today's manufacturing utilisation) and 10 (today's total-industry
  utilisation). wide-50 ran in the cloud: none of its inputs is on this machine.
- **W90 `hoard-cost`** (wide-55, `research/lib/wide55.py`): dose = H.15 RIFLGFCY10_N.B (H.15, already from the
  Board since p8-resource-1, equal on every day) minus CPI y/y from the **P8 vintages** of
  CPI-U SA (`macro.vintage_records`).
- **W100 `noncore-funding`** (wide-60, `research/lib/wide60.py`): dose from **P8's today's H.8
  series** (large time deposits, deposits, borrowings); the reader was switched to the Board's
  H.8 package by p8-resource-1 (equal on every month there). Shown cell 2 (as known) reads P8
  H.8 vintages.

## Publisher inputs (fixed here)

- W81: Philadelphia Fed RTDS `cumMvMd.xlsx` (capacity utilisation, manufacturing, monthly
  vintages), fetched fresh (host already used; robots.txt re-read 2026-12-08: only `/api/`,
  error and search pages disallowed; RTDS ruled free and open, 2026-12-08); cells 9 and 10 from
  the Board's G.17 package (`fed-ddp/g17-2026-12-08`, `p8sub` ids G.17 CAPUTL.B00004.S and G.17 CAPUTL.B50001.S). Ken French's
  factor files: the cloud pin `french/2026-12-07` is not on this machine; the two monthly and
  daily factor zips are fetched fresh (Tuck host already used) and the desktop pin
  `french/2026-11-12` is run beside them (shown).
- W90: Philadelphia Fed RTDS `pcpiMvMd.xlsx` (CPI-U SA, monthly vintages). Vintage labelled V
  becomes one P8-style record set with realtime start the 15th of V (the RTDS's "middle of the
  month" vintage date) and realtime end the day before the next vintage's start; the last
  vintage open-ended. These records go through the unchanged `macro.vintage_records(...,
  raw=...)` (its own back-fill before the first vintage), `macro.vintage_feature(..., macro.yoy)`
  and `wide55.real_yield_parts`' timing (`Step.at(m_end(m))`). No other change.
- W100: `p8sub.load` of the six H.8 ids (Board DDP package `fed-ddp/h8-2026-12-08`), cut at the
  P8 copy's last month (as `p8sub.read_copy`).

New downloads go to `<cache>/dose-rebuild-1/...` through `grimstrade.cache.write_once` (sha256
manifest line each); nothing raw is committed.

## Comparisons (statistics only; no raw rows printed)

Per gate:

1. **Dose match** between the P8-based dose and the publisher-based dose: months in both, months
   on one side only, first and last month of each, Pearson correlation, max abs difference and
   its month, and the same on the gate rows. The P8 copies are read for this only (the single
   re-source checker use allowed by DECISIONS 2026-12-08 (3)). W81: no P8 copy is on this
   machine, so its dose comparison is against the published dry-run statistics of the result
   file (dose rows, mean, SD, acf, share H > 0) and cells 9 and 10's published b, t, rows.
2. **Gate re-run** with the publisher dose, the card's own seeds, shifts and surrogate family
   rule: b, t, n, rank among 41 shifted calendars, rank among 41 gating surrogates, pass flag,
   against the published values. "Verdict unchanged" = the pass flag equals the published one.

Not in scope (follow-ups if needed): W100's as-known cell 2 (P8 H.8 vintages; the Board's
weekly H.8 release archive is the route); W99 (dead, R99 failed: no re-run).
