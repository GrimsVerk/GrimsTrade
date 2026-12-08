# halving-score-1: the one forward score of BTC's 2025-10-19..2026-10-18 halving window

Status: **done (2026-12-07). Verdict: not contradicted, on both data sources. Kill-only score:
it changes no count, z or bar, and `halving` stays failed on train.** Card
`cards/halving-score-1.md` (pushed 21:00 UTC, commit 37ee4a40) before the run (21:02 UTC);
table `results/halving-score-1.md`; script `lib/halvingscore1.py` (pure parts
`lib/halvingscore1_core.py`, 5 tests in `tests/test_halvingscore1.py`). Branch
`halving-score-1`, PR #397. Research only: fake money, cached keyless data, nothing downloaded.

## Was it scored before?

No. `research/` (records, results, cards, `tries.md`, register), `SUMMARY.md` and
`next-steps.md` held only pointers saying the window was still open (`results/halving.md`,
`halving-2.md`, `ideas.md`, `SUMMARY.md` "Leads still open"), and no `heldout` row of idea
`halving`.

## What was scored (as carded)

The frozen `halving-alone` rule (`cards/halving.md`, `halving-2.md`) on BTC alone with the BTC
clock: BTC held every week except when 548 <= days since the last halving < 913; weekly Friday
decision, next-open fills, gym fees, cash 0. The fourth window is days 548..912 after
2024-04-19 = 2025-10-19..2026-10-18. Twin `tsmom12` and `bh`, as in the earlier tests. Window
score = equity at the close of 2026-10-18 over the close of 2025-10-18, minus 1. Pass line
(card): F1 rule >= `tsmom12` (the protocol's held-out line) and F2 rule >= `bh` (the claim:
BTC falls in the window). The addendum (card A1-A6) fixed scope (BTC only), span, the metric
(total return: the rule is in cash, so its Sharpe means nothing), data, logging and the stated
protocol deviation (a held-out look for an idea that failed train, kill-only) before any number.

## Result

| Source | `halving-alone` | `tsmom12` | `bh` | F1 (rule - twin) | F2 (rule - bh) |
|---|---:|---:|---:|---|---|
| Coin Metrics (primary, the card's data definition) | +2.9% | -21.4% | -23.5% | PASS (+24.3 pts) | PASS (+26.5 pts) |
| Coinbase (cross-check) | +2.9% | -21.3% | -23.5% | PASS (+24.2 pts) | PASS (+26.4 pts) |

- **BTC did fall over the window**: close 107,144 on 2025-10-18, 81,935 on 2026-10-18 (log
  -0.268), with a 48.9% drawdown inside the window (low 58,525 on 2026-06-30, Coin Metrics).
- **The peak came 535 days after the halving** (highest close 124,824 on 2025-10-06), inside
  the folklore's 12-18 months (days 365-548) and 13 days before the window opened.
- **The rule's +2.9%** is the six window days it still held BTC by the frozen weekly lag
  (2025-10-19..24, BTC up from 107,144 to 111,025), then cash from the open of 2025-10-25.
- **Against the twin, the whole gap is one month.** `tsmom12` held BTC until its Friday
  2025-11-21 decision (fill at the next open) and never re-entered in the window (exposure 10%);
  BTC lost 23.5% between the rule's exit and the twin's. After that both sat in cash; from
  2025-11-21 to the window end BTC lost only another 3.5% (down to the June low, then back).
  So F1 rests on a four-week lead of a calendar exit over a 12-month trend exit, in one episode.

## Data and source differences

Primary: Coin Metrics community `PriceUSD`, snapshot 2026-11-13 already cached for `halving-2`
(the same file; cut moved from 2025-11-10 to 2026-11-12). Cross-check: Coinbase Exchange
BTC-USD 1-minute candles already cached (`coinbase/1m/BTC-USD/`, keyless public API, the venue
family of `sources.py`), daily close = close of the day's last 1-minute candle (UTC), no gaps
in 2024-09-12..2026-11-12. No new host, no Yahoo request, 0 bytes downloaded. On the train days
the halving-2 runs used, this lane's Coin Metrics series is that same file, so it equals
`halving-2`'s series exactly there.

| Span | Common days | Median close gap (CB/CM - 1) | Largest abs gap | Daily return corr | Log return CM / CB |
|---|---:|---:|---:|---:|---:|
| train days both cover, 2024-09-13..2025-11-10 | 424 | +0.002% | 0.755% | 0.9961 | +0.5610 / +0.5599 |
| window 2025-10-18..2026-10-18 | 366 | +0.001% | 1.141% | 0.9966 | -0.2682 / -0.2680 |
| held-out year and after, 2025-11-11..2026-11-12 | 367 | +0.002% | 1.592% | 0.9958 | -0.3679 / -0.3524 |

The two sources agree to within 0.1 point on every window score; the verdict does not depend on
the source.

## What it means

- **Not contradicted, as the card's reading says:** the one cycle the folklore had not seen
  peaked inside the 12-18 months and fell through the window, so stepping out in days 548-912
  beat both holding and the trend rule this time. One episode, and the twin gap is one month
  of it.
- **Nothing moves.** `halving-alone` keeps +0.23 Sharpe over `tsmom12` in train, z about
  3.2-3.6 against the bar (4.72 in `BAR.md` now); one more episode cannot close that gap, and
  `halving-2` showed the effect lives only on BTC's calendar (no support from other coins' own
  halvings). `halving` stays failed on train (card bar 2), so it is not an M3 candidate (the
  protocol needs a train pass). The idea's one held-out look is now spent (the harness refuses
  a second `heldout` variant row).
- **Episodes: four BTC winters timed, one of them out of sample.** The window is still a
  calendar fitted on three winters by people who watched them; the fourth agreeing is what a
  real cycle would do and also what a lucky one-off would do. Next unseen window: about
  2029-10 (18 months after the next halving, expected around 2028-04).
- **Not blind:** the card disclosed that the writer's general knowledge included BTC's late-2025
  fall in outline. The pass line was the protocol's and the claim's own, not chosen for it.
- **Counts.** As far as this lane can find, `halving` is a protocol idea (`ideas.md`), not one
  of the borrowed-ideas family's mechanisms, so "29 tested by a strategy" does not include
  it. Proposal (the lead decides): no change to mechanisms, gates or bar; this is a held-out
  look, not a gate and not a new strategy test. The lead agreed (below).

## Caveats

- One episode; F1's margin comes from four weeks. A drawdown exit would not have matched it
  this year: BTC first closed 30% below its 2025-10-06 high on 2025-11-20 (already 19% below
  the window's start close) and 40% below on 2026-02-04 (32% below), so a 30-40% stop lands
  next to `tsmom12`, not next to the calendar exit (reviewer's check, same Coin Metrics file).
- BTC only. ETH, the other coin of the original six-asset test, was not scored, and will not
  be (lead's call below: it would be a second look at a spent window).
- Cash earns 0 (the original convention); with bill interest the rule's lead would be slightly
  larger.
- The run started three weeks before the protocol's held-out year (the window opens inside
  train); the `tries.md` rows say so in their From cells.

## Lead's calls (lead, 2026-12-08, after review, reversible by the owner)

- The stated protocol deviation (card A6: a held-out look for an idea that failed train) is
  **accepted**: kill-only, disclosed before the run, and the owner asked for the window to be
  scored as carded.
- The result is recorded as **not contradicted, one episode, kill-only**. It cannot promote
  `halving` to an M3 candidate (the idea failed train; the protocol needs a train pass).
- Counts unchanged: no new mechanism, gate or bar change.
- The ETH shown-only follow-up is **not queued**: it would be a second look at a spent window.
- The next unseen window (about 2029-10, 18 months after the next halving) stays a pointer
  only, not a lane.
