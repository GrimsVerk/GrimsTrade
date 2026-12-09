# gate-power-cure-1: W82 does not reproduce on the open unemployment vintages (quarterly, t +0.515 on 105 rows against +0.425 on 176), so it stays held and the aggregates do not change; gate-power-2's draws of W58, W74, W82, W91, W98 and W108 are now refused by the code gate

**Verdict, plainly:**
- **W82 is not cured.** The open copy the brief expected on disk was not there: the file
  `philly-rtdsm/2026-11-12/ruc_qvmd.xlsx` is the Philadelphia Fed site's 404 page (noted in its
  folder since dose-rebuild-1). This lane fetched the Real-Time Data Set's unemployment file
  (`rucQvMd.xlsx`, 579,372 bytes; the monthly-vintage name `rucMvMd.xlsx` is not served). Its
  vintages are **quarterly** (245, from 1965Q4), where W82's P8 vintages change on each release
  day. On the open copy W82's t is **+0.5146 on 105 rows**, against the recorded
  **+0.4254266 on 176 rows**: gap **0.089**, far above the 1e-10 bar. So no switch: W82 stays
  held and nothing is drawn.
- **Before / after against #550: no change**, because W82 stays held. The figures are computed
  from the held list of #550's head named in section 4 (`gpcure1.py --aggregates`), not copied.
- **Code gate:** `snaps.p8_origin` now also refuses gate-power-2's cached draws of W58, W91, W98
  and W108 (their runs read P8 copies beside the row), and of W82 (built from the P8 vintages
  themselves). They are handled like W56's and W74's: only files under `gate-power-2/` are
  refused, and the gates' other caches pass.
- **Curable from files already on disk (listed, not cured):** probably W95, whose hold looks
  like an audit labelling slip and needs a check. W90's open copy is on disk, but its known
  re-run does not reproduce (section 3). (W99, W100 and W101 are untouched after #550's review,
  so they are not held and not listed.)

Meta lane `gate-power-cure-1`, 2026-12-09 (UTC). Ruling: CoS "prefer cure to withdrawal". Branch
based on `gate-power-custody-2` (PR #550, not on `main` when this lane started). Card
[`cards/gate-power-cure-1.md`](cards/gate-power-cure-1.md), pushed before any number (2e6b2927).
No new gate, no re-score, **no count change**. Code: `research/lib/gpcure1_fetch.py` (fetch),
`research/lib/gpcure1.py` (loader and reproduction check), output
`research/results/gate-power-cure-1.json`; tests `tests/test_gpcure1.py`, `tests/test_p8guard.py`.
Download: one file, 579,372 bytes, `<cache>/gate-power-cure-1/phil/2026-12-09/` (manifest line
with sha256). The source is open (P6 ruled open 2026-12-08); its files are never committed;
robots.txt allows the path; the request used a generic User-Agent.

## 1. W82 on the open copy (card step 1)

**Loader.** `gpcure1.parse_rtds_q` reads the RTDS sheet: each column `RUCyyQq` becomes one
vintage, dated the 15th of the middle month of its quarter (the RTDS's "middle of the quarter").
Only numeric cells count. `gpcure1.to_vint` turns these into a `wide51.Vint` whose real-time
period runs to the day before the next vintage. W82's dose, rows and fit are then wide-51's own
code unchanged (`asknown_dose(.., gap12)`, `build`, the trend-negative rows, `wide28.fit`). The
file is pinned as `snaps.GPCURE1_RTDS_UR_PIN`.

**Recorded rows.** W82 was re-run once on its P8 path with `GRIMSTRADE_P8_REPRODUCE=W82` (reader
`wide51`). It gives the recorded t exactly (gap 0.0, 176 rows). Only counts and t's were kept.

| | recorded (P8 vintages) | open copy (RTDS, quarterly vintages) |
|---|---:|---:|
| t (NW, predicted b < 0) | +0.4254265723 | +0.5146367370 |
| rows | 176 | 105 |
| gap to the recorded t | 0 (re-run) | **0.0892** (bar 1e-10) |

- Rows in common 105; only in the open run 0; only in the recorded run 71. Of those 71, 18 lie
  before the first open vintage (1965-11-15), where wide-51's rule uses a dose only for placebo
  shifts. The other 53 lie later: at the end of month m+1 the newest observation in a quarterly
  vintage is often older than m-1, and wide-51's as-known rule (`last_obs`) then drops the month.
- On the 105 common rows, 53 doses differ (largest 0.5 point). Quarterly vintages miss the
  revisions published between two mid-quarter dates. t on the common rows is the open run's
  t (+0.515), since every open row is a recorded row.
- **No switch.** `wide51.load` keeps its P8 path behind the reproduction flag; W82 stays held.
  The open copy cannot reproduce W82 at any bar finer than its quarterly dating: monthly
  vintages would be needed, and the RTDS does not serve them for this variable.
- Found on the way and fixed: `wide51.load` built its P8 file names with the public key appended
  after `p8path` had already run, so its reproduction path could not find the copies (labels-3).
  It now maps the full path. A re-run under the flag gives t +0.4254265723 on 176 rows.

## 2. Code gate for five more draw sets (card step 2)

In `snaps`, `_P8_BUILT_FILE` / `_P8_BUILT_DIRS` / `_P8_BUILT_GATE` now hold W58, W82, W91, W98
and W108 next to W56 and W74. A cached file named after one of them is refused under
`gate-power-2/` unless the flag names that gate. Elsewhere it passes: `tally-5/A-W58.npz`,
`panel-power-1/W108-PS-003.npz` and a future `gate-power-cure-1/` folder are not refused.
`gatepower2.load` refuses all five before it touches the cache. Tests: 17 new cases in
`tests/test_p8guard.py`.

The other held rows' gate-power-2 draws and designs (#550's held list) are built from P8 reads
too and are **not** refused by the code gate yet; only the held mark in the records protects
them. A follow-up for the lead, outside this lane's brief.

## 3. Held rows curable from files on disk (card step 3; listed, not cured)

| Row | Open file on disk | What still blocks the cure |
|---|---|---|
| W95 (wide-58) | publisher B gold-holdings files under `wide-58/` (not a P8-origin path by `snaps.p8_origin`), datahub gold, French factors | **probably mis-held.** The audit blocked a file whose name starts with the P8 folder name, so its label became "P8 folder listing". In the code as run, that file is W96's BEA wage copy, opened before any fit. W95's own three inputs are open. A reviewer check is needed. The publisher B files were fetched by script on 2026-12-07, before the "hand download only" ruling for publisher B, and have no manifest line |
| W90 (wide-55) | RTDS CPI vintages `pcpiMvMd.xlsx` (`dose-rebuild-1/phil/2026-12-08`), H.15 | on disk, but dose-rebuild-1's re-run gives t -0.58 against -0.61: it fails the reproduction bar (vintage history differs before 1999) |

Not curable from disk (open copy absent): W48, W96, W97, W102 (BEA, hand download); W51 (G.19
as-known vintages; only today's package is on disk); W83 (industrial production vintages; only
today's G.17 package; the RTDS monthly IP vintages are not fetched); W73, R73, W63, W66, W78
(publisher A; the hand export `manual-2026-12-09/oecd-finmark` is not on disk); R99 (publisher B
Canada bill rate before the Bank of Canada series starts); W82 (section 1).

## 4. Before / after (card step 1, last part)

Computed by `uv run python -I research/lib/gpcure1.py --aggregates` over #550's held list as
merged here: **#550 head `7b425de3`** (2026-12-09 17:39 UTC, 18 held rows, R36 withdrawn).
No row is cured (`gpcure1.CURED` is empty), so after = before:

| Figure (main rule) | before (#550 head 7b425de3) | after (this lane) |
|---|---:|---:|
| gate-power-2 kept rows | 61 | 61 |
| gate-power-2 median power at r 1% | 43.1% | 43.1% |
| gate-power-2 expected passes at r 1% | 28.4 | 28.4 |
| all kept rows (gate-power-2 and -3) | 80 | 80 |
| all kept rows: median at r 1% | 40.0% | 40.0% |
| all kept rows: expected passes at r 1% | 36.4 | 36.4 |

#550's review is moving W99, W100 and W101 from held to untouched (reviewer's figures: 64
gate-power-2 rows, median 45.1%, all rows 83 at 40.9%, 38.2 expected passes, 15 held). That
head was not pushed when this lane finished. W82 is held on both readings, so this lane changes
none of those figures either: re-run the command after #550's final head is merged.

## Follow-ups

- DEEPER: check W95's hold (its own inputs look open; likely untouched, as #550's review found
  for W99, W100 and W101).
- For the lead: whether W82 (and W90) may come back as **rebuilt** rows (an open dose that differs
  from the recorded one, labelled as such) instead of reproduced ones. This lane kept to the 1e-10
  bar and did not do it. Also whether the remaining held rows' gate-power-2 draws should be refused
  by file name too, and whether W99, W100 and W101 (untouched after #550's review, but captured
  by runs that read P8 copies before their fits: the H.8 as-known vintages, W102's BEA series)
  join W58 / W91 / W98 / W108 in the refused set.
- WIDER: monthly unemployment vintages would need another open source (the RTDS serves quarterly
  vintages only).

## Rows in `tries.md`

One note row (no gate, no count change).
