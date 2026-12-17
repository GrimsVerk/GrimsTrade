# Backtest (hindsight, NOT the record)

The live strategies replayed over the stored price history with the same gym rules (next-open fills, fees, slippage, T-bill interest on cash). This is hindsight: the strategies were chosen knowing roughly how such rules did in the past. Only the forward record in `scoreboard.md` counts as evidence.

## All stored history

Strategies that need a year of history sit in cash at first.

| Strategy | Since | Days | Equity (USD) | Return | Sharpe | Deflated Sharpe | Max drawdown | Turnover/yr |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| buy_hold_spy | 2024-12-12 | 735 | 11,725 | +17.2% | 0.31 ±0.7 | 0% | 18.7% | 0.46 |
| crypto_mean_reversion | 2024-12-12 | 735 | 11,492 | +14.9% | 0.35 ±0.7 | 0% | 8.2% | 10.07 |
| vol_target_spy | 2024-12-12 | 735 | 11,263 | +12.6% | 0.24 ±0.7 | 0% | 11.4% | 4.98 |
| sixty_forty | 2024-12-12 | 735 | 11,040 | +10.4% | 0.14 ±0.7 | 0% | 11.2% | 0.82 |
| own_vol_70 (fixed 70%) | 2024-12-12 | 735 | 10,789 | +7.9% | -0.00 ±0.7 | 0% | 4.4% | 1.12 |
| preset_middle | 2024-12-12 | 735 | 10,612 | +6.1% | -0.08 ±0.7 | 0% | 7.9% | 4.23 |
| ts_momentum | 2024-12-12 | 735 | 10,601 | +6.0% | -0.12 ±0.7 | 0% | 6.4% | 3.88 |
| preset_careful | 2024-12-12 | 735 | 10,495 | +5.0% | -0.17 ±0.7 | 0% | 7.5% | 4.93 |
| risk_parity | 2024-12-12 | 735 | 9,552 | -4.5% | -0.53 ±0.7 | 0% | 14.5% | 1.07 |
| equal_weight | 2024-12-12 | 735 | 8,712 | -12.9% | -0.35 ±0.7 | 0% | 28.8% | 1.50 |
| xs_momentum | 2024-12-12 | 735 | 6,552 | -34.5% | -1.03 ±0.7 | 0% | 41.6% | 2.31 |
| buy_hold_btc | 2024-12-12 | 735 | 4,359 | -56.4% | -0.76 ±0.7 | 0% | 65.5% | 0.57 |

## Last 365 days

With under two years stored, a strategy needing a year of history may still start this window in cash.

| Strategy | Since | Days | Equity (USD) | Return | Sharpe | Deflated Sharpe | Max drawdown | Turnover/yr |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| own_vol_70 (fixed 70%) | 2025-12-17 | 365 | 10,380 | +3.8% | 0.03 ±1.0 | 0% | 4.4% | 2.19 |
| buy_hold_spy | 2025-12-17 | 365 | 10,377 | +3.8% | 0.07 ±1.0 | 0% | 11.6% | 0.94 |
| vol_target_spy | 2025-12-17 | 365 | 10,331 | +3.3% | 0.01 ±1.0 | 0% | 7.4% | 5.77 |
| crypto_mean_reversion | 2025-12-17 | 365 | 10,243 | +2.4% | -0.14 ±1.0 | 0% | 3.9% | 8.91 |
| preset_middle | 2025-12-17 | 365 | 10,228 | +2.3% | -0.07 ±1.0 | 0% | 7.9% | 8.21 |
| ts_momentum | 2025-12-17 | 365 | 10,221 | +2.2% | -0.11 ±1.0 | 0% | 6.5% | 7.06 |
| sixty_forty | 2025-12-17 | 365 | 10,144 | +1.4% | -0.17 ±1.0 | 0% | 6.8% | 1.30 |
| preset_careful | 2025-12-17 | 365 | 10,134 | +1.3% | -0.18 ±1.0 | 0% | 7.5% | 9.65 |
| risk_parity | 2025-12-17 | 365 | 9,200 | -8.0% | -0.73 ±1.0 | 0% | 14.6% | 1.78 |
| equal_weight | 2025-12-17 | 365 | 8,006 | -19.9% | -1.00 ±1.0 | 0% | 25.1% | 2.05 |
| xs_momentum | 2025-12-17 | 365 | 7,262 | -27.4% | -1.17 ±1.0 | 0% | 34.7% | 4.76 |
| buy_hold_btc | 2025-12-17 | 365 | 5,059 | -49.4% | -1.23 ±1.0 | 0% | 55.6% | 1.18 |

Strategies tried so far (the record's plus the research lane's): 6114. Sharpe: daily, 365 days/yr, above what idle cash earned in the gym (the 13-week T-bill rate; zero before the first stored rate, and in the live record a rate counts only from the day after it was stored), with its standard error (±): the true value lies within about two of those, 19 times in 20. Deflated Sharpe: how confident we can be that the Sharpe beats the best that luck alone would give across all the strategies tried (Bailey & López de Prado 2014). Both are shown after 30 days; before that they mean nothing. The deflated Sharpe is strict: with 6114 strategies tried, 95% needs a Sharpe ratio (return for the risk taken) above about 7.7 after six months, 5.4 after one year, 3.1 after three and 2.4 after five; a very good strategy has about 1. A low number is not a verdict against a strategy; it says the record is still too short.

Rows marked fixed 70%: the book holds `tsmom12` at a fixed 70% until its own volatility estimate exists, so this replay never ran the own-vol rule: own_vol_70 (fixed 70%) (DECISIONS 2026-12-07).
