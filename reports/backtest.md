# Backtest (hindsight, NOT the record)

The live strategies replayed over the stored price history with the same gym rules (next-open fills, fees, slippage, T-bill interest on cash). This is hindsight: the strategies were chosen knowing roughly how such rules did in the past. Only the forward record in `scoreboard.md` counts as evidence.

## All stored history

Strategies that need a year of history sit in cash at first.

| Strategy | Since | Days | Equity (USD) | Return | Sharpe | Deflated Sharpe | Max drawdown | Turnover/yr |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| buy_hold_spy | 2024-12-12 | 747 | 12,479 | +24.8% | 0.48 ±0.7 | 0% | 18.7% | 0.45 |
| vol_target_spy | 2024-12-12 | 747 | 11,533 | +15.3% | 0.34 ±0.7 | 0% | 11.4% | 4.99 |
| crypto_mean_reversion | 2024-12-12 | 747 | 11,508 | +15.1% | 0.34 ±0.7 | 0% | 8.2% | 9.90 |
| sixty_forty | 2024-12-12 | 747 | 11,374 | +13.7% | 0.26 ±0.7 | 0% | 11.2% | 0.82 |
| own_vol_70 (fixed 70%) | 2024-12-12 | 747 | 10,963 | +9.6% | 0.14 ±0.7 | 0% | 4.4% | 1.10 |
| preset_middle | 2024-12-12 | 747 | 10,892 | +8.9% | 0.07 ±0.7 | 0% | 7.9% | 4.16 |
| ts_momentum | 2024-12-12 | 747 | 10,842 | +8.4% | 0.04 ±0.7 | 0% | 6.4% | 3.82 |
| preset_careful | 2024-12-12 | 747 | 10,699 | +7.0% | -0.05 ±0.7 | 0% | 7.5% | 4.91 |
| risk_parity | 2024-12-12 | 747 | 9,849 | -1.5% | -0.39 ±0.7 | 0% | 14.5% | 1.06 |
| equal_weight | 2024-12-12 | 747 | 9,224 | -7.8% | -0.22 ±0.7 | 0% | 28.8% | 1.49 |
| xs_momentum | 2024-12-12 | 747 | 7,022 | -29.8% | -0.85 ±0.7 | 0% | 41.6% | 2.28 |
| buy_hold_btc | 2024-12-12 | 747 | 4,854 | -51.5% | -0.63 ±0.7 | 0% | 65.5% | 0.56 |

## Last 365 days

With under two years stored, a strategy needing a year of history may still start this window in cash.

| Strategy | Since | Days | Equity (USD) | Return | Sharpe | Deflated Sharpe | Max drawdown | Turnover/yr |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| buy_hold_spy | 2025-12-29 | 365 | 10,863 | +8.6% | 0.37 ±1.0 | 0% | 11.5% | 0.95 |
| own_vol_70 (fixed 70%) | 2025-12-29 | 365 | 10,480 | +4.8% | 0.17 ±1.0 | 0% | 4.4% | 2.19 |
| vol_target_spy | 2025-12-29 | 365 | 10,418 | +4.2% | 0.09 ±1.0 | 0% | 7.4% | 5.95 |
| ts_momentum | 2025-12-29 | 365 | 10,397 | +4.0% | 0.06 ±1.0 | 0% | 6.4% | 6.80 |
| preset_middle | 2025-12-29 | 365 | 10,397 | +4.0% | 0.07 ±1.0 | 0% | 7.9% | 7.83 |
| sixty_forty | 2025-12-29 | 365 | 10,333 | +3.3% | 0.01 ±1.0 | 0% | 6.8% | 1.25 |
| crypto_mean_reversion | 2025-12-29 | 365 | 10,246 | +2.5% | -0.14 ±1.0 | 0% | 3.9% | 8.91 |
| preset_careful | 2025-12-29 | 365 | 10,214 | +2.1% | -0.11 ±1.0 | 0% | 7.5% | 9.33 |
| risk_parity | 2025-12-29 | 365 | 9,369 | -6.3% | -0.60 ±1.0 | 0% | 14.5% | 1.71 |
| equal_weight | 2025-12-29 | 365 | 8,343 | -16.6% | -0.81 ±1.0 | 0% | 25.1% | 2.06 |
| xs_momentum | 2025-12-29 | 365 | 7,641 | -23.6% | -0.98 ±1.0 | 0% | 34.6% | 4.83 |
| buy_hold_btc | 2025-12-29 | 365 | 5,573 | -44.3% | -1.01 ±1.0 | 0% | 55.6% | 1.22 |

Strategies tried so far (the record's plus the research lane's): 6114. Sharpe: daily, 365 days/yr, above what idle cash earned in the gym (the 13-week T-bill rate; zero before the first stored rate, and in the live record a rate counts only from the day after it was stored), with its standard error (±): the true value lies within about two of those, 19 times in 20. Deflated Sharpe: how confident we can be that the Sharpe beats the best that luck alone would give across all the strategies tried (Bailey & López de Prado 2014). Both are shown after 30 days; before that they mean nothing. The deflated Sharpe is strict: with 6114 strategies tried, 95% needs a Sharpe ratio (return for the risk taken) above about 7.7 after six months, 5.4 after one year, 3.1 after three and 2.4 after five; a very good strategy has about 1. A low number is not a verdict against a strategy; it says the record is still too short.

Rows marked fixed 70%: the book holds `tsmom12` at a fixed 70% until its own volatility estimate exists, so this replay never ran the own-vol rule: own_vol_70 (fixed 70%) (DECISIONS 2026-12-07).
