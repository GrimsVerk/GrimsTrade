# Backtest (hindsight, NOT the record)

The live strategies replayed over the stored price history with the same gym rules (next-open fills, fees, slippage, T-bill interest on cash). This is hindsight: the strategies were chosen knowing roughly how such rules did in the past. Only the forward record in `scoreboard.md` counts as evidence.

## All stored history

Strategies that need a year of history sit in cash at first.

| Strategy | Since | Days | Equity (USD) | Return | Sharpe | Deflated Sharpe | Max drawdown | Turnover/yr |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| buy_hold_spy | 2024-12-12 | 739 | 12,290 | +22.9% | 0.44 ±0.7 | 0% | 18.7% | 0.45 |
| crypto_mean_reversion | 2024-12-12 | 739 | 11,497 | +15.0% | 0.34 ±0.7 | 0% | 8.2% | 10.01 |
| vol_target_spy | 2024-12-12 | 739 | 11,457 | +14.6% | 0.32 ±0.7 | 0% | 11.4% | 4.97 |
| sixty_forty | 2024-12-12 | 739 | 11,306 | +13.1% | 0.24 ±0.7 | 0% | 11.2% | 0.83 |
| own_vol_70 (fixed 70%) | 2024-12-12 | 739 | 10,931 | +9.3% | 0.12 ±0.7 | 0% | 4.4% | 1.12 |
| preset_middle | 2024-12-12 | 739 | 10,845 | +8.5% | 0.05 ±0.7 | 0% | 7.9% | 4.21 |
| ts_momentum | 2024-12-12 | 739 | 10,801 | +8.0% | 0.02 ±0.7 | 0% | 6.4% | 3.86 |
| preset_careful | 2024-12-12 | 739 | 10,648 | +6.5% | -0.07 ±0.7 | 0% | 7.5% | 4.91 |
| risk_parity | 2024-12-12 | 739 | 9,807 | -1.9% | -0.40 ±0.7 | 0% | 14.5% | 1.07 |
| equal_weight | 2024-12-12 | 739 | 9,117 | -8.8% | -0.25 ±0.7 | 0% | 28.8% | 1.49 |
| xs_momentum | 2024-12-12 | 739 | 6,959 | -30.4% | -0.88 ±0.7 | 0% | 41.6% | 2.30 |
| buy_hold_btc | 2024-12-12 | 739 | 4,600 | -54.0% | -0.70 ±0.7 | 0% | 65.5% | 0.57 |

## Last 365 days

With under two years stored, a strategy needing a year of history may still start this window in cash.

| Strategy | Since | Days | Equity (USD) | Return | Sharpe | Deflated Sharpe | Max drawdown | Turnover/yr |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| buy_hold_spy | 2025-12-21 | 365 | 10,753 | +7.5% | 0.30 ±1.0 | 0% | 11.5% | 0.95 |
| own_vol_70 (fixed 70%) | 2025-12-21 | 365 | 10,447 | +4.5% | 0.12 ±1.0 | 0% | 4.4% | 2.19 |
| vol_target_spy | 2025-12-21 | 365 | 10,400 | +4.0% | 0.07 ±1.0 | 0% | 7.4% | 5.80 |
| ts_momentum | 2025-12-21 | 365 | 10,337 | +3.4% | 0.00 ±1.0 | 0% | 6.4% | 7.11 |
| preset_middle | 2025-12-21 | 365 | 10,331 | +3.3% | 0.02 ±1.0 | 0% | 7.9% | 8.21 |
| sixty_forty | 2025-12-21 | 365 | 10,317 | +3.2% | -0.01 ±1.0 | 0% | 6.8% | 1.25 |
| crypto_mean_reversion | 2025-12-21 | 365 | 10,242 | +2.4% | -0.14 ±1.0 | 0% | 3.9% | 8.91 |
| preset_careful | 2025-12-21 | 365 | 10,147 | +1.5% | -0.17 ±1.0 | 0% | 7.5% | 9.67 |
| risk_parity | 2025-12-21 | 365 | 9,315 | -6.9% | -0.64 ±1.0 | 0% | 14.6% | 1.77 |
| equal_weight | 2025-12-21 | 365 | 8,180 | -18.2% | -0.90 ±1.0 | 0% | 25.2% | 2.03 |
| xs_momentum | 2025-12-21 | 365 | 7,471 | -25.3% | -1.05 ±1.0 | 0% | 34.6% | 4.85 |
| buy_hold_btc | 2025-12-21 | 365 | 5,193 | -48.1% | -1.17 ±1.0 | 0% | 55.6% | 1.22 |

Strategies tried so far (the record's plus the research lane's): 6114. Sharpe: daily, 365 days/yr, above what idle cash earned in the gym (the 13-week T-bill rate; zero before the first stored rate, and in the live record a rate counts only from the day after it was stored), with its standard error (±): the true value lies within about two of those, 19 times in 20. Deflated Sharpe: how confident we can be that the Sharpe beats the best that luck alone would give across all the strategies tried (Bailey & López de Prado 2014). Both are shown after 30 days; before that they mean nothing. The deflated Sharpe is strict: with 6114 strategies tried, 95% needs a Sharpe ratio (return for the risk taken) above about 7.7 after six months, 5.4 after one year, 3.1 after three and 2.4 after five; a very good strategy has about 1. A low number is not a verdict against a strategy; it says the record is still too short.

Rows marked fixed 70%: the book holds `tsmom12` at a fixed 70% until its own volatility estimate exists, so this replay never ran the own-vol rule: own_vol_70 (fixed 70%) (DECISIONS 2026-12-07).
