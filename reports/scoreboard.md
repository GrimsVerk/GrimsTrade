# Scoreboard

Forward paper trading on real prices, fake money (10,000 USD start per strategy). Fills at the next open after each decision, after fees and slippage.

| Strategy | Since | Days | Equity (USD) | Return | Beats yardsticks | Sharpe | Deflated Sharpe | Max drawdown | Turnover/yr |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| own_vol_70 (fixed 70%) | 2026-11-25 | 31 | 10,213 | +2.1% | - | 3.57 ±3.5 | - | 1.6% | 2.72 |
| crypto_mean_reversion | 2026-11-12 | 44 | 10,034 | +0.3% | 4 of 4 | - | - | 0.0% | 0.00 |
| ts_momentum | 2026-11-12 | 44 | 10,019 | +0.2% | 4 of 4 | -0.07 ±2.9 | 0% | 3.4% | 3.08 |
| preset_middle | 2026-11-13 | 43 | 9,974 | -0.3% | 4 of 4 | -0.35 ±2.9 | 0% | 4.2% | 3.76 |
| preset_careful | 2026-11-13 | 43 | 9,962 | -0.4% | 4 of 4 | -0.64 ±2.9 | 0% | 3.3% | 4.82 |
| vol_target_spy | 2026-11-12 | 44 | 9,926 | -0.7% | 4 of 4 | -0.81 ±2.9 | 0% | 4.0% | 7.18 |
| sixty_forty | 2026-11-11 | 45 | 9,896 | -1.0% | - | -0.77 ±2.8 | 0% | 4.8% | 8.88 |
| buy_hold_spy | 2026-11-11 | 45 | 9,847 | -1.5% | - | -0.48 ±2.8 | 0% | 9.1% | 8.44 |
| xs_momentum | 2026-11-12 | 44 | 9,520 | -4.8% | 2 of 4 | -1.20 ±2.9 | 0% | 12.6% | 11.05 |
| risk_parity | 2026-11-12 | 44 | 9,433 | -5.7% | 2 of 4 | -2.72 ±2.9 | 0% | 8.7% | 9.58 |
| equal_weight | 2026-11-11 | 45 | 8,843 | -11.6% | - | -3.30 ±2.9 | 0% | 16.6% | 10.54 |
| buy_hold_btc | 2026-11-11 | 45 | 6,597 | -34.0% | - | -4.05 ±2.9 | 0% | 42.3% | 11.00 |

Rows started on different days, and Return runs from each row's own start: compare rows by "Beats yardsticks" (each yardstick restarted with fresh cash at that row's start), not by Return.

Prices through: BTC 2026-12-24, ETH 2026-12-24, SPY 2026-12-24, QQQ 2026-12-24, GLD 2026-12-24, TLT 2026-12-24.

Strategies tried so far (the record's plus the research lane's): 6114. Sharpe: daily, 365 days/yr, above what idle cash earned in the gym (the 13-week T-bill rate; zero before the first stored rate, and in the live record a rate counts only from the day after it was stored), with its standard error (±): the true value lies within about two of those, 19 times in 20. Deflated Sharpe: how confident we can be that the Sharpe beats the best that luck alone would give across all the strategies tried (Bailey & López de Prado 2014). Both are shown after 30 days; before that they mean nothing. The deflated Sharpe is strict: with 6114 strategies tried, 95% needs a Sharpe ratio (return for the risk taken) above about 7.7 after six months, 5.4 after one year, 3.1 after three and 2.4 after five; a very good strategy has about 1. A low number is not a verdict against a strategy; it says the record is still too short.

Timing: the daily run is scheduled for 22:30 UTC, but GitHub starts it at about 02:00-06:13 UTC the next day. So a strategy that buys coins on its very first decision fills that buy one day later than in a 22:30 backtest started the same day. In 1994-2025 backtests, leaving out each strategy's first 30 days (a cut chosen after seeing the results), the two schedules differed by at most 0.004 Sharpe and 0.27 points of yearly return (`research/lagcost-1.md`).

**"own_vol_70" holds a fixed 70% until its own volatility estimate exists.** It holds `tsmom12` at 70% until 52 weeks of its own `tsmom12` returns give it a sigma (about 2027-01; DECISIONS 2026-11-24). The row "own_vol_70 (fixed 70%)" is that stretch (its whole record so far, since 2026-11-25), shown apart: it is not the own-vol rule, has no deflated Sharpe and is not judged against the yardsticks. The own-vol record (row "own_vol_70", restarted with fresh cash) has not started: it starts at the book's first decision with an active sigma (DECISIONS 2026-12-07).

Runs that reported problems: 4. Latest, 2026-12-24T02:50:41Z: TLT 2026-12-22: yahoo now shows prices 0.03% away from the stored bar (kept as stored; see data/revisions.jsonl). All of them: `ledger/problems.jsonl`.

Stored bars whose source later showed other prices: 20 (largest difference 0.03%). The stored values are kept; details in `data/revisions.jsonl`.
