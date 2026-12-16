# GrimsTrade

A trading robot that plays with **fake money on real prices**. No real money is ever involved.

Every evening after the US stock market closes, a robot on GitHub:

1. downloads the day's prices for Bitcoin, Ethereum and four big stock/bond/gold funds
   (SPY, QQQ, GLD, TLT),
2. asks each strategy what it wants to hold,
3. writes those choices into a logbook; if any old line is changed later, the robot notices
   and refuses to carry on,
4. "buys and sells" at the **next** day's opening price, paying realistic fees,
5. updates the scoreboard.

Each strategy starts with a pretend 10,000 USD. The simple yardsticks (hold Bitcoin, hold SPY,
60% stocks / 40% bonds, equal parts of everything) run next to five classic strategies from
published research (trend following, momentum, volatility targeting, risk parity, and short-term
"buy the dip" in crypto), two risk presets built on the trend rule, and `own_vol_70`, a trend book
scaled by its own volatility (it holds a fixed 70% until its own 52-week volatility exists, about
2027-01). A strategy only counts as good if it beats the yardsticks after fees, and after allowing
for how many ideas we tried (more tries means more luck to discount). That takes years, not
months: the research summary (2026-12-15) puts an even chance of confirming an edge of the size
published papers report in sample (pooled IR 0.30) at about 30 years of forward record; sooner, the
record can show that the strategies run as written and, once the carded stop rule is applied,
catch large failures.

## Where to look

- **Start here:** `reports/weekly.md` on the [paper-trail branch](../../tree/paper-trail): one
  screen, plain language, rewritten every run.
- Scoreboard: `reports/scoreboard.md` on the
  [paper-trail branch](../../tree/paper-trail) (appears after the first daily run).
- What each strategy *would* have done in past years: `reports/backtest.md`. This is a
  backtest (hindsight, easy to flatter), so it is kept apart from the real forward record.
- The logbook of every decision: `ledger/decisions.jsonl` on the same branch.
- What the research has found so far: [`research/SUMMARY.md`](research/SUMMARY.md) ("What we
  know now"); every record in one table: [`research/INDEX.md`](research/INDEX.md).
- What's being worked on: `next-steps.md`.
- New here? A plain-words guide with a glossary: [`docs/guide-for-a-layman.md`](docs/guide-for-a-layman.md).

Agents: start with `AGENTS.md`. License: MIT.
