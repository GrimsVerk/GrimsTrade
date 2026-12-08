# Data sources for GrimsTrade

## The runner's data path (design, lane `data-exit-1`, 2026-12-07; vendor-neutral 2026-12-08)

Status: built and **dormant**. Nothing changes until the Actions secret `MARKETDATA_API_KEY` is
set; with it absent the daily job runs exactly as before (dry run below). Why it exists: the
keyless source the runner uses for ETF bars disallows scripts in its robots.txt and its terms
forbid building a database from its data (lead call 2026-12-07; DECISIONS 2026-11-13), and
yahoo-alt-1 found no keyless allowed source for ETF daily bars. The owner's rule of 2026-12-07:
data sources only as robots.txt and the terms allow, never keep a disallowed use. So this is the
allowed setup, ready for the owner to switch on with one account.

Owner rules of 2026-12-08 that shape it: never delete data; downloaded data never goes on GitHub
(`paper-trail` included); a source that is not fully free and open is never named on GitHub,
only by its opaque id. The account-and-key feed here is **private data source P2**: its name,
host, endpoints, plan and licence text are in the private registry, not in this repo.

### What the runner needs and where each comes from

| Need | Today (secret absent) | With `MARKETDATA_API_KEY` |
|---|---|---|
| ETF daily bars SPY, QQQ, GLD, TLT (raw, split-adjusted, not dividend-adjusted) | today's keyless sources (`sources.SOURCES`) | **P2**, free tier: consolidated daily bars, split-adjusted, each request ending 20 min before now (the free tier serves consolidated history only for requests ending 15+ min ago). No keyless ETF source. |
| ETF distributions (per unit, ex-date) | today's keyless source | **P2**: cash distributions per unit on the ex-date; ex-dates after today are left out. |
| BTC, ETH daily bars | the crypto exchanges (keyless) | unchanged |
| 13-week T-bill rate | US Treasury Daily Bill Rates CSV, Fed H.15 for days the Treasury lacks (#395) | unchanged (both public domain) |
| ETF 1-hour bars (collected, never read by trading or scoring) | today's keyless source | **P2**, 1-hour bars, same feed and adjustment |
| crypto 1-hour bars, futures funding and open interest | the crypto exchanges (keyless) | unchanged |

Fund issuers' distribution files were checked by yahoo-alt-1 and are not usable for all three
payers (a consent clause, a ban on automated reading in the terms, no documented file; GLD pays
none), so this design fetches **nothing** from any issuer site. SEC filings are no daily route
either (semi-annual, weeks late). So distributions come from the same licensed source as the
bars, whose licence covers automated use.

### Why P2 (licences read 2026-12-07; robots.txt of every host read first)

Six free tiers of account-and-key vendors were compared (the comparison is in the private
registry). P2 was chosen because its licence is the only one that says in writing what may be
done with results derived from its data. In short (exact clauses in the private registry):
- personal, non-commercial use; storing allowed while the agreement runs;
- no redistribution of its market data, which includes any derived data that can be used to
  identify or recalculate it, in any form, delayed or aggregated;
- own outputs (analyses, signals, research) may be used and published for any lawful purpose if
  they contain none of its data and cannot be used to identify, recalculate, reverse engineer or
  substitute for it, subject to any restriction in its product terms (not read yet);
- its data must not be made available to AI tools nor used to train, fine-tune, evaluate or
  distill any AI tool or machine-learning model;
- on termination, stored copies must be deleted within a few business days.

The runner-up (another vendor's free tier, also in the registry) is the switch if P2's
consolidated feed is refused. The crypto exchanges' terms let their prices be fetched for our own
use but forbid redistribution, so the private record below covers crypto bars too.

Points to watch, each checked on the first run with the secret:
- **Consolidated feed for a free account.** One P2 page says free accounts get only a
  single-exchange feed, another that consolidated history is free once 15+ min old. The code asks
  for the consolidated feed only and has **no single-exchange fallback** (such bars have other
  opens and closes). If refused, the ETF fetch fails like a source that is down (problem lines,
  nothing stored), and the fix is the runner-up vendor (follow-up), not the single-exchange feed.
- **AI tools**: P2's data must not reach AI tools or ML training. The private store lives only
  inside Actions caches of this repo; no agent reads it, research and the RL work never use it.
- **Termination** clashes with the owner's rule "never delete data": the licence would require
  deleting the private store within days of closing the account. Owner's call before any
  termination; the account is free and need never be closed.
- **Who can read the store.** A workflow run for a pull request can restore caches of the
  default branch, and a fork's pull request runs the fork's own workflow file. So "nobody outside
  can download it" holds only while pull requests are limited to collaborators (repo setting,
  owner's; same exposure as the hourly store) and outside contributors' runs need approval.

### What is stored where (the record split)

With the secret set, downloaded numbers leave the public `paper-trail` branch from the switch day
on (owner rule 2026-12-08: downloaded data never goes on GitHub):

| File | Today | With the secret |
|---|---|---|
| `data/bars/*.csv` (all six symbols), `data/dividends.csv`, `data/revisions.jsonl` | on `paper-trail` | frozen on `paper-trail` as they were on the switch day (history not rewritten); new lines go to the **private store**, an Actions cache `record-private-<run>-<attempt>` that nobody outside can download (same reasoning as the hourly store, DECISIONS 2026-11-13) |
| `data/digests/<file>.sha256` | - | on `paper-trail`, append-only: one HMAC-SHA-256 per private line, in order |
| `ledger/decisions.jsonl` | weights, `prices` (closes seen), `data_through`, reason | the same without `prices` |
| `data/rates.csv` (Treasury, public domain), `data/sources.jsonl` (dates and source ids; P2 is `p2`), `ledger/*`, `state/*`, `reports/*` | on `paper-trail` | unchanged **for now: `state/*` and `reports/*` must change before the switch** (below) |

The digests are keyed (HMAC; the random key lives only in the private store as `digest.key`)
because a plain hash of a price row could be checked against the source's data by anyone holding
it, and P2's outputs must not be usable "to identify" its data. What they still do: the private
store can't be changed after the fact without the next run noticing, because each day's commit
on `paper-trail` fixes the digests of the lines that run stored.

The daily job (`.github/workflows/daily.yml`, steps skipped when `PRIVATE_RECORD` is not `true`):
1. restore the newest `record-private-` cache into `private/`;
2. `python -m grimstrade.publish overlay`: put the private lines back under `trail/`, **refusing**
   (the run is skipped, the job fails) unless each private file continues the public file and its
   extra lines match the digests in order. Lines past the digests (a run whose push failed after
   the store was saved) are left out of today's run (they stay in the older cache entry); the next
   fetch brings those days again;
3. the run, unchanged, on the full record (every check and replay sees every bar);
4. `publish split`: copy the private files into `private/`, append the digests of the new lines,
   put the public files back as the branch has them;
5. save the store as a new cache entry, **before** the record is pushed (so every digest on the
   branch has its line in a saved store), then ask GitHub that the entry exists (`gh cache list`):
   `actions/cache/save` only warns when a save fails, so its step's success proves nothing;
6. commit and push only if the store was saved, after `publish guard` confirms no private file
   differs from the branch's version.

### Failure policy

- A source answer that fails: a problem line, the run goes on, the next run catches up
  (unchanged rule). No silent fallback to a keyless or single-exchange source while the secret is
  set.
- A malformed secret (not `<key id>:<secret key>`) or a missing or malformed
  `MARKETDATA_API_CONFIG`: the run stops with an error that shows neither value.
- A private store that is missing, short, changed or without its key while digests exist: the
  record stops (overlay refuses) rather than run on doubtful bars. Recovery is a documented
  correction, not built yet: rebuild the store by refetching the days from P2 and keeping only
  lines whose digests match; days that no longer match are listed and the owner-visible report
  says so. GitHub deletes a cache entry not read for 7 days: a daily job that stops for a week
  loses the store (the same exposure the hourly store accepts).

### Open points for the lead (technical; agents decide)

- **Published state recalculates P2's prices: must be fixed before the secret is set** (review
  of #398, 2026-12-08), required both by P2's licence (derived data that can recalculate its
  data counts as its data "regardless of form, delay, aggregation"; redistribution covers
  "derived, delayed" forms, so a publication delay is no fix) and by the owner's rule that
  downloaded data never goes on GitHub. `state/portfolio.json` gives buy_hold_spy's close exactly
  ((equity - cash) / units; the review's dry run with synthesized bars recovered the stored close
  to the cent), its cash/units changes give fill prices (opens), cash jumps give distributions;
  the reports' daily USD equity, with units already public, gives each close to about 5 cents.
  Required in private mode: no cash, units or equity in the public state; no daily per-book USD
  equity or returns in the public reports (coarse aggregates at a slow cadence only, the lead's
  call); crypto books likewise; no downloaded number in problem lines or the public Actions log
  (`data.append` jump, `append_dividends`, `reconcile` fill price). No P2 data feeds the RL work.
  Read P2's product terms (in the registry) before the switch. Queued in `next-steps.md`.

### The switch

Two secrets: `MARKETDATA_API_KEY` = `<key id>:<secret key>` of the private market-data account
(issued together; the job derives `PRIVATE_RECORD` from this one alone), and
`MARKETDATA_API_CONFIG` = P2's endpoints as one JSON object (`marketdata.endpoints`; the value to
paste is in the private registry). The run steps get both as environment variables;
`marketdata.authorize` registers the key as request headers for the configured host only
(`sources.HEADERS`, unredirected), so it never appears in a URL, a log line or an error message.
Removing the key switches everything back to today's path on the next run; the digests and
frozen files stay on the branch, and the private store's lines would then be missing from the
public bars, so switching back is a record break to note in DECISIONS, not a free toggle.

### Dry run (2026-12-07, re-run 2026-12-08 by the review; local, offline, nothing pushed)

Scratch clones of `paper-trail` (tip "Daily run 2026-12-07T03:43Z"), fixed clock
2026-12-07T21:30Z, a frozen mirror of the repo's branches (the tries count reads them). Run A:
`main`'s code, secret absent, recorded answers replayed (every request to the disallowed keyless
hosts refused locally instead of sent). Run B: this branch's code, secret absent, the same
answers. Result: the same requests in the same order; stdout, stderr, the hourly store and every
record file byte-identical (checked against `main` before and after #395). Run C: this branch,
secret set to a dummy value, P2 answers synthesized (no P2 request): ETFs stored from `p2`, the
rate from the Treasury, decisions without `prices`, `guard` empty, and the commits touched only
digests, `sources.jsonl`, ledger, state and reports, never a bar file; a bar line injected after
`split` made `guard` refuse (exit 2), a changed private line made `overlay` refuse.

## Data scout catalogue (data-search-1, 2026-11-12)

Data scout run `data-search-1`, 2026-11-12. Every "probe" line is a real fetch made that day from
a local test machine, not a GitHub runner. GitHub Actions runners have US IPs; where that
matters it says so. No keys, accounts or payments were used.

## Summary for the owner (read this first)

- **2026-12-08: P8 are retired** (their terms forbid caching): take each series
  from its publisher; see "Private dataset P8" in section 5. P8 advice below is history.
- **Yes, there is much more free data.** The biggest win is **1-minute crypto bars**: free and
  keyless, BTC back to 2012 (Bitstamp), 2013 (Bitfinex), 2015 (Coinbase), and hundreds of coins
  since 2017 (Binance bulk files). For BTC that is ~6 million bars instead of ~4,000 daily ones.
  This is the data an RL agent needs.
- **Crypto "derivatives" data is free too**: funding rates (what longs pay shorts), open interest
  and the Deribit volatility index (DVOL). One catch: Kraken Futures only serves the **last 12
  months**, so we should start saving it daily **now**, or lose it.
- **Stock/ETF intraday is the hard part.** Free and keyless: Yahoo hourly bars for the last ~2
  years only (a rolling window, so again: start saving now). Longer minute history (since 2016)
  needs a free P2 account, which only you can create.
- **Long daily history is easy**: S&P 500 since 1927 (Yahoo), factor returns since 1926 (Ken
  French), monthly S&P since 1871 (Shiller), 10-year yield since 1962 and US equity implied-volatility index (P10 a) since 1990 (P8).
- **Macro without cheating**: P8's sister site P8 vintage gives each number **as it was known on a
  past date** (keyless, verified). That lets the agent use macro data with no look-ahead.
- **Two warnings.** (1) P9, the former backup ETF source, shows a JavaScript bot check and its
  robots.txt disallows scripts: the fallback was removed from `sources.py` on 2026-12-07. (2) The repo is public; most exchange data
  terms forbid re-publishing raw data. Big raw files should live in a local, git-ignored cache that
  a script can rebuild, not in git.
- **Nothing here needs money.** Cheap paid options are listed at the end for you to decide.
- **Recommended first three to add**: (1) intraday bars (Coinbase 1-min crypto + Yahoo hourly ETFs),
  (2) crypto funding rates and open interest, (3) P8 macro with vintages.

## How to read the entries

Fields: **What / Assets / Granularity / History / Access / Key / Cost / Licence / US runner /
Reliability / Probe / Verdict.** "US runner" = can a GitHub Actions job fetch it. "Commit?" in
Licence is about the public repo. Verdicts: **ADD** (first wave), **LATER**, **SKIP**.

Rule of thumb for all exchange data: storing it locally for our own research is fine; re-publishing
raw bulk data in a public repo is not clearly allowed by any exchange's terms. The repo already
commits small daily bars on `paper-trail`; that is low-risk in practice, but minute data should not
be committed raw (size and terms). Owner's call if you want to change the current daily practice.

---

## 1. Intraday crypto history

### 1.1 Binance bulk archive (data.binance.vision)
- **What:** official public S3 archive of Binance spot and futures data, monthly and daily zips with
  `.CHECKSUM` files.
- **Assets:** every Binance spot pair (BTCUSDT, ETHUSDT, SOLUSDT, ... hundreds), plus USD-M and
  COIN-M futures.
- **Granularity:** klines 1s / 1m / 5m / ... / 1d; raw `trades` and `aggTrades` (tick level).
- **History:** spot BTCUSDT from 2017-08; other coins from their listing.
- **Access:** plain HTTPS file download, no rate limit published (CloudFront). ~2 MB per coin-month
  for 1m klines (estimate); BTC 1m 2017-2026 ≈ 0.2-0.3 GB zipped. Trades are far larger (GBs/month).
- **Key / Cost:** none / free.
- **Licence:** Binance Terms of Use; local research use is the intended use, re-publishing raw data
  is not granted. **Do not commit raw.**
- **US runner:** **unknown.** The archive is S3/CloudFront, not `api.binance.com` (which returns 451
  to US IPs). Not testable from here. Not needed: backfill is a one-off local run.
- **Reliability:** high; files are immutable, with checksums.
- **Probe 2026-11-12:** `HEAD .../spot/monthly/klines/BTCUSDT/1m/BTCUSDT-1m-2017-08.zip` -> 200,
  595,271 bytes, AmazonS3.
- **Verdict: ADD (second wave)** for breadth: many coins for RL training. Prices are USDT, not USD,
  and Binance is not our trading venue, so use it for training, and Coinbase/Kraken for the
  live/test record.

### 1.2 Coinbase Exchange candles API
- **What:** public REST candles, the same API `sources.py` already uses for daily bars.
- **Assets:** all Coinbase USD pairs (BTC-USD, ETH-USD, SOL-USD, ...).
- **Granularity:** 1m, 5m, 15m, 1h, 6h, 1d.
- **History:** BTC-USD 1m from 2015-07-20 (verified); ETH-USD from 2016 (listing).
- **Access:** 300 candles per request; public limit ~10 req/s. BTC 1m full backfill ≈ 20,000
  requests ≈ 1 hour at a polite 5 req/s. Gaps: minutes with no trades are simply missing.
- **Key / Cost:** none / free.
- **Licence:** Coinbase market data terms; same status as today's daily bars. Don't commit raw 1m.
- **US runner:** yes (US exchange; already used from Actions).
- **Reliability:** good; occasional 429s, needs retry with backoff.
- **Probe 2026-11-12:** `/products/BTC-USD/candles?granularity=60&start=2015-07-21T00:00Z` -> 200,
  11 one-minute candles at ~279.9 USD.
- **Verdict: ADD (first wave).** USD prices, same venue family as our record, reachable from
  Actions, so one source serves backfill and daily append.

### 1.3 Bitstamp OHLC API
- **What:** public REST OHLC of one of the oldest exchanges.
- **Assets:** BTC/USD, ETH/USD, a few dozen USD/EUR pairs.
- **Granularity:** 1m to 3d (`step` in seconds).
- **History:** BTC/USD from 2011-2012 (probe returned 2012-01-01 bars).
- **Access:** up to 1,000 candles per call; ~8,000 calls per 10 min allowed (docs, from memory).
- **Key / Cost:** none / free.
- **Licence:** exchange terms; don't commit raw.
- **US runner:** yes (Bitstamp serves US customers).
- **Reliability:** good. Early years are thin: zero-volume minutes are forward-filled at the last
  price (seen in the probe), so filter those.
- **Probe 2026-11-12:** `/api/v2/ohlc/btcusd/?step=60&start=1325376000` -> 200, 3 bars at 4.58 USD,
  volume 0.
- **Verdict: LATER.** Longest BTC intraday series (adds 2012-2015 incl. the Mt. Gox era) and a
  second source to cross-check Coinbase.

### 1.4 Bitfinex candles API
- **What / Assets:** public v2 candles; BTC, ETH and many USD pairs.
- **Granularity / History:** 1m to 1M; BTC from 2013-04-01 (verified).
- **Access:** up to 10,000 candles per call, ~30 req/min limit.
- **Key / Cost / Licence:** none / free / exchange terms, don't commit raw.
- **US runner:** probably yes for public data (Bitfinex bars US customers, not public endpoints);
  not verified.
- **Probe 2026-11-12:** `/v2/candles/trade:1m:tBTCUSD/hist?start=2013-01-01` -> 200, first bar
  2013-04-01 at 93.25.
- **Verdict: LATER** (cross-check source; Bitstamp is longer).

### 1.5 Kraken trades API and Kraken bulk files
- **What:** `/0/public/Trades` returns the full tick history paged by `since`; Kraken also publishes
  downloadable OHLCVT and trade zips (Google Drive link in their support article "Downloadable
  historical OHLCVT data"). The OHLC API itself only returns the last 720 candles.
- **Assets:** all Kraken pairs. **History:** XBT/USD trades from 2013-10-06 (verified).
- **Access:** 1,000 trades per call, ~1 call/s: the full BTC tick history would take days. The
  bulk zips are the practical route (Drive download, not probed).
- **Key / Cost / Licence:** none / free / exchange terms, don't commit raw.
- **US runner:** yes (already used).
- **Probe 2026-11-12:** `Trades?pair=XBTUSD&since=0&count=3` -> 200, first trade 1381095256
  (2013-10-06) at 122.00.
- **Verdict: LATER.** Our trading venue for crypto fees, so the best match for the gym, but the
  bulk path needs a manual Drive download; Coinbase gives the same bars more simply.

### 1.6 Bybit public archive (public.bybit.com)
- **What:** daily trade CSVs for Bybit perps/spot since 2019-2020.
- **Probe 2026-11-12:** `HEAD /trading/BTCUSDT/BTCUSDT2020-03-25.csv.gz` -> 200, 121 KB.
- **US runner:** no (Bybit blocks US IPs). Local runs only.
- **Verdict: SKIP for now** (Binance archive covers the same ground, larger).

### 1.7 BitMEX public archive and API
- **Probe 2026-11-12:** `public.bitmex.com/data/trade/...` -> 302 to the home page;
  `www.bitmex.com/api/v1/funding` -> 403 "Request blocked".
- **Verdict: SKIP** (the API refused the probe; would have had funding since 2016).

## 2. Longer and wider daily history

### 2.1 Yahoo chart API (already used)
- **What:** `query1.finance.yahoo.com/v8/finance/chart`. Assets: all ETFs, stocks, indexes (`^GSPC`,
  `^DJI`, `^IXIC`, P10 a's symbol, ...), FX, futures.
- **History:** `^GSPC` firstTradeDate 1927-12-30 (verified in the response metadata).
- **Access:** unofficial; returns 429 to clients without a browser-like User-Agent (probe with a
  plain curl client -> 429). The existing `sources.py` fetcher already handles this.
- **Key / Cost:** none / free. **Licence:** Yahoo terms forbid redistribution; personal use only.
- **US runner:** yes (in use). **Reliability:** medium: unofficial, can break or rate-limit.
- **Probe 2026-11-12:** `^GSPC` for Jan 1928 -> 200 with bars.
- **Verdict: ADD (cheap)** more symbols: indexes back to 1927 for the long-horizon investing agent,
  plus the BACKLOG ETFs (IWM, EFA, ...). Adjusted closes for dividends come from the same call.

### 2.2 P9
- **Probe 2026-11-12:** P9's CSV endpoint for the S&P 500 -> 200 but the body is an HTML page "This site
  requires JavaScript to verify your browser". P9 has added a bot check.
- **Verdict: excluded.** robots.txt disallows all agents but two search engines. The ETF fallback
  in `sources.py` was **removed 2026-12-07** (eng-runner-1; DECISIONS of that day); it had never
  served a stored row.

### 2.3 Ken French Data Library
- **What:** Fama-French factors (market, size, value, momentum, ...) and industry/size portfolios.
- **Granularity / History:** daily from 1926-07, monthly from 1926.
- **Access:** zip of CSV, ~180 KB for daily 3 factors. **Key / Cost:** none / free.
- **Licence:** freely published for research; no explicit licence. Small: commit with a citation
  is low-risk, but keep it in the cache to be safe.
- **US runner:** yes (Dartmouth, US). **Reliability:** high, updated monthly.
- **Probe 2026-11-12:** `HEAD F-F_Research_Data_Factors_daily_CSV.zip` -> 200, 178,326 bytes,
  last-modified 2026-10-27.
- **Verdict: ADD (investing agent)**: ~100 years of daily market returns incl. 1929 and 1970s.

### 2.4 Shiller "Irrational Exuberance" data
- **What:** monthly S&P price, dividends, earnings, CPI, 10-year rate, CAPE since 1871.
- **Probe 2026-11-12:** `HEAD .../ie_data.xls` -> 200 (Excel, last-modified 2024-09-04: updates
  may have stopped).
- **Verdict: LATER (investing agent)**, monthly only, and possibly no longer updated.

### 2.5 P8 daily market series (RETIRED 2026-12-08: see "Private dataset P8" in section 5)
- P8 (keyless `P8 graph CSV?id=`) has `DGS10` 10-year yield from 1962-01-02 (verified), `US equity implied-volatility index (P10 a, P8 copy)`
  from 1990-01-02 (verified), `DTWEXBGS` dollar index, `DCOILWTICO` oil, gold was removed. See 5.1.

## 3. Intraday ETF / stock history

### 3.1 Yahoo intraday
- **What:** same chart API: 1h bars for ~730 days, 5m/15m for 60 days, 1m for 7-8 days. A rolling
  window: older bars disappear.
- **Probe 2026-11-12:** `SPY range=730d interval=1h` -> 200, 5,099 bars, 2023-12-14 to 2026-11-11.
- **US runner:** yes. **Licence:** as 2.1.
- **Verdict: ADD (first wave), time-sensitive.** Every day we don't save it, a day of history
  falls out of the window. Hourly SPY/QQQ/GLD/TLT is ~2 KB/day in total.

### 3.2 P2 market data (free account needed)
- **What:** official API, US stocks and ETFs, minute bars from 2016, trades and quotes. Free plan:
  single-exchange feed live, full SIP history older than 15 minutes.
- **Key:** yes (free account; **owner must sign up**, keys go in Actions secrets as BACKLOG says).
- **Cost:** free plan; paid "Algo Trader Plus" ~99 USD/month (from memory, not needed).
- **US runner:** yes. **Licence:** for own use, no redistribution.
- **Probe:** not possible without a key.
- **Verdict: ADD when the owner creates the account.** The only free route to ~10 years of ETF
  minute bars found.

### 3.3 Dukascopy tick data
- **What:** Swiss bank's free tick feed for FX, gold, and index CFDs (USA500IDXUSD, USATECHIDXUSD, ...)
  from ~2003-2012, in `.bi5` hourly files.
- **Probe 2026-11-12:** `datafeed.dukascopy.com/.../USA500IDXUSD/2020/02/03/14h_ticks.bi5` -> 429
  "Too Many Requests. For instructions see wiki.dukascopy.com/.../data-export". They now throttle
  direct downloads.
- **Verdict: LATER.** CFD prices (not the ETF), throttled; useful only for very long intraday index
  history. Terms forbid redistribution.

### 3.4 Others noted, not probed
- Three other free-account vendors: all need a (free) key; free tiers are
  short (about 2 years) or rate-limited. See paid list.

## 4. Crypto derivatives (funding, open interest, basis, implied vol)

### 4.1 Kraken Futures funding rates
- **What:** hourly funding rate for Kraken perpetuals (PF_XBTUSD, PF_ETHUSD, ...).
- **Access:** `futures.kraken.com/derivatives/api/v4/historicalfundingrates?symbol=PF_XBTUSD` (the v3
  path in BACKLOG also works). One call returns everything it has.
- **History: only the last 12 months.** Probe returned 8,769 hourly rows, 2025-11-11 23:00 to
  2026-11-12 13:00. Older data is not served.
- **Key / Cost:** none / free. **US runner:** yes (Kraken, in use).
- **Licence:** exchange terms. ~1 MB/year as JSON, ~0.3 MB as CSV.
- **Kraken Futures analytics (open interest, candles):** `api/charts/v1/...` returned empty for
  2022 ranges: also short history only. Not explored further.
- **Verdict: ADD (first wave), time-sensitive.** It is the venue the carry idea in BACKLOG would
  trade, and history is lost daily if we don't store it.

### 4.2 Binance futures archive (funding, open interest, premium index)
- **What:** on data.binance.vision: `futures/um/monthly/fundingRate/` (8-hourly funding since
  2019-09), `futures/um/daily/metrics/` (5-minute open interest, long/short ratios, since ~2021),
  `premiumIndexKlines`, `markPriceKlines`, `indexPriceKlines` (basis).
- **Probes 2026-11-12:** `HEAD .../fundingRate/BTCUSDT/BTCUSDT-fundingRate-2020-01.zip` -> 200;
  `HEAD .../metrics/BTCUSDT/BTCUSDT-metrics-2022-01-01.zip` -> 200.
- **US runner:** unknown (see 1.1); backfill from the owner's PC.
- **Verdict: ADD (backfill for 4.1).** Longest free funding + OI history; the biggest market, so the
  best "crowding" signal.

### 4.3 Deribit public API (funding, DVOL implied volatility)
- **What:** `get_funding_rate_history` (BTC-PERPETUAL, hourly), `get_volatility_index_data` (DVOL,
  the crypto US equity implied-volatility index (P10 a), hourly/daily), plus options chains and historical volatility.
- **Probes 2026-11-12:** funding for 2021-01-01 -> 200 with hourly rows; for 2019-07-01 and
  2020-01-01 -> 200 with rows; for 2019-01-01 -> 200 but empty (history starts in H1 2019). DVOL for 2021-04-01 -> 200 with hourly OHLC (~86).
- **Key / Cost:** none / free. **US runner:** unknown; Deribit excludes US customers, public API
  geo-blocking not verified.
- **Verdict: ADD DVOL with wave 2.** The only free implied-vol series for crypto found. Funding is
  a backup to 4.2.

### 4.4 Hyperliquid info API
- **What:** POST `api.hyperliquid.xyz/info` `{"type":"fundingHistory",...}`; also candles and
  order-book snapshots (live).
- **Probe 2026-11-12:** BTC funding from 2023-05-12 -> 200, one row (-0.000613).
- **US runner:** likely yes (front-end blocks US, API is open; not verified).
- **Verdict: LATER** (short history; good fallback).

### 4.5 OKX public API
- **Probe 2026-11-12:** `funding-rate-history?instId=BTC-USDT-SWAP` -> 200, with recent 8-hourly
  rates (history depth not checked); OKX blocks US users. **Verdict: SKIP.**

## 5. Macro

### Private dataset P8 (rule since 2026-12-08, p8-exit-1)

**Do not use P8** (P8's host, P8's host, P8's host,
CSV or keyed API). Their terms forbid storing, caching or archiving any P8 content without the
P8's publisher's written consent (Prohibitions (p), API terms (l)); this project caches everything
it reads. Code is locked: `research/lib/p8exit.refuse` and `tests/test_p8exit.py`. Decision
and the cached P8 files (kept, not used: quarantined on disk from 2026-12-08, never deleted;
only a re-source checker may read them): `docs/DECISIONS.md` 2026-12-08; terms, quarantine
inventory, readers to gate and follow-ups: `research/p8-exit-1.md`.

Take each series from its publisher (the P8 series notes name it; read that host's robots.txt
and terms before the first fetch):

| P8 series family | Publisher's own file |
|---|---|
| H.15 rates (`DGS*`, `GS*`, `DTB3`, `TB3MS`, `DFF`) | Board release zip `www.federalreserve.gov/releases/h15/data/FRB_h15_xml.zip`; loader `research/lib/fedh15.py` (P8 ids mapped; equality checked) |
| Other Board releases (H.4.1, H.6, H.8, H.10, G.17, G.19, Z.1) | the release's own data file on `www.federalreserve.gov/releases/...` (public domain, cite the Board; the Data Download Program's packages end 2027-03-31) |
| BLS (CPI, payrolls, PPI) | `download.bls.gov` flat files; needs the project contact (`contact.toml`) |
| BEA (GDP, PCE, fixed assets) | BEA's interactive-table downloads or its API (the API needs a registered UserID) |
| Census, Treasury, Labor Department, EIA | the agency's own release files |
| Third party (BIS, publishers A-D, Eurostat, publishers E-G, ICE, S&P) | the publisher's site under its own terms, or not at all |

**Loader (p8-resource-1, 2026-12-08):** `research/lib/p8sub.py` serves 67 old P8 ids from
their publishers, keyed by the P8 id (`p8sub.load("DGS10")`, `p8sub.csv_text(id, last)` for
parsers of the old CSVs): Board package zips (`fedboard.py`: H.4.1, H.6, H.8, H.10, G.17, G.19,
Z.1; H.15 in `fedh15.py`), BLS flat files (`blsflat.py`; project contact from `contact.toml` in
the User-Agent), Labor Department claims, Census housing, EIA oil (`usagency.py`). Mapping,
terms and the check against the old copies: `research/p8-resource-1.md`; primary files and
sha256: `research/p8-resource-1-manifest.csv`. BEA is not covered (robots.txt of apps.bea.gov
disallows the data paths; the API needs a registered key).

Real-time vintages (P8's vintage point) have no general replacement: the Philadelphia Fed Real-Time
Data Set (5.4) covers some US series; elsewhere a gate needs the publisher's own revision
archive or is designed without vintages.

Limits line template for a record (use the line that fits):

- `Limits (data source): <series> from <publisher> (<file or URL>, fetched <date>), not via P8 (p8-exit-1).`
- A record whose P8-origin inputs are not yet re-sourced (appended, dated):
  `Limits (data source): inputs are P8 copies quarantined under p8-exit-1 (kept, not used); not re-run.`

No fetch, new gate, replication or re-run on the quarantined P8 copies: only a re-source
checker (comparing a publisher's replacement with the cached copy) may read them.

### 5.1 P8 (keyless CSV) - RETIRED 2026-12-08, see "Private dataset P8" above
- **What:** P8's publisher database: rates (`DFF`, `FEDFUNDS`, `DGS2`, `DGS10`, `T10Y2Y`), money
  (`M2SL`, `WALCL`), credit (`lower-grade corporate minus ten-year Treasury spread (P16 a, P8 copy)`), inflation (`CPIAUCSL`), jobs (`PAYEMS`), US equity implied-volatility index (P10 a) (`US equity implied-volatility index (P10 a, P8 copy)`).
- **Access:** P8's host; no key; be polite (~1 req/s).
- **Licence:** US-government series (Treasury, Fed, BLS, BEA) are public domain: committing them is
  fine. Some series are third-party copyrighted (S&P 500, ICE BofA spreads, US equity implied-volatility index (P10 a)): keep those
  out of git.
- **US runner:** yes. **Reliability:** high.
- **Probes 2026-11-12:** `DGS10` -> 200, 269 KB, from 1962-01-02. `US equity implied-volatility index (P10 a, P8 copy)` -> 200, from 1990-01-02.
- **Verdict (2026-11-12): ADD (first wave)** together with 5.2. **Superseded 2026-12-08: do not use** (terms forbid caching).

### 5.2 P8 vintages (keyless CSV) - RETIRED 2026-12-08, see "Private dataset P8" above
- **What:** every past version of each P8 series, as it was published on a given date.
- **Access:** P8's host.
  No key needed for the CSV (the JSON API does need a free key).
- **Probe 2026-11-12:** that URL -> 200, 17 KB, column `PAYEMS_20200401`, rows from 1939.
- **Verdict (2026-11-12): ADD (first wave); superseded 2026-12-08: do not use.** For revised monthly series (payrolls, M2, CPI, GDP) a decision at
  time T must use the vintage as of T. Daily market rates (`DFF`, `DGS10`) are not revised, so
  plain P8 plus "first seen" timestamps is enough for those.

### 5.3 US Treasury daily yield curve
- **What:** official par yield curve, 1-month to 30-year, daily since 1990.
- **Probe 2026-11-12:** 1990 CSV from home.treasury.gov -> 200, 14 KB, `12/31/1990 ... 8.08` (10y).
- **Licence:** public domain. **US runner:** yes.
- **Verdict: LATER** (P8's `DGS*` series carry the same numbers more simply).
- **Daily Treasury Bill Rates** (same site, `type=daily_treasury_bill_rates`): **USED** since
  2026-11-24 (fallback), since 2026-12-07 the cash rate's **primary** source ("13 WEEKS BANK
  DISCOUNT"); the Fed's H.15 release zip (`www.federalreserve.gov/releases/h15/data/
  FRB_h15_xml.zip`, series `RIFSGFSM03_N.B`, public domain, no robots.txt) is the fallback;
  Yahoo `^IRX` is no longer asked (DECISIONS, 2026-12-07).

### 5.4 Philadelphia Fed Real-Time Data Set
- **What:** quarterly vintages of GDP, etc. since 1965, as Excel.
- **Probe 2026-11-12:** `HEAD ROUTPUTQvQd.xlsx` -> 200, 245 KB.
- **Verdict: LATER** (P8 vintage covers this more conveniently).

### 5.5 CFTC Commitments of Traders (legacy and TFF, futures only)
- **What:** weekly positions by trader category (legacy: commercial / non-commercial /
  non-reportable, with top-4 and top-8 concentration; TFF: dealers, asset managers, leveraged
  funds, other) for every US futures market, as of Tuesday, released the following Friday.
- **Access:** yearly zip files without a key, `https://www.cftc.gov/files/dea/history/`
  (`deacot1986_2016.zip`, `deacot{YYYY}.zip`; TFF `fin_fut_txt_2006_2016.zip`,
  `fut_fin_txt_{YYYY}.zip`). Weekly from 1992-10, twice monthly before; shutdowns delayed some
  releases (2013-10, 2018-12 .. 2019-03, 2025-10 on).
- **Licence:** US government work, public domain. **US runner:** yes.
- **Used:** info-1 (screen), W22 (wide-11), W85 (wide-52), W86 and W87 (wide-53, TFF US equity implied-volatility index (P10 a) and Treasury futures); cached under `cftc/` in the research
  cache.

## 6. Volatility, on-chain, sentiment, news, order books

### 6.1 P10 index history (US equity implied-volatility index (P10 a), nine-day implied-volatility index (P10 e), three-month implied-volatility index (P10 c), implied-volatility-of-volatility index (P10 b), tail-skew index (P10 f))
- **Probe 2026-11-12:** `P10's file host/.../the US equity implied-volatility index (P10 a) file` -> 307 redirect behind Cloudflare; not
  followed (it would need a browser-like client). P8 `US equity implied-volatility index (P10 a, P8 copy)` (5.1) gives US equity implied-volatility index (P10 a) daily since 1990
  keyless; Yahoo has the symbols of P10 a, c, b and f.
- **Verdict: use P8/Yahoo for US equity implied-volatility index (P10 a); LATER** for the term structure (three-month implied-volatility index (P10 c)/US equity implied-volatility index (P10 a) ratio is a known
  risk-off signal).

### 6.2 Coin Metrics Community API (on-chain)
- **What:** daily on-chain metrics: active addresses, MVRV, realised cap, fees, hash rate, supply,
  for BTC, ETH and dozens of assets.
- **History:** BTC from 2009-01-03 (verified with `paging_from=start`).
- **Access:** `community-api.coinmetrics.io/v4/timeseries/asset-metrics`, keyless, ~10 req/6 s.
- **Licence:** **CC BY-NC 4.0** (non-commercial, attribution). Fine for this project; don't commit.
- **US runner:** yes (US company).
- **Probe 2026-11-12:** `btc AdrActCnt,CapMVRVCur,PriceUSD` -> 200, rows for 2026-11-10/11
  (MVRV 1.37).
- **Verdict: ADD (wave 2).** MVRV and active addresses are the standard "cycle phase" on-chain
  signals the macro lane in BACKLOG asks about. Note: on-chain values for day d are known only
  after d closes; stamp them as available at d+1 00:00 UTC (or later if the API lags).

### 6.3 Blockchain.com charts API
- **Probe 2026-11-12:** `charts/hash-rate?timespan=all` -> 200, daily from 2009-01-03.
- **Verdict: LATER** (overlaps Coin Metrics; useful backup for hash rate, miner revenue, fees).

### 6.4 Crypto Fear & Greed Index (alternative.me)
- **Probe 2026-11-12:** `api.alternative.me/fng/?limit=0` -> 200, 302 KB, full daily history
  (from 2018-02), today 28 "Fear".
- **Licence:** free with attribution. **US runner:** yes (likely).
- **Verdict: LATER.** Cheap sentiment feature; but it is itself built from price/volatility, so
  partly redundant.

### 6.5 GDELT 2.0 (news events and tone)
- **What:** global news events, mentions and tone, every 15 minutes since 2015-02.
- **Probe 2026-11-12:** `https://data.gdeltproject.org/gdeltv2/lastupdate.txt` -> 200, lists the
  14:00 files (export 95 KB, mentions 126 KB, GKG 5.5 MB zipped per 15 min).
- **Licence:** open, redistribution allowed with citation. **US runner:** yes.
- **Size:** full GKG history is several TB; events-only ~100 MB/month zipped.
- **Verdict: LATER (M3+).** Needs filtering to finance/crypto topics and a daily aggregate (counts,
  average tone); a good job for the owner's GPU box later, writing a dated signal file.

### 6.6 Historical order books
- **Tardis.dev** free samples (first day of each month): probe `datasets.tardis.dev/v1/deribit/...
  2020/09/01/...` -> 404 for both `trades` and `book_snapshot_25`. Free sample path not found;
  paid otherwise.
- No free historical order-book source found that works. Options: record our own snapshots (Kraken
  `/0/public/Depth`) - but Actions cron runs at most every 5 minutes and is unreliable, so this
  would need the owner's PC running a recorder.
- **Verdict: SKIP for now.** Revisit only if an intraday strategy needs it (VISION: no intraday
  trading before daily works).

## 7. Cheap paid options (owner decides; nothing bought)

Prices are from memory, **not verified today**; check before paying.

| Source | Price (approx.) | Adds over free |
|---|---|---|
| A pay-as-you-go vendor (signup credit) | a few USD for SPY/QQQ 1-min since 2018 | official exchange data, clean ETF minute bars |
| FirstRate Data (one-off bundles) | ~100-200 USD one-off | ETF 1-min history back to 2000s |
| A paid vendor's starter plan | ~29 USD/month | 5 years of stock/ETF minute bars, simple API |
| Another paid vendor's plan | ~30 USD/month | 30+ years EOD, single-exchange intraday, news |
| Tardis.dev | from ~50 USD/month | tick-level order books for crypto |

Free-with-account (no money, but the owner must sign up): P2 (3.2), P8 API key (JSON
access), two other vendors' free tiers (2 years, 5 calls/min).

## 8. Ranking for GrimsTrade (RL first)

1. Crypto 1-minute bars: Coinbase (1.2) for BTC/ETH/more, Binance archive (1.1) for breadth.
2. Crypto funding and open interest: Kraken Futures (4.1, start saving now), Binance archive (4.2).
3. Macro with vintages: P8 + P8 vintage (5.1, 5.2).
4. ETF hourly bars from Yahoo (3.1, start saving now); ETF minute bars from P2 (3.2, needs
   account).
5. Long daily history: Yahoo indexes from 1927 (2.1), Ken French factors from 1926 (2.3).
6. Implied vol: Deribit DVOL (4.3), US equity implied-volatility index (P10 a) family (6.1).
7. On-chain: Coin Metrics (6.2).
8. Sentiment/news: Fear & Greed (6.4), GDELT (6.5).
9. Order books: none free (6.6).

## 9. Recommended ingest plan (not implemented)

Shared rules for all three:
- New module `src/grimstrade/intraday.py` (or a `sources_*` file per family), one fetcher per source,
  same `settled()` rule as today: store a bar or rate only after its period has closed (+15 min).
- **Two tiers of storage.** (a) Raw bulk backfill: a local git-ignored cache
  (`cache/<source>/...`, path in the gitignored local config file with a committed `.example`), each
  file written once, with its source checksum, never edited; a script rebuilds it on any computer.
  (b) The append-only record on `paper-trail`: only what the daily runner itself fetches, small, in
  CSV, never rewritten; differences from a re-fetch go to `data/revisions.jsonl` as today.
- Every row carries `available_at` (UTC time it could first have been known). The gym and strategies
  filter on `available_at <= decision_time`, which generalises today's "bar close <= T" rule.

**1. Intraday bars (crypto 1-min, ETF 1-hour).**
- What: Coinbase 1m for BTC-USD, ETH-USD (+ SOL-USD and a few liquid coins); Yahoo 1h for the
  4 ETFs. Daily append from Actions; one-off backfill of Coinbase 1m from 2015 on the owner's PC.
- Why: ~1,500x more bars for RL; Yahoo hourly disappears after 730 days, so every day counts.
- Size: 1m backfill ≈ 5.9 M rows per coin ≈ 250-300 MB CSV / ~60 MB Parquet per coin (local
  cache). Committed record: crypto **1-hour** bars (~9k rows/year/coin ≈ 0.6 MB/year) plus ETF
  hourly (~2k rows/year/ETF); 1m stays local. Daily append from Actions ≈ 1,440 rows/coin/day
  fetched, aggregated to hourly for git.
- No look-ahead: bar timestamp = open; `available_at` = open + interval + 15 min. Coinbase omits
  empty minutes: store them as missing, never fill forward from a later bar.
- Append-only: backfill files immutable; the daily job only appends hours after the last stored one.

**2. Crypto funding rates and open interest.**
- What: Kraken Futures hourly funding (PF_XBTUSD, PF_ETHUSD) appended daily from Actions; one-off
  backfill from the Binance archive (8-hourly funding since 2019, 5-min OI since ~2021) locally.
- Why: crowding/leverage signal for RL and the input the funding-carry idea in BACKLOG needs;
  Kraken only keeps 12 months, so storing it starts the clock.
- Size: Kraken ~0.3 MB/year/symbol committed; Binance backfill ~10-50 MB local.
- No look-ahead: a funding rate is known when its period settles (Kraken timestamp = settlement);
  `available_at` = timestamp + 15 min. Kraken's live/estimated rate is never stored as history.
- Append-only: rows keyed by (symbol, timestamp); new rows only; a changed past value goes to
  `revisions.jsonl`.

**3. Macro with vintages (P8 + P8 vintage).**
- What: daily `DFF`, `DGS2`, `DGS10`, `T10Y2Y`, `lower-grade corporate minus ten-year Treasury spread (P16 a, P8 copy)`, `US equity implied-volatility index (P10 a, P8 copy)`; weekly `WALCL`; monthly `M2SL`,
  `CPIAUCSL`, `PAYEMS`.
- Why: the macro/cycle lane in BACKLOG; slow features for the investing agent and regime inputs
  for RL.
- Size: under 5 MB total including vintages; US-government series may be committed (public domain);
  `US equity implied-volatility index (P10 a, P8 copy)` (P10-owned) stays in the local cache.
- No look-ahead: monthly series are backfilled from P8 vintage so each observation's value is the one
  published at that time, with `available_at` = its release date; the daily job stores each new
  value with the date it first appeared. Daily market rates use the observation date + 1 day
  (P8 posts them the next morning).
- Append-only: a later revision is a new row (new vintage), never an edit.

## 10. Code requests (for a later `src/` session)

- ~~Check the P9 fallback~~: removed 2026-12-07 (robots.txt; see 2.2).
- Test once from an Actions runner whether `data.binance.vision`, `api.hyperliquid.xyz` and
  `www.deribit.com` answer from US IPs (a tiny `workflow_dispatch` job); this doc could not.

## 11. Long non-equity histories (data-long-3, 2026-11-24)

Lane `data-long-3` (record `research/data-long-3.md`, code `research/lib/long_x*.py`). Keyless,
cached under `<cache_root>/data-long-3/`, nothing raw committed.

- **P8 vintage graph CSV works where P8's does not.** P8's host answered for 80+ series; P8's host
  reset or timed out (as on 2026-11-18). The P8's publisher CDN reset requests with browser-like or
  "research script" User-Agents and answered urllib's default one. A fixed `vintage_date` gives
  the series as known that day: nothing from the held-out year, no later revision.
- **Rates:** Fed H.15 constant maturity daily `DGS1..DGS30` (1962 on; 2y 1976, 30y 1977), monthly
  averages `GS*` (1953), bills `DTB3`/`TB3MS` (1954/1934); publisher A monthly 3-month interbank,
  call money and long-term government rates for JP, GB, CH, CA, DE, EZ, AU, NZ, SE, NO, US
  (1955-2002 on); publisher B T-bill and discount rates as gap fillers (1950s on). US public domain
  (Fed); publisher A and publisher B under their own terms (attribution; keep out of git).
- **Currencies:** Fed H.10 daily noon rates, 8 G10 currencies from 1971-01, euro from 1999-01.
  The daily mark (`DEXGEUS`) is not on P8 vintage and not in the Fed's H.10 package; only the monthly
  average `EXGEUS` (1971-2001). H.10 is a weekly release: a day's rate is public the next Monday.
- **Commodities:** BLS PPI commodity indices (all commodities 1913, groups 1926/1947, natural
  gas 1967): mid-month point prices, revised 4 months after release; WTI monthly average
  `WTISPLC` (1946) and daily `DCOILWTICO` (1986); publisher B commodity prices from 1990.
- **Blocked for scripts:** World Bank Pink Sheet xlsx (HTTP 403; CC BY 4.0, monthly from 1960;
  download by hand in a browser, the parser exists), Bundesbank API (JavaScript bot check), LBMA
  gold JSON (403).
- **Validation:** bonds rebuilt from yields match IEF/TLT/SHY at monthly correlation 0.97-0.99
  (2002-2025); currency spot matches the CurrencyShares trusts at 0.99; spot oil beat a
  front-month futures fund (USO) by 10 points a year (2006-2025): commodity spot is not an
  investable return.

## Status

- **Done (2026-11-12):** read AGENTS/VISION/DESIGN/BACKLOG; ~35 keyless probes across all six
  categories; catalogue, ranking, ingest plan written.
- **Doing:** nothing.
- **Next (if another session continues):** verify paid prices in section 7 on the vendors' pages;
  find the Kraken bulk OHLCVT download link and its size; pin the exact start of Deribit funding
  history (between 2019-01 and 2019-07); look for a free source of older ETF intraday data; check whether
  Tardis still offers free monthly samples (new path?).
