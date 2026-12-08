# h8-cell-1: W100's as-known cell 2 rebuilt from the Board's weekly H.8 release archive

Lane h8-cell-1, 2026-12-08 (data compliance; card `research/cards/h8-cell-1.md`, pushed 6dbcc104
before any number). Follows dose-rebuild-1 (#448), which moved W100's dose to the Board's H.8
package but left the shown as-known cells on private dataset P8's H.8 vintages. Code
`research/lib/h8cell1.py`, numbers `research/results/h8-cell-1.md`, offline tests
`tests/test_h8cell1.py`. No new mechanism, no new gate, no re-gating: **counts unchanged; W100's
verdict (FAIL) unchanged and not re-decided.** One `note` row in `research/tries.md`.

## 1. Result in short

The Board's own archive of weekly H.8 releases reproduces W100's shown as-known cells without
P8. Cell 2 (noncore share, rows 2019-07 .. 2025-08): **b +5.1275, t +2.02, n 74** against the
published (P8) b +5.1201, t +2.02, n 74. Cell 2c (large time deposits / deposits, rows 2012-07 ..
2025-08): **b +1.2049, t +0.65, n 158** against b +1.1459, t +0.62, n 158. Re-run on the P8
vintages through the same code, both published cells reproduce digit for digit, so the code path
is the frozen one. Both cells keep the other sign from the gate's predicted b < 0, as published.

## 2. Match with the P8 vintages

| Comparison | Pairs or months | Agreement |
|---|---|---|
| Months the decision-date release itself prints (deposits / large time / borrowings) | 1,264 / 1,264 / 592 (vintage, month) pairs | equal at the printed 0.1 billion: 1,264 / 1,263 / 592; largest relative difference 0.0001 |
| Older months (the archive keeps them as last printed; P8 carries them through later revisions) | 30,257 / 30,257 / 17,279 pairs | equal at 0.1 billion: 348 / 457 / 278; largest relative difference 0.049 / 0.042 / 0.19 (borrowings, month 2009-10 in the 2021-12 vintage) |
| Cell 2 as-known dose, cell rows | 74 months both sides, none on one side only | corr 0.999997, max abs diff 0.0033 (2022-05), mean 0.0021 |
| Cell 2c as-known dose, cell rows | 158 months both sides | corr 0.99965, max abs diff 0.0132 (2012-07), mean 0.0042 |

Reading: what each release prints equals what P8 stored for that vintage. The only difference is
by construction: P8's vintages carry every old month through later benchmark revisions, while
an archive vintage holds an old month as last printed (at the latest in the year-ago column about
13 months on). Borrowings were revised most (up to 19% for 2009 months, as wide-60 noted from a
2019 vintage), yet the 120-month gap dose moves by at most 0.003, because the revisions shift
levels across the whole window and largely cancel in ln x(L) minus its window mean.

## 3. Construction (as on the card)

- Source: `https://www.federalreserve.gov/releases/h8/<YYYYMMDD>/` (release list
  `releaseDates.json`, 1,588 releases 1996-06-14 .. 2026-12-04); the **last release dated in each
  month**, 2003-08 .. 2025-09 (266). The 71 releases 2003-08 .. 2009-06 keep their tables in a sub-page,
  `h8.htm`, fetched too. All 266 parsed with all three lines.
- Table "Assets and Liabilities of Commercial Banks in the United States", seasonally adjusted,
  billions; lines Deposits, Large time deposits ("Large time" in the older layout), Borrowings;
  monthly columns only (the year-ago month and the recent months).
- Archive vintage of month V: each observed month's value from the newest sampled release dated
  in or before V that prints it. Fed into `wide60.asknown` and `wide55.cell` unchanged
  (borrowings x 1000 so `noncore_share`'s unit factor applies as written), wide-60's seed,
  controls, NW 2 and French pin.
- Coverage (count only, not regressed): the archive gives a noncore as-known dose from 2012-07
  (158 months), 84 months before the published cell's first row 2019-07 (P8's borrowings
  vintages start 2019-08). Not used: wide-60 says not to redo W100 on other vintages or
  sub-periods, and the cell is shown only.

## 4. Data

`<cache>/h8-cell-1/` (nothing raw committed; never deleted): `releaseDates.json` and 266 release
pages plus 71 `h8.htm` sub-pages, 176 MB, one sha256 line each in `<cache>/h8-cell-1/manifest.jsonl`
(338 lines; also in the cache root's manifest). Format probes fetched by hand before the card
(robots.txt, the H.8 index, five releases, one sub-page, the disclaimer) are kept in
`<cache>/h8-cell-1/probe-2026-12-08/` with `SHA256SUMS` and a `NOTE.txt`. Host checks 2026-12-08:
`www.federalreserve.gov/robots.txt` returns the site's 404 page (no rule), the Board's
`disclaimer.htm` re-read ("information on Board's website is in the public domain and may be
copied and distributed without permission. Please cite to the Board"). One request at a time,
about 4 s apart, generic User-Agent without contact, about 350 requests in 25 minutes. No P8
host, no Yahoo host, no new host. Source: Board of Governors of the Federal Reserve System, H.8
release archive.

## 5. Part 2: the two HTML error pages

`<cache>/philly-rtdsm/2026-11-12/pcpiqvqd.xlsx` and `ruc_qvmd.xlsx` are one and the same
18,366-byte HTML page ("Error - 404", sha256 af4a1f15...), saved under two workbook names by the
2026-11-12 backfill. Kept; a `NOTE.txt` beside them now says what they are. No reader in
`research/lib`, `src` or `tests` opens them; only the downloader `scripts/backfill/small.py`
lists the two names (it asked for names the RTDS does not have). So no real workbook was fetched.
The other two files in that folder (`employmvmd.xlsx`, `routputqvqd.xlsx`) are real workbooks.

## 6. Follow-ups

- CHECK: `scripts/backfill/small.py` still lists `pcpiqvqd.xlsx` and `ruc_qvmd.xlsx`; a later
  backfill would save the same error page again. Fix the names (the RTDS's current file names,
  e.g. `pcpiMvMd.xlsx` as dose-rebuild-1 used) or drop them, and make the downloader refuse a
  non-zip body as `doserebuild1._curl` does.
- None for W100: with this lane no W100 number rests on P8 any more.
