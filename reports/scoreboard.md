# Scoreboard

Forward paper trading on real prices, fake money (10,000 USD start per strategy). Fills at the next open after each decision, after fees and slippage.

| Strategy | Since | Days | Equity (USD) | Return | Beats yardsticks | Sharpe | Deflated Sharpe | Max drawdown | Turnover/yr |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| own_vol_70 | 2026-11-25 | 7 | 10,131 | +1.3% | 1 of 4 | - | - | 0.0% | 12.05 |
| crypto_mean_reversion | 2026-11-12 | 20 | 10,006 | +0.1% | 4 of 4 | - | - | 0.0% | 0.00 |
| ts_momentum | 2026-11-12 | 20 | 9,910 | -0.9% | 4 of 4 | - | - | 3.4% | 6.37 |
| sixty_forty | 2026-11-11 | 21 | 9,870 | -1.3% | - | - | - | 4.8% | 18.21 |
| preset_careful | 2026-11-13 | 19 | 9,863 | -1.4% | 3 of 4 | - | - | 3.3% | 7.90 |
| vol_target_spy | 2026-11-12 | 20 | 9,854 | -1.5% | 3 of 4 | - | - | 4.0% | 10.57 |
| preset_middle | 2026-11-13 | 19 | 9,852 | -1.5% | 3 of 4 | - | - | 4.2% | 8.11 |
| buy_hold_spy | 2026-11-11 | 21 | 9,719 | -2.8% | - | - | - | 8.9% | 18.01 |
| risk_parity | 2026-11-12 | 20 | 9,563 | -4.4% | 2 of 4 | - | - | 7.4% | 19.64 |
| xs_momentum | 2026-11-12 | 20 | 9,430 | -5.7% | 2 of 4 | - | - | 12.2% | 20.03 |
| equal_weight | 2026-11-11 | 21 | 9,111 | -8.9% | - | - | - | 12.0% | 19.70 |
| buy_hold_btc | 2026-11-11 | 21 | 7,986 | -20.1% | - | - | - | 21.1% | 20.48 |

Rows started on different days, and Return runs from each row's own start: compare rows by "Beats yardsticks" (each yardstick restarted with fresh cash at that row's start), not by Return.

Prices through: BTC 2026-11-30, ETH 2026-11-30, SPY 2026-11-30, QQQ 2026-11-30, GLD 2026-11-30, TLT 2026-11-30.

Strategies tried so far (the record's plus the research lane's): 4614. Sharpe: daily, 365 days/yr, above what idle cash earned in the gym (the 13-week T-bill rate; zero before the first stored rate, and in the live record a rate counts only from the day after it was stored), with its standard error (±): the true value lies within about two of those, 19 times in 20. Deflated Sharpe: how confident we can be that the Sharpe beats the best that luck alone would give across all the strategies tried (Bailey & López de Prado 2014). Both are shown after 30 days; before that they mean nothing. The deflated Sharpe is strict: with 4614 strategies tried, 95% needs a Sharpe ratio (return for the risk taken) above about 7.6 after six months, 5.3 after one year, 3.1 after three and 2.4 after five; a very good strategy has about 1. A low number is not a verdict against a strategy; it says the record is still too short.

Timing: the daily run is scheduled for 22:30 UTC, but GitHub starts it at about 02:00-06:13 UTC the next day. So a strategy that buys coins on its very first decision fills that buy one day later than in a 22:30 backtest started the same day. In 1994-2025 backtests, leaving out each strategy's first 30 days (a cut chosen after seeing the results), the two schedules differed by at most 0.004 Sharpe and 0.27 points of yearly return (`research/lagcost-1.md`).

Stored bars whose source later showed other prices: 3 (largest difference 0.01%). The stored values are kept; details in `data/revisions.jsonl`.
