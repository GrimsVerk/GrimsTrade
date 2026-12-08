# Data wide 3: free data libraries and new kinds of input

Lane `data-wide-3`, 2026-12-07/08 (UTC). Branch `data-wide-3`, card `research/cards/data-wide-3.md`
(pushed before the first request). Data survey only: no strategy, no backtest, no return
statistic of any rule, no gate, no tries row. Keyless public data only; no accounts, keys or
sign-ups; nothing paid. Continues data-wide-1 (non-price doses) and data-wide-2 (pre-1927
episodes); does not redo them or yahoo-alt-1 (`docs/yahoo-alternatives.md`). The sibling lane
`data-value-1` had no PR when this ran, so the order below follows the brief and the lead's
priority list (2026-12-08: Baltussen et al., JKP, OSAP, AQR, then non-price inputs). data-value-1 (#402) merged while this ran; its order agrees: D2 (century
multi-asset style book) first, which is BSV and AQR Century here; C2 (broad futures carry) is
covered only at the factor level (BSV, AQR); H2 and B2 (fundamentals, US + international stocks)
only as factor returns (OSAP, JKP); A2 (US stocks 1866-) not at all.

## The answer on one screen

**514 MB from 14 sources is now cached and pinned** (`<cache_root>/data-wide-3/<source>/2026-12-08/`,
sha256 per file in each `manifest.jsonl`; pins `DW3_*_PIN` in `research/lib/snaps.py`). Coverage
statistics (counts, spans, series starts; no data rows) are in `results/data-wide-3.md`, rebuilt
by `lib/datawide3_run.py`.

| Kind | Best new set | What it adds |
|---|---|---|
| Century-long multi-asset premia | **Baltussen-Swinkels-van Vliet (BSV) global factor premiums** | 30 monthly series 1800-01..2016-12 (equity, bond, commodity, FX, multi-asset; most start 1800, the last 1879) |
| Broad equity factors, many countries | **Jensen-Kelly-Pedersen (JKP)** | 153 factors x 71 countries monthly (2.7 M rows), 95 country market returns daily and monthly, 1926..2025-12 (US from 1926; 35 countries by 1990, 49 by 2000) |
| US stock signals from 1926 | **Open Source Asset Pricing (OSAP), release 2026.10** | 212 predictor long-short portfolios monthly and daily 1926..2025-12 (53 start by 1930, 148 by 1970), 114 placebos |
| Multi-asset factor premia | **AQR data library (8 sets not cached before)** | Century of Factor Premia (44 series monthly 1926-07..2026-02), Value and Momentum Everywhere (asset-class portfolios 1972-), HML Devil and BAB daily (29 countries), momentum indices |
| Market-implied policy expectations | SF Fed Bauer-Swanson surprises, USMPD (Acosta et al.), ECB EA-MPD | per-meeting futures/OIS moves: US 1988-2023 and 1994-2026, euro area 1999-2025 |
| Central-bank text | FOMC calendar pages (statements, minutes, release labels), ECB speeches | 194 statement dates 1997-2026, 270 minutes dates 1993-2026, 276 "Released <date>" labels; 3,099 ECB speeches 1997-2026 with full text |
| Yield curve and term premium | Fed Kim-Wright model, Fed TIPS curve | daily 1990- (40 series) and 1999- (126 series) |
| Survey expectations | Livingston survey, NY Fed SCE | semiannual 1946-2026 (individual answers too), monthly 2013-2026 |
| News counts | SF Fed daily news sentiment, EPU/EMV | daily 1980-; EPU monthly 1900-, daily 1985-; 45 EMV categories 1985- |
| Money and credit | BIS total credit, debt service, credit gaps, global liquidity | 2,266 credit series in 48 countries quarterly 1940-2026; DSR 32 countries 1999- |
| Positioning and flows | CFTC disaggregated COT (futures only); Japan MOF weekly portfolio flows | 901 markets weekly 2006-2026; weekly 2005-2026 |

What it does **not** add: a free source of US single stocks with delistings, international single
stocks or broad futures 1970s+ at the instrument level was not found. JKP's and OSAP's stock-level
data come from commercial databases (a subscription platform); the free files are portfolio and factor
returns built from them, which is what this lane cached. Single-stock work stays out of reach
without a paid licence (not surveyed here).

**Most promising new datasets and a first lane each** (card first; for the lead to launch). All
four price sets get the same first test the lead asked for: the published premia on the long or
broad sample against `tsmom12` at the bar, including "does any combination clear it net of
costs". The prior is negative: `SUMMARY.md` says the bar is out of reach for every class tested,
and the closest try was the century long-short style book in alpha form (z 2.75, #170). These
sets give **cleaner** negatives (published, replicated, no construction choices of ours), not a
new chance of a pass. Say so in each card.

1. **BSV global factor premiums 1800-2016** (`DW3_BSV_PIN`). Lane `bsv-bar-1`: the 24 premiums
   (and their 5 multi-asset composites) each against `tsmom12` at the bar on 1800-2016, then
   the best equal-weight and inverse-vol combinations net of 1-2x the paper's cost assumptions;
   report the all-in-sample overlap with #170's book. Licence: CC BY 4.0 on the record, but the
   description asks for the authors' consent for commercial use and a citation; research use
   only, raw never committed. Expect: no pass; most valuable as an independent pre-1926 test
   of trend/momentum/value/carry/defensive in four asset classes.
2. **JKP global factors** (`DW3_JKP_PIN`). Lane `jkp-bar-1`: the 13 theme factors and the market
   per region (and the 71 country files) against `tsmom12` at the bar, plus a cross-country
   pooled test; the out-of-US years are the new independent sample. CC BY-NC 4.0: statistics
   only, raw never republished. Expect: no pass at the bar; possibly a clean measure of how
   much factor premia shrink outside the US after costs.
3. **OSAP 212 predictors** (`DW3_OSAP_PIN`). Lane `osap-bar-1`: how many of 212 published
   long-short portfolios clear the bar against `tsmom12` once the try count includes all 212
   (and the 114 placebos as an empirical null). CC BY 4.0 (Hugging Face card). Expect: few or
   none net of costs; the placebo set gives the project its own false-discovery yardstick.
4. **AQR Century of Factor Premia and VME** (`DW3_AQR_PIN`). Lane `aqr-century-bar-1`: rerun #170's
   style-book question on AQR's published premia (value, momentum, carry, defensive in four
   asset classes, 1926-) instead of our own builds, and check the combination net of costs.
   No redistribution (AQR terms). Expect: the same verdict as #170 with fewer of our choices.
5. **Non-price inputs** (first lane `policy-text-1`, descriptive): build a real-release-date
   calendar from the FOMC pages (statements on the meeting day; minutes on their "Released"
   date, about three weeks later) joined to the SF Fed USMPD and Bauer-Swanson surprises, so
   any later test of central-bank text or policy surprises uses only what was public at the
   time. Card first; no return statistic in the first lane.

## Lead's calls (2026-12-08)

- Proposed lanes accepted, in this order: `bsv-bar-1` (launched 2026-12-08),
  `aqr-century-bar-1`, `jkp-bar-1`, `osap-bar-1` (OSAP placebos as an empirical null),
  `policy-text-1` (descriptive calendar of FOMC statements and minutes by real release date,
  joined to the surprises; feeds `fed-text-tone`).
- Fetch-list items 9 (Goyal-Welch) and 10 (P7 flows) accepted for the CoS browser agent.
- SEC EDGAR bulk fundamentals unparked: `contact.toml` exists; the contact rule works once the
  lane's `local.toml` has an absolute `private_dir` (a relative one resolves from the main clone
  only).
- Review (2026-12-08): terms re-read live for AQR, Figshare/BSV, JKP, OSAP (Hugging Face) and
  CFTC; all allow a scripted download and local caching for non-commercial research, none of
  the 14 folders has to be deleted. BSV: our use is non-commercial research (no consent
  needed). AQR: no redistribution, local research use only.

## Sources

Probed 2026-12-07 21:10 UTC to 2026-12-08 00:40 UTC from a local machine with the generic
User-Agent `grimstrade-research/0.1`, at least 3-4 s between requests to one host. robots.txt was
read before the first data request to every host listed here; terms are quoted where a page was
found. "Script" = robots.txt allows the path and no terms clause forbids a scripted download.

### Cached (script allowed)

| # | Source | Class | Coverage (from the files) | Licence / terms | robots.txt | Route | Status |
|---|---|---|---|---|---|---|---|
| 1 | Baltussen, Swinkels, van Vliet, "Global factor premiums" (JFE 2021), raw series; EUR data repository on Figshare, record 14237024 | century multi-asset | 30 monthly series 1800-01..2016-12 (EQ, FI, COM, FX, MA blocks per factor) | Figshare record: "CC BY 4.0"; description: "When using the data for commercial purpose or in commercial outings of any form explicit consent from the authors is required" and cite the paper ([record](https://api.figshare.com/v2/articles/14237024)). Our use is non-commercial research, so no consent is needed (review 2026-12-08). Figshare policy: "The content can be bulk- downloaded or mined using the Figshare API, depending on the licenses" ([policies](https://info.figshare.com/user-guide/figshare-policies/#data-access)) | api.figshare.com and ndownloader.figshare.com serve none (404); the DataverseNL copy (doi 10.34894/H7Y5UQ) is `Disallow: /`, not used | script (API) | cached, 0.9 MB |
| 2 | Jensen, Kelly, Pedersen global factor data (jkpfactors.com) | broad factors, international | 153 factors x 71 countries monthly vw_cap; 5 regions; market return of 95 countries daily and monthly; 1926-01..2025-12 | "Data is licensed under CC BY-NC 4.0"; the download page: "You can also read this file directly in your code" ([data](https://jkpfactors.com/data)) | jkpfactors.com `Disallow:` (empty: all allowed); data.jkpfactors.com none | script | cached, 62.6 MB (the daily all-factor file, 570 MB, not fetched) |
| 3 | Open Source Asset Pricing (Chen, Zimmermann), release 2026.10 on Hugging Face | US stock signals | 212 predictors (+114 placebos): long-short and portfolio returns monthly 1926-01..2025-12, daily 1926-01-02..2025-12-31 | Hugging Face dataset card `license: cc-by-4.0` ([dataset](https://huggingface.co/datasets/OpenSourceAP/CrossSection)); site: "LINK TO DATA (Hugging Face)" ([data](https://www.openassetpricing.com/data/)) | huggingface.co `Allow: /`; openassetpricing.com only `/wp-admin/` | script | cached, 281.5 MB; firm-level signal files (1.9 GB each, keyed by a commercial database's firm id) not fetched |
| 4 | AQR data library: Century of Factor Premia; Value and Momentum Everywhere (portfolios, factors, original paper); HML Devil monthly and daily; Momentum Indices; BAB daily | multi-asset factor premia | Century: 44 series monthly 1926-07..2026-02; VME portfolios 48 series 1967-2026; VME factors 22 series 1972-2026; HML Devil and BAB daily, 29 countries, 1926/1930-2026; momentum indices 7 series 1980-2026 | Terms of Use: "You may not reproduce, modify, copy, alter in any way, distribute, sell, resell, transmit, transfer, license, assign or publish any information obtained from this Website without AQR's express prior written consent"; no clause on automated access ([terms](https://www.aqr.com/Terms-of-Use)). Each data-set page offers a public "Download" link with no click-through and says the data are "provided merely to provide a framework to assist in the implementation of an investor's own analysis" ([example](https://www.aqr.com/Insights/Datasets/Century-of-Factor-Premia-Monthly)): download and local use for our own research only, nothing derived beyond statistics published (review 2026-12-08) | none served (redirects to the home page) | script (local use only) | cached, 62.6 MB (BAB and QMJ monthly, TSMOM and Commodities for the Long Run were already cached by survey-5/-6 and data-wide-2) |
| 5 | Hou, Xue, Zhang q5 factors (global-q.org) | US factors | 6 factors monthly 1967-01..2025-12 and daily | no terms page found (review 2026-12-08: the factors page has no terms, copyright or use-of-data text and links to none) | `Disallow: /ajax/`, `/apps/` only | script | cached, 0.9 MB |
| 6 | Fed Board: Kim-Wright three-factor term structure (feds200533), TIPS yield curve (feds200805), FOMC calendar pages 1993-2026 | yield curve / term premium; central-bank text | KW: 40 daily series 1990-01-02..2026-11-27; TIPS: 126 daily series 1999-2026; calendars: 194 statement dates 1997-2026, 270 minutes dates 1993-2026, 276 minutes "Released <date>" labels | US government work, public domain (as read by yahoo-alt-1) | none served (404) | script | cached, 24.6 MB (the GSW nominal curve and ACM were cached before: zc-curve-1, affine-tp-1) |
| 7 | Philadelphia Fed Livingston survey (medians, means, individual answers, release dates) | survey expectations | 16 variables semiannual 1946-06..2026-06 (CPI, PPI, IP, GDP, unemployment, T-bill, T-bond, S&P 500 level); individual forecasts | no terms page found on the site (404); the footer says only "Copyright 2026. All rights reserved. Federal Reserve Bank of Philadelphia" and links a privacy notice, no terms or use-of-data page (review 2026-12-08); earlier lanes fetched the same host (philly-spf, philly-rtdsm) | `Disallow: /api/`, error and search pages only | script | cached, 6.4 MB |
| 8 | NY Fed Survey of Consumer Expectations, chart data | survey expectations | about 20 monthly tables 2013-06..2026-11 (inflation 1y/3y and its distribution, home prices, commodities, earnings, credit access, stock prices); 9 sheets have a layout the describer did not parse | "You may: Access the Content, manually or through an automated process or device ... Download, store, and use Content"; SCE attribution "Source: Survey of Consumer Expectations, (c) 2013-2020 Federal Reserve Bank of New York" ([terms](https://www.newyorkfed.org/privacy/termsofuse)) | `/PrincipleInterest/` and two calendars only | script | cached, 1.3 MB (microdata files not fetched) |
| 9 | SF Fed: Daily News Sentiment Index; Bauer-Swanson monetary policy surprises; US Monetary Policy Event-Study Database (USMPD) | news counts; policy expectations | sentiment daily 1980-01-01..2026-12-06; surprises per FOMC 1988-2023 (and monthly 1973-2020 original); USMPD 280 statements 1994-2026, 96 press conferences 2011-2026, 207 minutes 2001-2026 | [Site Policies](https://www.frbsf.org/site-policies) (found in review 2026-12-08): "reproduction of any Federal Reserve Bank of San Francisco Information contained herein may be made ... provided however, that it is not distributed for the purpose of private gain and it is appropriately credited"; no clause on automated access. USMPD and the surprises are authors' data (cite them) | `/wp-admin/` only | script | cached, 1.0 MB |
| 10 | Baker, Bloom, Davis: US EPU (monthly 1900-, daily 1985-), categorical EPU, Equity Market Volatility tracker | news counts | EPU monthly 1900-01..2026-11; daily 1985-01-01..2026-12-06; 12 categories and 45 EMV categories monthly 1985- | data pages (found in review 2026-12-08): "This work is licensed under a Creative Commons Attribution 4.0 International License" ([page](https://www.policyuncertainty.com/us_monthly.html)); cite Baker, Bloom and Davis | none served (404) | script | cached, 0.9 MB |
| 11 | ECB: all speeches (CSV with full text); euro-area monetary policy event-study database (EA-MPD, Altavilla et al.) | central-bank text; policy expectations | 3,099 speeches 1997-02-07..2026-11-30; EA-MPD 307 meetings 1999-2025, 45 OIS/yield/asset moves per window | "users of this website may make free use of the information obtained directly from it subject to ... the ECB must be cited as the source" ([disclaimer](https://www.ecb.europa.eu/services/using-our-site/disclaimer/html/index.en.html)) | only CMS paths disallowed | script | cached, 59.3 MB |
| 12 | CFTC disaggregated Commitments of Traders, futures only, 2006-2026 | positioning | 188,162 weekly market rows, 901 market names, 2006-06-13..2026-12-01 (producer, swap dealer, managed money, other) | "Government information at the CFTC website is in the public domain" ([web policy](https://www.cftc.gov/WebPolicy/index.htm)); robots carries `Content-Signal: search=yes,ai-train=no,use=reference` for `*` (no AI training here) and disallows named AI crawlers, not the generic User-Agent used here | `Allow: /` | script | cached, 33.2 MB (legacy and TFF were cached before) |
| 13 | Japan MOF international transactions in securities, weekly | flows | 1,143 weekly rows 2005-2026 (foreign buying of Japanese stocks and bonds, Japanese buying abroad) | Public Data License 1.0 (compatible with CC BY 4.0) ([notice](https://www.mof.go.jp/english/about_mof/notice/index.html)) | none served (404) | script | cached, 0.3 MB |
| 14 | BIS data portal bulk: total credit, debt service ratios, credit-to-GDP gaps, global liquidity | money and credit | credit 2,266 series, 48 countries, quarterly 1940-2026; gaps 44 countries 1947-; DSR 32 countries 1999-; GLI 25 areas 1999- | "Users may download, display, print out, photocopy or redistribute any BIS Material for non-commercial purposes" ([terms](https://www.bis.org/about/terms-conditions)) | data.bis.org allows all but filtered views | script | cached, 2.4 MB |

### Not cached

| Source | Class | Why not / route | Status |
|---|---|---|---|
| Goyal-Welch(-Zafirov) predictor data to 2025 (Amit Goyal's site, Google Drive / Sheets) | century predictors, US 1871- | the files sit on Google Drive; downloads go through `drive.usercontent.google.com`, whose robots.txt is `Disallow: /` | **browser** (fetch list) |
| Goyal-Saretto option factor returns and other option data on the same site | options | same Google Drive route | browser if a lane asks (not listed yet) |
| P7 weekly and monthly fund flows | flows | P7's host answers 403 even to robots.txt; first-published values need the archived weekly releases | **browser** (fetch list) |
| publisher G's consumer survey | survey | host did not answer; may not be republished (lead); `US consumer sentiment survey index (P18, P8 copy)` is in the P8 cache already | not fetched |
| JPX investor-type trading (weekly xlsx) | positioning | robots allows all; no terms page found; the page lists only recent weeks (yearly archive pages not probed) | follow-up |
| Cleveland Fed inflation expectations (xlsx), Atlanta Fed market probability tracker | yield curve; policy expectations | robots allow; terms not read in this lane | follow-up |
| SEC EDGAR bulk fundamentals (companyfacts, financial statement data sets) | fundamentals, US firms incl. delisted, 2009- | needs the project contact. The lane wrongly read `contact.toml` as missing: it exists in the private folder; the lane worktree's `local.toml` had no `private_dir`, and the main clone's `private_dir` is relative to the main clone, so it does not resolve from a lane worktree. A lane sets an absolute `private_dir` in its own `local.toml` | **unparked** (lead, 2026-12-08) |
| Dukascopy tick history (FX, CFDs, 2003-) | intraday | `datafeed.dukascopy.com` robots.txt answered 503; terms not found | not fetched |
| BitMEX public trade/quote dumps | crypto ticks | `public.bitmex.com/robots.txt` redirects to the home page, bucket listing denied; the one file request tried was refused by this session's permission check before it was sent | dropped (crypto already deep: data-wide-2) |
| HistData FX 1-minute | intraday | robots allows; terms page 404; downloads are a form post | not fetched |
| NSE India, TWSE, Warsaw GPW daily all-stock files | international single stocks with delistings | NSE robots redirects (anti-bot site); TWSE timed out; GPW robots allows all but no terms page found | follow-up (GPW first) |
| Zenodo, Mendeley Data, Harvard Dataverse replication packages | various | Zenodo allows `/api/records/*/files` (crawl delay 10 s); Mendeley disallows `/api/`; Harvard Dataverse answered 202 (bot check); DataverseNL `Disallow: /`. No package picked in this lane | follow-up per package |
| JKP and OSAP stock-level data | single stocks | a subscription platform (paid, not surveyed) | out of scope |

## Data cards (one per cached source)

Each card: what a lane may read, how, and what it must not do. Common rules: read only through
the pin (`snaps.DW3_*_PIN`), look at statistics only, never print raw rows into a record or a
log, never commit raw files. Released dates matter: every series below is published with a lag.

- **bsv** `Baltussen_..._JFE.xlsx`, sheet `Data BSV_JFE`: Year, Month, then blocks of EQ, FI,
  COM, FX, MA per factor (block names in the row above the header). Monthly returns of
  published factor portfolios, 1800-2016; the paper's out-of-sample years are pre-1985 by
  construction. Licence: CC BY 4.0 with the authors' request for consent on commercial use;
  cite Baltussen, Swinkels and van Vliet (2021). Ends 2016: no overlap with the live record.
- **jkp** four CSV zips (long format: location, name, freq, weighting, direction, n_stocks,
  n_stocks_min, date, ret; excess returns in USD) plus `Documentation.pdf`. Capped value
  weights. Country coverage grows from 1 (US, 1926) to 35 by 1990 and 49 by 2000; `n_stocks`
  says how thin a country-month is. CC BY-NC 4.0, cite Jensen, Kelly and Pedersen (2023).
- **osap** parquet files (need `uv run --with pyarrow`; pyarrow is not a project dependency):
  `PredictorLSretWide` (1,200 months x 212 signals), `PredictorPortsFull` and
  `PlaceboPortsFull` (long: signalname, port, date, ret, ...), `DailyPredictor` (26.5 M rows),
  `SignalDoc.csv` (212 predictors, 114 placebos, 5 dropped; publication year, sample start and
  end per signal, so an out-of-publication split is possible). CC BY 4.0, cite Chen and
  Zimmermann (2022).
- **aqr** eight xlsx files, each with one or more dated data sheets (notes rows above the header), plus
  definition and source sheets. Century of Factor Premia: value, momentum, carry, defensive per
  asset class and combined, 1926-. No redistribution (AQR terms); cite the papers named in each
  file.
- **globalq** two CSVs (`year, month` or `date`, then R_F, R_MKT, R_ME, R_IA, R_ROE, R_EG).
  Cite Hou, Xue and Zhang.
- **fed** `feds200533.csv` (Kim-Wright yields, term premia, expected short rates; notes rows on
  top), `feds200805.csv` (TIPS real yields and breakevens), FOMC calendar pages (HTML; statement
  links name the meeting date, minutes carry "Released <date>"). Public domain.
- **philly** Livingston medians, means and individual answers: one sheet per variable,
  survey dates June and December; `livingston-release-dates.xlsx` gives when each survey was
  public. Cite the Philadelphia Fed.
- **nyfed** `frbny-sce-data.xlsx`: one sheet per question, a `License` and a `Disclaimer` sheet;
  dates as YYYYMM. Attribution line required (above).
- **sffed** news sentiment (daily, revised as the model is re-estimated: no vintages), Bauer-
  Swanson surprises (per FOMC and monthly), USMPD (per statement, press conference and minutes
  release; the minutes window gives market moves on the minutes' own release day).
- **epu** EPU and EMV xlsx (`Year, Month`), daily CSV (`day, month, year`). Revised over time:
  no vintages; cite Baker, Bloom and Davis.
- **ecb** speeches CSV (pipe-separated: date, speakers, title, subtitle, contents); EA-MPD
  (three event windows per meeting). Cite the ECB and Altavilla et al. (2019).
- **cftc** ten yearly zips plus 2006-2016 (futures only, disaggregated). Positions are as of
  Tuesday, published Friday: lag them by 3 days at least.
- **mof** `week.csv` (Shift-JIS, bilingual labels, period labels like `2005.1.2-1.8` in full-
  width digits); published the Thursday after the week. Cite the Ministry of Finance.
- **bis** four flat CSV zips (SDMX columns `KEY:...`, `TIME_PERIOD`, `OBS_VALUE`); quarterly,
  published about 3-6 months after the quarter; cite the BIS.

## Caveats

- **Terms not found for two cached hosts** (global-q.org; philadelphiafed.org, which has only an
  "All rights reserved" footer), plus JPX and HistData (not fetched). The review (2026-12-08)
  found terms for the other two: frbsf.org Site Policies (reproduction allowed when not for
  private gain and credited) and policyuncertainty.com (CC BY 4.0). robots.txt allows the
  paths, the data are published for download by public institutions or authors, and earlier
  lanes used the Philadelphia Fed host; a lane that publishes more than statistics from
  global-q or the Philadelphia Fed should look for the terms again.
- **Published premia are not independent of what the project scored.** BSV, AQR and JKP overlap
  heavily with French, Shiller and #170's builds after 1926; only BSV's 1800-1925 and JKP's
  non-US countries are new samples. OSAP's 212 signals are mostly correlated variants.
- **Licensed sets** (JKP non-commercial; BSV commercial consent; AQR no redistribution): only
  statistics leave the cache. `results/data-wide-3.md` holds counts and dates, nothing else.
- The describer failed on AQR `Momentum-Indices-Monthly.xlsx` (`results` says FAILED); a direct
  count in review (2026-12-08) gives a `Returns` sheet of 563 months 1980-01..2026-11 with up to
  6-7 series, which is where the table's "7 series 1980-2026" comes from.
- The describer could not parse 9 of the SCE sheets and the MOF monthly file (layout), and
  frequency guesses for event tables (FOMC meetings) read "?": counts above are lower bounds
  there.
- FOMC counts are links on the calendar pages: statement dates before 1997 and minutes before
  1993 are on pages this lane did not fetch.

## Requests made

robots.txt first on every host. Counts (approximate, from the probe commands) include robots.txt and terms pages. www.aqr.com 13,
huggingface.co 3 (+7 file downloads, redirected to its CDN), jkpfactors.com 3, data.jkpfactors.com
11, global-q.org 3, www.openassetpricing.com 3, sites.google.com 2, drive.google.com 1,
docs.google.com 1, drive.usercontent.google.com 1, api.figshare.com 2, ndownloader.figshare.com 2,
figshare.com 1, info.figshare.com 1, datarepository.eur.nl 1 (no answer), dataverse.nl 1,
dataverse.harvard.edu 1, zenodo.org 1, data.mendeley.com 1, www.federalreserve.gov 34,
www.philadelphiafed.org 7, www.newyorkfed.org 5, www.frbsf.org 9, www.policyuncertainty.com 7,
www.ecb.europa.eu 5, data-api.ecb.europa.eu 1, www.cftc.gov 13, publicreporting.cftc.gov 1,
www.mof.go.jp 6, data.bis.org 9, www.bis.org 2, P7's host 1, www.jpx.co.jp 3, www.naaim.org 1,
www.clevelandfed.org 2, www.atlantafed.org 1, publisher G's host 1 (no answer),
www.dukascopy.com 2, datafeed.dukascopy.com 1, public.bitmex.com 2,
s3-eu-west-1.amazonaws.com 1, www.bitmex.com 1, www.gate.io 1, download.gatedata.org 1,
www.sec.gov 1 (robots only), www.nseindia.com 1, nsearchives.nseindia.com 1, www.bseindia.com 1,
www.twse.com.tw 1 (time-out), openapi.twse.com.tw 1, www.gpw.pl 2, www.histdata.com 2,
api.statistiken.bundesbank.de 1, www.bundesbank.de 1. No Yahoo host. About 514 MB downloaded,
all in the cache, nothing raw committed.

## Files

- `lib/datawide3_fetch.py`: the fetch list (source -> pin, files), manifest with sha256; reruns
  skip fetched files. `python -I research/lib/datawide3_fetch.py [source ...]`.
- `lib/datawide3.py`: date parsing and table description (counts and spans only).
- `lib/datawide3_run.py`: writes `results/data-wide-3.md`
  (`uv run --with pyarrow python -I research/lib/datawide3_run.py`).
- Tests: `tests/test_datawide3.py` (offline).
- Pins: `snaps.DW3_*_PIN` (14 sources, 2026-12-08).
