# Backtest (hindsight, NOT the record)

The live strategies replayed over the stored price history with the same gym rules (next-open fills, fees, slippage, T-bill interest on cash). This is hindsight: the strategies were chosen knowing roughly how such rules did in the past. Only the forward record in `scoreboard.md` counts as evidence.

## All stored history

Strategies that need a year of history sit in cash at first.

| Strategy | Since | Days | Equity (USD) | Return | Sharpe | Deflated Sharpe | Max drawdown | Turnover/yr |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| buy_hold_spy | 2024-12-12 | 741 | 12,312 | +23.1% | 0.45 ±0.7 | 0% | 18.7% | 0.45 |
| crypto_mean_reversion | 2024-12-12 | 741 | 11,500 | +15.0% | 0.34 ±0.7 | 0% | 8.2% | 9.98 |
| vol_target_spy | 2024-12-12 | 741 | 11,466 | +14.7% | 0.32 ±0.7 | 0% | 11.4% | 4.96 |
| sixty_forty | 2024-12-12 | 741 | 11,293 | +12.9% | 0.23 ±0.7 | 0% | 11.2% | 0.82 |
| own_vol_70 (fixed 70%) | 2024-12-12 | 741 | 10,920 | +9.2% | 0.11 ±0.7 | 0% | 4.4% | 1.11 |
| preset_middle | 2024-12-12 | 741 | 10,826 | +8.3% | 0.04 ±0.7 | 0% | 7.9% | 4.20 |
| ts_momentum | 2024-12-12 | 741 | 10,787 | +7.9% | 0.01 ±0.7 | 0% | 6.4% | 3.85 |
| preset_careful | 2024-12-12 | 741 | 10,639 | +6.4% | -0.08 ±0.7 | 0% | 7.5% | 4.90 |
| risk_parity | 2024-12-12 | 741 | 9,782 | -2.2% | -0.42 ±0.7 | 0% | 14.5% | 1.06 |
| equal_weight | 2024-12-12 | 741 | 9,128 | -8.7% | -0.24 ±0.7 | 0% | 28.8% | 1.49 |
| xs_momentum | 2024-12-12 | 741 | 6,931 | -30.7% | -0.89 ±0.7 | 0% | 41.6% | 2.29 |
| buy_hold_btc | 2024-12-12 | 741 | 4,754 | -52.5% | -0.65 ±0.7 | 0% | 65.5% | 0.57 |

## Last 365 days

With under two years stored, a strategy needing a year of history may still start this window in cash.

| Strategy | Since | Days | Equity (USD) | Return | Sharpe | Deflated Sharpe | Max drawdown | Turnover/yr |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| buy_hold_spy | 2025-12-23 | 365 | 10,710 | +7.1% | 0.28 ±1.0 | 0% | 11.5% | 0.96 |
| own_vol_70 (fixed 70%) | 2025-12-23 | 365 | 10,410 | +4.1% | 0.07 ±1.0 | 0% | 4.4% | 2.19 |
| vol_target_spy | 2025-12-23 | 365 | 10,349 | +3.5% | 0.03 ±1.0 | 0% | 7.4% | 5.81 |
| ts_momentum | 2025-12-23 | 365 | 10,276 | +2.8% | -0.06 ±1.0 | 0% | 6.5% | 7.09 |
| preset_middle | 2025-12-23 | 365 | 10,268 | +2.7% | -0.04 ±1.0 | 0% | 7.9% | 8.22 |
| sixty_forty | 2025-12-23 | 365 | 10,255 | +2.5% | -0.06 ±1.0 | 0% | 6.8% | 1.25 |
| crypto_mean_reversion | 2025-12-23 | 365 | 10,244 | +2.4% | -0.14 ±1.0 | 0% | 3.9% | 8.91 |
| preset_careful | 2025-12-23 | 365 | 10,094 | +0.9% | -0.22 ±1.0 | 0% | 7.5% | 9.69 |
| risk_parity | 2025-12-23 | 365 | 9,271 | -7.3% | -0.67 ±1.0 | 0% | 14.5% | 1.71 |
| equal_weight | 2025-12-23 | 365 | 8,193 | -18.1% | -0.89 ±1.0 | 0% | 25.1% | 2.01 |
| xs_momentum | 2025-12-23 | 365 | 7,468 | -25.3% | -1.06 ±1.0 | 0% | 34.7% | 4.84 |
| buy_hold_btc | 2025-12-23 | 365 | 5,441 | -45.6% | -1.06 ±1.0 | 0% | 55.6% | 1.21 |

Strategies tried so far (the record's plus the research lane's): 6114. Sharpe: daily, 365 days/yr, above what idle cash earned in the gym (the 13-week T-bill rate; zero before the first stored rate, and in the live record a rate counts only from the day after it was stored), with its standard error (±): the true value lies within about two of those, 19 times in 20. Deflated Sharpe: how confident we can be that the Sharpe beats the best that luck alone would give across all the strategies tried (Bailey & López de Prado 2014). Both are shown after 30 days; before that they mean nothing. The deflated Sharpe is strict: with 6114 strategies tried, 95% needs a Sharpe ratio (return for the risk taken) above about 7.7 after six months, 5.4 after one year, 3.1 after three and 2.4 after five; a very good strategy has about 1. A low number is not a verdict against a strategy; it says the record is still too short.

Rows marked fixed 70%: the book holds `tsmom12` at a fixed 70% until its own volatility estimate exists, so this replay never ran the own-vol rule: own_vol_70 (fixed 70%) (DECISIONS 2026-12-07).
