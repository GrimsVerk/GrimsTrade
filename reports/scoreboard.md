# Scoreboard

Forward paper trading on real prices, fake money (10,000 USD start per strategy). Fills at the next open after each decision, after fees and slippage.

| Strategy | Since | Days | Equity (USD) | Return | Beats yardsticks | Sharpe | Deflated Sharpe | Max drawdown | Turnover/yr |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| own_vol_70 (fixed 70%) | 2026-11-25 | 14 | 10,091 | +0.9% | - | - | - | 0.8% | 6.02 |
| crypto_mean_reversion | 2026-11-12 | 27 | 10,014 | +0.1% | 4 of 4 | - | - | 0.0% | 0.00 |
| ts_momentum | 2026-11-12 | 27 | 9,852 | -1.5% | 4 of 4 | - | - | 3.4% | 4.71 |
| preset_careful | 2026-11-13 | 26 | 9,824 | -1.8% | 4 of 4 | - | - | 3.3% | 6.26 |
| vol_target_spy | 2026-11-12 | 27 | 9,809 | -1.9% | 4 of 4 | - | - | 4.0% | 8.11 |
| preset_middle | 2026-11-13 | 26 | 9,785 | -2.2% | 4 of 4 | - | - | 4.2% | 6.06 |
| sixty_forty | 2026-11-11 | 28 | 9,748 | -2.5% | - | - | - | 4.8% | 13.65 |
| buy_hold_spy | 2026-11-11 | 28 | 9,563 | -4.4% | - | - | - | 8.9% | 13.49 |
| risk_parity | 2026-11-12 | 27 | 9,298 | -7.0% | 2 of 4 | - | - | 7.6% | 15.05 |
| xs_momentum | 2026-11-12 | 27 | 9,092 | -9.1% | 2 of 4 | - | - | 12.2% | 17.58 |
| equal_weight | 2026-11-11 | 28 | 8,614 | -13.9% | - | - | - | 15.8% | 16.04 |
| buy_hold_btc | 2026-11-11 | 28 | 6,358 | -36.4% | - | - | - | 42.3% | 16.27 |

Rows started on different days, and Return runs from each row's own start: compare rows by "Beats yardsticks" (each yardstick restarted with fresh cash at that row's start), not by Return.

Prices through: BTC 2026-12-07, ETH 2026-12-07, SPY 2026-12-07, QQQ 2026-12-07, GLD 2026-12-07, TLT 2026-12-07.

Strategies tried so far (the record's plus the research lane's): 5847. Sharpe: daily, 365 days/yr, above what idle cash earned in the gym (the 13-week T-bill rate; zero before the first stored rate, and in the live record a rate counts only from the day after it was stored), with its standard error (±): the true value lies within about two of those, 19 times in 20. Deflated Sharpe: how confident we can be that the Sharpe beats the best that luck alone would give across all the strategies tried (Bailey & López de Prado 2014). Both are shown after 30 days; before that they mean nothing. The deflated Sharpe is strict: with 5847 strategies tried, 95% needs a Sharpe ratio (return for the risk taken) above about 7.7 after six months, 5.4 after one year, 3.1 after three and 2.4 after five; a very good strategy has about 1. A low number is not a verdict against a strategy; it says the record is still too short.

Timing: the daily run is scheduled for 22:30 UTC, but GitHub starts it at about 02:00-06:13 UTC the next day. So a strategy that buys coins on its very first decision fills that buy one day later than in a 22:30 backtest started the same day. In 1994-2025 backtests, leaving out each strategy's first 30 days (a cut chosen after seeing the results), the two schedules differed by at most 0.004 Sharpe and 0.27 points of yearly return (`research/lagcost-1.md`).

**"own_vol_70" holds a fixed 70% until its own volatility estimate exists.** It holds `tsmom12` at 70% until 52 weeks of its own `tsmom12` returns give it a sigma (about 2027-01; DECISIONS 2026-11-24). The row "own_vol_70 (fixed 70%)" is that stretch (its whole record so far, since 2026-11-25), shown apart: it is not the own-vol rule, has no deflated Sharpe and is not judged against the yardsticks. The own-vol record (row "own_vol_70", restarted with fresh cash) has not started: it starts at the book's first decision with an active sigma (DECISIONS 2026-12-07).

Stored bars whose source later showed other prices: 6 (largest difference 0.01%). The stored values are kept; details in `data/revisions.jsonl`.
