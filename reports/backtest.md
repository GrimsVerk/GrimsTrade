# Backtest (hindsight, NOT the record)

The live strategies replayed over the stored price history with the same gym rules (next-open fills, fees, slippage, T-bill interest on cash). This is hindsight: the strategies were chosen knowing roughly how such rules did in the past. Only the forward record in `scoreboard.md` counts as evidence.

## All stored history

Strategies that need a year of history sit in cash at first.

| Strategy | Since | Days | Equity (USD) | Return | Sharpe | Deflated Sharpe | Max drawdown | Turnover/yr |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| buy_hold_spy | 2024-12-12 | 733 | 11,746 | +17.5% | 0.32 ±0.7 | 0% | 18.7% | 0.46 |
| crypto_mean_reversion | 2024-12-12 | 733 | 11,489 | +14.9% | 0.35 ±0.7 | 0% | 8.2% | 10.10 |
| vol_target_spy | 2024-12-12 | 733 | 11,269 | +12.7% | 0.24 ±0.7 | 0% | 11.4% | 5.00 |
| sixty_forty | 2024-12-12 | 733 | 11,090 | +10.9% | 0.16 ±0.7 | 0% | 11.2% | 0.81 |
| own_vol_70 (fixed 70%) | 2024-12-12 | 733 | 10,774 | +7.7% | -0.01 ±0.7 | 0% | 4.4% | 1.13 |
| preset_middle | 2024-12-12 | 733 | 10,590 | +5.9% | -0.09 ±0.7 | 0% | 7.9% | 4.24 |
| ts_momentum | 2024-12-12 | 733 | 10,582 | +5.8% | -0.13 ±0.7 | 0% | 6.4% | 3.89 |
| preset_careful | 2024-12-12 | 733 | 10,484 | +4.8% | -0.17 ±0.7 | 0% | 7.5% | 4.94 |
| risk_parity | 2024-12-12 | 733 | 9,605 | -3.9% | -0.50 ±0.7 | 0% | 14.0% | 1.06 |
| equal_weight | 2024-12-12 | 733 | 8,793 | -12.1% | -0.33 ±0.7 | 0% | 28.2% | 1.50 |
| xs_momentum | 2024-12-12 | 733 | 6,549 | -34.5% | -1.03 ±0.7 | 0% | 41.4% | 2.31 |
| buy_hold_btc | 2024-12-12 | 733 | 4,530 | -54.7% | -0.72 ±0.7 | 0% | 65.5% | 0.57 |

## Last 365 days

With under two years stored, a strategy needing a year of history may still start this window in cash.

| Strategy | Since | Days | Equity (USD) | Return | Sharpe | Deflated Sharpe | Max drawdown | Turnover/yr |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| buy_hold_spy | 2025-12-15 | 365 | 10,371 | +3.7% | 0.07 ±1.0 | 0% | 11.4% | 0.94 |
| own_vol_70 (fixed 70%) | 2025-12-15 | 365 | 10,370 | +3.7% | 0.02 ±1.0 | 0% | 4.4% | 2.19 |
| vol_target_spy | 2025-12-15 | 365 | 10,316 | +3.2% | 0.00 ±1.0 | 0% | 7.4% | 5.80 |
| crypto_mean_reversion | 2025-12-15 | 365 | 10,243 | +2.4% | -0.14 ±1.0 | 0% | 3.9% | 8.91 |
| preset_middle | 2025-12-15 | 365 | 10,211 | +2.1% | -0.09 ±1.0 | 0% | 7.9% | 8.21 |
| sixty_forty | 2025-12-15 | 365 | 10,206 | +2.1% | -0.11 ±1.0 | 0% | 6.8% | 1.20 |
| ts_momentum | 2025-12-15 | 365 | 10,206 | +2.1% | -0.13 ±1.0 | 0% | 6.5% | 7.06 |
| preset_careful | 2025-12-15 | 365 | 10,126 | +1.3% | -0.19 ±1.0 | 0% | 7.5% | 9.65 |
| risk_parity | 2025-12-15 | 365 | 9,270 | -7.3% | -0.68 ±1.0 | 0% | 14.1% | 1.77 |
| equal_weight | 2025-12-15 | 365 | 8,032 | -19.7% | -0.98 ±1.0 | 0% | 24.4% | 2.04 |
| xs_momentum | 2025-12-15 | 365 | 7,177 | -28.2% | -1.21 ±1.0 | 0% | 34.4% | 4.74 |
| buy_hold_btc | 2025-12-15 | 365 | 5,243 | -47.6% | -1.16 ±1.0 | 0% | 55.6% | 1.18 |

Strategies tried so far (the record's plus the research lane's): 6098. Sharpe: daily, 365 days/yr, above what idle cash earned in the gym (the 13-week T-bill rate; zero before the first stored rate, and in the live record a rate counts only from the day after it was stored), with its standard error (±): the true value lies within about two of those, 19 times in 20. Deflated Sharpe: how confident we can be that the Sharpe beats the best that luck alone would give across all the strategies tried (Bailey & López de Prado 2014). Both are shown after 30 days; before that they mean nothing. The deflated Sharpe is strict: with 6098 strategies tried, 95% needs a Sharpe ratio (return for the risk taken) above about 7.7 after six months, 5.4 after one year, 3.1 after three and 2.4 after five; a very good strategy has about 1. A low number is not a verdict against a strategy; it says the record is still too short.

Rows marked fixed 70%: the book holds `tsmom12` at a fixed 70% until its own volatility estimate exists, so this replay never ran the own-vol rule: own_vol_70 (fixed 70%) (DECISIONS 2026-12-07).
