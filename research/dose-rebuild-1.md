# dose-rebuild-1: W81, W90 and W100 doses rebuilt from their publishers

Lane dose-rebuild-1, 2026-12-08 (data compliance; card `research/cards/dose-rebuild-1.md`,
pushed 35697d90 before any number). Follows p8-exit-1 (#406) and p8-resource-1 (#414): private
dataset P8 is retired, its copies are kept, not used. Code `research/lib/doserebuild1.py`, numbers
`research/results/dose-rebuild-1.md`, offline tests `tests/test_doserebuild1.py`. No new
mechanism, no new gate, no re-gating: **counts unchanged; no verdict changes.** Three `note` rows
in `research/tries.md` (re-runs, not new tries).

## 1. Result in short

| Gate | What came from P8 | Publisher rebuild | Dose match (gate rows) | Gate re-run (publisher dose) | Verdict |
|---|---|---|---|---|---|
| W100 `noncore-funding` | today's H.8 series (dose) | Board H.8 package (`p8sub`, DDP 2026-12-08) | identical: 409 of 409 months, corr 1, max abs diff 0; all 512 dose months identical | b -1.480, t -1.44, n 409, ranks 16 (shifted) and 5 (IAAFT, gating): equal to the published run | FAIL, unchanged |
| W90 `hoard-cost` | CPI-U SA vintages (as-known inflation) | Philadelphia Fed RTDS CPI vintages (`pcpiMvMd.xlsx`) through the same `macro` vintage code | 608 of 608 months; corr 0.99968, max abs diff 0.53 pp (1978-06), mean abs 0.033 pp; 249 months differ, 166 of 300 rows 1975-1999 by more than 0.05 pp, 1 of 308 rows from 2000 | b -0.00043, t -0.58 (published -0.00045, -0.61); ranks 6 shifted (6) and 31 phase, gating (34) | FAIL, unchanged |
| W81 `capacity-drop` | **not the dose**: only shown cells 9 and 10 (today's utilisation) | gating dose re-fetched from the Philadelphia Fed RTDS (its source all along); cells 9 and 10 from the Board's G.17 package | no P8 copy on this machine (wide-50 ran in the cloud); the rebuilt dose equals the published dose statistics exactly (801 gap rows, 646 dose months 1970-12 .. 2024-09, mean 1.137, SD 1.370, acf1 0.958) | b_H +1.686, t +1.00, n 543, ranks 28 and 27: equal to the published run; cells 9 (+0.083, t +0.06) and 10 (+0.333, t +0.22) equal too | FAIL, unchanged |

## 2. Per gate

**W100.** The three input series (large time deposits B1072NCBAM, deposits B1058NCBAM, borrowings
B3094NCBAM, all commercial banks, monthly) from the Board's H.8 package equal the P8 copies on
all 646 months (1973-01 .. 2026-10), so the gap dose is identical on all 512 months (1983-01 ..
2025-08) and the gate re-run reproduces the published numbers digit for digit (b -1.47985, NW t
-1.44, n 409, shifted rank 16, IAAFT rank 5, phase rank 8). Shown cell 2 (as known) still rests
on P8 H.8 vintages: not rebuilt here (route: the Board's weekly H.8 release archive). Not gating.

**W90.** The 10-year yield part was already the Board's H.15 file (p8-resource-1, equal on every
day). The inflation part now comes from the RTDS CPI file: 337 monthly vintages 1998-11 ..
2026-11, each with history from 1948-01; 336 of them end at the month before the vintage month
(one ends two months before). Each vintage is read as dated the 15th of its month (the RTDS's
"middle of the month"), so at every month end the decision sees the vintage of that month, as
with the P8 vintages. Months before the first RTDS vintage (1998-11) take the first vintage's
history through `macro.vintage_records`' own back-fill, unchanged. Where the doses differ:
almost only before 1999, where both sources back-fill from their own first vintage and the
seasonal factors of those two vintages differ (largest 0.53 pp in 1978-06); from 2000 on one
row of 308 differs by more than 0.05 pp. The publisher dose also starts earlier (1966-06 against
1972-01), which only lengthens the earliest shifted calendars. The gate is unchanged in every
gating cell: t -0.58 against -0.61, shifted rank 6 of 41 (most positive = 1), phase rank 31
against 34 (gating), IAAFT 29 against 28 (shown). Still the wrong sign.

**W81.** The gating dose never came from P8: it is the RTDS capacity-utilisation vintages
(`cumMvMd.xlsx`, open). Only shown cells 9 and 10 read P8 (today's manufacturing and
total-industry utilisation). wide-50's inputs were lane-local in the cloud, so no P8 copy is on
this machine and a dose-to-dose comparison with the P8 copies cannot be made; instead the RTDS
file was re-fetched (568 vintages 1979-08 .. 2026-11, as published), the cells were rebuilt from
G.17 (CAPUTL.B00004.S, CAPUTL.B50001.S) and the whole gate re-run. Every published number
reproduces at the published precision, with Ken French's factors fetched fresh on 2026-12-08 and
with the desktop pin of 2026-11-12 alike (Mkt-RF cut at 2025-10 as wide-50 read it).

## 3. Data

New downloads (2026-12-08, `<cache>/dose-rebuild-1/`, manifest lines with sha256; nothing raw
committed): Philadelphia Fed RTDS `cumMvMd.xlsx` (1.49 MB) and `pcpiMvMd.xlsx` (0.83 MB); Ken
French's monthly and daily three-factor zips (0.19 MB). 2.5 MB in all. No new host: both hosts
were used before; robots.txt re-read first (Philadelphia Fed: only `/api/`, error and search
pages disallowed; Tuck: only unrelated folders). RTDS ruled free and open (CoS 2026-12-08); its
files are never committed; cite the Federal Reserve Bank of Philadelphia. Board data: public
domain, cite the Board. No P8 host, no Yahoo host.

Found on the way: the desktop's `philly-rtdsm/2026-11-12/pcpiqvqd.xlsx` and `ruc_qvmd.xlsx` are
HTML pages (18,366 bytes, the RTDS's page for a wrong file name), not workbooks: error pages
saved as xlsx (kept, not used; no reader in `research/lib` or `src` names them).

## 4. Follow-ups

- DEEPER: W100's shown as-known cell 2 from the Board's weekly H.8 release archive (P8 H.8
  vintages there); not gating.
- CHECK: the two HTML error pages under `philly-rtdsm/2026-11-12/`; no current reader, so only a
  re-fetch under the RTDS's current file names if a lane needs them.
