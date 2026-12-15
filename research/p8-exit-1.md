# p8-exit-1: P8 retired as a data source

Lane p8-exit-1, 2026-12-08 (data compliance; card `research/cards/p8-exit-1.md`, pushed before
any change). Decided by the agents under the owner's rule of 2026-12-07 ("P8: stop downloads
its terms forbid; use primary sources (Treasury, Fed, BLS, BEA) or an allowed route. Your call
how to treat existing cached P8 inputs; record it."). No new mechanism, no gate, no try row:
counts unchanged. Decision: `docs/DECISIONS.md` 2026-12-08. Rule for future lanes:
`docs/data-sources.md`, "Private dataset P8".

## 1. What the terms allow (read 2026-12-08)

Sources, fetched once each with a generic User-Agent and kept in a scratch folder (nothing
committed): P8's terms page (FAQ, Summarized and Full P8 Services Terms of
Use, the latter with the Additional Terms for the P8 API), P8's API terms page,
and the robots.txt of the three hosts.

| Question | Answer | Clause (quoted) |
|---|---|---|
| Which services do the terms cover? | All of them: P8, its vintage archive, the graph CSVs, the API | "These terms of use apply to all of the 'P8 Services,' which include ... P8, ALP8, ... P8 Graphs, ... the P8 API" (Introduction and Applicability) |
| robots.txt | Allows the CSV paths we used; only graph images, search and widgets are disallowed | p8: `Crawl-delay: 1`, `Disallow: /graph/graph-landing.php`, `/graph/image.php`, P8's graph images, `/searchresults`, a P8 widget page, `/seriesBeta`; p8v: `Crawl-delay: 2`, the same plus `/search`; api: `Crawl-delay: 2`, `Disallow:` (nothing) |
| Scripted CSV downloads (P8's graph CSV, P8's vintage CSV) | Not forbidden as such when polite; the general licence is for personal, non-commercial use | Prohibitions (g): no scripts, bots or scrapers "in any manner that is excessive, disruptive, or adversely impacts the stability ... of the P8 Services". FAQ: "Don't do any data mining, scraping or extraction of P8 data." General License: "download or print a copy of any portion of the P8 Content ... solely for your personal, non-commercial use" |
| Caching / a local data store | **Forbidden** without the Bank's prior written consent, for every series | Prohibitions (p): "Store, cache, or archive any portion of the P8 Services or P8 Content; provide any stored, cached, or archived portion ... to any third party; or incorporate any P8 Content in any database, compilation, archive, cache, or other medium." Property Rights: P8 Content may not be "downloaded, scraped ... nor ... incorporated in any other database or compilation ... without the Bank's prior written permission" except as the terms expressly provide |
| The keyed API | **No way out**: the API terms repeat the cache ban | API Prohibitions (l): "Use the P8 API in connection with storing, caching, or archiving any portion of the P8 Services or P8 Content ..."; (m): no "wholesale downloading" |
| Research use | Allowed as personal use | Intended and Permissible Use: "Conduct research, and support your own policy positions with P8 data on social media or a personal blog"; cite the source "and note that it was accessed via P8" |
| Publishing derived statistics | Graphs and maps may be published under the graph licence; publishing results is not addressed; derivative works of the Services are forbidden | P8 Graphs License (publish, "so long as your use is not excessive and does not attempt to replicate the P8 Services"); Prohibitions (q): no "derivative works of ... the P8 Services" |
| Third-party series (copyright notice) | Beyond personal use only with the owner's permission, which P8 cannot give | "BEFORE USING DATA SERIES OWNED BY THIRD PARTIES FOR ANYTHING OTHER THAN YOUR OWN PERSONAL USE, YOU MUST CONTACT THE DATA OWNER TO OBTAIN PERMISSION." Three labels: "Copyrighted: Pre-approval required", "Copyrighted: Citation required", "Public Domain: Citation requested" |
| AI use | Forbidden | Prohibited Use: P8 Content may not be used "in connection with the development or training of any ... machine learning ... deep learning ..." (relevant to the RL agent plans: no P8 data in any training set) |

Reading: robots.txt was never the problem. The terms are: this project keeps every download in a
cache (by design: write-once, pinned snapshots, reproducible reruns), so every P8 use
here broke (p), whether by CSV or by key, and whatever the series. There is no allowed P8 route
for a caching research project short of the Bank's written consent. US government series are
public domain at their publishers (Federal Reserve Board: "Unless otherwise indicated,
information on Board's website is in the public domain and may be copied and distributed without
permission. Please cite to the Board as the source of the information.",
https://www.federalreserve.gov/disclaimer.htm; BLS, BEA, Census, Treasury likewise): taking the
same numbers from the publisher is free of the P8 contract.

## 2. Inventory (code and cache, 2026-12-08)

**Live runner: no P8 use.** `src/` and `.github/workflows/` name no P8 host. The cash rate
was Yahoo `^IRX` with the Treasury as fallback; eng-runner-1 (PR #395) moves it to the
Treasury's bill-rate CSV with the Board's H.15 release zip as fallback (not P8, not the Data
Download Program); not duplicated here.

**Code that requested P8** (all stopped in this PR, see 3): `scripts/backfill/<P8 backfill>.py` (keyed
API, 21 series plus 7 P8 vintage sets, 2026-11-12; removed), `scripts/backfill/small.py`
(planned P8 graph CSV and P8 vintage URLs, already skipped by host; removed), and the research fetchers
`hhcredit1`, `corpcredit1`, `houseprice1`, `irishdose1`, `wide32`, `wide45`, `wide49_fetch`,
`wide50_fetch`, `wide59_fetch`, `wide60_fetch`, `wide61_fetch`, `long_x_fetch` (also used by
`long_macro_fetch` and `reversal3rd1_fetch`), `parkedgates1`, `usd1`, and `r99_fetch` (merged from
r99-1, #405, after this lane started; guarded at review). Others (`patentgate1`, `wide31`, `wide35`,
`wide58`, `wide22`) read files fetched by hand.

**Cached P8-origin files**: 974 files carry the P8 format signature (CSV header
`observation_date`, or API JSON with `realtime_start`) plus a few older `DATE`-header CSVs and
saved P8 pages, about 76 MB in 25 folders of the cache root. By folder (publisher as named in
P8's series notes; "third party" = a non-US-government owner whose own terms apply):

| Cache folder | Series (count) | Original publisher | Status of the data at its publisher | Read by (records; gates) |
|---|---|---|---|---|
| `<P8>/api/latest`, `<P8>/api/vintages` | H.15 RIFSPFF_N.D, H.15 RIFSPFF_N.M, H.15 RIFLGFCM03_N.B, H.15 RIFLGFCY02_N.B, H.15 RIFLGFCY10_N.B, H.15 RIFLGFCY30_N.B, H.15 RIFLGFCY10_N.B minus RIFLGFCY02_N.B, H.15 RIFLGFCY10_N.B minus RIFLGFCM03_N.B (H.15; the spreads computed by P8), H.4.1 RESPPMA_N.WW (H.4.1), H.6 M2.M (H.6), H.10 JRXWTFB_N.B (H.10), G.17 IP.B50001.S (G.17), NY Fed overnight reverse repo total (P8 copy) (NY Fed), BLS CUSR0000SA0, BLS CES0000000001, BLS LNS14000000 (BLS), EIA RWTC (EIA); **lower-grade corporate minus ten-year Treasury spread (P16 a, P8 copy), top-grade corporate minus ten-year Treasury spread (P16 b, P8 copy) (publisher E), US equity implied-volatility index (P10 a, P8 copy) (publisher F), US consumer sentiment survey index (P18, P8 copy) (publisher G)**; 7 vintage sets (21 series) | Fed Board, NY Fed, BLS, EIA; third party in bold | public domain except the bold ones | `macro.py` (macro-1, info-1, rl-1, wide-27, wide-55 and others), `invest1` (ecy-parts-1, invest-rescore-1), `combo2_longrun` (combo-2), `wide53` (R87, not run: W87 failed) |
| `data-long-3/<P8V>/2025-11-10` | H.15 RIFLGFCY01_N.B-H.15 RIFLGFCY30_N.B, H.15 RIFSGFSM03_N.B, H.15 RIFLGFCY01_N.M-H.15 RIFLGFCY30_N.M, H.15 RIFSGFSM03_N.M (H.15); H.10 daily exchange rates (P8 copies), G.5 monthly German mark rate (P8 copy) (H.10); WPU*, BLS WPU00000000 (BLS); EIA RWTC, spliced monthly WTI spot price (P8 copy); **publisher B bill and discount rates (P8 copies); publisher A interbank, call-money and 10-year yields (MEI IR3TIB01, IRSTCI01, IRLTLT01; P8 copies); publisher B copper price (PCPS PCOPP; P8 copy) and other commodity prices (publisher B)** (91 files) | Fed Board, BLS, EIA; publisher B and publisher A | mixed | `long_x`/`long_x_build` and everything built on them: data-long-3 panels, `pooled2` (pooled-2 asset panel and the rule tests on it), `xs_century_run`, ts-carry family (W76, W78, W79, R76), `assetledger1`, `smoothscreen1_run`, `ticktier1`, `acfrule1`, `dfagrid1`, JST and panel lanes through `long_macro_build` |
| `data-long-4/<P8V>/2025-11-10` | BLS CUUR0000SA0 (BLS); **publisher A CPI (P8 copy), publisher A share prices (MEI SPASTT01; P8 copy)** (22) | BLS; publisher A | mixed | `long_macro_build`: infl-memory-xc-1 (W63), JST gates (W38, W39), wide-36..wide-43 (W62, W64, W65, W68, W69, W71), panel lanes |
| `hh-credit-1/<P8V>`, `hh-credit-1/<P8>` | **BIS household credit to GDP, BIS key Q.<cc>.H.A.M.770.A (P8 copy)** (22 x vintages) | BIS | third party | hh-credit-1 (W53, kill-only pass killed by R53), jst-credit-smooth-1, irish-dose-1, gate-null-5, panel lanes (panel-episodes-1, panel-lomo-2, ...) |
| `corp-credit-1/<P8V>`, `corp-credit-1/<P8>` | **BIS non-financial corporate credit to GDP, BIS key Q.<cc>.N.A.M.770.A (P8 copy)** | BIS | third party | corp-credit-1 (W54, R54), w54-lomo-1, panel lanes, gate-null-5 |
| `house-price-1/<P8V>`, `house-price-1/<P8>` | **BIS real residential property prices, BIS key Q.<cc>.R.628 (P8 copy)** | BIS | third party | house-price-1 (W55), house-value-1 (W56), panel-episodes-1, panel-lomo-2 |
| `irish-dose-1/2026-12-02` | **Eurostat Ireland quarterly nominal GDP, namq_10_gdp Q.CP_MEUR.NSA.B1GQ.IE (P8 copy)** | Eurostat | third party | irish-dose-1 (no gate) |
| `patent-gate-1/<P8>` | **utility patent grants (P14, P8 copy) (publisher C)** (21) | publisher C | third party | patent-gate-1 (W50) |
| `parked-gates-1/<P8>` | Z.1 FL663067003.Q, Z.1 LM893064105.Q (Z.1); H.15 RIFLGFCY10_N.B (H.15); BLS CUSR0000SAF1 (BLS) | Fed Board, BLS | public domain | parked-gates-1: W33 (Z.1), R32 (H.15 RIFLGFCY10_N.B, BLS CUSR0000SAF1; W32 itself reads NOAA); gate-null-2 and gate-null-6 re-scores |
| `r99-1/<P8>` | **publisher B Canada Treasury bill rate (P8 copy)**: the one data file, fetched 2026-12-07/08, after the owner's 2026-12-07 rule; publisher A Canada 3-month Treasury bill rate (MEI IR3TTS01; P8 copy) and Canada Treasury bill rate (P8 copy) are two saved P8 HTML pages, no data | publisher B | third party | r99-1 (`r99.py`; R99 failed, and its verdict holds without the bill: t +0.29) |
| `wide-22/2026-11-25/<P8>` | **US electricity output index (P15 n, P8 copy), US electricity output index, later segment (P15 o, P8 copy) (publisher D)** | publisher D | third party (free at its publisher's site) | wide-22: R36 (W36 kill-only pass killed by R36) |
| `wide-31/<P8>` | BEA real manufacturing and trade inventories (P8 copy) (BEA) | BEA | public domain | wide-31 (W48) |
| `wide-32/<P8V>`, `wide-32/<P8>-ca` | G.19 DTCTLR.M vintages (G.19); **publisher A current account balance (MEI BPBLTT01; P8 copy)** | Fed Board; publisher A | mixed | wide-32 (W51), shift-wave-1/3/4, wide-49, wide-50, gate-null-6 |
| `wide-35/<P8>` | ETA 539 initial claims SA, ETA 539 initial claims NSA (Labor Department) | DOL | public domain | wide-35 (W61) |
| `wide-45/<P8V>`, `<P8>-latest`, `<P8>-lrun` | **publisher A harmonised, registered and other unemployment rates (MEI LRHUTTTT, LMUNRRTT, LRUNTTTT; P8 copies)** (275 files) | publisher A | third party | wide-45 (W73, kill-only pass killed by R73), common-dose-size-1, dk-bspec-1, w73-power-1 |
| `wide-58/<P8>` | BEA A576RC, BEA DPCERC monthly (BEA), PRS85006173 (BLS) | BEA, BLS | public domain | wide-58 (W95, W96) |
| `wide-59/<P8>` | BEA DHSGRC annual, BEA DHUTRC annual, BEA DHUTRC quarterly, BEA DPCERC quarterly, BEA DPCERC annual (BEA), Census NRC starts total SAAR, Census NRC permits total SAAR (Census) | BEA, Census | public domain | wide-59 (W97, W98) |
| `wide-60/<P8>`, `wide-60/<P8V>` | H.8 B1002NCBAM, H.8 B1003NCBAM, H.8 B1020NCBAM, H.8 B1072NCBAM, H.8 B1058NCBAM, H.8 B3094NCBAM (H.8) + vintages | Fed Board | public domain | wide-60 (W99, an unreplicated kill-only pass; W100) |
| `wide-61/<P8>` | BEA A191RC quarterly, BEA A191RX quarterly, BEA A008RC quarterly, BEA A008RX quarterly, BEA A782RC quarterly, BEA government net capital stock annual, BEA private nonresidential net capital stock annual (BEA) | BEA | public domain | wide-61 (W101, W102) |
| not in the shared cache (lane-local) | G.17 IP.B50001.S + vintages, G.19 DTCTLR.M vintages (wide-49); G.17 CAPUTL.B00004.S, G.17 CAPUTL.B50001.S (wide-50) | Fed Board (G.17, G.19) | public domain | wide-49 (W80), wide-50 (W81) |
| saved pages, robots files | P8 HTML pages and robots.txt copies in 9 folders | - | - | none (scouting) |

Allowed under the terms? **No row is**: every one is P8 Content held in a cache (p). The
publisher column decides the way out: public-domain US series can be re-taken from the publisher
with no restriction beyond a citation; the bold third-party series need the publisher's own terms
read first (BIS, publishers A-D, Eurostat all publish these data openly, but each under
its own licence), and the real-time vintages P8 vintage adds have no equivalent at most publishers.

The repo itself holds no P8 data beyond a few format lines in tests (made-up values, or two
H.15 values that are public domain at the Board).

## 3. Code changes in this PR

- `research/lib/p8exit.py`: `refuse(url)` raises for every P8's hosts host. Every old
  fetcher calls it before any request (at the top of P8-only fetch functions; inside the
  shared curl/urllib helper of mixed fetchers, so their Philadelphia Fed or French downloads still
  work). `scripts/backfill/<P8 backfill>.py` is removed, the P8 plans in `small.py` are
  removed (its host skip stays as a second lock), and `local.toml.example` drops `[p8]`.
- `tests/test_p8exit.py`: every old fetcher raises before touching the network (network calls
  stubbed to fail the test); other hosts pass; the set of code files that name a P8 host is
  frozen (a new one fails the test), and each of them that fetches carries the guard.
- `research/lib/fedh15.py` (tested in `tests/test_fedh15.py`): H.15 from the Board's own release
  zip, keyed by the old P8 ids (`H.15 RIFLGFCY10_N.B` -> `RIFLGFCY10_N.B`, `H.15 RIFSPFF_N.D` -> `RIFSPFF_N.D`, `H.15 RIFLGFCY10_N.M` ->
  `RIFLGFCY10_N.M` re-dated to the first of the month, ...), so a lane swaps its loader in one line.

## 4. Reproduction from the primary source

`research/lib/p8exit1_check.py` compares every cached P8 copy of an H.15 series with the
Board's release file `fed-h15/2026-12-08/FRB_h15_xml.zip` (4,291,899 bytes; the only download of
this lane apart from the terms pages and robots files). Days compared: up to each P8 file's
last day.

| P8 copy | Series | H.15 name | First | Last | Both | P8 only | H.15 only | Max diff |
|---|---|---|---|---|---:|---:|---:|---:|
| `<P8>` | H.15 RIFLGFCY10_N.B | RIFLGFCY10_N.B | 1962-01-02 | 2026-11-10 | 16200 | 0 | 0 | 0.0000 |
| `<P8>` | H.15 RIFLGFCY02_N.B | RIFLGFCY02_N.B | 1976-06-01 | 2026-11-10 | 12608 | 0 | 0 | 0.0000 |
| `<P8>` | H.15 RIFLGFCY30_N.B | RIFLGFCY30_N.B | 1977-02-15 | 2026-11-10 | 12430 | 0 | 0 | 0.0000 |
| `<P8>` | H.15 RIFLGFCM03_N.B | RIFLGFCM03_N.B | 1981-09-01 | 2026-11-10 | 11298 | 0 | 0 | 0.0000 |
| `<P8>` | H.15 RIFSPFF_N.D | RIFSPFF_N.D | 1954-07-01 | 2026-11-11 | 26432 | 0 | 0 | 0.0000 |
| `data-long-3` | H.15 RIFLGFCY01_N.B | RIFLGFCY01_N.B | 1962-01-02 | 2025-11-07 | 15949 | 0 | 0 | 0.0000 |
| `data-long-3` | H.15 RIFLGFCY02_N.B | RIFLGFCY02_N.B | 1976-06-01 | 2025-11-07 | 12357 | 0 | 0 | 0.0000 |
| `data-long-3` | H.15 RIFLGFCY05_N.B | RIFLGFCY05_N.B | 1962-01-02 | 2025-11-07 | 15949 | 0 | 0 | 0.0000 |
| `data-long-3` | H.15 RIFLGFCY07_N.B | RIFLGFCY07_N.B | 1969-07-01 | 2025-11-07 | 14079 | 0 | 0 | 0.0000 |
| `data-long-3` | H.15 RIFLGFCY10_N.B | RIFLGFCY10_N.B | 1962-01-02 | 2025-11-07 | 15949 | 0 | 0 | 0.0000 |
| `data-long-3` | H.15 RIFLGFCY20_N.B | RIFLGFCY20_N.B | 1962-01-02 | 2025-11-07 | 14260 | 0 | 0 | 0.0000 |
| `data-long-3` | H.15 RIFLGFCY30_N.B | RIFLGFCY30_N.B | 1977-02-15 | 2025-11-07 | 12179 | 0 | 0 | 0.0000 |
| `data-long-3` | H.15 RIFSGFSM03_N.B | RIFSGFSM03_N.B | 1954-01-04 | 2025-11-07 | 17955 | 0 | 0 | 0.0000 |
| `data-long-3` | H.15 RIFLGFCY01_N.M | RIFLGFCY01_N.M | 1953-04-01 | 2025-10-01 | 871 | 0 | 0 | 0.0000 |
| `data-long-3` | H.15 RIFLGFCY02_N.M | RIFLGFCY02_N.M | 1976-06-01 | 2025-10-01 | 593 | 0 | 0 | 0.0000 |
| `data-long-3` | H.15 RIFLGFCY05_N.M | RIFLGFCY05_N.M | 1953-04-01 | 2025-10-01 | 871 | 0 | 0 | 0.0000 |
| `data-long-3` | H.15 RIFLGFCY07_N.M | RIFLGFCY07_N.M | 1969-07-01 | 2025-10-01 | 676 | 0 | 0 | 0.0000 |
| `data-long-3` | H.15 RIFLGFCY10_N.M | RIFLGFCY10_N.M | 1953-04-01 | 2025-10-01 | 871 | 0 | 0 | 0.0000 |
| `data-long-3` | H.15 RIFLGFCY20_N.M | RIFLGFCY20_N.M | 1953-04-01 | 2025-10-01 | 790 | 0 | 0 | 0.0000 |
| `data-long-3` | H.15 RIFLGFCY30_N.M | RIFLGFCY30_N.M | 1977-02-01 | 2025-10-01 | 585 | 0 | 0 | 0.0000 |
| `data-long-3` | H.15 RIFSGFSM03_N.M | RIFSGFSM03_N.M | 1934-01-01 | 2025-10-01 | 1102 | 0 | 0 | 0.0000 |
| `parked-gates-1` | H.15 RIFLGFCY10_N.B | RIFLGFCY10_N.B | 1962-01-02 | 2026-11-23 | 16208 | 0 | 0 | 0.0000 |

All 22 copies equal the Board's file on every day, with no day missing on either side. So any
computation that reads only these series, truncated at the same last day, gives the same numbers
from H.15. That covers the H.15 inputs of the ts-carry family, combo-2, R32's yield leg and
`macro.py`'s rate series. **No gate was re-run.** With identical inputs and deterministic code a
re-run would only exercise the loader swap; the swaps themselves (truncate H.15 at the P8 file's
last day, then point the loader at `fedh15.load`) are follow-ups. The first gate to re-run when
its other inputs arrive is W33 (Z.1 only, from the Board's Z.1 release zip).

## 5. Decision on the cached inputs (summary; full text in DECISIONS 2026-12-08)

**Kept, not used.** The lane first proposed keeping the files in use until 2026-12-31 and then
deleting them; the lead's call at review replaced that with quarantine plus deletion; then the
owner's rule of 2026-12-08 ("never delete data") cancelled every planned deletion. The decision
now in force:

1. No new use from today: no new record, gate, replication, re-run, tally or lane reads a
   P8-origin file, and no code fetches one (section 3).
2. **Quarantined on disk from merge.** The cached P8-origin files (section 6), and every file
   derived from them, stay where they are and are not deleted. No code path reads them except one
   re-source checker that compares a replacement from the publisher with the cached copy, as
   reproduction proof (`research/lib/p8exit1_check.py` is the first such checker). Gating the
   readers in code is not a small change (about thirty read sites in about thirty modules,
   section 6), so it is a follow-up lane; until it lands the rule holds by instruction: no lane
   runs a module from that list. Holding the copies is still storage in the sense of the terms'
   clause (p); keeping them is the owner's call, and they are not read, fetched or extended.
3. Re-sourcing lanes replace the inputs from the publishers, public-domain primary sources first
   (Board H.15, H.8, Z.1, G.17, G.19, H.10; BEA, Census, BLS, DOL, EIA, Treasury); third-party
   publishers only after reading their own terms. A replaced folder stays on disk, quarantined.
4. **Recorded verdicts stand** as historical records; none is re-scored. The H.15 inputs are
   proven identical (section 4), and the other public-domain series are the publishers' numbers
   passed on by P8. Records that read **third-party** series via P8 are flagged here: W50
   (publisher C), W51 (publisher A current account), W53/R53, W54/R54, W55, W56 and the BIS panel lanes, W63
   and the data-long-4 consumers (publisher A CPI and share prices), W73/R73 and its follow-ups (publisher A),
   R36 (publisher D), r99-1 and the data-long-3 consumers (publisher B, publisher A), and any `macro.py` user of
   lower-grade corporate minus ten-year Treasury spread (P16 a, P8 copy), top-grade corporate minus ten-year Treasury spread (P16 b, P8 copy), US equity implied-volatility index (P10 a, P8 copy) or US consumer sentiment survey index (P18, P8 copy). No current claim rests on one of them: the two kill-only
   passes among them (W53, W73) were already killed by their replications, and no strategy passed.
5. **W99** (wide-60) is dead already: R99 failed (PR #405, merged 2026-12-08). Its verdict rested
   on H.8 copies held from P8 (public domain at the Board, but P8 Content in our
   cache). The lane's proposed "re-source H.8 and re-run W99 before R99" is dropped.
6. A record whose inputs are P8 copies and not yet re-sourced gets an appended dated note
   "inputs are P8 copies quarantined under p8-exit-1 (kept, not used); not re-run".

## 6. Quarantine inventory (kept on disk, not used)

What is quarantined (found by this rule; nothing is deleted):

- In the shared cache root and in any lane-local cache (wide-49, wide-50): folders named `p8*`
  or `p8v*`, plus any CSV whose first line starts `observation_date` (or `DATE,` in an older
  P8 folder) and any JSON holding `"realtime_start"`: the 974 signature files and the saved P8
  pages of section 2's table.
- `r99-1/<P8>/` (publisher B Treasury bill rate (P8 copy) plus the two saved P8 pages; fetched after the owner's
  2026-12-07 rule; R99's verdict holds without it, t +0.29 without the bill). Its siblings
  `boc/`, `nb/`, `boj/` and `french/` are not P8 and are not quarantined.
- Files derived from P8 copies: the data-long-3 and data-long-4 built panels and any other
  output of the readers below.
- Not quarantined: non-P8 files in mixed folders (e.g. `irish-dose-1/2026-12-02/NA001.csv` is
  the CSO's). The manifest lines stay as the record of what is held.

Readers (the follow-up lane gates each read with a `p8exit` check that raises outside the
re-source checker; found by `grep -E '"(p8|p8v)|/<P8>|/<P8V>|_PIN'` over `research/lib`,
fetchers excluded):

- P8 API copies (`<P8>/api/latest`, `<P8>/api/vintages`, `snaps.P8_UST10Y_PIN`): `macro.py`
  (two read sites; imported by about ninety modules, so gating it covers most of them),
  `invest1.py`, `combo2_longrun.py`, `wide33b.py`, `wide51.py`, `wide53.py`.
- P8 vintage panels (`data-long-3/<P8V>`, `data-long-4/<P8V>`) and their derived panels:
  `long_x_build.py` (and everything reading its built panels through `long_x.py`: `pooled2`,
  `xs_century_run`, the ts-carry family, `assetledger1`, `ticktier1`, `acfrule1`, `dfagrid1`),
  `long_macro_build.py` (JST and panel lanes), `smoothscreen1_run.py`, `wide35.py`.
- BIS via P8 (`hh-credit-1`, `corp-credit-1`, `house-price-1`): `hhcredit1.py`,
  `corpcredit1.py`, `houseprice1.py`, `houseval1.py`, `irishdose1.py`, `jstcreditsmooth1.py`,
  `gatenull5.py`, `w54lomo1.py`, `panelepisodes1.py`.
- Lane folders: `parkedgates1.py` (`_read`, also used by `gatenull2_rescore_c.py` and
  `gatenull6_rows.py`), `patentgate1.py`, `wide22.py`, `wide31.py`, `wide32.py`, `wide45.py`,
  `wide49.py`, `wide58.py`, `wide59.py`, `wide60.py`, `wide61.py`, `r99.py` (`r99-1/<P8>`).

## 7. Follow-ups (each its own lane; robots.txt and terms of every host first)

- CODE (first): the quarantine gate above (`p8exit.quarantined(path)` or similar, called at each
  read site; only the re-source checker may pass).
- DEEPER (cheap, Board release files, public domain): swap `long_x` (data-long-3) H.15 series to
  `fedh15` (truncate at 2025-11-07) and the H.10 FX series to the Board's H.10 release file; Z.1
  for W33 (re-run W33: Z.1 only); H.8 for W100; G.17/G.19 for W80/W81 and W51's G.19 DTCTLR.M
  (current values; the vintages need P8-vintage-free sources: Philadelphia Fed RTDSM where it covers
  the series, otherwise the record gets the quarantine note of section 5).
- WIDER (public domain, other agencies): BEA (W48, W95-W98, W101, W102; BEA's API needs a free
  registered UserID, so check its bulk table downloads first), Census (Census NRC starts total SAAR, Census NRC permits total SAAR), Labor
  Department claims (W61), BLS (BLS CUSR0000SAF1 for R32, PPI, CPI; BLS needs the project contact in
  `<private_dir>/contact.toml`, which exists; this record first called it absent because the
  main clone's relative `private_dir` does not resolve from a lane worktree), EIA (oil).
- WIDER (third party, read the publisher's terms first): BIS data portal (W53-W56, panels), publisher A
  data explorer (W51 current account, W63, W73 family, MEI rates and CPI), publisher B (publisher B rates,
  commodity prices), publisher C (W50), publisher D (R36), Eurostat (irish-dose-1). Vintages:
  publisher A's MEI revisions database and BIS vintages, if any, decide whether the real-time gates can
  be rebuilt; otherwise those records get the quarantine note of section 5.
- `macro.py` users: lower-grade corporate minus ten-year Treasury spread (P16 a, P8 copy)/top-grade corporate minus ten-year Treasury spread (P16 b, P8 copy) (publisher E) and US equity implied-volatility index (P10 a, P8 copy) (publisher F) have no free publisher route known
  here; drop them from `macro.py` (own US equity implied-volatility index (P10 a) history file is already cached under `p10/`,
  read under P10's terms as before).
- NOTES (summary lane): append the section-5 note to each record whose P8 inputs are not
  re-sourced.

Downloads of this lane: H.15 release zip 4.3 MB; P8 legal page and API terms page (two
requests), robots.txt of p8, p8v, api and www.federalreserve.gov, the Board's site policy
page. No Yahoo host.
