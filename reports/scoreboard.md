# Scoreboard

Forward paper trading on real prices, fake money (10,000 USD start per strategy). Fills at the next open after each decision, after fees and slippage.

| Strategy | Since | Days | Equity (USD) | Return | Beats yardsticks | Sharpe | Deflated Sharpe | Max drawdown | Turnover/yr |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| own_vol_70 (fixed 70%) | 2026-11-25 | 37 | 10,156 | +1.6% | - | 2.05 ±3.1 | - | 1.6% | 2.27 |
| crypto_mean_reversion | 2026-11-12 | 51 | 10,042 | +0.4% | 4 of 4 | - | - | 0.0% | 0.00 |
| own_vol_70 | 2027-01-01 | 1 | 10,000 | +0.0% | 0 of 4 | - | - | 0.0% | 0.00 |
| ts_momentum | 2026-11-12 | 51 | 9,940 | -0.6% | 4 of 4 | -0.72 ±2.7 | 0% | 3.4% | 2.65 |
| preset_middle | 2026-11-13 | 50 | 9,877 | -1.2% | 4 of 4 | -1.00 ±2.7 | 0% | 4.2% | 3.23 |
| preset_careful | 2026-11-13 | 50 | 9,873 | -1.3% | 4 of 4 | -1.44 ±2.7 | 0% | 3.3% | 4.22 |
| vol_target_spy | 2026-11-12 | 51 | 9,817 | -1.8% | 4 of 4 | -1.61 ±2.7 | 0% | 4.0% | 6.30 |
| sixty_forty | 2026-11-11 | 52 | 9,668 | -3.3% | - | -1.98 ±2.7 | 0% | 4.8% | 7.68 |
| buy_hold_spy | 2026-11-11 | 52 | 9,624 | -3.8% | - | -1.14 ±2.7 | 0% | 9.1% | 7.29 |
| xs_momentum | 2026-11-12 | 51 | 9,362 | -6.4% | 2 of 4 | -1.52 ±2.7 | 0% | 12.6% | 9.51 |
| risk_parity | 2026-11-12 | 51 | 9,264 | -7.4% | 2 of 4 | -3.28 ±2.7 | 0% | 8.7% | 8.44 |
| equal_weight | 2026-11-11 | 52 | 8,751 | -12.5% | - | -3.31 ±2.7 | 0% | 16.6% | 9.14 |
| buy_hold_btc | 2026-11-11 | 52 | 6,617 | -33.8% | - | -3.66 ±2.7 | 0% | 42.3% | 9.64 |

Rows started on different days, and Return runs from each row's own start: compare rows by "Beats yardsticks" (each yardstick restarted with fresh cash at that row's start), not by Return.

Prices through: BTC 2026-12-31, ETH 2026-12-31, SPY 2026-12-31, QQQ 2026-12-31, GLD 2026-12-31, TLT 2026-12-31.

Strategies tried so far (the record's plus the research lane's): 6114. Sharpe: daily, 365 days/yr, above what idle cash earned in the gym (the 13-week T-bill rate; zero before the first stored rate, and in the live record a rate counts only from the day after it was stored), with its standard error (±): the true value lies within about two of those, 19 times in 20. Deflated Sharpe: how confident we can be that the Sharpe beats the best that luck alone would give across all the strategies tried (Bailey & López de Prado 2014). Both are shown after 30 days; before that they mean nothing. The deflated Sharpe is strict: with 6114 strategies tried, 95% needs a Sharpe ratio (return for the risk taken) above about 7.7 after six months, 5.4 after one year, 3.1 after three and 2.4 after five; a very good strategy has about 1. A low number is not a verdict against a strategy; it says the record is still too short.

Timing: the daily run is scheduled for 22:30 UTC, but GitHub starts it at about 02:00-06:13 UTC the next day. So a strategy that buys coins on its very first decision fills that buy one day later than in a 22:30 backtest started the same day. In 1994-2025 backtests, leaving out each strategy's first 30 days (a cut chosen after seeing the results), the two schedules differed by at most 0.004 Sharpe and 0.27 points of yearly return (`research/lagcost-1.md`).

**"own_vol_70" held a fixed 70% until its own volatility estimate existed.** It holds `tsmom12` at 70% until 52 weeks of its own `tsmom12` returns give it a sigma (about 2027-01; DECISIONS 2026-11-24). The row "own_vol_70 (fixed 70%)" is that stretch (2026-11-25 to 2026-12-31), shown apart: it is not the own-vol rule, has no deflated Sharpe and is not judged against the yardsticks. The own-vol record (row "own_vol_70", restarted with fresh cash) counts from 2027-01-01, its first decision with an active sigma (DECISIONS 2026-12-07).

Runs that reported problems: 4. Latest, 2026-12-24T02:50:41Z: TLT 2026-12-22: yahoo now shows prices 0.03% away from the stored bar (kept as stored; see data/revisions.jsonl). All of them: `ledger/problems.jsonl`.

Stored bars whose source later showed other prices: 20 (largest difference 0.03%). The stored values are kept; details in `data/revisions.jsonl`.
