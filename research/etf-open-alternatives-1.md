# Open alternatives for the ETF books' daily closes (etf-open-alternatives-1, 2026-12-09)

Status: done 2026-12-09. The plan ("Why" to "Method") was pushed (commit a468974b) before the
first request and before any number; findings, numbers and the recommendation follow it. Decision support: no runner code changes. No gate, no try row of its own
kind: one note row in `tries.md`.

## Why

The runner's four ETFs (SPY, QQQ, GLD, TLT; `data.UNIVERSE`) take their daily bars from the old
price host, whose robots.txt disallows all agents (DECISIONS 2026-12-07; `docs/yahoo-alternatives.md`).
The prepared replacement, private data source P2 (`docs/data-sources.md`), forbids publishing any
derived number from which its prices could be recalculated, so in private mode the public would
see only daily commitments for books that read a P2 price (PR #502). The question here: is there
an open route that keeps a public record with numbers?

## Options weighed

- (i) Stay in today's mode (no fetch; from DECISIONS and data-sources only).
- (ii) An open source of daily closes of the four ETFs or close substitutes whose terms allow
  publishing derived numbers: exchange end-of-day files, issuer NAV publications, official index
  levels, official gold prices.
- (iii) Rebuild the ETF books on open proxies: Treasury yields through a duration model for TLT,
  an open gold price for GLD, an open index level or factor return for SPY and QQQ.

## Method (fixed before the first request)

- Per host: robots.txt first, then the terms page, before any other request. Each copy saved
  with its response headers under `<cache root>/etf-open-alternatives-1/2026-12-09/` (a sha256
  manifest; never committed), and checked to be the real file, not a redirect or a block page.
- Robots tiers (CoS 2026-12-08): Tier 1, robots.txt names Claude or AI agents with Disallow: no
  access of any kind. Tier 2, generic `User-agent: *` Disallow of the needed path, a host that
  refuses scripts, or a bot check: no scripted access and no web-fetch either; the page goes on
  the CoS browser list.
- Source test (owner): free of charge for anyone, no account or special status, and the terms
  allow our use, non-commercial research that publishes derived numbers and republishes no data.
  Unsure means private: such a source is not named here (data rule 3) and goes to the private note.
- At most a handful of small requests per host, one every 3 s or slower, generic User-Agent, no
  contact address. No data download beyond one small sample file to check a format.
  BlackRock/iShares hosts are never requested (their terms forbid automated access).
- Per candidate: host, robots result and tier, the exact terms text quoted, history length,
  delay (when a session's value appears), whether it allows our use, fidelity to the traded
  instrument.
- Fidelity of proxies (iii): computed only from files already in the cache, no new download.
  Daily log returns of the proxy against the ETF's total return over a common window; reported:
  the tracking error (standard deviation of the daily return difference, annualised by sqrt 252),
  the correlation, and the mean annual return gap. The ETF side is the held price bars of the old
  price host (P0, the dividend-adjusted closes held under `p0-held/`), used read-only as a one-off
  fidelity diagnostic, not a test, gate, feature or re-score. Only these statistics are printed
  or written, never a price row. The TLT duration model is fixed here: a par bond with the 20-year
  Treasury par yield as its coupon, priced each day at the new 20-year par yield with a fixed
  20-year maturity (rolled daily), plus one day's carry (yield / 252). Variant: the average of the
  20- and 30-year par yields. Nothing is tuned on the ETF.

## Summary (one screen)

| Option | Instrument(s) | Source status | Delay | Fidelity to the traded ETF | Terms allow publishing derived numbers? | Verdict |
|---|---|---|---|---|---|---|
| (i) Stay in today's mode | SPY, QQQ, GLD, TLT | old price host: robots.txt disallows all agents; terms forbid building a database | next run | exact | no (terms); the use itself is disallowed | not a lasting option (owner rule 2026-12-07: never keep a disallowed use) |
| (ii) Issuer NAV / data pages | SPY, GLD, QQQ, TLT | three non-open sources (see private notes); one refuses scripts (Tier 2); TLT's issuer forbids automated access (lane rules) | 1 day | NAV, close to the close | no: personal use only, written consent for any reuse | excluded |
| (ii) Exchange end-of-day files | all four | the primary listing exchange refuses scripts (Tier 2); an exchange with free historical files has robots.txt naming Claude agents with Disallow (Tier 1); a third exchange's index data is licensed | 1 day | exact or near | no (licensed or unreadable) | excluded |
| (ii) Official index levels | SPY, QQQ underlying indices | index providers: one refuses scripts (Tier 2), one licensed (see private notes) | 1 day | index, not total return | no or unknown | excluded |
| (ii) Official gold price | GLD | the benchmark administrator's site has a bot check (Tier 2); a central bank's copy is behind a bot challenge (Tier 2); the GLD sponsor's terms forbid disclosing the benchmark | 1 day | high (GLD holds bullion) | no (benchmark licensed) | excluded; one browser item |
| (iii) TLT on Treasury par yields | TLT | US Treasury daily par yield curve: robots allow all, US government work (public domain) | same day or next | daily TE 4.5% a year, monthly TE 2.5%, corr 0.99 monthly, beta 1.1 | **yes** | **usable**, but no book is TLT-only |
| (iii) GLD on World Bank Pink Sheet gold | GLD | open (CC BY 4.0) | monthly, 2-4 business days after month end | monthly **average** price: TE 13.6% a year vs GLD month-end returns | yes, with attribution | not usable for daily books |
| (iii) SPY, QQQ on Ken French daily returns | SPY, QQQ | open (free, no account, no terms; precedent as Goyal-Welch) | about one to two months (monthly updates) | SPY vs US market: daily TE 3.9%, monthly 2.5%; QQQ vs HiTec: daily TE 7.5%, monthly 4.2% | yes (no terms; cite) | backtest or delayed shadow only; not a live price |

**Recommendation.** There is no open, daily, publishable source for SPY, QQQ or GLD, nor for a
close substitute: every candidate that has the data in time is non-open, licensed or blocked to
scripts. Only TLT has an open daily proxy (the Treasury 20-year par bond). Because every ETF book
except the two SPY-only books and 60/40 holds all four ETFs (and those hold SPY), an open TLT
alone takes **no** book out of commitment-only mode. So: go ahead with P2 and private mode as
planned (PR #502); do not stay in today's mode beyond the switch. If public numbers matter to the
owner, the one open option is a **separate, labelled "open shadow" set of books** run on open
data with a lag of one to two months (SPY -> French US market, QQQ -> French HiTec, TLT ->
Treasury 20-year par bond, GLD -> none daily: drop it or carry the monthly-average gold at
month level only). It would cost a new runner path, it would not be the traded instruments
(QQQ's proxy misses by 4-8% a year in tracking error), and it would be weeks late. My call:
not worth building now; revisit only if the owner wants public numbers on ETF books.

## (i) Today's mode (no fetch)

- The runner's ETF bars and distributions come from the old price host only (P9 fallback
  removed 2026-12-07). Its robots.txt disallows all agents and its terms forbid using the
  service "to create any database, archive, ... data feed" (DECISIONS 2026-11-13, 2026-12-07;
  `docs/yahoo-alternatives.md`). DECISIONS 2026-12-07: it "stays the ETFs' only source until a
  replacement is decided".
- The owner's rule of 2026-12-07 (lane rules): data sources only as robots.txt and the terms
  allow; never keep a disallowed use. So today's mode is a transition state, not an option to
  keep. The held bars (P0) stay frozen for reproduction only (CoS 2026-12-08 17:02).
- The P2 switch path is built and dormant (`docs/data-sources.md`): one owner step (the two
  Actions secrets), then private mode. Practical risk while waiting: the host can throttle or
  block Actions on any day; failure policy is one problem line per ETF and nothing stored.

## (ii) Open sources of daily closes: hosts checked 2026-12-09

All requests 02:55-03:00 UTC from a local machine, generic User-Agent, no contact address, one
request every 3 s or slower. Saved copies with headers and a sha256 manifest under
`<cache root>/etf-open-alternatives-1/2026-12-09/` (never committed). Only fully open sources are
named; the others are described generically, with names, URLs and quoted terms in the private
notes.

| Candidate | Host status (robots, tier) | Terms (quoted in the private notes unless open) | History | Delay | Our use allowed? | Fidelity |
|---|---|---|---|---|---|---|
| US Treasury daily par yield curve (`home.treasury.gov`) | robots.txt `User-agent: * / Allow: /` (real file, 71 bytes) | site policies page (saved) sets no reuse limit and has no copyright notice; a US government work (public domain), as recorded in DECISIONS 2026-12-07 | 1990 on (20-year: gap 1987-1993 not needed; 30-year missing 2002-02 to 2006-02) | same evening or next day; occasionally a day late (yahoo-alt-1) | **yes** | a yield, not a price: TLT through a model (iii) |
| SPY's issuer, NAV history and terms (non-open source A) | robots.txt allows the pages (only unrelated paths disallowed) | personal or internal use only; no copying, dissemination or redistribution; data from its suppliers may not be published | fund life | 1 day | **no** | NAV, near the close |
| GLD's sponsor, NAV and gold benchmark (non-open source B) | robots.txt allows all | personal, non-commercial use only; any other use needs written authorisation; the gold benchmark it shows may be used internally only and "may not be disclosed" | fund life | 1 day | **no** | NAV, near the close |
| QQQ's issuer (non-open source C) | robots.txt allows the pages, but the terms page answered **406** to a plain script: refuses scripts (Tier 2) | not read (browser item) | - | - | unknown -> treated as private | - |
| TLT's issuer | not requested (lane rules: its terms forbid automated access) | - | - | - | **no** | - |
| The primary listing exchange (non-open source D) | robots.txt answered **403 Access Denied**: refuses scripts (Tier 2) | not read | - | - | unknown -> private; end-of-day data is a paid product there | - |
| An exchange with free historical files (non-open source E) | robots.txt names ClaudeBot, anthropic-ai and Claude-Web with `Disallow: /` (**Tier 1**); its legacy host allows all but is the same organisation, so not used | not read (Tier 1: no agent access) | 2016 on | T+1 | unknown; the files are tick captures of one venue (gigabytes a day), not a consolidated close | low (one venue's last trade) |
| A third exchange's index data (non-open source F) | robots.txt allows; crawl-delay 30 s; the policy PDF link redirects to a 404 page | its index data falls under a paid data agreement (from the public search snippet; not read in full) | - | 1 day | **no** (licensed) | index level, no dividends |
| SPY's index provider (non-open source G) | robots.txt answered **403 Access Denied** (Tier 2) | not read | - | - | unknown -> private | index level |
| Gold benchmark administrator (non-open source H) | robots.txt behind a JavaScript bot check (Tier 2) | not read; source B's terms say the benchmark is licensed and may not be disclosed | - | same day | **no** | high |
| A central bank's copy of the gold benchmark (non-open source I) | robots.txt behind a bot challenge on both hosts (Tier 2) | not read (browser item) | - | 1 day | unknown | high, if still published |
| SEC filings (N-PORT, N-CSR) | not requested (yahoo-alt-1: no daily route) | public | - | quarterly to semi-annual, weeks late | yes | no daily price |

Requests: 13 robots.txt hosts, 4 terms pages, 2 on one more host (robots and one policy link);
19 in all, no data file downloaded (no sample was needed: no candidate passed the terms check
except the Treasury, whose files are already cached). Hosts behind Tier 1 or Tier 2 got exactly
one request (their robots.txt) and nothing more.

## (iii) Open proxies: fidelity

Computed by `research/lib/etfopenalt1.py` from cached files only (no download): the ETF side is
the held dividend-adjusted closes of the old price host (P0, read-only, one-off fidelity
diagnostic: no test, gate, feature or re-score); proxies: the cached Treasury par yield curve
(2026-11-12 snapshot), the World Bank Pink Sheet (2026-12-07 copy), the Ken French daily files
(2026-11-12 snapshot). Log returns on common dates; tracking error = SD of (ETF - proxy) daily
return times sqrt(252) (monthly: sums of daily log returns, times sqrt(12)); gap = mean
difference a year; beta = ETF on proxy. All windows end 2025-10-31: the held-out year is not
read. The TLT model is the one fixed in the plan (par bond, 20-year maturity, rolled daily,
`long_x.bond_returns`, coupon accrual by calendar days); the blend variant uses the mean of the
20- and 30-year par yields in the same 20-year model, from 2006-02 (the 30-year was not
published 2002-02 to 2006-02). Only statistics were printed.

| Proxy vs ETF (ETF minus proxy) | Window | Steps | Corr | TE a year | Gap a year | Beta |
|---|---|---:|---:|---:|---:|---:|
| TLT vs 20y par bond, daily (full) | 2002-08 to 2025-10 | 5808 | 0.955 | 4.49% | +0.06% | 1.10 |
| TLT vs 20y par bond, daily (runner era) | 2024-12 to 2025-10 | 229 | 0.963 | 3.96% | -1.82% | 1.20 |
| TLT vs 20y par bond, monthly | 2002-09 to 2025-10 | 278 | 0.987 | 2.52% | +0.03% | 1.11 |
| TLT vs 20/30y blend, daily (full) | 2006-02 to 2025-10 | 4927 | 0.961 | 4.57% | +0.00% | 1.15 |
| TLT vs 20/30y blend, daily (runner era) | 2024-12 to 2025-10 | 229 | 0.973 | 3.68% | -1.01% | 1.22 |
| TLT vs 20/30y blend, monthly | 2006-03 to 2025-10 | 236 | 0.994 | 2.43% | -0.01% | 1.16 |
| GLD (month end) vs monthly-average gold | 2004-12 to 2025-10 | 251 | 0.602 | 13.64% | -0.60% | 0.76 |
| GLD (monthly average) vs monthly-average gold | 2005-01 to 2025-10 | 250 | 0.998 | 0.93% | -0.41% | 1.00 |
| SPY vs US market, daily | 1993-02 to 2025-10 | 8246 | 0.979 | 3.86% | -0.14% | 0.98 |
| SPY vs US market, daily (runner era) | 2024-12 to 2025-10 | 230 | 0.996 | 1.85% | -0.38% | 1.00 |
| SPY vs US market, monthly | 1993-03 to 2025-10 | 392 | 0.988 | 2.45% | -0.17% | 0.95 |
| QQQ vs US market, daily | 1999-04 to 2025-10 | 6689 | 0.864 | 14.11% | +1.46% | 1.19 |
| QQQ vs US market, daily (runner era) | 2024-12 to 2025-10 | 230 | 0.975 | 6.44% | +8.36% | 1.18 |
| QQQ vs US market, monthly | 1999-05 to 2025-10 | 318 | 0.868 | 12.65% | +1.55% | 1.30 |
| QQQ vs HiTec industry, daily | 1999-04 to 2025-10 | 6689 | 0.961 | 7.54% | +0.03% | 0.98 |
| QQQ vs HiTec industry, daily (runner era) | 2024-12 to 2025-10 | 230 | 0.981 | 5.91% | -5.66% | 0.87 |
| QQQ vs HiTec industry, monthly | 1999-05 to 2025-10 | 318 | 0.984 | 4.24% | +0.03% | 0.97 |

Reading:
- **TLT**: the open proxy follows TLT well at the month level (corr 0.99, TE about 2.5% a year,
  no long-run gap), as data-long-3 found with H.15 yields (2.62% / 1.58%). Daily it is noisier
  (TE about 4.5%): the curve is read mid-afternoon, TLT closes at 16:00 ET, and TLT's beta of
  1.1-1.2 says the fund carries more duration than a 20-year par bond. A runner trading this
  proxy would publish an honest record of a synthetic constant-maturity bond, not of TLT.
- **GLD**: the only open gold series is a monthly average. Against GLD's month-end returns it
  is useless (corr 0.60); the 0.998 against GLD's own monthly average only shows the averaging is
  the whole problem. No daily open gold price was found.
- **SPY, QQQ**: Ken French's daily returns are close for SPY (runner-era daily TE 1.9%) and
  passable for QQQ via the HiTec industry (TE 6-8% daily, 4% monthly; the runner-era gap of
  -5.7% a year shows how far apart they can drift in a year), but they are published with a lag
  of one to two months, so they can only rebuild a book after the fact, never feed a live
  decision.
- Caveat: the runner-era windows are 11 months (229-230 days): their gaps are noisy.

## Browser items for the CoS (Tier 2; no lane access)

Value order; each is one page, terms only (no data):
1. The central bank's gold series page and its terms (non-open source I; URL in the private
   notes): the only route seen to an open daily gold price, if the series is still published and
   its terms allow reuse of a third-party benchmark. If both hold, GLD gets a daily open proxy.
2. QQQ's issuer terms page (non-open source C): to close the issuer row; low value (the other
   issuers' terms forbid reuse, so this one likely does too).
3. Optional, low value: the primary listing exchange's and the index provider's terms (D, G).
Tier 1 (owner by hand only, if at all): the exchange with free historical files (E). Low value:
one venue's trades, gigabytes a day.

## Not done / follow-ups

- No P2 product terms read here (the general licence's carve-out for own outputs is "subject to
  any restriction in its product terms", `docs/data-sources.md`): a follow-up for the private-mode
  lane, not an open-source question.
- An "open shadow" book set (above) is sketched, not designed: no card, no code.
