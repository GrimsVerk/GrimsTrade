# Scoreboard

Forward paper trading on real prices, fake money (10,000 USD start per strategy). Fills at the next open after each decision, after fees and slippage.

| Strategy | Since | Days | Equity (USD) | Return | Beats yardsticks | Sharpe | Deflated Sharpe | Max drawdown | Turnover/yr |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| own_vol_70 (fixed 70%) | 2026-11-25 | 36 | 10,200 | +2.0% | - | 2.93 ±3.2 | - | 1.6% | 2.34 |
| crypto_mean_reversion | 2026-11-12 | 49 | 10,040 | +0.4% | 4 of 4 | - | - | 0.0% | 0.00 |
| ts_momentum | 2026-11-12 | 49 | 9,999 | -0.0% | 4 of 4 | -0.27 ±2.7 | 0% | 3.4% | 2.76 |
| preset_middle | 2026-11-13 | 48 | 9,948 | -0.5% | 4 of 4 | -0.54 ±2.8 | 0% | 4.2% | 3.37 |
| preset_careful | 2026-11-13 | 48 | 9,940 | -0.6% | 4 of 4 | -0.86 ±2.8 | 0% | 3.3% | 4.40 |
| vol_target_spy | 2026-11-12 | 49 | 9,903 | -1.0% | 4 of 4 | -0.99 ±2.7 | 0% | 4.0% | 6.44 |
| sixty_forty | 2026-11-11 | 50 | 9,853 | -1.5% | - | -1.01 ±2.7 | 0% | 4.8% | 7.98 |
| buy_hold_spy | 2026-11-11 | 50 | 9,794 | -2.1% | - | -0.63 ±2.7 | 0% | 9.1% | 7.58 |
| xs_momentum | 2026-11-12 | 49 | 9,441 | -5.6% | 2 of 4 | -1.35 ±2.7 | 0% | 12.6% | 9.90 |
| risk_parity | 2026-11-12 | 49 | 9,341 | -6.6% | 2 of 4 | -3.01 ±2.7 | 0% | 8.7% | 8.64 |
| equal_weight | 2026-11-11 | 50 | 8,724 | -12.8% | - | -3.47 ±2.7 | 0% | 16.6% | 9.50 |
| buy_hold_btc | 2026-11-11 | 50 | 6,441 | -35.6% | - | -4.07 ±2.7 | 0% | 42.3% | 10.00 |

Rows started on different days, and Return runs from each row's own start: compare rows by "Beats yardsticks" (each yardstick restarted with fresh cash at that row's start), not by Return.

Prices through: BTC 2026-12-29, ETH 2026-12-29, SPY 2026-12-29, QQQ 2026-12-29, GLD 2026-12-29, TLT 2026-12-29.

Strategies tried so far (the record's plus the research lane's): 6114. Sharpe: daily, 365 days/yr, above what idle cash earned in the gym (the 13-week T-bill rate; zero before the first stored rate, and in the live record a rate counts only from the day after it was stored), with its standard error (±): the true value lies within about two of those, 19 times in 20. Deflated Sharpe: how confident we can be that the Sharpe beats the best that luck alone would give across all the strategies tried (Bailey & López de Prado 2014). Both are shown after 30 days; before that they mean nothing. The deflated Sharpe is strict: with 6114 strategies tried, 95% needs a Sharpe ratio (return for the risk taken) above about 7.7 after six months, 5.4 after one year, 3.1 after three and 2.4 after five; a very good strategy has about 1. A low number is not a verdict against a strategy; it says the record is still too short.

Timing: the daily run is scheduled for 22:30 UTC, but GitHub starts it at about 02:00-06:13 UTC the next day. So a strategy that buys coins on its very first decision fills that buy one day later than in a 22:30 backtest started the same day. In 1994-2025 backtests, leaving out each strategy's first 30 days (a cut chosen after seeing the results), the two schedules differed by at most 0.004 Sharpe and 0.27 points of yearly return (`research/lagcost-1.md`).

**"own_vol_70" holds a fixed 70% until its own volatility estimate exists.** It holds `tsmom12` at 70% until 52 weeks of its own `tsmom12` returns give it a sigma (about 2027-01; DECISIONS 2026-11-24). The row "own_vol_70 (fixed 70%)" is that stretch (its whole record so far, since 2026-11-25), shown apart: it is not the own-vol rule, has no deflated Sharpe and is not judged against the yardsticks. The own-vol record (row "own_vol_70", restarted with fresh cash) has not started: it starts at the book's first decision with an active sigma (DECISIONS 2026-12-07).

Runs that reported problems: 4. Latest, 2026-12-24T02:50:41Z: TLT 2026-12-22: yahoo now shows prices 0.03% away from the stored bar (kept as stored; see data/revisions.jsonl). All of them: `ledger/problems.jsonl`.

Stored bars whose source later showed other prices: 20 (largest difference 0.03%). The stored values are kept; details in `data/revisions.jsonl`.
