# Keyless alternatives to Yahoo Finance for the daily runner (yahoo-alt-1, 2026-12-07)

Status: done 2026-12-07. The plan ("Why" to "Method") was pushed before the first request
(commit cf3e3e9); the findings and the recommendation follow it. Recommendations 1 (bill rate:
Treasury primary, H.15 fallback) and 5 (remove Stooq) were built by eng-runner-1 the same day
(DECISIONS, 2026-12-07); 2-4 stay open.

## Why

The daily runner asks `query1.finance.yahoo.com` for four things (`src/grimstrade/sources.py`,
`rates.py`, `intraday.py`). That host's robots.txt disallows all agents (lead call 2026-12-07),
so the project should know what it would use instead. This is decision support for the owner:
no runner code changes here.

## What the runner needs (from the code)

1. Daily OHLC bars for SPY, QQQ, GLD, TLT: **raw** prices (split-adjusted, NOT dividend-adjusted;
   DECISIONS 2026-11-11), settled after the close, appended once and never rewritten.
2. Distributions per unit with their **ex-date** (DECISIONS 2026-11-17, audit G4).
3. The 13-week T-bill **bank discount** rate per session (^IRX's convention; the Treasury CSV is
   already the second source, DECISIONS 2026-11-24).
4. 1-hour bars for the same four ETFs (`intraday.py`, collected, never published, read by nothing
   that trades or scores).

BTC and ETH come from Kraken and Coinbase and are out of scope.

## Method (fixed before the first request)

- Per host: read robots.txt and the terms of use first. A path that robots.txt disallows is not
  requested. A source that needs a key or an account (even a free one) is listed as excluded and
  not tested.
- At most a handful (<= 5) of test requests per allowed host, from this desktop, with a generic
  User-Agent and no contact e-mail. Caveat: the runner fetches from GitHub Actions (US IPs); a host
  that answers here may still block Actions, and the other way round.
- Per candidate: what it covers of needs 1-4, history length, adjustment (raw / split / dividend),
  timeliness (when a session's value appears), failure modes (bot checks, rate limits, format
  changes), terms (automated use, storing, publishing on the public record branch).
- Candidates named in the brief: Stooq, US Treasury (bill rates), FRED (DTB3), Nasdaq Data Link
  free tier, Alpha Vantage, issuer pages for ETF distributions. Others added if found keyless.

## Findings

All requests 2026-12-07, 14:00-14:40 UTC, from a local machine (not from Actions). Per-host request
counts are at the end. robots.txt "disallow" below means the path the runner would use is
disallowed for `User-agent: *`.

| Source | Covers | robots.txt | Terms (automated use; storing; publishing) | Key | Test result | History | Adjustment / units | Timeliness seen | Failure modes | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| Yahoo chart API (today) | 1, 2, 3 (^IRX), 4 | disallow all | database/archive and redistribution forbidden (DECISIONS 2026-11-13) | no | not requested (lead rule) | decades | raw split-adjusted OHLC; dividends per unit, 3 decimals | bars by the next 03:4x UTC run | unofficial; 429 without browser-like UA | in use; robots conflict |
| Stooq CSV (`sources.py` fallback) | 1 | **disallow all** (only Bingbot, Googlebot allowed) | not read (robots already excludes it) | no | not requested here; 2026-11-12 probe got a JavaScript bot check; **the runner itself asks it** whenever Yahoo has no new session (4 requests on 4 of the 8 runs 2026-11-30 to 2026-12-07, each answered with the bot-check page from Actions) | decades | believed split+dividend adjusted (unverified) | - | bot check; robots | **exclude; remove the fallback** (it never served a stored row: 0 `stooq` lines in `data/sources.jsonl`) |
| US Treasury Daily Bill Rates CSV (`home.treasury.gov`) | 3 | allow all | US government work; site policy page sets no reuse limit | no | 200, 19 KB, 230 rows for 2026 | one CSV per year (start year not checked) | "13 WEEKS BANK DISCOUNT", same convention as ^IRX, 2 decimals | latest row 2026-12-03 at 14:33 UTC Mon 2026-12-07: **Fri 2026-12-04 not yet published** | late days; no row on bond-market holidays when ^IRX prints | **use as primary** (already coded as the fallback) |
| Fed H.15 (`federalreserve.gov`, release page and Data Download Program CSV) | 3 | no robots.txt (404) | Federal Reserve Board data, public domain | no | release page 200: 3-month secondary market 4.22 on 2026-12-03 (Treasury 4.22, Yahoo 4.213) | DDP: daily since 1954 | secondary-market discount basis (the series FRED calls DTB3), 2 decimals | one business day behind by design (H.15 posts the prior day at 16:15 ET) | DDP series id must be picked once in its form | **fallback for 3** |
| FRED / ALFRED (`fredgraph.csv?id=DTB3`) | 3 | allow (crawl-delay 1 s; 2 s on ALFRED) | **forbids** scraping ("Don't do any data mining, scraping or extraction") and to "store, cache, or archive" FRED content; the API needs a key | no for CSV | robots answered only to urllib's default UA (generic UA timed out) | 1954 on | as H.15 | as H.15, plus FRED's own lag | CDN resets some User-Agents | exclude for the runner (use H.15 at the source instead) |
| Nasdaq Data Link (`data.nasdaq.com`) | 1, 2 | **disallow** `/api/*.csv`, `*.json`, `*.xml` | - | yes | not requested | - | - | - | - | exclude (key and robots) |
| nasdaq.com quote API (`api.nasdaq.com`) | 1, 2, 4 (today only) | **disallow all** | - | no | not requested | - | - | - | - | exclude |
| Alpha Vantage | 1, 2 | no robots.txt | - | **yes** (docs: `apikey` required; daily adjusted is premium) | not requested | - | - | - | - | exclude (key) |
| Cboe delayed quotes / index history (`cdn.cboe.com` -> `cdn-api.cboe.com`) | 1, 3 (IRX), 4 | no robots.txt (S3 403) | website terms: one copy for personal non-commercial use; no storing "in an electronic retrieval system", no publishing; reuse of Cboe data needs a signed licence | no | 307 to `cdn-api`, then **403 Cloudflare "you have been blocked"** | - | - | - | Cloudflare bot block | exclude |
| WSJ / MarketWatch CSV download | 1 | **disallow all** | - | no | not requested | - | - | - | - | exclude |
| SSGA historical distributions xlsx (SPY; SPDR funds) | 2 (SPY) | allowed | no clause on automated access; "may not be reproduced, copied or transmitted ... without ... express written consent" | no | 200, 588 KB xlsx, 13.5k rows, all SPDR funds | SPY from 1993-03-19, 136 ex-dates | per unit, 6 decimals; ex, record and pay date; income and capital gains columns | newest SPY row 2026-09-18 (next ex-date due mid-December: delay after an ex-date unknown) | one large file for 4 numbers a year; layout may change | usable for SPY; terms unclear for publishing |
| iShares product page (TLT) | 2 (TLT) | allowed (only `*.dl`, search, sign-on disallowed) | BlackRock terms **forbid** "any robot, spider ... automatic device ... to search, monitor or copy this Website" without permission; personal non-commercial use only | no | 200, 2.1 MB HTML; distributions embedded as JSON (`dataPointsByNameMap.exDate` ...) | TLT from 2002-09-03, 292 ex-dates | per unit, 6 decimals; income, capital gains, return of capital | **2026-12-01 ex-date listed; the record still lacked it after the 2026-12-07 03:43 UTC run** | scraping a 2 MB page; layout may change | exclude for automation (terms) |
| Invesco (QQQ) | 2 (QQQ) | allowed for pages; the data host `dng-api.invesco.com` answers 401 to robots.txt | not read | no | product page has no download link; numbers come from an undocumented internal API, not requested | - | - | - | - | no documented keyless file found |
| GLD | 2 | - | - | - | - | - | GLD pays no distributions | - | - | nothing needed |
| Free-account APIs (Alpaca free plan, Tiingo, Polygon/Massive, Twelve Data, EODHD, FMP, Finnhub) | 1, 2, 4 | - | vendor licences; most forbid redistribution | **yes** | not requested (keys excluded by the brief) | Alpaca: SIP history from 2016, minute bars | raw bars, corporate actions as separate events (Alpaca) | - | key in Actions secrets; account terms | outside this survey; see recommendation |

Checks against the record (cached files on `paper-trail`, read as they are; no new Yahoo request):

- **Distributions.** SSGA vs the record's SPY rows (8 ex-dates 2024-12-20 to 2026-09-18): same
  ex-dates, largest amount gap 0.00048 (Yahoo rounds to 3 decimals). iShares vs the record's TLT
  rows (23 ex-dates 2024-12-18 to 2026-11-02): same ex-dates, largest gap 0.00047. The issuer page
  also had TLT's 2026-12-01 ex-date (0.325283), which the record does not have yet (all stored
  dividends were written in one commit on 2026-11-25; none since). Not a failed fetch (review
  check): no run logged a dividend problem (`ledger/problems.jsonl` has never existed on
  `paper-trail`; no `dividends FAILED` line in the Actions logs 2026-11-30 to 2026-12-07), and
  TLT's bars run to 2026-12-04, so `append_dividends` did not hold it back. Yahoo's answer did not
  list it. Whether Yahoo lists it late (the next run then catches up) or never: a follow-up.
- **Bill rate.** Record (Yahoo ^IRX) vs Treasury, 2026, 231 common days: Yahoo minus Treasury
  mean -0.013, median -0.010, largest 0.063 percentage points; 92.6% within 0.03 (DECISIONS
  2026-11-24 found the same on its own span). Days only Yahoo has in 2026: 2026-10-12 and
  2026-11-11 (bond market closed) and 2026-12-04 (Treasury late, above).

## Recommendation (owner decision)

1. **Bill rate (need 3): drop Yahoo, no loss.** Make the Treasury CSV primary (already coded,
   public domain, robots allow all) and add Fed H.15 (Data Download Program CSV, public domain)
   as the fallback for days the Treasury is late. FRED is not a good fallback for the runner: its
   terms forbid scraping and storing. Mind that the record's `rates.csv` would change source mid-way
   (gap ~0.01 points, logged per row in `sources.jsonl` as today).
2. **Daily bars (need 1): no keyless source found that robots.txt allows, the terms allow and a
   script can reach.** Stooq and the Nasdaq/WSJ endpoints are robots-disallowed, Cboe blocks
   scripts, the rest need a key. The owner chooses between (a) keeping Yahoo knowingly (robots
   and terms conflict, as now) and (b) a free-account official API with the key in an Actions
   secret (Alpaca's free plan is the candidate `docs/data-sources.md` 3.2 already names). Either
   way the public `paper-trail` branch republishes vendor bars; most vendor licences forbid that,
   so (b) needs its licence read for exactly that point before sign-up.
3. **Distributions (need 2): no complete keyless set.** SPY from the SSGA xlsx works (terms
   unclear on republishing); TLT's issuer forbids automated access; QQQ has no documented
   download. With (b) above, the same vendor's corporate-actions data would cover all three.
4. **Hourly bars (need 4): none keyless.** If Yahoo goes, the ETF hourly series stops (or comes
   from the same free-account API). `INTRADAY_COLLECT=off` turns off all series, crypto included:
   a per-series switch would be a small code change.
5. **Remove the Stooq fallback now** in a runner change: robots.txt disallows it for scripts, it
   shows a bot check, and it never served a stored row, yet `fetch_from` asks it on every run that
   finds no new session at Yahoo (weekends, holidays, a second run the same day).

Caveat: all tests ran from a local machine; the runner fetches from GitHub Actions (US IPs), where
a host can answer differently (both ways).

## Requests made

robots.txt was read first on every host. Counts include robots.txt and terms pages.
stooq.com 1, home.treasury.gov 3, fred.stlouisfed.org 3 (one timed out), alfred.stlouisfed.org 1,
data.nasdaq.com 1, api.nasdaq.com 1, www.nasdaq.com 1, www.alphavantage.co 2, www.cboe.com 4,
cdn.cboe.com 3, cdn-api.cboe.com 2, www.ssga.com 5, www.invesco.com 3, dng-api.invesco.com 1,
www.ishares.com 2, www.blackrock.com 1, www.federalreserve.gov 2, www.spdrgoldshares.com 1,
www.wsj.com 1, www.marketwatch.com 1. No Yahoo host. Downloads about 3 MB in all, kept in a
scratch folder, nothing committed. Generic User-Agent, no contact address.
