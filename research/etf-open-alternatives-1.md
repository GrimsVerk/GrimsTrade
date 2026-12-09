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

Slip, recorded (CoS ruling 2026-12-09 03:08 UTC): the first version of this record computed the
proxies' fidelity against the held ETF closes (P0) as the plan above says; a new computation on
P0 is outside "reproduction only", so those figures were removed from this PR and kept only in
the private notes, the script no longer reads P0, and no further P0 read is made.

## Summary (one screen)

| Option | Instrument(s) | Source status | Delay | Fidelity to the traded ETF | Terms allow publishing derived numbers? | Verdict |
|---|---|---|---|---|---|---|
| (i) Stay in today's mode | SPY, QQQ, GLD, TLT | old price host: robots.txt disallows all agents; terms forbid building a database | next run | exact | no (terms); the use itself is disallowed | not a lasting option (owner rule 2026-12-07: never keep a disallowed use) |
| (ii) Issuer NAV / data pages | SPY, GLD, QQQ, TLT | three non-open sources (see private notes); one refuses scripts (Tier 2); TLT's issuer forbids automated access (lane rules) | 1 day | NAV, close to the close | no: personal use only, written consent for any reuse | excluded |
| (ii) Exchange end-of-day files | all four | the primary listing exchange refuses scripts (Tier 2); an exchange with free historical files has robots.txt naming Claude agents with Disallow (Tier 1); a third exchange's index data is licensed | 1 day | exact or near | no (licensed or unreadable) | excluded |
| (ii) Official index levels | SPY, QQQ underlying indices | index providers: one refuses scripts (Tier 2), one licensed (see private notes) | 1 day | index, not total return | no or unknown | excluded |
| (ii) Official gold price | GLD | the benchmark administrator's site has a bot check (Tier 2); a central bank's copy is behind a bot challenge (Tier 2); the GLD sponsor's terms forbid disclosing the benchmark | 1 day | high (GLD holds bullion) | no (benchmark licensed) | excluded; one browser item |
| (iii) TLT on Treasury par yields | TLT | US Treasury daily par yield curve: robots allow all, US government work (public domain) | same day or next | not measured: the only ETF data held is frozen for reproduction; model choice (20y vs 20/30y blend) moves it by 1.3% a year daily TE | **yes** | **usable**, but no book is TLT-only |
| (iii) GLD on World Bank Pink Sheet gold | GLD | open (CC BY 4.0) | monthly, 2-4 business days after month end | not measured: the only ETF data held is frozen for reproduction; a monthly **average** price, so no daily or month-end price at all | yes, with attribution | not usable for daily books |
| (iii) SPY, QQQ on Ken French daily returns | SPY, QQQ | open (free, no account, no terms; precedent as Goyal-Welch) | 43 days from the newest row to our fetch; file built 26 days after its newest row (monthly updates) | not measured: the only ETF data held is frozen for reproduction; the two equity proxies differ from each other by 12.6% a year (daily TE, HiTec vs market) | yes (no terms; cite) | backtest or delayed shadow only; not a live price |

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
(their fidelity to the ETFs is not measured: the only ETF data held is frozen for reproduction), and it would be weeks late. My call:
not worth building now; revisit only if the owner wants public numbers on ETF books. The
sketch for the owner is in [`open-shadow-sketch.md`](open-shadow-sketch.md).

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

Requests: 13 robots.txt hosts, 4 terms pages, 2 on one more host (robots and one policy link),
and later one robots.txt of the Ken French data host for the shadow sketch (data path not
disallowed); 20 in all, no data file downloaded (no sample was needed: no candidate passed the terms check
except the Treasury, whose files are already cached). Hosts behind Tier 1 or Tier 2 got exactly
one request (their robots.txt) and nothing more.

## (iii) Open proxies: what can be measured without the ETFs

Fidelity to the traded ETFs is **not measured**: the only ETF data held is frozen for
reproduction (P0), and no open ETF series exists (section ii). What follows touches no ETF data.
Computed by `research/lib/etfopenalt1.py` from cached open files only (the Treasury par yield
curve, 2026-11-12 snapshot; the Ken French daily files, 2026-11-12 snapshot); log returns on
common dates; TE = SD of the daily (monthly) difference x sqrt(252) (sqrt(12)); gap = mean
difference a year; beta = first on second. Windows end 2025-10-31 (held-out year not read). TLT
model as fixed in the plan (`long_x.bond_returns`, 20-year maturity, rolled daily, calendar-day
accrual); the blend uses the mean of the 20- and 30-year par yields in the same model, from
2006-02 (no 30-year 2002-02 to 2006-02). Only statistics and dates were printed.

| Pair (first minus second) | Window | Steps | Corr | TE a year | Gap a year | Beta |
|---|---|---:|---:|---:|---:|---:|
| 20/30y blend vs 20y par bond, daily | 2006-02 to 2025-10 | 4936 | 0.995 | 1.27% | -0.01% | 0.98 |
| 20/30y blend vs 20y par bond, monthly | 2006-03 to 2025-10 | 236 | 0.996 | 1.05% | -0.00% | 0.98 |
| HiTec vs US market, daily (1999-04 on) | 1999-04 to 2025-10 | 6689 | 0.894 | 12.59% | +1.43% | 1.21 |
| HiTec vs US market, daily (2024-12 on) | 2024-12 to 2025-10 | 230 | 0.947 | 10.54% | +14.01% | 1.30 |
| HiTec vs US market, monthly | 1999-05 to 2025-10 | 318 | 0.876 | 12.62% | +1.53% | 1.33 |

| Snapshot | Newest row | Fetched (UTC) | Days from newest row to fetch |
|---|---|---|---:|
| French daily factors | 2026-09-30 | 2026-11-12 15:28 | 43 |
| French 10 industries, daily | 2026-09-30 | 2026-11-12 15:28 | 43 |
| Treasury par yield curve 2026 | 2026-11-10 | 2026-11-12 15:29 | 2 (2026-11-11 was a bond-market holiday) |

The French daily factors file inside the zip is dated 2026-10-26: that update was built 26 days
after its newest row, so a day's return becomes public 26 to about 56 days later (monthly
updates; a day early in the month waits longest).

Reading:
- **TLT**: the model choice matters little (blend vs 20y: TE about 1% a year, no gap). How far
  either is from TLT is not measured here; the fund holds a spread of maturities and closes at
  16:00 ET while the curve is read mid-afternoon, so a daily gap is expected. A runner trading
  this proxy would publish an honest record of a synthetic constant-maturity bond, not of TLT.
- **GLD**: the only open gold series is a monthly average, so it gives no daily or month-end
  price at all; no daily open gold price was found.
- **SPY, QQQ**: the two French proxies are far apart from each other (TE 12.6% a year), so the
  choice of proxy per ETF matters; how close each is to its ETF is not measured. Either way they
  are public one to two months late, so they can rebuild a book after the fact, never feed a
  live decision with current data.
- The 2024-12-on window is 11 months (230 days): its gap is noisy.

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
