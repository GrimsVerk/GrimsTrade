# Card: data-wide-3 (data survey, no test)

Lane `data-wide-3`, 2026-12-07. Written and pushed before the first request to any new host.
Data survey only: no strategy, no backtest, no return statistic of any rule, no gate.

## Goal

Find free data not yet used by the project (keyless, or free registration listed for the
owner's hands), in this order of classes: US single stocks with delistings, international single
stocks, broad futures 1970s+, century-long multi-asset indices, options / implied volatility,
intraday bars, crypto tick / order-book dumps, fundamentals, alternative data. Do not redo
data-wide-1, data-wide-2, data-long-1..4 or yahoo-alt-1 (`docs/yahoo-alternatives.md`).

## Method (fixed now)

- Per host: robots.txt and the terms of use read BEFORE the first data request; the relevant
  clause quoted briefly with a link in the record. Disallowed path or terms that forbid scripts:
  not fetched by script (browser list or skipped). Needs an account: "Needs the owner's hands".
  Needs a contact address: only via the project contact file (lane rules); missing: parked.
- No Yahoo host. Generic User-Agent `grimstrade-research/0.1`, no contact address. Crawl delays
  kept; at least 3 s between requests to one host otherwise.
- Downloads into `<cache_root>/data-wide-3/<source>/<date>/` with a sha256 manifest; total
  well under the brief's 15 GB (aim < 3 GB). Raw files never committed. Pinned in
  `research/lib/snaps.py`; a short data card per cached source.
- Loader code gets offline tests on small fixtures; ruff clean.
- Per source in the record: class, coverage (assets, frequency, span), licence, fetch route
  (script / browser / owner's hands / no), status.
- Output: `research/data-wide-3.md` with the table and 3-5 most promising new datasets, each
  with a proposed first lane (card first).

## Candidates to probe (not yet used by the project)

AQR data library sets not cached (Century of Factor Premia, Value and Momentum Everywhere and
others); Open Source Asset Pricing (Chen-Zimmermann); Jensen-Kelly-Pedersen global factors;
Goyal-Welch predictors; Hou-Xue-Zhang q-factors; Baltussen et al. global factor premiums;
Dataverse / Zenodo / Mendeley replication packages; exchange daily all-stock files
(e.g. NSE India, TWSE, Warsaw); Dukascopy tick history; BitMEX and other crypto public
dumps; SEC EDGAR bulk fundamentals (contact rule); central-bank and statistics-office archives.
