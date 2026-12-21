# Scoreboard

Forward paper trading on real prices, fake money (10,000 USD start per strategy). Fills at the next open after each decision, after fees and slippage.

| Strategy | Since | Days | Equity (USD) | Return | Beats yardsticks | Sharpe | Deflated Sharpe | Max drawdown | Turnover/yr |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| own_vol_70 (fixed 70%) | 2026-11-25 | 27 | 10,181 | +1.8% | - | - | - | 1.6% | 3.12 |
| crypto_mean_reversion | 2026-11-12 | 40 | 10,029 | +0.3% | 4 of 4 | - | - | 0.0% | 0.00 |
| ts_momentum | 2026-11-12 | 40 | 9,975 | -0.3% | 4 of 4 | -0.41 ±3.0 | 0% | 3.4% | 3.27 |
| preset_middle | 2026-11-13 | 39 | 9,923 | -0.8% | 4 of 4 | -0.72 ±3.1 | 0% | 4.2% | 4.16 |
| preset_careful | 2026-11-13 | 39 | 9,907 | -0.9% | 4 of 4 | -1.19 ±3.1 | 0% | 3.3% | 4.30 |
| vol_target_spy | 2026-11-12 | 40 | 9,852 | -1.5% | 4 of 4 | -1.45 ±3.0 | 0% | 4.0% | 6.55 |
| sixty_forty | 2026-11-11 | 41 | 9,824 | -1.8% | - | -1.25 ±3.0 | 0% | 4.8% | 9.75 |
| buy_hold_spy | 2026-11-11 | 41 | 9,676 | -3.2% | - | -1.08 ±3.0 | 0% | 9.1% | 9.28 |
| xs_momentum | 2026-11-12 | 40 | 9,429 | -5.7% | 2 of 4 | -1.51 ±3.0 | 0% | 12.6% | 12.17 |
| risk_parity | 2026-11-12 | 40 | 9,370 | -6.3% | 2 of 4 | -3.21 ±3.0 | 0% | 8.7% | 10.53 |
| equal_weight | 2026-11-11 | 41 | 8,723 | -12.8% | - | -3.95 ±3.0 | 0% | 16.6% | 11.46 |
| buy_hold_btc | 2026-11-11 | 41 | 6,224 | -37.8% | - | -5.29 ±3.0 | 0% | 42.3% | 11.93 |

Rows started on different days, and Return runs from each row's own start: compare rows by "Beats yardsticks" (each yardstick restarted with fresh cash at that row's start), not by Return.

Prices through: BTC 2026-12-20, ETH 2026-12-20, SPY 2026-12-18, QQQ 2026-12-18, GLD 2026-12-18, TLT 2026-12-18.

Strategies tried so far (the record's plus the research lane's): 6114. Sharpe: daily, 365 days/yr, above what idle cash earned in the gym (the 13-week T-bill rate; zero before the first stored rate, and in the live record a rate counts only from the day after it was stored), with its standard error (±): the true value lies within about two of those, 19 times in 20. Deflated Sharpe: how confident we can be that the Sharpe beats the best that luck alone would give across all the strategies tried (Bailey & López de Prado 2014). Both are shown after 30 days; before that they mean nothing. The deflated Sharpe is strict: with 6114 strategies tried, 95% needs a Sharpe ratio (return for the risk taken) above about 7.7 after six months, 5.4 after one year, 3.1 after three and 2.4 after five; a very good strategy has about 1. A low number is not a verdict against a strategy; it says the record is still too short.

Timing: the daily run is scheduled for 22:30 UTC, but GitHub starts it at about 02:00-06:13 UTC the next day. So a strategy that buys coins on its very first decision fills that buy one day later than in a 22:30 backtest started the same day. In 1994-2025 backtests, leaving out each strategy's first 30 days (a cut chosen after seeing the results), the two schedules differed by at most 0.004 Sharpe and 0.27 points of yearly return (`research/lagcost-1.md`).

**"own_vol_70" holds a fixed 70% until its own volatility estimate exists.** It holds `tsmom12` at 70% until 52 weeks of its own `tsmom12` returns give it a sigma (about 2027-01; DECISIONS 2026-11-24). The row "own_vol_70 (fixed 70%)" is that stretch (its whole record so far, since 2026-11-25), shown apart: it is not the own-vol rule, has no deflated Sharpe and is not judged against the yardsticks. The own-vol record (row "own_vol_70", restarted with fresh cash) has not started: it starts at the book's first decision with an active sigma (DECISIONS 2026-12-07).

Runs that reported problems: 3. Latest, 2026-12-20T01:15:38Z: QQQ 2026-12-18: yahoo now shows prices 0.01% away from the stored bar (kept as stored; see data/revisions.jsonl); TLT 2026-12-18: yahoo now shows prices 0.02% away from the stored bar (kept as stored; see data/revisions.jsonl). All of them: `ledger/problems.jsonl`.

Stored bars whose source later showed other prices: 17 (largest difference 0.02%). The stored values are kept; details in `data/revisions.jsonl`.
