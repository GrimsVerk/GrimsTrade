# Backtest (hindsight, NOT the record)

The live strategies replayed over the stored price history with the same gym rules (next-open fills, fees, slippage, T-bill interest on cash). This is hindsight: the strategies were chosen knowing roughly how such rules did in the past. Only the forward record in `scoreboard.md` counts as evidence.

## All stored history

Strategies that need a year of history sit in cash at first.

| Strategy | Since | Days | Equity (USD) | Return | Sharpe | Deflated Sharpe | Max drawdown | Turnover/yr |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| buy_hold_spy | 2024-12-12 | 750 | 12,223 | +22.2% | 0.42 ±0.7 | 0% | 18.7% | 0.44 |
| crypto_mean_reversion | 2024-12-12 | 750 | 11,513 | +15.1% | 0.34 ±0.7 | 0% | 8.2% | 9.85 |
| vol_target_spy | 2024-12-12 | 750 | 11,416 | +14.2% | 0.29 ±0.7 | 0% | 11.4% | 4.98 |
| sixty_forty | 2024-12-12 | 750 | 11,126 | +11.3% | 0.17 ±0.7 | 0% | 11.2% | 0.81 |
| own_vol_70 (fixed 70%) | 2024-12-12 | 750 | 10,906 | +9.1% | 0.09 ±0.7 | 0% | 4.4% | 1.10 |
| preset_middle | 2024-12-12 | 750 | 10,795 | +8.0% | 0.02 ±0.7 | 0% | 7.9% | 4.15 |
| ts_momentum | 2024-12-12 | 750 | 10,763 | +7.6% | -0.02 ±0.7 | 0% | 6.4% | 3.81 |
| preset_careful | 2024-12-12 | 750 | 10,611 | +6.1% | -0.10 ±0.7 | 0% | 7.5% | 4.89 |
| risk_parity | 2024-12-12 | 750 | 9,695 | -3.0% | -0.46 ±0.7 | 0% | 14.5% | 1.06 |
| equal_weight | 2024-12-12 | 750 | 9,146 | -8.5% | -0.24 ±0.7 | 0% | 28.8% | 1.48 |
| xs_momentum | 2024-12-12 | 750 | 6,910 | -30.9% | -0.89 ±0.7 | 0% | 41.6% | 2.27 |
| buy_hold_btc | 2024-12-12 | 750 | 4,890 | -51.1% | -0.61 ±0.7 | 0% | 65.5% | 0.56 |

## Last 365 days

With under two years stored, a strategy needing a year of history may still start this window in cash.

| Strategy | Since | Days | Equity (USD) | Return | Sharpe | Deflated Sharpe | Max drawdown | Turnover/yr |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| buy_hold_spy | 2026-01-01 | 365 | 10,667 | +6.7% | 0.25 ±1.0 | 0% | 11.5% | 0.95 |
| own_vol_70 (fixed 70%) | 2026-01-01 | 365 | 10,433 | +4.3% | 0.10 ±1.0 | 0% | 4.4% | 2.19 |
| ts_momentum | 2026-01-01 | 365 | 10,341 | +3.4% | 0.00 ±1.0 | 0% | 6.4% | 6.48 |
| vol_target_spy | 2026-01-01 | 365 | 10,338 | +3.4% | 0.02 ±1.0 | 0% | 7.4% | 5.96 |
| preset_middle | 2026-01-01 | 365 | 10,328 | +3.3% | 0.01 ±1.0 | 0% | 7.9% | 7.44 |
| crypto_mean_reversion | 2026-01-01 | 365 | 10,247 | +2.5% | -0.14 ±1.0 | 0% | 3.9% | 8.90 |
| preset_careful | 2026-01-01 | 365 | 10,156 | +1.6% | -0.16 ±1.0 | 0% | 7.5% | 8.90 |
| sixty_forty | 2026-01-01 | 365 | 10,140 | +1.4% | -0.17 ±1.0 | 0% | 6.8% | 1.25 |
| risk_parity | 2026-01-01 | 365 | 9,230 | -7.7% | -0.70 ±1.0 | 0% | 14.6% | 1.78 |
| equal_weight | 2026-01-01 | 365 | 8,236 | -17.6% | -0.87 ±1.0 | 0% | 25.1% | 2.07 |
| xs_momentum | 2026-01-01 | 365 | 7,440 | -25.6% | -1.07 ±1.0 | 0% | 34.7% | 4.64 |
| buy_hold_btc | 2026-01-01 | 365 | 5,513 | -44.9% | -1.02 ±1.0 | 0% | 55.6% | 1.25 |

Strategies tried so far (the record's plus the research lane's): 6114. Sharpe: daily, 365 days/yr, above what idle cash earned in the gym (the 13-week T-bill rate; zero before the first stored rate, and in the live record a rate counts only from the day after it was stored), with its standard error (±): the true value lies within about two of those, 19 times in 20. Deflated Sharpe: how confident we can be that the Sharpe beats the best that luck alone would give across all the strategies tried (Bailey & López de Prado 2014). Both are shown after 30 days; before that they mean nothing. The deflated Sharpe is strict: with 6114 strategies tried, 95% needs a Sharpe ratio (return for the risk taken) above about 7.7 after six months, 5.4 after one year, 3.1 after three and 2.4 after five; a very good strategy has about 1. A low number is not a verdict against a strategy; it says the record is still too short.

Rows marked fixed 70%: the book holds `tsmom12` at a fixed 70% until its own volatility estimate exists, so this replay never ran the own-vol rule: own_vol_70 (fixed 70%) (DECISIONS 2026-12-07).
