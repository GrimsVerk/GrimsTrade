# data-hunt-check-1: one new open stock-level set (German exchanges 1871-1914, CC BY-SA) is confirmed, but only a browser can fetch it; the Paris set is open but has no bulk route; Swiss rates added to the cache; nine claimed candidates are private or unreleased

Lane `data-hunt-check-1`, 2026-12-08 (UTC). Branch `data-hunt-check-1` (from `main` e6bd0617).
A data check only. No backtest, no gate, no return statistic, no tries row. Nothing was bought, no
account was made, nobody was contacted. Input: an outside agent's list of 38 long-history datasets
(a private file). Each row was treated as a claim to check at the source, not as a fact.
Open sources are named below. The rest go by labels X1-X9, with details in the private registry
proposal (`<private_dir>/data-hunt-check-1.md`, committed by the lead).
Already covered elsewhere and not redone here: data-wide-1/2/3, `docs/data-sources.md`, and the
"Fetch list for the CoS browser agent" in `next-steps.md`.

## In plain words

The best new find is real. A German database of month-end share prices from six exchanges
(Berlin, Frankfurt, Hamburg, Cologne, Leipzig, Munich), 1871-1914, has dividends and share
capital, plus a notes file on mergers and name changes. It is free and under CC BY-SA 4.0. No
published trading signal was fitted to this era. But its only host refuses connections from this
machine, and its robots.txt blocks AI crawlers by name, so the nine files (about 7.7 MB) go on
the browser fetch list. The Paris price lists 1795-1953 are free to use with a citation, but
only as one web page per trading day. The table export needs an account, so they are not usable
in bulk. The Swiss National Bank's historical interest-rate file is now cached (Confederation
bond yields at month end 1899-1990). Its capital-market file was already cached by data-wide-2.
The other claimed free sets are private by the owner's test or not released: an account, terms
nobody could read, a bot wall, or no file at all.

## Candidates checked (2026-12-08, 10:35-10:55 UTC)

Owner's test: free for anyone, no account or special status, and terms that allow our
non-commercial research with no republication of data. Robots.txt was read before the first
request to each host, with at least 2 s between requests (5 s where the script fetched).

| Candidate | Verdict | Coverage as claimed vs verified | Terms (quoted) | robots.txt / scripted access | Cached |
|---|---|---|---|---|---|
| **Historische Geld- und Kapitalmarktdatenbank** (Center for Financial Studies, Frankfurt; HeBIS repository `fif.hebis.de/xmlui/handle/123456789/58`; record also on BERD@NFDI, item 39) | **open** | Claimed: 1,459 firms, six exchanges, 1871-1914 monthly, dividends. Verified on the repository and BERD pages: end-of-month prices of ordinary shares on the six exchanges, total share capital and annual dividends, 1871-1914. Six Excel files (one per exchange, 13 industry tabs each), a notes PDF ("Anmerkungen") on full names, capital changes, name changes and mergers, and two description files. The repository says "about 700,000 stock market data points" and more than 100,000 fixed-income points. **The firm count (1,459) is not on either page: unverified.** File sizes: Berlin 2.8 MB, Frankfurt 1.0 MB, the other four 0.5-0.65 MB each, notes 1.5 MB. | Repository: "Solange nicht anders angezeigt, wird die Lizenz wie folgt beschrieben: Attribution-ShareAlike 4.0 International". BERD: "License CC-BY-SA 4.0" (its badge links to CC BY 4.0). Cite the CFS database (compiled by Eube and Weigt, per the SAFE data-center listing). | `User-agent: *` disallows only search, browse, statistics and account paths. **Named AI crawlers (ClaudeBot, Claude-Web, GPTBot and others) get `Disallow: /`.** From this machine the TLS handshake is reset (curl, Python and openssl, three settings), so no script fetch is possible anyway. The repository and BERD pages were read through a web fetcher. The robots block on named AI crawlers covers the whole site, so even a browser fetch for an agent is for the CoS to rule: fetch-list item 13 is marked "awaiting CoS decision (robots blocks AI crawlers)". | **no**: browser list (9 files) |
| **DFIH, Paris official list** (`dfih.fr`, Paris School of Economics) | **open (visible pages)**, no bulk route | Claimed: prices 1795-1953, about 8,300 firms. Verified: the daily-list calendar runs from 1795-09-24 to 1976-12-31. One sample day (1885-03-16) carries structured records by section (French government funds, French and foreign shares and bonds) with the page scan. Price years and firm counts were not counted. | Use page: "Every information visible without login on the website can be used freely with the proper citation". It also says "An authenticated interface is being developed, that will allow you to extract data series in tabular file format (csv)". That export needs an account with name, e-mail and project, so it was not requested. | No robots.txt (404). Getting the data would mean scripting a day-by-day page crawl over 158 years, and the site offers no bulk file. Not done: the terms allow use, not crawling at that scale. | no (4 pages read) |
| **SNB historical time series** (`snb.ch`) | **open** (already in use) | data-wide-2 cached the capital-market file `histz_km.n.xls` (equity index 1924-1968, bond index 1943-1981). This lane re-fetched it: byte-identical. **New**: `histz_rd.n.xls` (interest rates and yields, 16.4 MB, 43 sheets). Per its table of contents: Confederation bond yields at month end 11.1899-12.1990 (table 3.1a), daily 1942-2001; official rates 1907-2007 and discount/Lombard rates 1838-1906 (annual); money-market rates monthly 1948-2007; mortgage rates 1850-. | Copyright page: "Such information and data may be saved, translated (with reference to the source), transmitted or used in other ways, for non-commercial purposes, compatible with the purpose of such information or data." | `User-agent: *` with no disallow; direct files. | **yes** (2 files) |
| **Private dataset P15 (publisher D), non-US bonds** | private until its terms are read (lead's call); see "Rules" | Claimed: 17 series. The cached chapter pages list **14** non-US bond price or yield series: GB consols (5 series; they overlap the cached Bank of England consols, data-wide-2), GB fixed-interest (1867-1914 and 1919-1934), DE 3.5% bonds (1877-1925, gaps), DE yields (1870-1935), FR rentes (1873-1940), FR yields (1898-1939). Series ids are in the private notes. | No dataset licence found. Publisher D's terms pages answered 502/504 today, so its terms could not be quoted. | The data host disallows all agents (data-wide-2): browser only. | no: private browser list |
| **Private dataset P15 (publisher D), commodities** | as above | 27 pre-1890 single-commodity series are already on the fetch list. This lane picks the five a first test would use (private notes). | as above | as above | no: private browser list |
| Helsinki Stock Exchange indices 1912-1981 (Vaihekoski, `users.utu.fi/moovai/data/`) | open, low value | Verified: only **year-end** indices are posted (one xlsx, no licence stated). The monthly indices and the asset list are "coming later". | No licence text. | robots allow. | no (annual; Finland is in JST) |
| X1 | private (terms unread) | A 20th-century European exchange's company-level files (1900-1987: prices, volumes, dividends), plus a structural closure. The file list was verified on a library page; files not opened. | The publisher's site is a script-only app: its terms could not be read. | robots allow. | no |
| X2 | private (account) | Early 19th-century multi-market securities prices. Neither host answered: one timed out, the archive gave 403. | Archive route needs an account (the brief's ruling). | n/a | no |
| X3-X5 | not released | Three historical European exchange databases: no public file, or a bot wall on robots.txt. | none visible | n/a | no |
| X6 | private | Scanned quotation records and bulletins from a publisher that also owns a private set. | The report quotes a scraping ban and personal non-commercial use. | not fetched | no |
| X7-X9 | not released | US pre-1926 stock-level research set, proprietary long-run futures, and an asset-level Nordic list ("on request"). | n/a | n/a | no |

Status X1, 2026-12-08 15:00 UTC (x1-fetch-1, appended; the X1 row above is left as written): X1 is
ruled **open** by the CoS (11:32 UTC) and named in `research/x1-fetch-1.md`: the CMVM "Indice da
Bolsa de Lisboa desde 1900" (Costa, Mata and Justino). The site notice reads "A informação
disponível neste site é gratuita, podendo ser utilizada livremente, desde que seja mencionada a
fonte de informação. No entanto, é proibida a sua utilização para fins comerciais ou ofensivos."
cmvm.pt robots.txt allows the path. Nine files are linked, not ten; a script gets only the
JavaScript app's HTML shell, so the files are on the CoS browser list (`next-steps.md` item 18).
Not cached yet.

The report's paid rows (multi-country vendors, individual futures contracts, US stocks with
delistings, fundamentals, sentiment and policy-probability feeds) got no action: no contact, no
account, no price check.

The report's other free rows are already covered: the central-bank and international-organisation
rows are in data-wide-2 and on the fetch list's "Dropped" list. SEC EDGAR is in the `sec/` cache. A newspaper
OCR API was used by panic-words-1. The rest are not in scope: the consumer survey (publisher G)
may not be republished, and the fund-flow files are P7. One more free source is open but low
value and not cached: a government company-accounts register (bulk accounts under the Open
Government Licence, no prices, mostly from the 2000s).

## Worth in data-value-1's terms

These are data-value-1's formulas with its own inputs: N_eff = N / (1 + (N - 1) rho),
t = IR sqrt(Y) / 1.08, and the bars from recount-1 (mechanism z 3.19, pick z 4.73). This is
power arithmetic, not a statistic of any data.

- **German stocks 1871-1914: class A2 (individual stocks in an era no published signal was fitted
  on), but one country and 43.5 years.** At a residual correlation of 0.02, 300-800 firms at a
  time give N_eff 43-47, close to data-value-1's ceiling of 49. So a one-signal book behaves like
  its A2 row, except for the years. MDE80: IR 0.66 at the mechanism bar, 0.91 at the pick bar.
  The chance to pass the mechanism bar is 2% at A2's plausible top (IR 0.20, published 0.50 x 0.5
  minus costs), 18% at the new-era haircut (IR 0.37, 0.74 x published), and 45% at the full
  published 0.50. At the pick bar it is below 1% at either haircut. **Alone it can rule out a
  published-size effect** (a "cleaner negative"). Pooled with private dataset P1's era (overlapping
  years, another market, low correlation between the two) and post-1926 US results, it
  is one more independent era. That is where A2's value lies.
- **DFIH Paris: A2/B2-class in principle**, up to 158 nominal years of a second continental
  market. Not usable until a bulk route exists without an account. If a lead ever requests the
  CSV account, the source moves to the private list by the owner's test.
- **SNB rates and P15's non-US bonds: D-class additions.** Monthly bond legs for CH (1899-),
  DE (1870-1935) and FR (1873-1940) inside years that JST covers each year. They add monthly
  detail, not new independent years (data-wide-2 counted bond market-years by this rule). Their
  near-term use is the German test's short rate and bond benchmark (P15's Berlin private
  discount rate 1876-1914 and its German bond series).
- **P15 commodities**: data-wide-2's rank 3. Single commodities share macro shocks, so
  2,702 nominal commodity-years are far fewer independent bets.

## Survivorship and terminal outcomes (checked before trusting any return)

- **German stocks.** No terminal-return field. Exits are documented only as text in the notes
  PDF (capital changes, name changes, mergers), according to the BERD description. The files are
  not on this machine yet, so none of the following has been checked. Before any return is
  computed, a card must (1) count series that end before 1914-07, per exchange and year;
  (2) classify every ending from the notes: merger (with terms), liquidation or bankruptcy,
  delisting while still listed on another of the six exchanges, or a name change (which
  continues the series); (3) remove cross-listed duplicates (one firm, several exchanges);
  (4) set a bankruptcy exit to -100% and a liquidation to the last price, with the sensitivity
  shown; (5) stop at 1914-06 (the exchanges closed at the end of July 1914); (6) check whether
  firms listed after 1871 enter from their first quote (SAFE keeps a separate IPO history).
  Prices are probably quoted in percent of par. Dividends are annual: their timing (ex-date
  around the AGM) must be fixed on the card, not fitted.
- **DFIH.** Dead firms and disappearances are present (the list structure is kept to 1976); no
  terminal returns.
- **Bond and commodity series** have no firm survivorship. They do have instrument risks.
  P15's German 3.5% bond series has gaps in 1914-1919 and after 1919: the 1920-1923 inflation must be
  carried as a loss, not dropped as a gap. Commodity grades and quotation markets change inside
  some series (read each series' doc file).

## Proposed first test (sketch only, in `research/ideas.md`; no card, no number on returns)

`german-mom-1871`: 12-1 cross-sectional momentum on German shares 1871-1914, the project's first
stock-level signal in an era no published signal was fitted on. Steps before a card: fetch the
files (browser list); a coverage-only audit (firms per month, stale-price share, exit classes,
cross-listing duplicates; counts only); **a literature check for earlier published uses of this
database** (it has been public since 2008; if momentum was already published on it, the era is
not untouched and the card must say so). Sketch of the card: universe = the six exchanges
deduplicated, a firm qualifies with valid month-end prices at t-12..t-1 and t; signal = return
from t-12 to t-2 (dividends included as fixed on the card); book = equal-weight top-third minus
bottom-third, monthly, one-month skip; excess over the Berlin private discount rate; costs of
half the published 1880-1910 Berlin spreads (Gehrig and Fohlin, from memory; the card fixes the
number). Gate = the mechanism bar, one-sided. Placebo = the protocol's standard null for
cross-sections (signals permuted across firms within each month), fixed on the card. One test,
counted toward N. Power (above): it can pass only if the effect is near its published size;
otherwise it is a cleaner negative.

## Rules followed, and one for the lead

- Files fetched: 2 (SNB), into `<cache_root>/data-hunt-check-1/2026-12-08/snb/` with
  `manifest.jsonl` (url, bytes, sha256), 21.8 MB. Robots copies and the pages read are in
  `.../robots/` and `.../pages/`. Nothing downloaded is committed. Nothing was deleted.
- **Private dataset P15 (publisher D), lead's call (PR #431 review):** P15 is private until its
  terms are read, so its browser fetch list (30 files) and series ids are in the private notes, and
  public `next-steps.md` item 14 only points there. Publisher D's terms pages answered 502/504
  today; the browser agent saves the terms page first.
- **German database (item 13):** open by its licence, but its robots.txt gives named AI crawlers
  `Disallow: /` for the whole site, so (CoS ruling 2026-12-08 10:58) the owner fetches the nine files by hand and no agent
  accesses this host. The lane's saved robots copy turned out to be a 301 redirect page, not the
  robots file; the CoS read the real file in a browser.
- One CPU process at a time; no GPU.

## Follow-ups

- WIDER: once the German files are on disk, run the coverage-only audit and literature check,
  then write the `german-mom-1871` card (or retire the sketch if the era turns out to be used).
- WIDER (low): DFIH only if a no-account bulk route appears.
- The two blocked tracks (long multi-country panels; non-price inputs) were not continued here
  (budget): data-wide-3 stands as the latest survey of both.
