# data-wide-4: no free monthly panel of 20+ countries from 1900 exists; the nearest candidates are private or browser-only, and three small open sets are cached

Lane `data-wide-4`, 2026-12-08 (UTC). Branch `data-wide-4` (from `main` 63bccf92). A data survey
only: no backtest, no gate, no return statistic, no tries row. Nothing bought, no account, nobody
contacted. robots.txt was read before the first request to every host this lane fetched from. Terms
were read before any file was fetched, and quoted below for every source named as open. Fresh
web research on the long multi-country panels track (data-hunt-check-1 left it open). It does not
redo data-wide-1/2/3, data-long-1..4, data-hunt-check-1 or `docs/data-inventory.md`.
Sources that are not free and open (or not yet ruled) are labels Y1-Y6 here. Their details,
the paid options and their browser steps are in the private notes (`<private_dir>/data-wide-4.md`,
which the lead commits).

## In plain words

We wanted monthly prices for many countries going back to about 1900: stocks, bonds, bills,
currencies and commodities. **No free and open monthly panel of 20 or more countries from 1900
exists.** The best near-misses are these:

- a 39-market monthly stock index set from the 1920s (Y3). Its author's links are dead; only an
  archive copy is left, with no licence.
- a large monthly currency and interest-rate collection for 70+ countries up to 1950 (Y2). Its
  site refuses scripts, and its terms appear to limit reuse in databases.
- a 27-30-country monthly interwar set, 1919-1936 (Y4). It sits behind an account, and its host
  blocks AI agents.
- an international organisation's monthly statistics from 1948 (Y1). Its terms allow reuse, but
  not bulk automated download.

What is open is national and small:

- **Swedish monthly stock and bond data**, with stocks from 1870/1901 and bond yields from 1856.
  A person must download it by hand, because its file host blocks every script.
- **Canada's monthly financial-market table from 1934.** The open licence is clean, but its host
  shows scripts a security check.
- **Interwar Japan monthly government bond yields, 1928-1944** (cached).
- **The BIS monthly US-dollar exchange rates for 192 economies** (cached). Only 11 of them start
  before 1950, and before 1971 almost all were fixed pegs.

So most of the open data adds monthly detail inside years the project already holds annually. It
does not add new independent years. The one find that would add many new years is the 39-market
set (Y3), and it awaits a CoS ruling (private until then).

## Finds (checked 2026-12-08, 10:55-11:50 UTC)

Owner's test: free for anyone, no account or special status, and terms that allow our
non-commercial research with no republication of data. "Open by precedent": posted publicly by
the author with no licence text. This is the reading the CoS gave the Goyal-Welch files (OPEN,
2026-12-08 06:00 UTC). **Lead ruling 2026-12-08: accepted as open for Kobe MJ-MED (2) and the
Swedish files (3), matching the Goyal-Welch ruling.**

| # | Source | Verdict | Coverage (verified unless marked) | Terms (quoted) | robots.txt / access | Cached |
|---|---|---|---|---|---|---|
| 1 | **BIS US-dollar exchange rates** (`WS_XRU`, data.bis.org bulk `WS_XRU_csv_flat.zip`) | **open** | Counted from the file: monthly series for 192 economies; start before 1950: 11, before 1960: 150, before 1970: 158; earliest GB 1791-01, ZA 1900-01, PT 1908-10, then AR, BS, FM, PA 1940, CA, PH 1945, HU, US 1949. Daily: 82 economies, 3 before 1950, 21 before 1970. **Pegs**: of 2,569 area-years before 1971-08, only 70 (in 12 economies) have 3+ monthly moves above 1%. | [Legal](https://data.bis.org/help/legal): "The use of the statistics is unrestricted, provided that: if the statistics are reproduced, the BIS must be cited in your publication or product as the source of the statistics" | `User-agent: *` `Allow: /`; only query-parameter paths disallowed; direct file | **yes**, 10.4 MB |
| 2 | **Kobe University CCSS, Modern Japan Macroeconomic Database (MJ-MED)** ([page](https://ccss.kobe-u.ac.jp/en/research/database/index.html)) | **open** (by precedent: no licence text; lead ruling 2026-12-08) | Counted from the file: JGB yields to maturity of individual bonds from Tokyo Stock Exchange prices, monthly, **1928-01..1944-12** (204 months, 11 columns), and principal components 1928-1936. Captions: monthly interwar WPI, cotton-yarn futures spread (Osaka), effective exchange rate (1920-1936), note issue, railway freight. Several series are seasonally adjusted by the authors. | The page has no terms for MJ-MED. Its only "Terms of Use" link belongs to a different database. Footer: "Copyright (c) Center for Computational Social Science, Kobe University. All Rights Reserved." Cite Shibamoto and Shizume (2014) and the database. | no robots.txt (404); direct files | **yes**, 0.5 MB (3 files) |
| 3 | **Waldenström, Swedish stock and bond returns** (author's data page, `sites.google.com/view/danielwaldenstrom/data-programs`) | **open** (by precedent: no licence; lead ruling 2026-12-08); the **owner fetches by hand** | Page: "Stock and bond returns 1901-2022", "Swedish Stock Returns, 1870-2022", "Bond yields 1856-2022" (each with an appendix of underlying data), "Monthly and weekly bond yields and prices 1933-1948", "Monthly bond prices 1933-1948", "Weekly and monthly bond yields 1938-1940". These are chapters of the Riksbank's Historical Monetary and Financial Statistics for Sweden, vol. 2. The main files' frequency is **unverified**. The paper's host blocks Claude agents, so it was not read. A search summary says monthly stocks from 1901 and bonds from 1874. | No licence or terms on the page. | The page host allows it. **The files sit on Dropbox, whose robots.txt for `User-agent: *` has `Disallow: /s/`, `/sh/`, `/scl/`**: no agent may fetch them, the browser agent included. The owner may fetch them by hand. | no: owner's hand list (below) |
| 4 | **Statistics Canada table 10-10-0122-01**, "Financial market statistics, last Wednesday unless otherwise stated, Bank of Canada" (catalogue on open.canada.ca; file `www150.statcan.gc.ca/n1/tbl/csv/10100122-eng.zip`) | **open** (licence) | Catalogue: monthly, "71 series, with data starting from 1934 (not all combinations necessarily have data for all years)". Which series start before 1950 is **unverified**. The table was discontinued in 2023, so it is frozen. Companion tables give monthly exchange rates from 1950-2015. | Catalogue `license_title`: "Open Government Licence - Canada" | open.canada.ca: `User-agent: *`, `Crawl-delay: 20`, data paths allowed. **www150.statcan.gc.ca serves a "Security Check" page (403) for robots.txt and the table page**, so its robots could not be read: no script fetch. | no: browser item (below) |
| 5 | Banco Central do Brasil open data, USD exchange rate (`dadosabertos.bcb.gov.br`, dataset 10813) | open, **low value** | Page: monthly from 1953-01 (annual from 1942); a mil-réis series ends in 1941. Managed or multiple rates until 1990. | "Licença Open Data Commons Open Database License (ODbL)" | `Disallow: /api/` on the catalogue host, `Crawl-Delay: 10` | no (pegged or managed rates) |
| Y1 | An international organisation's monthly statistics (exchange rates, bill and bond yields, share prices; many countries) | open by its data terms, but **no bulk automated download**; browser | 1948/1957- (doc, from the organisation's description; unverified per country) | quoted in the private notes | robots.txt answers 403 (bot wall) | no: private browser item |
| Y2 | A free historical financial statistics collection (exchange rates, interest rates, balance sheets; 70+ countries, about 1500-1950, daily and monthly) | **unsure**: terms appear to restrict reuse in databases (seen only in a third-party quote) | the site's own description, via search snippets; not opened | private notes | the site answers 403 to scripts and to a web fetcher (robots unreadable) | no: private browser item (terms first) |
| Y3 | A 39-market monthly capital-appreciation stock index set from the 1920s (USD and real) | **unsure**: posted by the author with no licence, but the files now answer 404; only a 2015 web-archive copy is left | 39 markets "going back to the 1920s" (author's page); monthly (the paper's abstract); price only, no dividends | none stated | the author's host allows; the archive answered 429 (rate limit), so nothing was fetched | no: private browser item |
| Y4 | An interwar monthly and quarterly macro-financial set, 27-30 countries, 1919-1936 (1,500+ variables), from a journal replication package | **private**: the download needs an account, and the host's robots.txt gives ClaudeBot, Claude-Web and anthropic-ai `Disallow: /` | from the working paper (read) | n/a | robots blocks Claude agents: no agent access | no |
| Y5 | An early-modern (18th-19th century) Japanese economic database | **private**: its terms forbid passing data to third parties and ask users to notify the maintainers after publishing | not opened | private notes | no robots.txt | no |
| Y6 | Historical official interest rates of a European central bank, 1873-1998 | **unsure**: free and cite-only per the project page; the legal notice was not read; frequency unknown | page only | private notes | the repository answers 400 ("Request Rejected") to scripts; robots unreadable | no (low value: official rates) |

**Checked and found nothing usable** (named for the next lane, so nobody retries blindly):

- RBA historical tables: nothing monthly before 1969, and the robots file was unreadable (403).
- Reserve Bank of New Zealand: its robots.txt gives ClaudeBot, Claude-Web and anthropic-ai
  `Disallow: /`, so it gets no agent access.
- Statistics Bureau of Japan historical statistics: the pages have been retired (404).
- Bank of Japan: no prewar monthly series online.
- Hitotsubashi LTES: annual.
- Banco Central de Chile historical tables: annual, or scans.
- Banco de México: the peg makes its 1954 data low value, and the source was not verified.
- RBI India and Ipeadata Brazil: bot walls.
- Banca d'Italia: the historical-statistics page answers 404.
- Danmarks Nationalbank and Statistics Denmark: their tables start in 1985-1996.
- CBS Netherlands: annual long series.
- Bundesbank, De Nederlandsche Bank, Banco de Portugal, Bank of Greece, OeNB and Banque de France
  Webstat: bot walls, 403, or TLS failures from this machine.
- Helsinki monthly indices 1912-1981: the author's page still says "coming later"; only the
  year-end file is posted (data-hunt-check-1).
- Two Reinhart-Rogoff exchange-rate sources:
  - the official and parallel market-rate levels: the link is dead;
  - the Ilzetzki-Reinhart-Rogoff files: open, but they hold only regime and anchor codes, no
    rates.
- USDA NASS monthly farm prices from 1908: Quick Stats robots.txt `Disallow: /`, and the bulk
  folder is behind a web firewall.
- Allen-Unger and Jacks commodity prices: annual.
- League of Nations monthly bulletins: page scans only.
- Several academic panels (interwar weekly FX; 1870-1913 sovereign spreads; four-century
  return-predictability data): no public files found.

## Is there a free monthly panel of 20+ countries from 1900?

No. Every multi-country monthly panel that reaches back before 1950 is one of three things:

- **Paid**: the long-history vendors (generic: a global historical-data vendor and a
  global-returns yearbook; prices "quote only", private notes).
- **Academic-only**: P1, the project's own London 1869-1929 and NYSE 1815-1925 source. Its
- **Not openly released**: Y2, Y3 and Y4, plus data-hunt-check-1's X1-X5.

The closest free and open things are these:

- the IMM-derived country counts already in data-wide-2 (private P1 terms);
- BIS exchange rates: 192 economies, but mostly pegs before 1971;
- Y1 from 1948, if its browser route works without an account.

**For the decision**: Y3 is the one candidate that would add many independent equity years
(about 1921-1965 monthly, about 39 markets, before the project's monthly panel starts in 1966).
The CoS has to rule whether an archive copy of an author's own unlicensed posting is open.
If yes, a person fetches 5 files (private notes).

## Value in data-value-1's terms

These are power arithmetic with data-value-1's own inputs (`results/data-value-1.md`): MDE80 at the
mechanism bar is 0.55 at 62 years, 0.44 at 99 and 0.39 at 125. Width saturates at about 1/rho.
None of this is a statistic of any data.

- **Y3 (class D, equity leg).** It moves the start of a monthly multi-country equity panel from 1966 to
  1921. That gives about 45 more years for the equity block, from about 60 to about 105 years, and
  takes the mechanism-bar MDE80 from about 0.55 to about 0.43.
  - The effective instruments stay about 3-4 at a cross-market correlation of 0.26-0.3. Width
    does not help.
  - The data are price only, with no dividends. Total returns would need the annual JST dividend
    yields for the 16 JST countries, and nothing for the rest.
  - Of the candidates found, it is the only one that changes a data-value-1 row: D1 and D2 gain
    years.
- **Y2 and Y4 (class D, FX and rates legs).** The independent part is the floating periods. In the
  interwar years many currencies floated, but gold-standard years carry almost no FX information.
  - Y4's 18 interwar years fall inside JST's annual years. They add monthly detail and the 1919-1936
    crashes at monthly resolution, not new calendar years.
  - Y2's pre-1914 exchange rates are mostly gold pegs.
- **Swedish monthly data (open, by hand).** One country inside JST's years: 0 new market-years by
  data-wide-2's rule. It adds monthly stock (1870/1901-) and bond (1856-) legs for monthly rules
  before 1926, and WWII monthly bond prices (1933-1948).
- **Canada 1934- and Japan 1928-1944 (open).** These are monthly rate and bond legs inside JST
  years. Japan's monthly JGB yields are the project's first pre-war Japanese monthly bond series.
  Both are useful as short-rate or benchmark legs, not as new years.
- **BIS exchange rates (open, cached).** 158 economies before 1970, but only 70 area-years before
  1971-08 show real monthly movement. Effective information before 1971 is close to nil.
  - Their use is as an open replacement for FX history the project took from now-quarantined
    copies (fred-exit-1): monthly from 1953-1957 for the main European currencies, from 1945 for
    CA, and daily for 21 economies before 1970.
  - South Africa (1900-) and Portugal (1908-) are new monthly currency series before 1950.
- **Y1 (classes D and C).** About 1950-1970 monthly for 20-40 countries: FX (mostly pegged), bill
  and bond yields, share prices. Share prices and yields before 1966 are new monthly market-years
  for about 20 markets (about 300 market-years, from the organisation's description, unverified).
  - It may also re-source some series that data-long-3 took from now-quarantined copies
    (private notes).

## Browser and hand-fetch items

These are added to "Fetch list for the CoS browser agent" in `next-steps.md` (items 15-16). The
private items (Y1-Y3) are in the private notes; they stay private and unfetched until the
CoS rules.

- **15 (browser agent).** Statistics Canada table 10-10-0122-01. The agent reads
  `www150.statcan.gc.ca/robots.txt` first, and stops if it blocks Claude agents. If not, it saves
  `10100122-eng.zip` and the open.canada.ca catalogue record.
- **16 (owner by hand; Dropbox robots blocks all agents, the browser agent included).** Waldenström's six Swedish files:
  - stock and bond returns 1901-2022 (a folder link), with its appendix;
  - bond yields 1856-2022, with its appendix;
  - monthly bond prices 1933-1948;
  - monthly and weekly bond yields and prices 1933-1948.

## Rules followed

- **Requests and files.** At least 2 s between requests to one host; generic User-Agent.
  Fetched: 4 files into `<cache_root>/data-wide-4/2026-12-08/files/` (BIS 10.4 MB, Kobe 0.5 MB),
  with `manifest.jsonl` (url, bytes, sha256). Robots copies are in `.../robots/`, and the pages
  read are in `.../pages/`. Nothing downloaded is committed, and nothing was deleted.
- **Robots copies checked.** The saved copies for Y1's hosts are 403 block pages, not robots
  files, and are treated as unreadable. The copy for ccss.kobe-u.ac.jp is a 404 (no
  file). The copy for Y5's host is a redirect to a 404 page (no file).
  web.archive.org has no robots file (404).
- **Helper agents.** Three read-only helper agents checked robots.txt before reading any page on
  a host. They skipped hosts that block Claude agents: RBNZ, ifn.se and two replication-package
  repositories. They downloaded no data files.
- **Wayback.** One request to the web archive for a readme answered 429 (rate limit). It was not
  retried.
- **CPU and paid sources.** One CPU process at a time, no GPU. Paid options are listed only in the
  private notes: no contact, no account.

## Files

- `research/lib/datawide4_fetch.py`: the fetch list of open sources (BIS `WS_XRU`, Kobe MJ-MED),
  with a manifest and sha256. Reruns skip fetched files:
  `python -I research/lib/datawide4_fetch.py [source ...]`.

## Follow-ups

- **Lead ruling (2026-12-08), applied above:** "open by precedent" (author-posted, no licence) is
  accepted as open for Kobe MJ-MED and the Swedish files, as for Goyal-Welch. The Dropbox-hosted
  Swedish files are fetched by the owner by hand (item 16).
- **Pending a CoS ruling; Y1, Y2 and Y3 stay private until then:**
  - Y3: is an archive copy of an author's unlicensed posting open? If yes, a person fetches the 5
    files, and a lane `y3-audit-1` counts markets, months and gaps (statistics only).
  - Y1: if its browser export works without an account, re-source some quarantined rates from it
    (private notes).
  - Y2: needs its terms page read by a person first.
- **WIDER:** once item 16 is on disk, the Swedish monthly legs plus SNB, Norges Bank and BoE give a
  4-country monthly bond panel before 1914 inside JST years. That is a monthly-detail check of
  the bond insurance tests, not new years.
- **DEEPER (low):** the BIS FX history as the open replacement for the FX that data-long-3 took
  from quarantined copies (1971-, the H.10 currencies). A rebuild lane would check it against the
  held copies by statistics only.
