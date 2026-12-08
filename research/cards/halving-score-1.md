# halving-score-1: the one forward score of BTC's 2025-10-19..2026-10-18 halving window

Written 2026-12-07 (pushed 21:00 UTC, commit 37ee4a40; the header first said "~21:20", a wrong guess corrected after the run), lane `halving-score-1`, before any price of the window was read
or printed by this lane. Research only: fake money, cached keyless data, no change to the gym,
the daily runner or the live strategies.

## Has the window been scored already?

No. Searched `research/` (records, results, cards, `tries.md`, `register/`), `SUMMARY.md` and
`next-steps.md` for `halving-2`, "halving forward", the window dates and held-out rows of idea
`halving`. Found only pointers that it is still open: `results/halving.md` ("can be judged
honestly only by watching it"), `halving-2.md` ("No more backtests of the halving family are
worth running before that window is scored once"), `ideas.md` ("Only the forward window
(2025-10..2026-10) is left") and `SUMMARY.md` ("Leads still open: the halving window's one
forward score (#137)"). `tries.md` has no `heldout` row of idea `halving`.

## What the earlier cards fix (not changed here)

- Rule `halving-alone` (`cards/halving.md`, frozen again in `halving-2.md`): the coin's slot is
  held every week except when 548 <= days since the last BTC halving < 913; then the slot is
  cash. BTC calendar 2012-11-28, 2016-07-09, 2020-05-11, 2024-04-19. Window of the fourth cycle:
  **2025-10-19..2026-10-18** (days 548..912 after 2024-04-19). Weekly decision on Friday
  (`common.weekly`), 365 bars of history before a coin can be held, fills and fees from
  `grimstrade.gym` unchanged (next open, crypto taker fee), cash earns 0. Code:
  `halving2.alone` with the BTC calendar (the "BTC alone, BTC clock" row of `halving-2`).
- Twin: `tsmom12` (`cards/halving.md`); also `bh` (buy-and-hold), as in `halving-2`.
- Data definition (`halving-2.md`, "Data"): Coin Metrics community `PriceUSD`, close of day d =
  `PriceUSD` of d (fixed 00:00 UTC of d+1), open = previous close, high/low = max/min of the two,
  volume = reported spot volume (`halving2_core.bars`).
- Held-out line (`protocol.md`, "Periods" and the pass bar): the held-out year is looked at once
  per idea; it passes if the idea is not behind its twin there ("12 months cannot prove
  anything; it can only fail to contradict").
- The claim being scored (`cards/halving.md`): "Bitcoin peaks 12 to 18 months after each halving
  and falls for about a year after that."

## Addendum: choices where the cards are silent (written before computing)

- **A1 Scope.** BTC alone, BTC clock (`halving-alone@BTC`, `tsmom12@BTC`, `bh@BTC`). The
  original six-asset test differs from its twin only in the coin slots (ETFs are on `tsmom12` in
  both), and the held-out ETF bars would need the Yahoo cache, which this lane does not extend.
  ETH (the other live coin of the original test) is not scored here (follow-up, shown only if
  ever run).
- **A2 Span.** Runs decide from Friday 2025-10-17 (the last Friday before the window; all three
  hold BTC from the open of 2025-10-18) to 2026-10-18. The **window score** is each run's equity
  at the close of 2026-10-18 over its equity at the close of 2025-10-18, minus 1 (gym fees
  included). By the frozen weekly lag the rule still holds BTC on the window's first days and
  goes to cash from the Friday 2025-10-24 decision; it re-enters only after the window (Friday
  2026-10-23). These follow from the rule; nothing is adjusted for them.
- **A3 Metric.** Total return over the window, not Sharpe: the rule is in cash for about 359 of
  the 365 days, so its Sharpe over the window is near 0/0 and means nothing. Sharpe, return and
  drawdown over the run span still go into the `tries.md` rows as the harness writes them.
- **A4 Data.** Primary: the Coin Metrics snapshot already cached for `halving-2`
  (`<cache_root>/coinmetrics/full/2026-11-13/assets/btc/page-000.json`, last complete day
  2026-11-12), read with `halving2_core` and the cut moved from 2025-11-10 to 2026-11-12; nothing
  downloaded. Cross-check (robustness rows): Coinbase Exchange BTC-USD 1-minute candles already
  in the shared cache (`<cache_root>/coinbase/1m/BTC-USD/`, keyless public API, the venue family
  of `sources.py`); daily close = close of the last 1-minute candle that starts on that UTC day,
  bars built by the same `halving2_core.bars`. A differences table compares the two series on
  the window and on the train days both cover. No new host, no Yahoo request.
- **A5 Logging.** Idea `halving` (this is that idea's one held-out look; the harness refuses a
  second `heldout` variant row). Rows: `halving-alone@BTC-fwd` (`variant`, `heldout`),
  `tsmom12@BTC-fwd` and `bh@BTC-fwd` (`baseline`, `heldout`), and the same three on Coinbase
  bars tagged `@BTC-fwd-cb` (`robustness`). From/To cells are the run span (2025-10-17..2026-10-18),
  which starts three weeks before the protocol's held-out year: the window starts inside train.
- **A6 Protocol deviation, stated.** `protocol.md` reserves the held-out look for ideas that
  passed train; `halving` failed train (bar 2). It is looked at anyway because every halving
  record since 2026-11-13 names this window as the only test left, and because the look cannot
  promote anything: a failed-train idea cannot become an M3 candidate whatever the window shows.
  This score is **kill-only**.

## Pass line (fixed now)

On the primary data (Coin Metrics), window score W(.) as in A2:

1. **F1 (twin, the protocol's held-out line):** W(`halving-alone@BTC`) >= W(`tsmom12@BTC`).
2. **F2 (the claim):** W(`halving-alone@BTC`) >= W(`bh@BTC`), i.e. BTC lost more over the window
   than the rule's few in-window days and one exit fee cost it.

**Not contradicted** if both hold; **contradicted** if either fails. If the Coinbase rows give a
different verdict, the score is "source-dependent", which counts as no support (not a pass).

Shown only, no verdict: BTC's window log return and drawdown on both sources; the day of BTC's
highest close between the 2024 halving and the window end, as days after the halving, next to
the folklore's "12 to 18 months" (days 365-548).

## Reading, written before the run

- **Not contradicted:** the one cycle the folklore had not seen behaved as the window predicts.
  One episode: the z of `halving-alone` (about 3.2-3.6 against a bar of 4.69 or more) and the
  bar do not move; the idea stays failed on train and is not an M3 candidate. It stays a lead to
  watch, with the next window opening about 18 months after the next halving (about 2029-10).
- **Contradicted:** the folklore window missed the one unseen cycle. `halving-alone` is closed
  as an in-sample coincidence fitted on three winters; the halving family has no open item left.

## What was seen before (disclosures)

- All halving records (`cards/halving.md`, `results/halving.md`, `results/halving-shift.md`,
  `halving-2.md`, `results/halving-2.md`) and the protocol.
- `halving-2`'s BTC replication ran through 2025-11-09, so the window's first 22 days were inside
  a train run already; no number for those days alone was printed there.
- Other lanes have read held-out crypto rows (for example `breadth-1-cm`, `carry-3`).
- **The writer's general knowledge** (a language model with a training cutoff in mid-2026)
  includes BTC's broad path into 2026: a high in early October 2025 and a large fall in the
  following months. The direction of a good part of the window is therefore known in outline
  before the run; the pass line above was not tuned to it (it is the protocol's line and the
  claim's own), but the score is not blind.
