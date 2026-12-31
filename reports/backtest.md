# Backtest (hindsight, NOT the record)

The live strategies replayed over the stored price history with the same gym rules (next-open fills, fees, slippage, T-bill interest on cash). This is hindsight: the strategies were chosen knowing roughly how such rules did in the past. Only the forward record in `scoreboard.md` counts as evidence.

## All stored history

Strategies that need a year of history sit in cash at first.

| Strategy | Since | Days | Equity (USD) | Return | Sharpe | Deflated Sharpe | Max drawdown | Turnover/yr |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| buy_hold_spy | 2024-12-12 | 749 | 12,328 | +23.3% | 0.44 ±0.7 | 0% | 18.7% | 0.45 |
| crypto_mean_reversion | 2024-12-12 | 749 | 11,511 | +15.1% | 0.34 ±0.7 | 0% | 8.2% | 9.87 |
| vol_target_spy | 2024-12-12 | 749 | 11,465 | +14.6% | 0.31 ±0.7 | 0% | 11.4% | 4.98 |
| sixty_forty | 2024-12-12 | 749 | 11,262 | +12.6% | 0.22 ±0.7 | 0% | 11.2% | 0.81 |
| own_vol_70 (fixed 70%) | 2024-12-12 | 749 | 10,930 | +9.3% | 0.11 ±0.7 | 0% | 4.4% | 1.10 |
| preset_middle | 2024-12-12 | 749 | 10,837 | +8.4% | 0.04 ±0.7 | 0% | 7.9% | 4.15 |
| ts_momentum | 2024-12-12 | 749 | 10,797 | +8.0% | 0.01 ±0.7 | 0% | 6.4% | 3.81 |
| preset_careful | 2024-12-12 | 749 | 10,649 | +6.5% | -0.08 ±0.7 | 0% | 7.5% | 4.90 |
| risk_parity | 2024-12-12 | 749 | 9,775 | -2.2% | -0.42 ±0.7 | 0% | 14.5% | 1.06 |
| equal_weight | 2024-12-12 | 749 | 9,195 | -8.0% | -0.23 ±0.7 | 0% | 28.8% | 1.48 |
| xs_momentum | 2024-12-12 | 749 | 6,967 | -30.3% | -0.87 ±0.7 | 0% | 41.6% | 2.28 |
| buy_hold_btc | 2024-12-12 | 749 | 4,950 | -50.5% | -0.60 ±0.7 | 0% | 65.5% | 0.56 |

## Last 365 days

With under two years stored, a strategy needing a year of history may still start this window in cash.

| Strategy | Since | Days | Equity (USD) | Return | Sharpe | Deflated Sharpe | Max drawdown | Turnover/yr |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| buy_hold_spy | 2025-12-31 | 365 | 10,759 | +7.6% | 0.30 ±1.0 | 0% | 11.5% | 0.95 |
| own_vol_70 (fixed 70%) | 2025-12-31 | 365 | 10,457 | +4.6% | 0.14 ±1.0 | 0% | 4.4% | 2.19 |
| vol_target_spy | 2025-12-31 | 365 | 10,383 | +3.8% | 0.06 ±1.0 | 0% | 7.4% | 5.96 |
| ts_momentum | 2025-12-31 | 365 | 10,374 | +3.7% | 0.04 ±1.0 | 0% | 6.4% | 6.48 |
| preset_middle | 2025-12-31 | 365 | 10,368 | +3.7% | 0.04 ±1.0 | 0% | 7.9% | 7.45 |
| sixty_forty | 2025-12-31 | 365 | 10,264 | +2.6% | -0.06 ±1.0 | 0% | 6.8% | 1.25 |
| crypto_mean_reversion | 2025-12-31 | 365 | 10,246 | +2.5% | -0.14 ±1.0 | 0% | 3.9% | 8.90 |
| preset_careful | 2025-12-31 | 365 | 10,193 | +1.9% | -0.13 ±1.0 | 0% | 7.5% | 8.90 |
| risk_parity | 2025-12-31 | 365 | 9,339 | -6.6% | -0.63 ±1.0 | 0% | 14.5% | 1.75 |
| equal_weight | 2025-12-31 | 365 | 8,306 | -16.9% | -0.83 ±1.0 | 0% | 25.1% | 2.05 |
| xs_momentum | 2025-12-31 | 365 | 7,568 | -24.3% | -1.01 ±1.0 | 0% | 34.6% | 4.87 |
| buy_hold_btc | 2025-12-31 | 365 | 5,660 | -43.4% | -0.97 ±1.0 | 0% | 55.6% | 1.23 |

Strategies tried so far (the record's plus the research lane's): 6114. Sharpe: daily, 365 days/yr, above what idle cash earned in the gym (the 13-week T-bill rate; zero before the first stored rate, and in the live record a rate counts only from the day after it was stored), with its standard error (±): the true value lies within about two of those, 19 times in 20. Deflated Sharpe: how confident we can be that the Sharpe beats the best that luck alone would give across all the strategies tried (Bailey & López de Prado 2014). Both are shown after 30 days; before that they mean nothing. The deflated Sharpe is strict: with 6114 strategies tried, 95% needs a Sharpe ratio (return for the risk taken) above about 7.7 after six months, 5.4 after one year, 3.1 after three and 2.4 after five; a very good strategy has about 1. A low number is not a verdict against a strategy; it says the record is still too short.

Rows marked fixed 70%: the book holds `tsmom12` at a fixed 70% until its own volatility estimate exists, so this replay never ran the own-vol rule: own_vol_70 (fixed 70%) (DECISIONS 2026-12-07).
