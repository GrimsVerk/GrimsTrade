# Scoreboard

Forward paper trading on real prices, fake money (10,000 USD start per strategy). Fills at the next open after each decision, after fees and slippage.

| Strategy | Since | Days | Equity (USD) | Return | Beats yardsticks | Sharpe | Deflated Sharpe | Max drawdown | Turnover/yr |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| own_vol_70 (fixed 70%) | 2026-11-25 | 30 | 10,196 | +2.0% | - | 3.31 ±3.5 | - | 1.6% | 2.81 |
| crypto_mean_reversion | 2026-11-12 | 43 | 10,033 | +0.3% | 4 of 4 | - | - | 0.0% | 0.00 |
| ts_momentum | 2026-11-12 | 43 | 9,996 | -0.0% | 4 of 4 | -0.25 ±2.9 | 0% | 3.4% | 3.15 |
| preset_middle | 2026-11-13 | 42 | 9,947 | -0.5% | 4 of 4 | -0.54 ±2.9 | 0% | 4.2% | 3.85 |
| preset_careful | 2026-11-13 | 42 | 9,936 | -0.6% | 4 of 4 | -0.89 ±2.9 | 0% | 3.3% | 4.94 |
| vol_target_spy | 2026-11-12 | 43 | 9,891 | -1.1% | 4 of 4 | -1.11 ±2.9 | 0% | 4.0% | 6.49 |
| sixty_forty | 2026-11-11 | 44 | 9,860 | -1.4% | - | -1.00 ±2.9 | 0% | 4.8% | 9.08 |
| buy_hold_spy | 2026-11-11 | 44 | 9,770 | -2.3% | - | -0.74 ±2.9 | 0% | 9.1% | 8.64 |
| xs_momentum | 2026-11-12 | 43 | 9,441 | -5.6% | 2 of 4 | -1.43 ±2.9 | 0% | 12.6% | 11.31 |
| risk_parity | 2026-11-12 | 43 | 9,366 | -6.3% | 2 of 4 | -3.11 ±2.9 | 0% | 8.7% | 9.80 |
| equal_weight | 2026-11-11 | 44 | 8,723 | -12.8% | - | -3.76 ±2.9 | 0% | 16.6% | 10.78 |
| buy_hold_btc | 2026-11-11 | 44 | 6,305 | -37.0% | - | -4.70 ±2.9 | 0% | 42.3% | 11.23 |

Rows started on different days, and Return runs from each row's own start: compare rows by "Beats yardsticks" (each yardstick restarted with fresh cash at that row's start), not by Return.

Prices through: BTC 2026-12-23, ETH 2026-12-23, SPY 2026-12-23, QQQ 2026-12-23, GLD 2026-12-23, TLT 2026-12-23.

Strategies tried so far (the record's plus the research lane's): 6114. Sharpe: daily, 365 days/yr, above what idle cash earned in the gym (the 13-week T-bill rate; zero before the first stored rate, and in the live record a rate counts only from the day after it was stored), with its standard error (±): the true value lies within about two of those, 19 times in 20. Deflated Sharpe: how confident we can be that the Sharpe beats the best that luck alone would give across all the strategies tried (Bailey & López de Prado 2014). Both are shown after 30 days; before that they mean nothing. The deflated Sharpe is strict: with 6114 strategies tried, 95% needs a Sharpe ratio (return for the risk taken) above about 7.7 after six months, 5.4 after one year, 3.1 after three and 2.4 after five; a very good strategy has about 1. A low number is not a verdict against a strategy; it says the record is still too short.

Timing: the daily run is scheduled for 22:30 UTC, but GitHub starts it at about 02:00-06:13 UTC the next day. So a strategy that buys coins on its very first decision fills that buy one day later than in a 22:30 backtest started the same day. In 1994-2025 backtests, leaving out each strategy's first 30 days (a cut chosen after seeing the results), the two schedules differed by at most 0.004 Sharpe and 0.27 points of yearly return (`research/lagcost-1.md`).

**"own_vol_70" holds a fixed 70% until its own volatility estimate exists.** It holds `tsmom12` at 70% until 52 weeks of its own `tsmom12` returns give it a sigma (about 2027-01; DECISIONS 2026-11-24). The row "own_vol_70 (fixed 70%)" is that stretch (its whole record so far, since 2026-11-25), shown apart: it is not the own-vol rule, has no deflated Sharpe and is not judged against the yardsticks. The own-vol record (row "own_vol_70", restarted with fresh cash) has not started: it starts at the book's first decision with an active sigma (DECISIONS 2026-12-07).

Runs that reported problems: 4. Latest, 2026-12-24T02:50:41Z: TLT 2026-12-22: yahoo now shows prices 0.03% away from the stored bar (kept as stored; see data/revisions.jsonl). All of them: `ledger/problems.jsonl`.

Stored bars whose source later showed other prices: 20 (largest difference 0.03%). The stored values are kept; details in `data/revisions.jsonl`.
