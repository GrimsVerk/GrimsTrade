# stockholm-hunt-1: no free and open stock-level base was found for any small European market after 1925; the best candidates (the Swedish, Finnish, Belgian and Dutch firm-level sets) all need an account, are unreleased, or have unread terms, so nothing can be pooled with the Portuguese files (X1) for a post-1925 stock momentum test now

Data lane `stockholm-hunt-1`, 2026-12-08 (UTC). Branch `stockholm-hunt-1` (from `main` 08e4f545).
A data hunt only, the WIDER follow-up of [lit-small-mkts-1.md](lit-small-mkts-1.md) (#465). No
card, no backtest, no gate, no tries row, no statistic on any data. One structure sample was
fetched (an index file; its sheet names and headers were read, no value). Counts unchanged.

Sources that are not free and open, or where this lane was unsure, go by labels Z1-Z10. Their
details are in the private registry note (`<private_dir>/stockholm-hunt-1.md`, committed by the
lead). Open sources are named. Exchanges are named by country, not by city.

## In plain words

The Swedish exchange has the best historical base of the lot: daily share prices from 1912 and
the official lists 1912-2007 (Z1, Z2). But both sit behind an academic login for Swedish
universities, with a fee and terms that allow only "academical research projects". By the
owner's test (free for anyone, no account) they are closed to us.

The other markets look the same:
- **Finland**: a careful month-end firm database 1912-1981 exists (Z3), with dividends and every
  delisting documented. It is not released; only year-end indices are posted.
- **Belgium**: a firm-level monthly base back to 1832 exists (Z5), with dividends and capital
  changes. There is no public download, and no access terms were found.
- **The Netherlands**: a new firm database from 1796 exists (Z4). Its host blocks scripts with a
  bot check, so its terms could not be read.
- **Spain**: the long series are index level, and the one firm-level set covers only 1930-1936
  (Z6). Their host blocks Claude agents by name.
- **Norway, Denmark, Switzerland and Italy**: only index-level series were found for the
  interwar and post-war decades. The firm-level sets are academic-only (Z7), paid (Z8), start in
  1973 (Z9), or were not found at all.

So no source can be pooled with the Portuguese files (X1) for a post-1925 stock momentum test
today. The Portuguese sketch in `ideas.md` (from x1-structure-1) stays a one-market test.

## Ranked table

Value for a post-1925 small-market stock momentum family (pooled with X1 1926-1973), in
data-value-1's terms. Rank orders data value first, then access. "Exits" = are delistings visible
with a last price or outcome.

| Rank | Source | Market | Post-1925 years | Level | Firms | Freq. | Dividends | Exits | Source test | Robots | Value (data-value-1 terms) |
|---:|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Z3 | Finland | 1926-1981 | stock | 202 stock series, 392 issue rights over 1912-1981 | month-end (bid, ask, trade, volume) | yes, plus capital actions | yes: 136 delisted by 1981, 9 bankruptcies; delisting return not computable in 64 cases | **fails** (not released; "coming later") | allow (author page); repository Tier 1 | Best fit: a new era (no published stock signal), long, exits documented. Would add N_eff to X1 over the same years. Unusable until released openly. |
| 2 | Z2 | Sweden | 1926-2017 | stock | all listed (count not read) | daily | yes (corporate actions) | likely (FinBas links to the later vendor feed) | **fails** (login, fee, academic-only terms) | allow (site); login wall (data host) | The strongest base (daily, 90+ years). Closed to us by account and terms. |
| 3 | Z5 | Belgium | 1926- | stock | all listed since 1832 | monthly | yes (amount, ex-day), share counts, capital operations | take-overs and mergers noted; delisting values not stated | **fails / unsure** (no public download; terms not found) | allow (site) | Interwar years are a new era; a pool candidate if its holders allow non-commercial use. |
| 4 | Z4 | Netherlands | 1926-1940 (one page says to 1980) | stock (fields not stated) | "domestic and foreign companies listed since 1796" | not stated | not stated | not stated | **unsure** (terms unread) | bot check (host refuses scripts: Tier 2) | 15 post-1925 years if it ends in 1940; 55 if it runs to 1980. Worth one terms read. |
| 5 | Z1 | Sweden | 1926-2007 | stock (list scans) | all listed | daily lists | in the lists | in the lists | **fails** (as Z2) | as Z2 | Raw scans: would need transcription even with access. |
| 6 | Z6 | Spain | 1926-1987 index; 1930-1936 firms | index; stock for 6 years | - | monthly | index with dividends | no | **fails** (Tier 1 host, login) | Tier 1 | Six firm-level years cannot carry a 12-1 momentum test. |
| 7 | Z9 | Italy | 1973-2011 | stock | not stated | daily | not stated | name changes, mergers, splits handled | **unsure** (no licence stated) | allow | Post-1973 only: outside the window, overlaps published modern-era tests. |
| 8 | Norges Bank, Historical Monetary Statistics, stock price indices (Klovland) | Norway | 1914-2003 | index (total and five sectors) | - | monthly | no (price indices) | - | **passes** (free download; "copies ... may be made ... if Norges Bank is quoted as the source") | allow, crawl-delay 5 | Index level: adds one series, N_eff about 1 to an index panel. No stock-level value. |
| 9 | Vaihekoski, yearly Finnish indices (`users.utu.fi/moovai/data/`) | Finland | 1912-1981 | index | - | yearly | total-return variant | - | passes (no licence; cite request) | allow | Already known (data-hunt-check-1); Finland is in JST. |
| 10 | Z7, Z8 | Norway 1980-; Denmark 1893-1937 | stock | - | - | - | - | - | **fails** (academic-only; paid) | not fetched | Norway from 1980 is the modern era; the paid Danish set stops in 1937. |
| - | Z10 | newspaper scans (NL, SE, FI) | - | stock tables in print | - | daily | in print | in print | Dutch archive Tier 2; Swedish years after about 1911-1926 only on library terminals | - | A hand-transcription route only; not a data source for us. |

Also checked, nothing usable: Danish annual returns from 1922 (an author database, not posted;
Statistics Denmark index tables); Italian index reconstructions (Siciliano 2001, the CONSOB 2011
volume; no posted firm data); the Italian exchange's listing and delisting tables (page 404
today); a Swiss university's database list (licensed vendors only, no historical Swiss stock
base); the Dutch and Swiss 1900-1925 replication data (pre-1926, and the host served a bot check
to lit-small-mkts-1).

## Per source: host, robots, terms, format

- **Z1, Z2 (Sweden).** Site robots: `User-agent: *` Allow / with search paths disallowed; no AI
  agent named. The dataset link redirects to an institutional login (no robots file there).
  Terms (quoted from the data centre's terms page): use "for academical research projects during
  the term of this Agreement"; "You shall not use the Service or the Data for any other purpose
  whatsoever"; registration and login; "You shall pay for use of the Service and the Data in
  accordance with the fees"; no transfer to third parties; "You may publish, share, and
  distribute research analysis and aggregate statistics derived from the Service and the Data".
  The archive page: "Database available for SSE students and staff, as well as to the Swedish
  Academic Community through SWAMID." Verdict: private (account, fee, academic status).
- **Z3 (Finland).** Author page robots allow (only `/wp-admin/` disallowed). The page lists the
  monthly indices and the "List of quoted assets, 1912-1981" as "coming later"; no licence, only
  "If you use these indices, please cite:". The 2024 article (Vaihekoski, *Journal of Risk and
  Financial Management* 17(3), 90; CC BY; read on mdpi.com, robots allow) describes the firm
  base: hand-extracted from the official quotation lists, month-end bid, ask, trade and volume,
  dividends, nominal values and capital actions; its data statement covers "The indices presented
  in this article" only. The university repository names Claude agents with Disallow / (Tier 1).
- **Z4 (Netherlands).** robots.txt and pages answer with a "request is being verified" bot check:
  no scripted access (Tier 2). The university's own pages (robots allow) give the coverage and no
  access text. A browser read of the terms is the one open step.
- **Z5 (Belgium).** University site robots: `User-agent: *` with an empty Disallow (allow all).
  The research centre's page describes monthly prices, dividends (amount, ex-coupon day), share
  counts and capital operations back to 1832, and take-overs and mergers; no download and no
  access terms. Its repository host is Tier 1 (lit-small-mkts-1).
- **Z6 (Spain).** The deposit host names ClaudeBot, anthropic-ai and Claude-Web with Disallow /
  (Tier 1), and downloads need a login; the university repository with the regional exchange
  papers is also Tier 1. Read from search results only.
- **Norges Bank.** robots: `User-agent: *`, Crawl-delay 5. Disclaimer page (quoted): "copies -
  both electronic and paper-based - may be made of material on this website" if "Norges Bank is
  quoted as the source"; "No changes may be made in the contents of the material". Our use reads
  the file and republishes no data. **Structure sample**: `stockprices.xlsx` (117,056 bytes,
  sha256 `29120cc9...6d0e6`, under `<cache_root>/stockholm-hunt-1/norges-bank/` with a manifest;
  not committed). Sheets: a front sheet and one table, "Stock price indices, monthly (1914 -
  2003)", columns Year, Total, Manufacturing, Shipping, Whaling, Banking, Insurance (base January
  1928 = 100), 1,067 rows. Cite Eitrheim, Gerdrup and Klovland (2004). Index level only.

## Could any source be pooled with X1 (one family, post-1925)?

**Not now.** A pool partner must be stock level, show exits, cover a good part of 1926-1973, and
pass the owner's test. No candidate does all four:

| Candidate | Stock level | Exits | 1926-1973 | Owner's test |
|---|---|---|---|---|
| Z3 Finland | yes | yes | all 48 years | **no** (unreleased) |
| Z2 Sweden | yes | probably | all | **no** (account, fee, academic terms) |
| Z5 Belgium | yes | partly | all | unsure (no terms found) |
| Z4 Netherlands | probably | unknown | 15 years (or 48) | unsure (terms unread) |

What a partner would buy, in data-value-1's terms (planning arithmetic, no data used): the eras
overlap, so pooling adds **width, not years**. X1's 1926-1973 window keeps its MDE80 (book IR
about 0.63 at the mechanism bar for 48 years, lit-small-mkts-1). A second market with a
comparable thin cross-section would at most double N_eff (cross-market residual correlation is
low). That raises the book IR a given per-stock edge buys by up to about 1.4x. Even the best
case leaves the family in "cleaner negatives / could pass barely" at the mechanism bar, and
nowhere near the pick bar. A pooled family is worth carding only if a partner passes the test
and shows exits with outcomes (#437's lesson).

## Follow-ups

- **Needs the owner's hands / CoS browser** (nothing for agents to fetch):
  1. CoS browser agent: read Z4's terms and access page (Tier 2: the host refuses scripts, robots
     not readable). If free for anyone, no account, and our use is allowed: report the coverage
     end year (1940 or 1980) and whether delistings carry outcomes.
  2. Z5: no terms page was found. Only a person can ask the research centre whether non-commercial
     use without republication is allowed. That is a contact, so the owner decides whether to ask.
  3. Z3: watch the author page for the "List of quoted assets" and monthly files (no contact
     needed). A list alone gives exits, not prices.
- **WIDER**: none of the open sources found is stock level; no further open lead is known for
  these markets after 1925.
- **No idea row and no card.** The Portuguese sketch's status line can note "no open pool
  partner found (stockholm-hunt-1)" when the lead next edits it.

## Reproduce

Searches with a web search tool, pages through a web fetcher, robots.txt with curl (generic UA,
no contact address) before the first page of every host; copies in the lead's scratch folder
(`stockholm-hunt-1-robots/`; non-robots answers are kept and renamed `*.NOT-ROBOTS-*`). Nothing
deleted, nothing committed but this record and a next-steps line. One download: the Norges Bank
file above (117 KB). Structure read with openpyxl (sheet names, header text, row counts only).

Counts unchanged: no mechanism, gate or bar change. No try logged.
