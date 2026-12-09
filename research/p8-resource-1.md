# p8-resource-1: the public-domain US series re-taken from their publishers

Lane p8-resource-1, 2026-12-08 (data compliance; card `research/cards/p8-resource-1.md`,
pushed before any comparison). Follows p8-exit-1 (PR #406: P8 retired because their
terms forbid caching; inventory in `research/p8-exit-1.md` section 2). No new mechanism, no
gate, no try row, nothing re-run or re-scored: **counts unchanged**. No cache file touched: the P8 copies are kept, not used for new work
(owner data rule of 2026-12-08: data is never deleted).

## 1. Result in short

- **67 P8 ids now come from their publishers** through one loader keyed by the old P8 id,
  `research/lib/p8sub.py` (Federal Reserve Board H.15, H.4.1, H.6, H.8, H.10, G.17, G.19, Z.1;
  BLS CPI, PPI, payrolls, productivity; Labor Department claims; Census housing starts and
  permits; EIA WTI). Primary files: `research/p8-resource-1-manifest.csv` (P8 id, publisher,
  primary series, cache path, URL, access date, bytes, sha256).
- **Reproduction check, run once against every cached P8 copy of these series** (section 3,
  `research/lib/p8resource1_check.py`, statistics only): 51 of 71 copies equal the primary file
  on every common date with no date missing on either side. The rest differ only where the
  publisher revised after the P8 copy was taken (PPI's last 2-4 months, M2 and payrolls' last
  months, G.17's whole history, G.19 from 2016), in P8's own rounding of two spreads (3 and 2
  days of about 12,000), or in dates P8 held that the publisher no longer lists (2 newest claims
  weeks; 743 oil days in one P8 vintage).
- **Shared loaders switched** (behaviour-preserving, section 4): `long_x_build.p8v` (data-long-3,
  so `pooled2`, the long_x panels, ts-carry family, `long_macro_build`), data-long-4's US CPI,
  `macro.py`'s market series (H.15 rates and P8's two spreads, H.10 broad dollar, H.4.1, EIA
  oil; also read through `macro.market_records` by usd-1, `breadth_screen`, `multisignal_ic`,
  `wide1_yields`, `idea_yt`), `parkedgates1._read` (W33, R32 and the
  gate-null-2/6 re-scores that call it), `combo2_longrun.ust10y`, `invest1` (CPI, H.15 RIFLGFCY10_N.B), and the
  lane readers of wide-35, wide-58, wide-59, wide-60 (`p8sub.read_copy`). Three gates' inputs are
  **identical** from the new sources: W33 (4,792 values), R32 (3,422), and the pooled-2 bond and
  FX specs (578,188 values) every pooled-2 rule test reads. The one input difference in a shared
  panel: `long_x_build.panel()` differs in 34 of 58,862 values (BLS PPI commodity series,
  months 2025-05 .. 2025-08, revised by BLS after the 2025-11-10 vintage; largest 0.061 in a
  monthly return).
- **Not re-sourced here**: BEA series (robots.txt of apps.bea.gov disallows the data paths; the
  API needs a registered key), P8 vintages (routes in section 5), third-party series via P8
  (section 6, terms only), and four leftovers (BLS LNS14000000, NY Fed overnight reverse repo total (P8 copy), G.5 monthly German mark rate (P8 copy), spliced monthly WTI spot price (P8 copy); section 2).
- Downloads: 99.7 MB (Board packages 58.9 MB, BLS 38.8 MB, DOL/Census/EIA 2.0 MB). No Yahoo host,
  no P8 host.

## 2. Per P8 id: publisher, primary source, terms, status, records affected

Terms (read 2026-12-08, before the first data request to each host):

- **Federal Reserve Board** (www.federalreserve.gov, no robots.txt: 404): "Unless otherwise
  indicated, information on Board's website is in the public domain and may be copied and
  distributed without permission. Please cite to the Board as the source of the information."
  (https://www.federalreserve.gov/disclaimer.htm). Package zips from the Data Download Program
  (`datadownload/Output.aspx?rel=<REL>&filetype=zip`); the DDP is being retired (its package
  header), so a later refresh takes each release page's own data file; the cached snapshots stay.
- **BLS** (download.bls.gov flat files; www.bls.gov robots.txt does not disallow
  `/pub/time.series/`): public domain ("Most of the information on the BLS Web site is in the
  public domain and may be reproduced without permission", credit BLS,
  https://www.bls.gov/opub/copyright-information.htm). Scripts must carry a contact in the
  User-Agent or get 403: the project contact from `<private_dir>/contact.toml` (`blsflat.py`,
  read only in the fetch path, never printed or stored).
- **Labor Department, ETA** (oui.doleta.gov; robots.txt empty): a US government work, no
  copyright (17 U.S.C. 105). www.dol.gov returned 403 to scripts and was not used.
- **Census Bureau** (www.census.gov; robots.txt does not cover `/construction/`): public use,
  cite the Census Bureau (https://www.census.gov/about/policies/citation.html).
- **EIA** (www.eia.gov; robots.txt allows `/dnav/`): "U.S. government publications are in the
  public domain and are not subject to copyright protection. You may use and/or distribute any of
  our data" (https://www.eia.gov/about/copyrights_reuse.php).

Status: **same** = equal on every common date and no date missing; **revised** = equal except
where the publisher revised after the P8 copy; **see note** = other documented difference.

| P8 id | Publisher | Primary URL | Terms | Status | Records affected |
|---|---|---|---|---|---|
| H.15 RIFLGFCY01_N.B, H.15 RIFLGFCY02_N.B, H.15 RIFLGFCY05_N.B, H.15 RIFLGFCY07_N.B, H.15 RIFLGFCY10_N.B, H.15 RIFLGFCY20_N.B, H.15 RIFLGFCY30_N.B, H.15 RIFLGFCM03_N.B, H.15 RIFSGFSM03_N.B, H.15 RIFSPFF_N.D, H.15 RIFSPFF_N.M, H.15 RIFLGFCY01_N.M .. H.15 RIFLGFCY30_N.M, H.15 RIFSGFSM03_N.M | Board, H.15 | https://www.federalreserve.gov/releases/h15/data/FRB_h15_xml.zip | public domain, cite the Board | same (p8-exit-1 and here) | data-long-3 panels, pooled-2, ts-carry W76 W78 W79 R76, combo-2, R32, macro-1 family, ecy-parts-1, invest-rescore-1, wide-35 W61, W87 (R87 not run) |
| H.15 RIFLGFCY10_N.B minus RIFLGFCY02_N.B, H.15 RIFLGFCY10_N.B minus RIFLGFCM03_N.B | Board, H.15 (difference of two yields; P8 computes these spreads) | as above | public domain | see note: P8's value differs on 3 of 12,609 days (H.15 RIFLGFCY10_N.B minus RIFLGFCY02_N.B, max 0.02) and 2 of 11,218 days (H.15 RIFLGFCY10_N.B minus RIFLGFCM03_N.B, max 0.10 on 1999-10-01); the new loader is H.15 RIFLGFCY10_N.B minus H.15 RIFLGFCY02_N.B / H.15 RIFLGFCM03_N.B, rounded to 2 decimals | macro-1 family (curve feature), rl-1 |
| H.4.1 RESPPMA_N.WW | Board, H.4.1 (RESPPMA_N.WW) | DDP package H41 | public domain | same | macro-1 family (as-known feature: vintages, section 5) |
| H.6 M2.M | Board, H.6 (M2.M) | DDP package H6 | public domain | revised (6 months from 2026-01, max relative 1.7e-5) | macro-1 family (vintages, section 5) |
| H.8 B1002NCBAM, H.8 B1003NCBAM, H.8 B1020NCBAM, H.8 B1072NCBAM, H.8 B1058NCBAM, H.8 B3094NCBAM | Board, H.8 (B1002NCBAM, B1003NCBAM, B1020NCBAM, B1072NCBAM, B1058NCBAM, B3094NCBAM) | DDP package H8 | public domain | same | wide-60: W99 (open kill-only pass, R99 failed), W100; reader switched |
| H.10 JRXWTFB_N.B, H.10 RXI_N.B.JA, H.10 RXI$US_N.B.UK, H.10 RXI_N.B.SZ, H.10 RXI_N.B.CA, H.10 RXI$US_N.B.EU, H.10 RXI$US_N.B.AL, H.10 RXI$US_N.B.NZ, H.10 RXI_N.B.SD, H.10 RXI_N.B.NO | Board, H.10 (JRXWTFB_N.B, RXI_N.B.xx, RXI$US_N.B.xx) | DDP package H10 | public domain | same | data-long-3 FX panel, pooled-2 FX, ts-carry family, usd-1 |
| G.17 IP.B50001.S | Board, G.17 (IP.B50001.S) | DDP package G17 | public domain | revised: every month differs (max relative 1.5%, 1986-02), the Board has revised the history since the 2026-11-13 copy | macro-1 family (vintages), wide-49 W80 |
| G.17 CAPUTL.B50001.S, G.17 CAPUTL.B00004.S | Board, G.17 (CAPUTL.B50001.S, CAPUTL.B00004.S) | DDP package G17 | public domain | mapped by series name only: wide-50's copies were lane-local and are not in the shared cache | wide-50 W81 |
| G.19 DTCTLR.M | Board, G.19 (DTCTLR.M) | DDP package G19 | public domain | revised from 2016-01 (110 of 693 months, max relative 0.44%) against the newest vintage wide-32 held | wide-32 W51 (vintages, section 5) |
| Z.1 FL663067003.Q, Z.1 LM893064105.Q | Board, Z.1 (FL663067003.Q, LM893064105.Q) | DDP package Z1 | public domain | same | parked-gates-1 W33, gate-null-2 and gate-null-6 re-scores; reader switched |
| BLS CUSR0000SA0, BLS CUUR0000SA0, BLS CUSR0000SAF1 | BLS (CUSR0000SA0, CUUR0000SA0, CUSR0000SAF1) | https://download.bls.gov/pub/time.series/cu/ | public domain, credit BLS | same | macro-1 family, invest-1, data-long-4 consumers (infl-memory-xc-1 W63 US leg, JST and panel lanes), wide-35, R32 |
| BLS CES0000000001 | BLS (CES0000000001) | .../ce/ce.data.00a.TotalNonfarm.Employment | public domain | revised (2 newest months) | macro-1 family (vintages) |
| BLS WPU00000000, WPU01, WPU012, WPU0121, WPU013, WPU0211, WPU051, WPU0531, WPU0561, WPU10, WPU101, WPU102, WPU1022 | BLS (WPU00000000 and the same ids) | .../wp/ | public domain | revised (2-4 months, 2025-05 .. 2025-08; BLS revises PPI for four months) | data-long-3 commodity panel, pooled-2 monthly commodities |
| PRS85006173 | BLS (same id) | .../pr/pr.data.1.AllData | public domain | same | wide-58 W95, W96; reader switched |
| ETA 539 initial claims SA, ETA 539 initial claims NSA | Labor Department, ETA (national weekly claims) | https://oui.doleta.gov/unemploy/wkclaims/report.asp | US government work | see note: same on 3,123 weeks; the 2 newest P8 weeks (2026-11-14, 2026-11-21) are not yet in the ETA report, both after the held-out start 2025-11-11 | wide-35 W61; reader switched |
| Census NRC starts total SAAR, Census NRC permits total SAAR | Census Bureau, New Residential Construction | https://www.census.gov/construction/nrc/xls/starts_cust.xlsx, permits_cust.xlsx | public use, cite Census | same | wide-59 W98; reader switched |
| EIA RWTC | EIA (RWTC) | https://www.eia.gov/dnav/pet/hist_xls/RWTCd.xls | public domain | same against P8's 2026-11-13 copy (9,543 days); see note for data-long-3's P8 vintage copy: 743 weekdays 1986-2015 that P8's vintage 2025-11-10 vintage held and neither EIA nor P8's own later copy list (read only by `validate_commodities`, not a gate input) | data-long-3 validation |
| BLS LNS14000000 | BLS (LNS14000000) | .../ln/ln.data.1.AllData (394 MB) | public domain | not fetched (size); macro.py reads only its vintages, route in section 5 | macro-1 family |
| NY Fed overnight reverse repo total (P8 copy) | a regional Reserve Bank's market operations data | not looked up | not read | not re-sourced (no current reader found) | none found |
| G.5 monthly German mark rate (P8 copy) | Board G.5 (monthly DEM, discontinued 2001) | not in the H.10 package or the H.10 history pages | public domain | not re-sourced: the Board no longer lists DEM rates; the EUR series before 1999 in `long_x_build.fx_spot_month_end("EUR")` fails once the copy is deleted | data-long-3 EUR carry before 1999, pooled-2 EUR monthly |
| spliced monthly WTI spot price (P8 copy) | compiled by P8 from a private vendor before 1982 | none | not public domain at a US agency | not re-sourced; EIA monthly RWTC covers 1986 on only | data-long-3 WTI monthly |
| BEA real manufacturing and trade inventories (P8 copy), BEA A576RC, BEA DPCERC monthly, BEA DHSGRC annual, BEA DHUTRC annual, BEA DHUTRC quarterly, BEA DPCERC quarterly, BEA DPCERC annual, GDP, BEA A191RX quarterly, BEA A008RC quarterly, BEA A008RX quarterly, BEA A782RC quarterly, BEA government net capital stock annual, BEA private nonresidential net capital stock annual | BEA | apps.bea.gov (robots.txt: `Disallow: /` with exceptions; the NIPA flat files under `/national/` are disallowed); the BEA API needs a registered UserID | public domain | not re-sourced (robots and key) | wide-31 W48 and gate-null-4, wide-58 W95 W96, wide-59 W97, wide-61 W101 W102 |

## 3. Reproduction check (run once against the quarantined copies)

`uv run python research/lib/p8resource1_check.py`: each cached P8 copy against the primary
series from `p8sub.load`, up to the P8 copy's last date. "Primary only": dates the publisher
lists inside the copy's span that the copy lacks. "Differ": dates whose values differ by more
than 1e-9. Max abs / max rel: the largest absolute and relative differences, with their dates.
API copies are `<P8>/api/latest/<id>/2026-11-13.json`; data-long-3/4 are the P8 vintage
2025-11-10; wide-32 is the newest vintage column (2025-11-30) of its last P8 vintage file.

| P8 copy | P8 id | P8 first | P8 last | Both | P8 only | Primary only | Differ | Max abs (date) | Max rel (date) |
|---|---|---|---|---:|---:|---:|---:|---|---|
| `<P8>` | H.15 RIFSPFF_N.D | 1954-07-01 | 2026-11-11 | 26432 | 0 | 0 | 0 | 0 (-) | 0 (-) |
| `<P8>` | H.15 RIFLGFCY10_N.B | 1962-01-02 | 2026-11-10 | 16200 | 0 | 0 | 0 | 0 (-) | 0 (-) |
| `<P8>` | H.15 RIFLGFCY02_N.B | 1976-06-01 | 2026-11-10 | 12608 | 0 | 0 | 0 | 0 (-) | 0 (-) |
| `<P8>` | H.15 RIFLGFCY30_N.B | 1977-02-15 | 2026-11-10 | 12430 | 0 | 0 | 0 | 0 (-) | 0 (-) |
| `<P8>` | H.15 RIFLGFCM03_N.B | 1981-09-01 | 2026-11-10 | 11298 | 0 | 0 | 0 | 0 (-) | 0 (-) |
| `<P8>` | H.15 RIFSPFF_N.M | 1954-07-01 | 2026-10-01 | 868 | 0 | 0 | 0 | 0 (-) | 0 (-) |
| `<P8>` | H.15 RIFLGFCY10_N.B minus RIFLGFCY02_N.B | 1976-06-01 | 2026-11-12 | 12609 | 0 | 0 | 3 | 0.02 (1990-11-21) | 0.027 (1990-11-21) |
| `<P8>` | H.15 RIFLGFCY10_N.B minus RIFLGFCM03_N.B | 1982-01-04 | 2026-11-12 | 11218 | 0 | 0 | 2 | 0.1 (1999-10-01) | 0.098 (1999-10-01) |
| `<P8>` | H.4.1 RESPPMA_N.WW | 2002-12-18 | 2026-11-11 | 1248 | 0 | 0 | 0 | 0 (-) | 0 (-) |
| `<P8>` | H.6 M2.M | 1959-01-01 | 2026-09-01 | 813 | 0 | 0 | 6 | 0.4 (2026-09-01) | 1.71e-05 (2026-09-01) |
| `<P8>` | H.10 JRXWTFB_N.B | 2006-01-02 | 2026-11-06 | 5227 | 0 | 0 | 0 | 0 (-) | 0 (-) |
| `<P8>` | G.17 IP.B50001.S | 1919-01-01 | 2026-09-01 | 1293 | 0 | 0 | 1293 | 1.2842 (1999-07-01) | 0.0148 (1986-02-01) |
| `<P8>` | BLS CUSR0000SA0 | 1947-01-01 | 2026-10-01 | 957 | 0 | 0 | 0 | 0 (-) | 0 (-) |
| `<P8>` | BLS CES0000000001 | 1939-01-01 | 2026-10-01 | 1054 | 0 | 0 | 2 | 78 (2026-10-01) | 0.00049 (2026-10-01) |
| `<P8>` | EIA RWTC | 1986-01-02 | 2026-11-11 | 9543 | 0 | 0 | 0 | 0 (-) | 0 (-) |
| `data-long-3` | H.15 RIFLGFCY01_N.B | 1962-01-02 | 2025-11-07 | 15949 | 0 | 0 | 0 | 0 (-) | 0 (-) |
| `data-long-3` | H.15 RIFLGFCY02_N.B | 1976-06-01 | 2025-11-07 | 12357 | 0 | 0 | 0 | 0 (-) | 0 (-) |
| `data-long-3` | H.15 RIFLGFCY05_N.B | 1962-01-02 | 2025-11-07 | 15949 | 0 | 0 | 0 | 0 (-) | 0 (-) |
| `data-long-3` | H.15 RIFLGFCY07_N.B | 1969-07-01 | 2025-11-07 | 14079 | 0 | 0 | 0 | 0 (-) | 0 (-) |
| `data-long-3` | H.15 RIFLGFCY10_N.B | 1962-01-02 | 2025-11-07 | 15949 | 0 | 0 | 0 | 0 (-) | 0 (-) |
| `data-long-3` | H.15 RIFLGFCY20_N.B | 1962-01-02 | 2025-11-07 | 14260 | 0 | 0 | 0 | 0 (-) | 0 (-) |
| `data-long-3` | H.15 RIFLGFCY30_N.B | 1977-02-15 | 2025-11-07 | 12179 | 0 | 0 | 0 | 0 (-) | 0 (-) |
| `data-long-3` | H.15 RIFSGFSM03_N.B | 1954-01-04 | 2025-11-07 | 17955 | 0 | 0 | 0 | 0 (-) | 0 (-) |
| `data-long-3` | H.15 RIFLGFCY01_N.M | 1953-04-01 | 2025-10-01 | 871 | 0 | 0 | 0 | 0 (-) | 0 (-) |
| `data-long-3` | H.15 RIFLGFCY02_N.M | 1976-06-01 | 2025-10-01 | 593 | 0 | 0 | 0 | 0 (-) | 0 (-) |
| `data-long-3` | H.15 RIFLGFCY05_N.M | 1953-04-01 | 2025-10-01 | 871 | 0 | 0 | 0 | 0 (-) | 0 (-) |
| `data-long-3` | H.15 RIFLGFCY07_N.M | 1969-07-01 | 2025-10-01 | 676 | 0 | 0 | 0 | 0 (-) | 0 (-) |
| `data-long-3` | H.15 RIFLGFCY10_N.M | 1953-04-01 | 2025-10-01 | 871 | 0 | 0 | 0 | 0 (-) | 0 (-) |
| `data-long-3` | H.15 RIFLGFCY20_N.M | 1953-04-01 | 2025-10-01 | 790 | 0 | 0 | 0 | 0 (-) | 0 (-) |
| `data-long-3` | H.15 RIFLGFCY30_N.M | 1977-02-01 | 2025-10-01 | 585 | 0 | 0 | 0 | 0 (-) | 0 (-) |
| `data-long-3` | H.15 RIFSGFSM03_N.M | 1934-01-01 | 2025-10-01 | 1102 | 0 | 0 | 0 | 0 (-) | 0 (-) |
| `data-long-3` | H.10 RXI_N.B.JA | 1971-01-04 | 2025-11-07 | 13750 | 0 | 0 | 0 | 0 (-) | 0 (-) |
| `data-long-3` | H.10 RXI$US_N.B.UK | 1971-01-04 | 2025-11-07 | 13756 | 0 | 0 | 0 | 0 (-) | 0 (-) |
| `data-long-3` | H.10 RXI_N.B.SZ | 1971-01-04 | 2025-11-07 | 13756 | 0 | 0 | 0 | 0 (-) | 0 (-) |
| `data-long-3` | H.10 RXI_N.B.CA | 1971-01-04 | 2025-11-07 | 13762 | 0 | 0 | 0 | 0 (-) | 0 (-) |
| `data-long-3` | H.10 RXI$US_N.B.EU | 1999-01-04 | 2025-11-07 | 6735 | 0 | 0 | 0 | 0 (-) | 0 (-) |
| `data-long-3` | H.10 RXI$US_N.B.AL | 1971-01-04 | 2025-11-07 | 13749 | 0 | 0 | 0 | 0 (-) | 0 (-) |
| `data-long-3` | H.10 RXI$US_N.B.NZ | 1971-01-04 | 2025-11-07 | 13740 | 0 | 0 | 0 | 0 (-) | 0 (-) |
| `data-long-3` | H.10 RXI_N.B.SD | 1971-01-04 | 2025-11-07 | 13755 | 0 | 0 | 0 | 0 (-) | 0 (-) |
| `data-long-3` | H.10 RXI_N.B.NO | 1971-01-04 | 2025-11-07 | 13755 | 0 | 0 | 0 | 0 (-) | 0 (-) |
| `data-long-3` | BLS WPU00000000 | 1913-01-01 | 2025-08-01 | 1352 | 0 | 0 | 4 | 0.333 (2025-08-01) | 0.00127 (2025-08-01) |
| `data-long-3` | WPU01 | 1913-01-01 | 2025-08-01 | 1352 | 0 | 0 | 4 | 2.156 (2025-08-01) | 0.00903 (2025-08-01) |
| `data-long-3` | WPU012 | 1926-01-01 | 2025-08-01 | 1196 | 0 | 0 | 2 | 0.48 (2025-08-01) | 0.00324 (2025-08-01) |
| `data-long-3` | WPU0121 | 1947-01-01 | 2025-08-01 | 944 | 0 | 0 | 0 | 0 (-) | 0 (-) |
| `data-long-3` | WPU013 | 1939-03-01 | 2025-08-01 | 985 | 0 | 0 | 0 | 0 (-) | 0 (-) |
| `data-long-3` | WPU0211 | 1947-01-01 | 2025-08-01 | 944 | 0 | 0 | 4 | 1.924 (2025-08-01) | 0.0052 (2025-08-01) |
| `data-long-3` | WPU051 | 1926-01-01 | 2025-08-01 | 1196 | 0 | 0 | 3 | 17.172 (2025-07-01) | 0.0601 (2025-07-01) |
| `data-long-3` | WPU0531 | 1967-01-01 | 2025-08-01 | 704 | 0 | 0 | 4 | 2.99 (2025-07-01) | 0.034 (2025-07-01) |
| `data-long-3` | WPU0561 | 1947-01-01 | 2025-08-01 | 944 | 0 | 0 | 4 | 3.402 (2025-08-01) | 0.0184 (2025-08-01) |
| `data-long-3` | WPU10 | 1926-01-01 | 2025-08-01 | 1196 | 0 | 0 | 4 | 1.166 (2025-08-01) | 0.00349 (2025-08-01) |
| `data-long-3` | WPU101 | 1926-01-01 | 2025-08-01 | 1196 | 0 | 0 | 3 | 1.989 (2025-08-01) | 0.00616 (2025-08-01) |
| `data-long-3` | WPU102 | 1926-01-01 | 2025-08-01 | 1196 | 0 | 0 | 4 | 5.037 (2025-07-01) | 0.0125 (2025-07-01) |
| `data-long-3` | WPU1022 | 1947-01-01 | 2025-08-01 | 944 | 0 | 0 | 2 | 7.186 (2025-07-01) | 0.0198 (2025-07-01) |
| `data-long-3` | EIA RWTC | 1986-01-02 | 2025-11-03 | 9287 | 743 | 0 | 0 | 0 (-) | 0 (-) |
| `data-long-4` | BLS CUUR0000SA0 | 1913-01-01 | 2025-09-01 | 1353 | 0 | 0 | 0 | 0 (-) | 0 (-) |
| `parked-gates-1` | Z.1 FL663067003.Q | 1945-10-01 | 2026-04-01 | 305 | 0 | 0 | 0 | 0 (-) | 0 (-) |
| `parked-gates-1` | Z.1 LM893064105.Q | 1945-10-01 | 2026-04-01 | 305 | 0 | 0 | 0 | 0 (-) | 0 (-) |
| `parked-gates-1` | H.15 RIFLGFCY10_N.B | 1962-01-02 | 2026-11-23 | 16208 | 0 | 0 | 0 | 0 (-) | 0 (-) |
| `parked-gates-1` | BLS CUSR0000SAF1 | 1947-01-01 | 2026-10-01 | 957 | 0 | 0 | 0 | 0 (-) | 0 (-) |
| `wide-58` | PRS85006173 | 1947-01-01 | 2026-07-01 | 319 | 0 | 0 | 0 | 0 (-) | 0 (-) |
| `wide-60` | H.8 B1002NCBAM | 1947-01-01 | 2026-10-01 | 958 | 0 | 0 | 0 | 0 (-) | 0 (-) |
| `wide-60` | H.8 B1003NCBAM | 1947-01-01 | 2026-10-01 | 958 | 0 | 0 | 0 | 0 (-) | 0 (-) |
| `wide-60` | H.8 B1020NCBAM | 1947-01-01 | 2026-10-01 | 958 | 0 | 0 | 0 | 0 (-) | 0 (-) |
| `wide-60` | H.8 B1072NCBAM | 1973-01-01 | 2026-10-01 | 646 | 0 | 0 | 0 | 0 (-) | 0 (-) |
| `wide-60` | H.8 B1058NCBAM | 1973-01-01 | 2026-10-01 | 646 | 0 | 0 | 0 | 0 (-) | 0 (-) |
| `wide-60` | H.8 B3094NCBAM | 1973-01-01 | 2026-10-01 | 646 | 0 | 0 | 0 | 0 (-) | 0 (-) |
| `wide-35` | ETA 539 initial claims SA | 1967-01-07 | 2026-11-21 | 3123 | 2 | 0 | 0 | 0 (-) | 0 (-) |
| `wide-35` | ETA 539 initial claims NSA | 1967-01-07 | 2026-11-21 | 3123 | 2 | 0 | 0 | 0 (-) | 0 (-) |
| `wide-59` | Census NRC starts total SAAR | 1959-01-01 | 2026-10-01 | 814 | 0 | 0 | 0 | 0 (-) | 0 (-) |
| `wide-59` | Census NRC permits total SAAR | 1960-01-01 | 2026-10-01 | 802 | 0 | 0 | 0 | 0 (-) | 0 (-) |
| `wide-32` | G.19 DTCTLR.M | 1968-01-01 | 2025-09-01 | 693 | 0 | 0 | 110 | 5806.66 (2025-09-01) | 0.00444 (2025-09-01) |

Reading the differences:

- **Revisions after the P8 copy** (the primary file is newer): PPI 2025-05 .. 2025-08 (BLS
  revises PPI four months after first release; the 2025-11-10 vintage held first prints), M2 from
  2026-01 (H.6), BLS CES0000000001 2026-09 and 2026-10 (the two newest months, as CES revises), G.17 IP.B50001.S (all
  months: a G.17 revision after 2026-11-13; largest 1.5% relative), G.19 DTCTLR.M from 2016-01 (G.19
  revisions after 2025-11-30). Not errors of either side; a re-run from the primary files uses
  today's values for these months.
- **P8's own computation**: H.15 RIFLGFCY10_N.B minus RIFLGFCY02_N.B and H.15 RIFLGFCY10_N.B minus RIFLGFCM03_N.B are P8's spreads. On 3 and 2 days P8's value
  is not H.15 RIFLGFCY10_N.B minus H.15 RIFLGFCY02_N.B / H.15 RIFLGFCM03_N.B of the same day's H.15 values (largest 0.10, 1999-10-01).
- **Dates P8 held that the publisher does not list**: ETA 539 initial claims SA/ETA 539 initial claims NSA's 2 newest weeks (the ETA
  report lags the news release); EIA RWTC's 743 extra days in the 2025-11-10 P8 vintage
  (also absent from P8's own 2026-11-13 copy; only 23 of them repeat the previous day's value,
  so not simple carry-forward; origin unknown).
- Units and dating, handled in `p8sub.SOURCES`: H.8 package in millions (P8 billions; the
  scaled value is rounded to 9 decimals, after which every month is equal), monthly and quarterly
  periods re-dated from period end to the first day as P8 dates them, H.15 monthly averages
  likewise.

## 4. Shared loaders switched; three gates' inputs

Readers not switched (lane-specific, listed for their own follow-up): `wide33b` (H.15 RIFLGFCY10_N.B via the
latest P8 API copy), `wide53` (H.15 RIFLGFCY10_N.B pin; R87 was never run), and the vintage readers of
section 5 (`macro.vintage_records`, `wide51`, `variancenull1`, `shiftwave1`, `wide49`, `wide60`'s
P8 vintage cells, `gatenull6_rows`' G.19 DTCTLR.M vintages).

Each switched reader takes the primary series cut at the last observation the P8 copy held
(`p8sub.COPY_LAST`, `p8sub.COPY_FILES`), so a series the publisher has since extended gains no
later point and a revision-free series gives exactly the old input. Third-party series and the
leftovers in section 2 still read the retired file (kept, not used for new work), with a clear
message ("retired P8 copy missing and not re-sourced") if it is ever absent.

`uv run python research/lib/p8resource1_inputs.py` builds each loader's output from the primary
sources and again from the P8 copies (by emptying the cut tables for the run) and compares every
value (leaves = values and keys compared):

| Loader output | Leaves | Unequal | Max abs diff |
|---|---:|---:|---:|
| W33 inputs (Z.1 receivables, market value, dose, known 3/6 m) | 4792 | 0 | 0 |
| R32 inputs (H.15 RIFLGFCY10_N.B month-end, BLS CUSR0000SAF1) | 3422 | 0 | 0 |
| pooled-2 `load_bonds()` | 161940 | 0 | 0 |
| pooled-2 `load_fx_daily()` | 416248 | 0 | 0 |
| `long_x_build.p8v('EIA RWTC')` | 20058 | 1486 | inf |
| `long_x_build.p8v('BLS WPU00000000')` | 2704 | 4 | 0.333 |
| `long_x_build.p8v('WPU01')` | 2704 | 4 | 2.16 |
| `long_x_build.p8v('WPU012')` | 2392 | 2 | 0.48 |
| `long_x_build.p8v('WPU0211')` | 1888 | 4 | 1.92 |
| `long_x_build.p8v('WPU051')` | 2392 | 3 | 17.2 |
| `long_x_build.p8v('WPU0531')` | 1408 | 4 | 2.99 |
| `long_x_build.p8v('WPU0561')` | 1888 | 4 | 3.4 |
| `long_x_build.p8v('WPU10')` | 2392 | 4 | 1.17 |
| `long_x_build.p8v('WPU101')` | 2392 | 3 | 1.99 |
| `long_x_build.p8v('WPU102')` | 2392 | 4 | 5.04 |
| `long_x_build.p8v('WPU1022')` | 1888 | 2 | 7.19 |
| `long_x_build.p8v`, the other 27 ids | - | 0 | 0 |
| `long_x_build.panel()` | 58862 | 34 | 0.0612 |
| data-long-4 `p8v4('BLS CUUR0000SA0')` | 2706 | 0 | 0 |
| `read_copy` wide-60/<P8>/2026-12-07/H.8 B1002NCBAM.csv (parsed) | 1916 | 0 | 0 |
| `read_copy` wide-60/<P8>/2026-12-07/H.8 B1003NCBAM.csv (parsed) | 1916 | 0 | 0 |
| `read_copy` wide-60/<P8>/2026-12-07/H.8 B1020NCBAM.csv (parsed) | 1916 | 0 | 0 |
| `read_copy` wide-60/<P8>/2026-12-07/H.8 B1072NCBAM.csv (parsed) | 1292 | 0 | 0 |
| `read_copy` wide-60/<P8>/2026-12-07/H.8 B1058NCBAM.csv (parsed) | 1292 | 0 | 0 |
| `read_copy` wide-60/<P8>/2026-12-07/H.8 B3094NCBAM.csv (parsed) | 1292 | 0 | 0 |
| `read_copy` wide-35/<P8>/2026-12-02/ETA 539 initial claims SA.csv (parsed) | 6250 | 4 | inf |
| `read_copy` wide-35/<P8>/2026-12-02/ETA 539 initial claims NSA.csv (parsed) | 6250 | 4 | inf |
| `read_copy` wide-59/<P8>/2026-12-07/Census NRC starts total SAAR.csv (parsed) | 1628 | 0 | 0 |
| `read_copy` wide-59/<P8>/2026-12-07/Census NRC permits total SAAR.csv (parsed) | 1604 | 0 | 0 |
| `read_copy` wide-58/<P8>/<P8>-PRS85006173.csv (parsed) | 638 | 0 | 0 |
| `macro.market_records`, every id in COPY_LAST p8-api | 965104 | 5 | 0.1 |
| `combo2_longrun.ust10y()` | 1558 | 0 | 0 |

- **W33** (margin-susceptibles, Z.1 only), **R32** (H.15 RIFLGFCY10_N.B month-end and BLS CUSR0000SAF1 as R32 parses
  them) and **pooled-2** (`load_bonds`, `load_fx_daily`: the US bond and G10 FX specs every
  pooled-2 rule test reads, the ts-carry family W76/W78/W79/R76 among them) are identical.
  Re-running them from the primary files would reproduce their recorded numbers; none was re-run.
- `long_x_build.p8v`: 27 of 39 ids identical; 11 PPI ids differ in the revised months
  above; EIA RWTC lacks the 743 P8-vintage-only days ("inf" = the lists differ in length).
  `long_x_build.panel()` (the monthly panel `pooled2` and data-long-3 records read): 34 of 58,862
  values differ, all PPI commodity returns in 2025-05 .. 2025-08 (largest 0.061, coal WPU051).
  A re-run of a record using the PPI commodity series would differ in those months only.
- `macro.market_records` (12 ids): only P8's own spread values differ (H.15 RIFLGFCY10_N.B minus RIFLGFCY02_N.B 3 days, H.15 RIFLGFCY10_N.B minus RIFLGFCM03_N.B
  2 days; the H.15 RIFLGFCY10_N.B minus RIFLGFCM03_N.B loader starts on P8's first day, 1982-01-04, though H.15 has both yields
  from 1981-09-01). wide-35's ETA 539 initial claims SA/ETA 539 initial claims NSA: the 2 newest weeks
  (after the held-out start, outside every gate window). The H.8, Census and BLS productivity
  copies of wide-58/59/60 are identical.

## 5. P8 vintage uses

The P8 ids above give today's values. The as-known (real-time) cells read P8 vintages, which
no P8-free loader here reproduces yet. Primary vintage archives exist for each:

| Use | Records | Primary vintage route | Status |
|---|---|---|---|
| `macro.py` `vintage_records`: BLS CES0000000001, H.6 M2.M, BLS CUSR0000SA0, BLS LNS14000000, G.17 IP.B50001.S, H.4.1 RESPPMA_N.WW (`<P8>/api/vintages`) | macro-1, info-1, rl-1, wide-27, wide-55 and the other macro.py users | the Philadelphia Fed Real-Time Data Set (open, ruled 2026-12-08; files never committed; monthly vintages of payrolls, M2, CPI, unemployment, industrial production; vintage dates mid-month, coarser than P8's vintage release days); H.4.1 RESPPMA_N.WW: the Board's weekly H.4.1 release archive (rarely revised) | not rebuilt: follow-up |
| wide-60 H.8 vintages (`wide-60/<P8V>`) | W99 as-known cell, W100 | the Board's weekly H.8 release archive (`releases/h8/<date>/`) | not rebuilt: follow-up |
| wide-32 G.19 DTCTLR.M vintages (`wide-32/<P8V>`) | W51, shift-wave-1/3/4, wide-49, wide-50, gate-null-6 | the Board's G.19 release archive (`releases/g19/<date>/`) | not rebuilt: follow-up |
| wide-49 G.17 IP.B50001.S vintages (lane-local) | W80 | the Philadelphia Fed Real-Time Data Set, or the Board's G.17 release archive | not rebuilt: follow-up |
| US consumer sentiment survey index (P18, P8 copy) vintages | macro.py users | third-party publisher | not this lane |

Appended note, for the summary lane and each record above: these as-known (P8 vintages) cells rest on
P8 copies that are kept, not used for new work. **They are "not reproducible from primary
sources: vintages retired" until a follow-up rebuilds them from the archives named.** Their
today's-value cells reproduce from the primary files as in section 3 (with the revisions noted
there). The data-long-3 and data-long-4 "<P8V>" folders are single vintages read as today's
values; they are covered by the switch in section 4.

## 6. Third-party series that came via P8 (not re-sourced here; terms only, no downloads)

Read-only survey of each publisher's own terms page, robots.txt first (2026-12-08, generic
User-Agent). Under the owner data rules (2026-12-08) data that is not confirmed free and open is
not named in public text: publishers whose terms could not be read, or whose terms restrict
storage or reuse, appear below by the P8 ids and records only ("publisher A" ..), with their
status. Their names and the terms pages read are in the lane's report to the lead, for the CoS's
private registry.

| Publisher | Series via P8 (records) | Governing page | Terms status |
|---|---|---|---|
| BIS | credit to GDP (W53/R53, W54/R54, panels, gate-null-5), real house prices (W55, W56) | https://data.bis.org/help/legal | "The use of the statistics is unrestricted, provided that ... the BIS must be cited"; no storage clause: free and open with citation; take from the BIS data portal's bulk files (query-string paths are robots-disallowed) |
| Eurostat | Irish GDP (irish-dose-1) | https://ec.europa.eu/eurostat/help/copyright-notice | "Reuse of statistical data ... for commercial or non-commercial purposes is authorised provided the source is acknowledged": free and open with citation (bulk download; the SDMX REST path is robots-disallowed) |
| publisher A | interest rates, CPI, share prices, unemployment, current account (data-long-3/4, W51, W63, W73/R73 family, r99-1) | not readable by script (403) | unverified |
| publisher B | international interest rates, commodity prices (data-long-3, r99-1) | not found (404) | unverified |
| publisher C | patent counts (W50) | not found (404); its statistics database path is robots-disallowed | unverified, script route blocked |
| publisher D | historical macro series (R36) | not found (redirect to 404) | unverified |
| publisher E | lower-grade corporate minus ten-year Treasury spread (P16 a, P8 copy), top-grade corporate minus ten-year Treasury spread (P16 b, P8 copy) (`macro.py` spread feature, macro-1 family) | robots.txt 403 | unverified; no free route known |
| publisher F | US equity implied-volatility index (P10 a, P8 copy) (`macro.py`) | read | personal, non-commercial use, one copy; storing in a retrieval system forbidden without consent: **not free and open**. The same terms govern a direct download of this index already in the cache (see the report to the lead) |
| publisher G | US consumer sentiment survey index (P18, P8 copy) (`macro.py` inputs) | host not reachable from the script | unverified; the run rules already say its survey data may not be republished |

## 7. Cache folders: kept, not used

Nothing is deleted (owner data rule, 2026-12-08). Folders whose every series is now served from
its publisher and whose readers are switched (no code path reads them any more):

- `parked-gates-1/<P8>/2026-11-25` (4 files: W33, R32, gate-null-2/6)
- `wide-60/<P8>/2026-12-07` (6 files: W99, W100 today's values)
- `wide-35/<P8>/2026-12-02` (ETA 539 initial claims SA, ETA 539 initial claims NSA: W61; the 2 newest weeks are only in the P8 copy)
- `<P8>/api/latest/` subfolders H.15 RIFSPFF_N.D, H.15 RIFLGFCY10_N.B, H.15 RIFLGFCY02_N.B, H.15 RIFLGFCY30_N.B, H.15 RIFLGFCM03_N.B, H.15 RIFSPFF_N.M, H.15 RIFLGFCY10_N.B minus RIFLGFCY02_N.B, H.15 RIFLGFCY10_N.B minus RIFLGFCM03_N.B,
  H.10 JRXWTFB_N.B, BLS CUSR0000SA0, EIA RWTC, H.4.1 RESPPMA_N.WW (readers switched), and H.6 M2.M, G.17 IP.B50001.S, BLS CES0000000001 (no current
  reader: macro.py reads their vintages, not these)

Folders still read by existing code for inputs not re-sourced (kept, not used for new work):

- `data-long-3/<P8V>/2025-11-10`: 38 of 86 files re-sourced; still read: the third-party rates
  and commodity series, G.5 monthly German mark rate (P8 copy) (EUR before 1999) and spliced monthly WTI spot price (P8 copy) (the ts-carry short rates and
  foreign bonds, `long_x_build.short_rate`, and the data-long-3 / pooled-2 rows built on them).
- `data-long-4/<P8V>/2025-11-10`: BLS CUUR0000SA0 re-sourced; still read: the third-party CPI and share
  prices (W63, JST gates W38/W39, wide-36..43, panel lanes).
- `wide-58/<P8>`, `wide-59/<P8>` (PRS85006173, Census NRC starts total SAAR, Census NRC permits total SAAR re-sourced; BEA files still read:
  W95-W97), `wide-61/<P8>`, `wide-31/<P8>` (BEA: W101, W102, W48, gate-null-4).
- `<P8>/api/vintages`, `wide-60/<P8V>`, `wide-32/<P8V>`, wide-49's lane-local vintages: the
  as-known cells of section 5.
- `<P8>/api/latest/` top-grade corporate minus ten-year Treasury spread (P16 b, P8 copy), lower-grade corporate minus ten-year Treasury spread (P16 a, P8 copy), US equity implied-volatility index (P10 a, P8 copy), US consumer sentiment survey index (P18, P8 copy), BLS LNS14000000, NY Fed overnight reverse repo total (P8 copy), and every third-party
  folder (hh-credit-1, corp-credit-1, house-price-1, irish-dose-1, patent-gate-1, r99-1, wide-22,
  wide-32/<P8>-ca, wide-45).

## 8. Follow-ups

- DEEPER: vintages from primary archives (section 5): W100 from the H.8 release archive (W99 is
  dead: no re-run), the W51 family from the G.19 archive, macro.py's vintages (the Philadelphia
  Fed Real-Time Data Set, or the Board's and BLS's release archives; needs a card: vintage dates
  shift, so a re-run is a new try).
- WIDER: BEA series. The CoS browser agent downloads the NIPA tables by hand (robots.txt
  disallows scripts on the data paths; next-steps fetch list item 12).
- WIDER: third-party re-source where the terms are free and open (BIS, Eurostat), each with its
  own reproduction check; publishers A-D, E and G once their terms are read by hand.
- Publisher F: its terms forbid storing; the lead decides the existing direct-download cache of
  that index and `macro.py`'s US equity implied-volatility index (P10 a) feature (details in the report to the lead).
- `long_x_build`: EUR before 1999 without G.5 monthly German mark rate (P8 copy) (drop the pre-1999 EUR months or find a
  permitted DEM source), WTI monthly before 1986 without spliced monthly WTI spot price (P8 copy).
- Refresh path: the DDP is being retired; a future refresh of `fedboard` should read each
  release's own data file.

Owner's hands: none needed. BEA goes to the CoS browser fetch list (`next-steps.md`, item 12).
A free BEA API UserID registered by the owner would allow scripted BEA fetches instead; not
requested.
