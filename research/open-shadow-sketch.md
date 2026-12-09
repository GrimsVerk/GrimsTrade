# Sketch: an "open shadow" set of books (etf-open-alternatives-1, 2026-12-09)

Status: a sketch for the owner's decision. No card, no code, no runner change. It follows from
`research/etf-open-alternatives-1.md`: there is no open daily source for SPY, QQQ or GLD, so once the
runner switches to P2 and private mode, the ETF books publish commitments only (PR #502). This
sketch shows what a separate public record built only on fully open data could be, and what it
could not claim.

## The idea in one paragraph

Run the same rules as the live ETF books on open series that stand in for the ETFs, as a
separate set of books with its own name ("shadow"), its own ledger and its own scoreboard. Because
the inputs are open, every decision, weight and result can be published in full and recomputed
by anyone. The cost: the inputs are not the traded instruments, the equity series is public only
one to two months late, and gold and the coins have no open daily series at all.

## Open series and the lag each implies

| Stands in for | Open series | Licence / terms | robots.txt | When a day's value is public |
|---|---|---|---|---|
| SPY | Ken French data library, daily US market return (Mkt-RF + RF, value-weighted, total return) | free, no account, no terms (cite the library; precedent as Goyal-Welch) | data path `/pages/faculty/ken.french/ftp/` not disallowed (read 2026-12-09) | monthly updates: the 2026-11-12 snapshot ended 2026-09-30 and its file was built 2026-10-26, so a day is public **about 26 to 56 days** later |
| QQQ | Ken French, 10 industries daily, HiTec (value-weighted) | as above | as above | as above |
| TLT | US Treasury daily par yield curve, 20-year, rebuilt as a constant-maturity par bond (`research/lib/long_x.py`, `bond_returns`) | US government work, public domain | `Allow: /` | the same evening or the next business day (the 2026-11-12 15:29 UTC snapshot had 2026-11-10; 11-11 was a bond-market holiday) |
| cash | US Treasury daily bill rates, 13-week (already the runner's cash rate) | public domain | `Allow: /` | the same or the next business day |
| GLD | **none daily.** The only open gold series found is the World Bank Pink Sheet (CC BY 4.0), a monthly *average* published 2-4 business days after the month | - | - | not usable as a daily or month-end price: GLD is dropped |
| BTC, ETH | **none open** (exchange terms forbid redistribution) | - | - | coins are dropped |

The shadow universe is therefore three assets: market proxy, HiTec proxy, 20-year par bond, plus
cash. Ken French's other daily files (more industries, size or value portfolios) are open on the
same terms if a better QQQ stand-in is wanted; choosing among them would need its own card
because the two French proxies differ a lot from each other (HiTec vs market: daily tracking
error 12.6% a year, 1999-2025, `etf-open-alternatives-1.md`).

## Which books

Crypto-only books (`buy_hold_btc`, `crypto_mean_reversion`) have no shadow. The ETF books map as
follows; "same rule" means the live code runs unchanged on the shadow universe.

| Live book | Shadow version | Same rule? |
|---|---|---|
| `buy_hold_spy` | 100% market proxy | yes |
| `sixty_forty` | 60% market proxy, 40% par bond | yes |
| `vol_target_spy` | market proxy scaled by 10% / its 21-day vol | yes in form; in variant A its 21-day vol is one to two months old (below), which defeats the point of a one-month vol |
| `equal_weight` | equal parts of 3 assets instead of 6 | changed (no GLD, no coins) |
| `ts_momentum` | 12-month sign, 60-day EWMA vol, on 3 assets | yes in form, 3 assets |
| `xs_momentum` | top third of 3 assets = the single best one | changed in meaning (top 1 of 3 instead of 2 of 6) |
| `risk_parity` | 3-year inverse vol on 3 assets | yes in form, 3 assets |
| `preset_careful`, `preset_middle` | trend rule (and the 20% cap) on 3 assets; coin slots stay in cash | changed (no coin slots) |
| `own_vol_70` | tsmom12 sized by its own 52-week vol, decided on Fridays | yes in form, 3 assets |

## Dating: decisions and fills, so that nothing uses data before it was public

Two variants; the choice is the owner's.

**Variant A, stale-input forward record (the honest analogue of the live record).** Each day,
at the runner's time, the shadow decides with only the open data already public at that moment:
the Treasury curve and bill rate through the newest published day (usually yesterday), and the
French returns through the newest published update (one to two months old). The decision is
committed in full (weights and reason, public: the data is open) before the US close of that
day. It is in force from that close: the weights committed before the close of day t-1 apply to
the proxies' return from close t-1 to close t. There is no open in the French data, so fills are
at the close (close-to-close), one session later than the live books' next-open fill would be
at the earliest. Results are scored only when the French update that covers those days appears,
so the shadow scoreboard moves once a month, one to two months behind. Every rule input is as
known at decision time, so it is a real forward test, but of a **different rule**: the equity
signals are one to two months stale. For 12-month trend and 3-year volatility that changes little;
for the 21-day vol target it changes a lot.

**Variant B, delayed replay (cheaper, weaker claim).** Once a French update lands, replay the
live rules unchanged over the newly covered days, each day deciding on the shadow data through
the previous close and filling at the close (the gym's backtest convention). The rule code is
frozen by its commit time, which precedes the data, so the record is out of sample in rule time
only: decisions are made after the fact, and anyone could rerun them differently. It is a
monthly pre-registered backtest, not a forward test.

My call: variant A if the shadow is built at all, because it keeps the project's promise
("decided before the outcome") for every number it publishes; label it plainly as a stale-input
rule. Variant B adds little over the research backtests the project already runs.

## What it can and cannot claim

Can:
- A public, timestamped record (variant A) of the live rules' logic on open data, every number
  recomputable by anyone from the cited sources; full weights, not only commitments.
- A month-by-month public view of how the rule families (trend, risk parity, vol target, 60/40)
  behave out of sample, with the same code as the live books.

Cannot:
- Say anything about the returns of SPY, QQQ, GLD or TLT, or of the live books: the proxies are
  other series (QQQ is not HiTec; TLT is not a 20-year par bond; GLD and the coins are absent),
  and their fidelity to the ETFs is not measured (the only ETF data held is frozen for
  reproduction).
- Show tradable fills: index returns close to close, no spread, no open auction, costs only
  assumed; no fees, no distributions on ex-dates (the French returns already include dividends).
- Decide on current data (variant A uses stale equity data) or decide before the outcome at all
  (variant B).
- Be compared with the live books in public beyond what private mode allows (monthly whole
  percent per book): a public shadow-minus-live gap would reveal live performance.
- Show a daily equity curve without a check first: `shadow buy_hold_spy` is the French market
  index itself, so its daily curve is close to "lightly processed downloaded data" (data rule 2).
  Proposed: publish weights in full but results monthly in whole percent, as private mode does,
  unless the CoS rules that open data without terms may be shown daily.

## What building it would take (rough)

- A design note or card first (runner change: the CoS merge rule applies, with a dry run and a
  fresh review).
- Fetchers: Ken French daily factors and 10-industry zips (keyless, about 0.6 MB, checked once a
  day for a new build; re-fetched each run, never committed); the Treasury par yield curve CSV
  (same host as the bill rates the runner already reads).
- A proxy-bar builder: close-only bars from French returns and the par-bond level
  (move `bond_returns` from `research/lib/long_x.py` into `src/`), and a shadow universe; the gym
  already takes a `universe` argument.
- Variant A: a daily decision step in `daily.yml` writing `shadow/decisions.jsonl` on
  `paper-trail` (append-only), and a scoring step that runs when a new French build appears and
  appends `shadow/scoreboard.md`; tests offline with synthetic files; a dry run as for the
  data-exit lanes.
- Size: about two lane sessions for variant A (one for fetchers, bars and scoring, one for the
  runner step, tests, dry run and review); one for variant B (a monthly replay script and report).
- Before any build: the owner says whether public ETF-like numbers are worth a second ledger
  that is weeks late and is not the traded instruments. If not, nothing is lost: the live books
  keep their private record and their public commitments.
