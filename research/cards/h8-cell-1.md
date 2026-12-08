# h8-cell-1: W100's as-known cell 2 rebuilt from the Board's weekly H.8 release archive

Design note (data compliance; follows dose-rebuild-1 #448, p8-exit-1 #406, p8-resource-1 #414).
Pushed before any rebuilt dose, match statistic or cell number is computed. No new mechanism, no
new gate, no re-gating. W100's gate (dose from the Board's H.8 package since dose-rebuild-1)
is untouched; only its **shown, not gating** as-known cells 2 and 2c, which still read private
dataset P8's H.8 vintages, are rebuilt from the Board's own archive of weekly H.8 releases. The
gate verdict (FAIL) is **not re-decided**; `research/gate-null.md` is not edited. The re-run is
logged as one `note` row in `research/tries.md` ("cell rebuild re-run, not a new try"), eleven
cells, no vertical bar.

## What the published cells read (wide-60, `research/lib/wide60.py`)

- Cell 2: `asknown(...)` on P8 vintages of large time deposits, deposits and borrowings (all
  commercial banks, seasonally adjusted, monthly): row m takes the vintage of month m+1 (dated
  its last day), its newest month L (m or m-1) and the gap ln x(L) minus the mean of ln x over
  L-120 .. L-1, x = (large time deposits + borrowings) / (deposits + borrowings). Rows 2019-07 ..
  2025-08 (74; P8's borrowings vintages start 2019-08). 2b: today's dose on the same rows.
- Cell 2c: the same with x = large time deposits / deposits, rows 2012-07 .. 2025-08 (158).

## Source (fixed here)

- The Board's H.8 release archive, `https://www.federalreserve.gov/releases/h8/<YYYYMMDD>/`
  (release list `releases/h8/releaseDates.json`: 1,588 releases 1996-06-14 .. 2026-12-04).
  Board terms: public domain, cite the Board (`disclaimer.htm`, re-read 2026-12-08);
  `www.federalreserve.gov/robots.txt` re-read 2026-12-08: 404 (no rule). Polite: one request at a
  time, at least 3 s apart, a generic User-Agent without contact. Cache
  `<cache>/h8-cell-1/releases/<YYYYMMDD>/` with one sha256 line per file in
  `<cache>/h8-cell-1/manifest.jsonl`; nothing raw committed; files never deleted.
- Sample: the **last release dated in each calendar month**, 2003-08 .. 2025-09 (266 releases).
  Where the release page itself holds no tables (older layout), its `h8.htm` page is fetched too.
- Table: "Assets and Liabilities of Commercial Banks in the United States", **seasonally
  adjusted**, billions of dollars (the first such table in the release); lines "Deposits",
  "Large time deposits" (older layout: "Large time" under Nontransaction) and "Borrowings";
  monthly columns only (column heads "YYYY Mon"; weekly columns ignored). These are the H.8
  package series B1058NCBAM, B1072NCBAM and B3094NCBAM (all SA, all commercial banks) that
  dose-rebuild-1 found equal to P8's today's copies.

## Archive vintage (fixed here)

For a decision date D (the last day of month m+1), the archive vintage holds, for each observed
month j and each line, the value printed in the **newest sampled release dated on or before D
that prints a monthly column for j** (the current release's recent months; older months as last
printed, at the latest in the year-ago column of the release about 13 months later). Every
number used was printed by the Board on or before D. Unlike P8's full-history vintages, months
older than about 13 months are not carried forward through later benchmark revisions; that
difference is what the match statistics below measure.

The archive vintages go into wide-60's **frozen code path unchanged**: `wide60.asknown`,
`wide60.noncore_share` / `wide60.ltd_share`, `wide60.combine`, `wide60.gap_at`, and the cell
through `wide55.cell` with wide-60's `Gate` (seed 5700, NW 2, controls c12, c1, rv, the cached
French pin), as `wide60.main` builds them. Borrowings are fed in USD millions (x 1000) so that
`noncore_share`'s fixed unit factor applies as written. Rows are the published cells' rows:
2019-07 .. 2025-08 for cell 2 and 2012-07 .. 2025-08 for cell 2c (rows outside them are not
regressed; how many earlier rows the archive could cover is reported as a count only).

## Comparisons (statistics only; no raw rows printed)

1. **Input match**, per line: every (vintage month, observed month) pair present in both the P8
   vintages wide-60 read and the archive vintages: pairs, share equal at the printed 0.1
   billion, max abs relative difference and where; split into months the decision-date release
   itself prints and older months.
2. **Dose match** (`doserebuild1.match_stats`): P8-based as-known dose against the archive
   as-known dose, on the cell rows: months in both, months on one side only, correlation, max
   and mean abs difference.
3. **Cell re-run**: b, NW t, n for cells 2 and 2c with the archive dose, and 2b / today's
   comparisons as published, against the published values (cell 2 b +5.1201, t +2.02, n 74;
   2c b +1.1459, t +0.62, n 158). The P8 vintages are read for comparisons 1 and 2 only (the
   re-source checker use allowed by DECISIONS 2026-12-08 (3)).

Reading: none of this changes W100's verdict. If the archive cell's t differs in sign or by more
than 0.5 from the published one, the record says so plainly and the shown cell in the record is
updated to the archive value (P8 no longer used); the gate stays FAIL.

## Part 2 (cache hygiene, no numbers)

`<cache>/philly-rtdsm/2026-11-12/pcpiqvqd.xlsx` and `ruc_qvmd.xlsx` (found by dose-rebuild-1 to
be HTML error pages): kept; a `NOTE.txt` beside them says what they are. The real workbooks are
fetched fresh (Philadelphia Fed host, robots.txt already read) only if some code reads them; if
only the backfill downloader lists the names, that is recorded as a follow-up, no fetch.

Code `research/lib/h8cell1.py`, offline tests `tests/test_h8cell1.py`, record
`research/h8-cell-1.md`, numbers `research/results/h8-cell-1.md`.
