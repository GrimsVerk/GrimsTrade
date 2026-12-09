# gate-power-cure-1: W82 does not reproduce on the open unemployment vintages (quarterly, t +0.515 on 105 rows against +0.425 on 176), so it stays held and the aggregates do not change; gate-power-2's draws and designs of every held row and of seven untouched rows whose runs read P8 copies are now refused by the code gate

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
- **Code gate:** `snaps.p8_origin` now refuses gate-power-2's cached draws and designs of W58,
  W91, W95, W98, W99, W100, W101 and W108 (untouched rows whose capture runs read P8 copies beside the
  row; their recorded power figures stay in the aggregates) and of every row #550 holds (W82
  among them). They are handled like W56's and W74's: only files under `gate-power-2/` are
  refused, and the gates' other caches pass. The list was extended after the lead's rulings.
- **Curable from files already on disk (listed, not cured): none.** W90's open copy is on disk,
  but its known re-run does not reproduce (section 3). W95, which this lane first listed as
  probably mis-held, was found untouched by #550's second review fix, as were W99, W100 and
  W101, so none of them is held any more.

Meta lane `gate-power-cure-1`, 2026-12-09 (UTC). Ruling: CoS "prefer cure to withdrawal". Branch
based on `gate-power-custody-2` (PR #550, not on `main` when this lane started; #550 has since
merged, and `main` is merged here). Card
[`cards/gate-power-cure-1.md`](cards/gate-power-cure-1.md), pushed before any number (2e6b2927).
No new gate, no re-score, **no count change**. Code: `research/lib/gpcure1_fetch.py` (fetch),
`research/lib/gpcure1.py` (loader and reproduction check), output
`research/results/gate-power-cure-1.json`; tests `tests/test_gpcure1.py`, `tests/test_p8guard.py`.
Download: one file, 579,372 bytes, `<cache>/gate-power-cure-1/phil/2026-12-09/` (manifest line
with sha256). The source is open (P6 ruled open 2026-12-08); its files are never committed;
robots.txt allows the path (copy of 2026-12-08, inputs-wide-1: `www.philadelphiafed.org`
disallows `/api/`, error pages and search only); the site's terms, as quoted by money-growth-1:
"The content provided on this website may be used for informational, educational, and research
purposes only", no clause on scripts. Same host and file path as the RTDS files fetched under
`snaps.PHILLY_RTDSM_PIN` (wide-59, wide-61, dose-rebuild-1). The request used a generic User-Agent.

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

## 2. Code gate for gate-power-2's draws (card step 2, widened by the lead's rulings)

In `snaps`, `_P8_BUILT_FILE` / `_P8_BUILT_DIRS` / `_P8_BUILT_GATE` now hold two named lists next
to W56 and W74:

- `GP2_UNTOUCHED_P8_RUN` = W58, W91, W95, W98, W99, W100, W101, W108: rows the audit left
  untouched (their own inputs hold no P8 value), but whose capture runs also read P8 copies. W58
  and W108 read them after the row's fits. W91, W95, W98, W99, W100 and W101 read them before:
  an earlier gate's inputs, W96's or W102's BEA series, or the H.8 as-known vintages of a shown
  cell. Their recorded
  power figures stay in the aggregates; only the cached draws and designs are refused.
- `GP2_HELD` = W48, W51, W73, R73, W82, W83, W90, W96, W97, W102, R99: every row #550 holds
  (W63, W66 and W78 are refused everywhere already as bond gates). The held mark alone is too
  weak (lead's ruling).

A cached file named after one of them is refused under `gate-power-2/` unless the flag names that
gate, and `gatepower2.load` refuses them before it touches the cache. Elsewhere such a file
passes: `tally-5/A-W58.npz`, `tally-5/A-W73.npz`, `panel-power-1/W108-PS-003.npz` and a future
`gate-power-cure-1/` folder are not refused. Tests in `tests/test_p8guard.py`. One of them checks
that every id in `gpcustody_recompute.HELD` is refused in `gate-power-2/`, so the two lists cannot
drift apart.

## 3. Held rows curable from files on disk (card step 3; listed, not cured)

| Row | Open file on disk | What still blocks the cure |
|---|---|---|
| W90 (wide-55) | RTDS CPI vintages `pcpiMvMd.xlsx` (`dose-rebuild-1/phil/2026-12-08`), H.15 | on disk, but dose-rebuild-1's re-run gives t -0.58 against -0.61: it fails the reproduction bar (vintage history differs before 1999) |

W95 was in this table as "probably mis-held" (its own inputs open; the blocked open was W96's
BEA copy, whose audit label collapsed to "P8 folder listing"). #550's second review fix rebuilt
it alone with every P8 open blocked and found it untouched, so it is no longer held.

Not curable from disk (open copy absent): W48, W96, W97, W102 (BEA, hand download); W51 (G.19
as-known vintages; only today's package is on disk); W83 (industrial production vintages; only
today's G.17 package; the RTDS monthly IP vintages are not fetched); W73, R73, W63, W66, W78
(publisher A; the hand export `manual-2026-12-09/oecd-finmark` is not on disk); R99 (publisher B
Canada bill rate before the Bank of Canada series starts); W82 (section 1).

## 4. Before / after (card step 1, last part)

Computed by `uv run python -I research/lib/p8audit.py research/lib/gpcure1.py --aggregates` over
#550's held list as merged here. The head used is **#550 head `9d11198e`** (second review fix:
W95, W99, W100 and W101 untouched; 14 held rows, R36 withdrawn), merged to `main` as `496de522`
and merged here; the result files and held list on `main` give the same figures. No row is cured (`gpcure1.CURED` is empty), so after = before:

| Figure (main rule) | before (#550 head 9d11198e) | after (this lane) |
|---|---:|---:|
| gate-power-2 kept rows | 65 | 65 |
| gate-power-2 median power at r 1% | 46.3% | 46.3% |
| gate-power-2 expected passes at r 1% | 30.7 | 30.7 |
| all kept rows (gate-power-2 and -3) | 84 | 84 |
| all kept rows: median at r 1% | 41.5% | 41.5% |
| all kept rows: expected passes at r 1% | 38.6 | 38.6 |

On #550's earlier heads the same command gave, also unchanged by this lane: `7b425de3` (18 held)
61 / 43.1% / 28.4 and 80 / 40.0% / 36.4; `b798413b` (15 held) 64 / 45.1% / 30.2 and
83 / 40.9% / 38.2. If #550 changes again before it lands, re-run the command; W82 is held on
every reading.

## 5. Lead's rulings (2026-12-09, after the first hand-back)

1. **W82 and W90 stay held.** They do not come back now as rebuilt rows. A rebuilt row (an open
   dose that differs from the recorded one, labelled as such) is a new computation, not a cure.
   The aggregates take only reproduced or untouched rows. A later lane may compute rebuilt
   power rows for W82 (on the quarterly RTDS vintages) and W90 (on the RTDS CPI vintages) as
   separate, labelled figures outside the aggregates.
2. **gate-power-2's draws and designs of every held row are refused by the code gate** (section 2).
3. **W99, W100 and W101's gate-power-2 draws are refused too**, while their recorded power figures
   stay in the aggregates (section 2).

**Custody note (publisher B, W95; #550 records the same question).** The publisher B
gold-holdings files that W95 reads
(`wide-58/`, two series files and one flow file) were fetched **by script on 2026-12-07**. That
was before the CoS ruling of 2026-12-08 11:28 UTC that publisher B data are hand-download only.
The files have **no manifest line** (no sha256 recorded at fetch). They are kept, not deleted
(owner data rule 1). Any cure or re-check of W95 should first settle whether these copies may
stay in use (the CoS's call) and add a manifest entry (sha256 of the files as held).

## Follow-ups

- LATER LANE (optional): rebuilt power rows for W82 and W90 on their open doses, labelled as
  rebuilt and kept out of the aggregates (ruling 1).
- For the CoS: whether W95's script-fetched publisher B copies may stay in use (custody note).
- WIDER: monthly unemployment vintages would need another open source (the RTDS serves quarterly
  vintages only).

## Rows in `tries.md`

One note row (no gate, no count change).
