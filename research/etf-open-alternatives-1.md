# Open alternatives for the ETF books' daily closes (etf-open-alternatives-1, 2026-12-09)

Status: plan pushed before the first request and before any number (this section). Findings
follow below once done. Decision support: no runner code changes. No gate, no try row of its own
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
