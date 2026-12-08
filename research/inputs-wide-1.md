# inputs-wide-1: non-price inputs with a long real-time history (data survey)

Lane `inputs-wide-1`, 2026-12-08 (UTC). Branch `inputs-wide-1` (from `main` 63bccf92). Data survey
only: no strategy, no backtest, no gate, no return statistic, no tries row. Free sources without an
account only; nothing bought, nobody contacted. Continues data-wide-1/-2/-3, data-long-*,
data-hunt-check-1, p8-resource-1, inputs-map-1 and the text and survey lanes (fed-text-1,
news-uncertainty-1, policy-surprise-1/2, money-growth-1, insider-tell-1); does not repeat them.
Sources that are not free and open, or whose terms or robots.txt could not be read, are named
only as **Z1, Z2, ...** (private registry file, `private_dir`); the lead assigns registry ids.

## In plain words

- **The one real gap filled: money as it was first printed, for many countries, before 1999.**
  The Dallas Fed's free real-time database copies the OECD's monthly statistics book issue by
  issue: money supply and industrial production for 26 countries, up to 147 vintages from 1962
  to 1998. 23 countries have money vintages from 1975 or earlier (19 from May 1962). The project had
  as-printed money only for the US (Philadelphia Fed, from 1971).
- **Two long expectation surveys are new and open.** The Philadelphia Fed's monthly factory
  survey (May 1968 on, unadjusted answers that are never revised, including a six-months-ahead
  question) and the European Commission's consumer and business surveys (monthly from 1985,
  12-17 countries from the 1980s, 35 today; CC BY 4.0).
- **A dated record of what the Fed said it did, 1967-1992.** The Board publishes the FOMC's
  Record of Policy Actions for every meeting 1967-1992, with the delay before each was made public
  (90 days at first, 45 days from 1975, about a month from 1976). That is central-bank text dated
  by its real release, before the statements fed-text-1 used (1994 on).
- **A survey of expected stock returns that is free:** the CFO Survey (Duke, Richmond and Atlanta
  Feds) has chief financial officers' expected S&P 500 return for one and ten years, quarterly
  from 2001.
- **What could not be had free:** market prices of expected Fed policy before fed funds futures
  (1988); Treasury-bill and Eurodollar futures (1976/1981 on) live only in paid archives. The
  futures positioning reports before 1986 (published monthly from 1962) were not found in digital
  form. Long fund-flow histories stay behind a personal-use licence (P7). Several foreign archives
  (newspapers, central-bank bulletins, surveys) block scripts or have unreadable terms (Z-labels).
- **Expect little.** By data-value-1's arithmetic a new input adds a mechanism, not years: each
  test has the power of the price history it is read against. The finds below make honest
  replications possible (other countries, earlier years, as-known values); none makes a pick-bar
  pass likely.

## Method

robots.txt was read (and a copy saved) before the first data request to every host; a saved copy
was checked to be the real file, not a redirect or block page (where it was a block page the host
is listed as unreadable). Terms pages were read with the fetch tool or a script and are quoted
below. Generic User-Agent `grimstrade-research/0.1`, at least 2.5 s between requests. Owner's
test: free for anyone, no account or special status, terms allow non-commercial research that
republishes no data. Coverage numbers below are counts and spans computed from the cached files
(no data rows were printed into this record).

Cache: `~/data/grimstrade/inputs-wide-1/2026-12-08/` (not committed), with `manifest.jsonl`
(url, path, bytes, sha256, UTC time) and `robots/` (the robots.txt copies). Fetch script:
`research/lib/inputswide1_fetch.py` (stdlib only; `python3 -I research/lib/inputswide1_fetch.py
[OUT_DIR] [--ropa]`). Total cached: 381 files, 209 MB (178 MB of it the Record of Policy Actions PDFs; slightly over the brief's ~200 MB guide), plus 29 robots copies (their own manifest).

## Finds (open: named; cached unless said otherwise)

Attribution for find 1: Real-Time Historical Database for the OECD, Federal Reserve Bank of Dallas;
underlying data from OECD Main Economic Indicators (OECD). Both are cited wherever find 1 is used
(CoS ruling 2026-12-08: OECD and the Dallas Fed set are open with this attribution).

Value columns follow data-value-1: **Y** = years with the input as known at the time; **N_eff** =
roughly independent units (countries or series) after correlation; MDE80 at the mechanism bar
from data-value-1's table (portfolio IR: 30 y 0.79, 40 y 0.69, 62 y 0.55). Every test below would
count toward N as a new or repeated mechanism; F2 (wide-11) is not waived.

| # | Source (publisher) | Class | Coverage (from the files) | Real-time status | Terms (quoted) and robots | Y / N_eff | Test it enables (one line) |
|---|---|---|---|---|---|---|---|
| 1 | **Real-Time Historical Database for the OECD** (Fernandez, Koenig and Nikolsko-Rzhevskyy 2011; Federal Reserve Bank of Dallas), `dallasfed.org/research/international/oecd` | money and credit as first published; macro vintages | 26 country pages, 13 variables each. Cached: money supply (26 files, 25 with data, 34,332 numbers) and industrial production (24 files, 28,728 numbers). Money vintages 1962-05..1998-11 for 19 countries (up to 147 each), from 1964 Japan, 1970 Finland, 1972 Australia, 1974 New Zealand; Korea and Mexico only from the 1990s; Luxembourg none | **As printed** in each issue of OECD Main Economic Indicators (issue-dated vintages; each issue holds 8-10 quarters); conservative dating = issue month + 1. Ends 1998 (a later real-time source, Z1, is private until its terms are read) | Dallas Fed terms: "Reproduction of the Bank's information, data, or materials contained herein may be made without limitation as to quantity provided it is not distributed for the purpose of private gain and is appropriately credited to the Bank" ([terms](https://www.dallasfed.org/fed/disclaimer)); the page: "This is not a commercial project". robots: `/api/`, `/Search`, `/forms/` only | 37 y (1962-1998) / about 3-5 (money growth correlates across Europe) | R106's question (money growth before stock returns) on **as-known** money in 23 countries 1962-1998, quarterly dose, next-quarter country equity return, kill-only; also an as-known industrial-production gate outside the US (W83's design) |
| 2 | **Manufacturing Business Outlook Survey** (Federal Reserve Bank of Philadelphia), all series file | business expectations survey | 703 months 1968-05..2026-11, 168 series (current and six-months-ahead diffusion indexes and their up/down shares; adjusted and unadjusted) | Unadjusted answers are never revised (respondents' shares); adjusted series are re-estimated each January (a "Historical Revisions" release). Released the third Thursday of the survey month | Site terms (quoted by money-growth-1, same host): "The content provided on this website may be used for informational, educational, and research purposes only"; no clause on scripts. robots: `/api/`, error and search pages only | 58 y / 1 (US) | Six-months-ahead general activity (unadjusted, 12-month change) before the US market's next-month excess return, earlier-dose calendars as placebos; 1968-1993 is a new era for any survey-sentiment claim |
| 3 | **Business and Consumer Surveys** (European Commission, DG ECFIN), main indicators (adjusted) and all surveys (unadjusted totals) | business and consumer expectations, many countries | Consumer survey: 35 countries, 420 series with data; from 1985-87 for 14 (BE, DE, DK, EL, ES, FI, FR, IE, IT, NL, PT, UK, EU, euro area), others join 1992-2016. Industry survey: 17 countries from 1985-1990 | Balances of answers; the NACE rev.2 files are back-cast to 1985 for continuity (a compiled series, not issue vintages); unadjusted balances are not re-estimated, adjusted ones are | Commission legal notice: "Unless otherwise indicated ... content owned by the EU on this website is licensed under the Creative Commons Attribution 4.0 International (CC BY 4.0) licence" ([notice](https://commission.europa.eu/legal-notice_en)); no clause on automated access. robots (`ec.europa.eu`, `economy-finance.ec.europa.eu`): admin, search and archive paths only; no Claude rule | 41 y (1985-2025) / about 2-3 for 12 European markets (rho high) | Consumer confidence before country stock returns (published as a negative predictor for 18 industrialized countries, Schmeling 2009, JEF 16(3); sample 1985-2004 per a secondary literature table, to be checked in the paper): pooled panel on the unseen 2006-2025 years, JKP country returns, kill-only |
| 4 | **FOMC historical materials** (Board of Governors), year pages 1967-1992 and every **Record of Policy Actions** PDF | central-bank text before 1990, dated | 272 PDFs (one per meeting; 12-17 a year to 1978, 8 a year from 1981) 1967-1992, 178 MB, with a text layer (pdftotext reads about 300-400 words on the first two pages of the two checked); year pages also list Minutes of Actions, Memoranda of Discussion, Greenbooks, Bluebooks (not fetched) | The Board's page gives the release lag: Record "90 days (1967), then 45 days (1975), then about 30 days after the next meeting (1976)"; Memoranda, Greenbooks, Bluebooks and transcripts only after about five years (not real-time: never usable as a dose) | US government work, public domain (as data-wide-3 and fed-text-1 read it); `www.federalreserve.gov/robots.txt` is 404 (no rule) | 26 y (1967-1992) / 1 | fed-text-1's fixed hawkish-dovish word list, frozen, on the Record's directive paragraph, dated meeting + the stated lag, before T-bill and bond returns over the following month; a new era for a test that failed on 1994-2026 (W110), so prior low |
| 5 | **The CFO Survey** (Duke University, Federal Reserve Banks of Richmond and Atlanta), current and historical data | survey of expected stock returns | Quarterly 2001..2020Q1 (old Duke survey: expected S&P 500 return over 1 and 10 years, with low and high estimates; optimism; plans) and 2020..2026 (new survey: 12-month and 10-year expectations, survey open and close dates) | Answers not revised; survey dates given only from 2020 (before that a conservative lag rule, e.g. the quarter after the survey quarter, must be carded) | Richmond Fed terms: "hereby grants permission to reproduce written materials in which the Federal Reserve Bank of Richmond owns the copyright ... provided however, that reproduction is not for the purpose of private and/or commercial gain and ... appropriately credited" ([terms](https://www.richmondfed.org/terms_and_conditions)); no clause on scripts. robots: query strings, `/surveys/`, `/HTML/` and others; the `/-/media/` file path is not disallowed | 25 y / 1 | Greenwood-Shleifer (2014) "expectations high, returns low": CFO 1-year expectation before the next 4 quarters' US excess return, years after their sample (2012-2026) gating; F2 problem as Livingston (expectations follow past returns), so the card must answer it first |
| 6 | **TANKAN** (Bank of Japan), via the Time-Series Data Search API (launched 2026-02-18; an unofficial client reports no key; the Bank's separate API-use notice not yet read) | business expectations survey, Japan | Cached: only the current flat file `co.zip` (the latest few periods of 37,179 series codes, quarterly and half-yearly), not the history. The long history (business-conditions DIs, actual and forecast, from the 1970s `[memory: 1974]`) needs the API; series codes break at sample and industry-classification revisions (2004, 2010, 2018) | DIs are not seasonally adjusted and not revised, but at each sample revision the Bank restates the previous survey on the new basis; first-release values then need the release archive | BoJ copyright page: "The information included in the site may be copied or reproduced ... When copying or reproducing, the source, the Bank of Japan, should be explicitly credited"; commercial reproduction needs permission ([copyright](https://www.boj.or.jp/en/about/copyright.htm)); no clause on scripts. robots: `www.boj.or.jp` and `www.stat-search.boj.or.jp` both 404 (no rule) | about 50 y / 1 (Japan) | Large-manufacturer business-conditions DI change before the next quarter's Japanese equity return (our 13-market monthly set), kill-only; needs a short data lane on the API first |
| 7 | **Chronicling America** (Library of Congress), loc.gov API | dated newspaper text | Not fetched: the cached American Stories corpus (1774-1963, 30 GB) is built from these same page scans, so it adds little | OCR text dated by issue | LOC: "no more than 10 requests per minute"; "You should determine for yourself whether or not an item is protected by copyright or in the public domain" ([legal](https://www.loc.gov/legal/)); robots: `/search` and staff paths disallowed, `Crawl-Delay: 5`, no Claude rule | as American Stories | none new; use American Stories |

## What was looked for and not found free

| Asked for | Finding |
|---|---|
| Market-implied policy expectations before 1988 | Fed funds futures start October 1988. Before that the market instruments are Treasury-bill futures (from January 1976) and Eurodollar futures (from 1981); no free daily archive was found (exchange or vendor only; paid). The free market-implied path before 1988 is the Treasury curve itself: forward rates from the Board's fitted curve (cached since zc-curve-1, from 1961) and Treasury-bill yields. Survey forecasts of the bill rate: Livingston (cached) and the Survey of Professional Forecasters (from 1981). |
| Positioning before 1986 | Commitments of Traders were published monthly from 30 June 1962 (CFTC history page), but the CFTC's files start in 1986; no digitised copy found. |
| Fund flows with a long first-published history | Only behind a personal-use licence (P7) or in archived releases; nothing new and open. |
| Money and credit as first published after 1998, many countries | Z1 (terms unread) and Z2 (robots.txt disallows Claude agents). |
| Central-bank bulletins and newspapers outside the US | Z4-Z8, Z13, Z15: robots.txt unreadable or blocking, or terms unread. Bank of England and Swiss National Bank terms allow non-commercial reuse and their robots allow scripts, but no long online archive of bulletins was located in this pass (a guessed Bank of England Quarterly Bulletin path returned 404; the SNB archive is on site). |
| More surveys of expected returns | Z10-Z12 (paid, on request, or the P1 provider). |

Private or unreadable sources, by label (details in the private file): Z1 a real-time
revisions database from 1999 (terms unread); Z2 a euro-area real-time database
(robots.txt disallows Claude agents; person-only); Z3 a national consumer-confidence survey from 1982
(terms not found); Z4 a central bank's monthly reports from 1949 (anti-bot page instead of
robots.txt); Z5, Z6, Z13 three national newspaper archives (blocked or terms unread); Z7 a central
bank bulletin archive (robots.txt 403); Z8 a national statistics office's business surveys (robots.txt
disallows every data-file route); Z9 a national business-climate survey (terms unread); Z10 an analyst
expectations survey (access unverified); Z11 investor-confidence indices from the P1 provider; Z12
paid weekly sentiment surveys; Z14 an exchange's investor-type flows (terms not found, English
archive from 2016 only); Z15 a digital library of central-bank publications (terms forbid robots).

## Ranking for the lead (value per data-value-1, not adopted)

1. **EC consumer and business surveys (find 3).** The only find that brings both width and unseen
   years: about 12 European markets from 1985 with a published claim (consumer confidence predicts
   lower returns) whose sample ends around 2004, so 2005/2006-2025 are out of sample. Y 20 unseen years
   at N_eff 2-3 gives a mechanism-bar MDE of roughly IR 0.7-0.8; kill-only.
2. **Dallas Fed OECD money vintages (find 1).** First-published money for 23 countries 1962-1998.
   It turns R106 (JST, revised annual money, t -1.09) into an as-known quarterly test, but the idea
   is already dead twice (W106, R106): a cleaner negative at best. Higher value as the vintage
   source for any future macro-as-known gate outside the US (industrial production too).
3. **Philadelphia Fed factory survey (find 2).** 58 years of unrevised expectations, US only; a
   persistent dose, so about 50-120 effective months.
4. **FOMC Record of Policy Actions (find 4).** Dated text 1967-1992; extends fed-text-1 into a new
   era with a known release lag. W110 failed on 1994-2026; prior low.
5. **CFO expected returns (find 5) and TANKAN (find 6).** Short (25 y) or needing an API lane first.

## Follow-ups (not done here)

- WIDER: `tankan-api-1`: read the BoJ API manual (`stat-search.boj.or.jp/info/api_manual_en.pdf`) and its API-use notice first, fetch the large-manufacturer business-conditions
  DIs (actual and forecast) by script, record series-code breaks; descriptive only.
- WIDER: a gate card for find 3 (EC consumer confidence, 2006-2025 gating, Schmeling's sample end
  checked first), counted as a new mechanism.
- DEEPER: a descriptive lane that builds the Record-of-Policy-Actions release calendar (meeting date
  + the Board's stated lag; check a few against Federal Reserve Bulletin dates by hand) before any
  text gate.
- CoS browser: the items listed in the private file (Z1 terms, Z3 terms, Z8 terms; at most a few
  files each).
- Lead: Z2's host has a robots.txt that disallows Claude agents; data-wide-3 counted one request to
  that host (its euro-area surprise row). Check whether any cached file came from it.

## Requests made

robots.txt: 29 copies from 27 hosts (in the cache's `robots/`, own manifest). Terms and index pages: dallasfed.org 4,
philadelphiafed.org (terms 404 at the URL tried; the quote is money-growth-1's), richmondfed.org 2,
boj.or.jp 4, stat-search.boj.or.jp 1, commission.europa.eu 1, economy-finance.ec.europa.eu 2,
federalreserve.gov 3, minneapolisfed.org 1, bankofengland.co.uk 2, snb.ch 3, oecd.org 2 (403),
newyorkfed.org 1, loc.gov 1, and the hosts of Z3 4, Z9 1, Z10 1 and Z14 3. Data: the manifest
(381 files, 209 MB, no request refused). No request to the old price host, to the retired US macro
data service (P8) or to the US options exchange's index files (P10); no account, key or payment.

ECB data API host: no agent calls `data-api.ecb.europa.eu` (its robots.txt disallows Claude agents;
CoS ruling 2026-12-08). This lane saved only its robots.txt (the 301 answer and the followed copy, in
`robots/`); no data file in this lane's cache came from that host (manifest hosts checked), so nothing
here needs quarantine.

## Status updates

- 2026-12-08 (lead, after the 11:42 UTC data ruling): Z1 is the OECD Main Economic Indicators
  Original Release Data and Revisions Database. OECD data is now ruled open with attribution, so
  Z1 is no longer "private until its terms are read" and may be named (cite the OECD). Direct OECD
  downloads are by hand only: no agent (browser agent included) fetches from OECD hosts; a person
  downloads the files and they land in the cache like other hand downloads.
- 2026-12-08 (tankan-api-1, PR #463): find 6 followed up. The API's use notice has been read:
  anyone may use it, no key or account is needed, no rate number is given (only "excessive
  access" is banned), and the source passes the test. The 372 business-conditions DI series are
  cached: large manufacturers 1974 Q2-2026 Q3, small manufacturers from 1967 Q3. The API holds
  first-release values at every sample revision checked (2004-2026) but no release dates; the
  Bank's archive gives release dates from the March 2004 survey on. No idea sketch was added
  (one market, mechanism-bar chance at most about 12% at plausible sizes). Record
  [tankan-api-1.md](tankan-api-1.md).
