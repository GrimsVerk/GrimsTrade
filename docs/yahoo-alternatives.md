# Keyless alternatives to Yahoo Finance for the daily runner (yahoo-alt-1, 2026-12-07)

Status: plan written before any request (the survey's "card"). Findings follow below as they come.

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
