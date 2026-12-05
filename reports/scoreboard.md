# Scoreboard

Forward paper trading on real prices, fake money (10,000 USD start per strategy). Fills at the next open after each decision, after fees and slippage.

| Strategy | Since | Days | Equity (USD) | Return | Beats yardsticks | Sharpe | Deflated Sharpe | Max drawdown | Turnover/yr |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| own_vol_70 | 2026-11-25 | 11 | 10,119 | +1.2% | 3 of 4 | - | - | 0.5% | 7.65 |
| crypto_mean_reversion | 2026-11-12 | 24 | 10,010 | +0.1% | 4 of 4 | - | - | 0.0% | 0.00 |
| ts_momentum | 2026-11-12 | 24 | 9,892 | -1.1% | 4 of 4 | - | - | 3.4% | 5.30 |
| preset_careful | 2026-11-13 | 23 | 9,851 | -1.5% | 4 of 4 | - | - | 3.3% | 6.52 |
| vol_target_spy | 2026-11-12 | 24 | 9,837 | -1.6% | 4 of 4 | - | - | 4.0% | 8.97 |
| preset_middle | 2026-11-13 | 23 | 9,831 | -1.7% | 4 of 4 | - | - | 4.2% | 6.85 |
| sixty_forty | 2026-11-11 | 25 | 9,783 | -2.2% | - | - | - | 4.8% | 15.29 |
| buy_hold_spy | 2026-11-11 | 25 | 9,655 | -3.5% | - | - | - | 8.9% | 15.10 |
| risk_parity | 2026-11-12 | 24 | 9,287 | -7.1% | 2 of 4 | - | - | 7.4% | 16.60 |
| xs_momentum | 2026-11-12 | 24 | 9,152 | -8.5% | 2 of 4 | - | - | 12.2% | 19.44 |
| equal_weight | 2026-11-11 | 25 | 8,567 | -14.3% | - | - | - | 14.3% | 17.15 |
| buy_hold_btc | 2026-11-11 | 25 | 6,094 | -39.1% | - | - | - | 39.1% | 17.75 |

Rows started on different days, and Return runs from each row's own start: compare rows by "Beats yardsticks" (each yardstick restarted with fresh cash at that row's start), not by Return.

Prices through: BTC 2026-12-04, ETH 2026-12-04, SPY 2026-12-04, QQQ 2026-12-04, GLD 2026-12-04, TLT 2026-12-04.

Strategies tried so far (the record's plus the research lane's): 5424. Sharpe: daily, 365 days/yr, above what idle cash earned in the gym (the 13-week T-bill rate; zero before the first stored rate, and in the live record a rate counts only from the day after it was stored), with its standard error (±): the true value lies within about two of those, 19 times in 20. Deflated Sharpe: how confident we can be that the Sharpe beats the best that luck alone would give across all the strategies tried (Bailey & López de Prado 2014). Both are shown after 30 days; before that they mean nothing. The deflated Sharpe is strict: with 5424 strategies tried, 95% needs a Sharpe ratio (return for the risk taken) above about 7.7 after six months, 5.4 after one year, 3.1 after three and 2.4 after five; a very good strategy has about 1. A low number is not a verdict against a strategy; it says the record is still too short.

Timing: the daily run is scheduled for 22:30 UTC, but GitHub starts it at about 02:00-06:13 UTC the next day. So a strategy that buys coins on its very first decision fills that buy one day later than in a 22:30 backtest started the same day. In 1994-2025 backtests, leaving out each strategy's first 30 days (a cut chosen after seeing the results), the two schedules differed by at most 0.004 Sharpe and 0.27 points of yearly return (`research/lagcost-1.md`).

Stored bars whose source later showed other prices: 6 (largest difference 0.01%). The stored values are kept; details in `data/revisions.jsonl`.
