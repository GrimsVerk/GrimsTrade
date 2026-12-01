# Backtest (hindsight, NOT the record)

The live strategies replayed over the stored price history with the same gym rules (next-open fills, fees, slippage, T-bill interest on cash). This is hindsight: the strategies were chosen knowing roughly how such rules did in the past. Only the forward record in `scoreboard.md` counts as evidence.

## All stored history

Strategies that need a year of history sit in cash at first.

| Strategy | Since | Days | Equity (USD) | Return | Sharpe | Deflated Sharpe | Max drawdown | Turnover/yr |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| buy_hold_spy | 2024-12-12 | 719 | 12,344 | +23.4% | 0.48 ±0.7 | 0% | 18.7% | 0.47 |
| crypto_mean_reversion | 2024-12-12 | 719 | 11,471 | +14.7% | 0.35 ±0.7 | 0% | 8.2% | 10.30 |
| vol_target_spy | 2024-12-12 | 719 | 11,459 | +14.6% | 0.33 ±0.7 | 0% | 11.4% | 5.04 |
| sixty_forty | 2024-12-12 | 719 | 11,353 | +13.5% | 0.27 ±0.7 | 0% | 11.2% | 0.80 |
| own_vol_70 | 2024-12-12 | 719 | 10,877 | +8.8% | 0.10 ±0.7 | 0% | 4.4% | 1.15 |
| preset_middle | 2024-12-12 | 719 | 10,768 | +7.7% | 0.02 ±0.7 | 0% | 7.9% | 4.32 |
| ts_momentum | 2024-12-12 | 719 | 10,729 | +7.3% | -0.02 ±0.7 | 0% | 6.4% | 3.96 |
| preset_careful | 2024-12-12 | 719 | 10,599 | +6.0% | -0.09 ±0.7 | 0% | 7.5% | 5.02 |
| risk_parity | 2024-12-12 | 719 | 9,993 | -0.1% | -0.33 ±0.7 | 0% | 13.4% | 1.06 |
| equal_weight | 2024-12-12 | 719 | 9,525 | -4.7% | -0.16 ±0.7 | 0% | 24.8% | 1.48 |
| xs_momentum | 2024-12-12 | 719 | 6,951 | -30.5% | -0.92 ±0.7 | 0% | 41.4% | 2.26 |
| buy_hold_btc | 2024-12-12 | 719 | 5,901 | -41.0% | -0.49 ±0.7 | 0% | 53.1% | 0.57 |

## Last 365 days

With under two years stored, a strategy needing a year of history may still start this window in cash.

| Strategy | Since | Days | Equity (USD) | Return | Sharpe | Deflated Sharpe | Max drawdown | Turnover/yr |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| buy_hold_spy | 2025-12-01 | 365 | 10,856 | +8.6% | 0.38 ±1.0 | 0% | 11.4% | 0.95 |
| vol_target_spy | 2025-12-01 | 365 | 10,459 | +4.6% | 0.13 ±1.0 | 0% | 7.4% | 5.78 |
| own_vol_70 | 2025-12-01 | 365 | 10,453 | +4.5% | 0.14 ±1.0 | 0% | 4.4% | 2.20 |
| sixty_forty | 2025-12-01 | 365 | 10,381 | +3.8% | 0.06 ±1.0 | 0% | 6.7% | 1.32 |
| preset_middle | 2025-12-01 | 365 | 10,348 | +3.5% | 0.03 ±1.0 | 0% | 7.9% | 8.26 |
| ts_momentum | 2025-12-01 | 365 | 10,311 | +3.1% | -0.02 ±1.0 | 0% | 6.4% | 7.60 |
| crypto_mean_reversion | 2025-12-01 | 365 | 10,241 | +2.4% | -0.14 ±1.0 | 0% | 3.9% | 8.92 |
| preset_careful | 2025-12-01 | 365 | 10,186 | +1.9% | -0.13 ±1.0 | 0% | 7.5% | 9.63 |
| risk_parity | 2025-12-01 | 365 | 9,602 | -4.0% | -0.46 ±1.0 | 0% | 13.4% | 2.06 |
| equal_weight | 2025-12-01 | 365 | 8,794 | -12.1% | -0.62 ±1.0 | 0% | 20.9% | 1.99 |
| xs_momentum | 2025-12-01 | 365 | 7,766 | -22.3% | -0.92 ±1.0 | 0% | 34.4% | 4.63 |
| buy_hold_btc | 2025-12-01 | 365 | 6,841 | -31.6% | -0.73 ±1.0 | 0% | 39.6% | 1.16 |

Strategies tried so far (the record's plus the research lane's): 4614. Sharpe: daily, 365 days/yr, above what idle cash earned in the gym (the 13-week T-bill rate; zero before the first stored rate, and in the live record a rate counts only from the day after it was stored), with its standard error (±): the true value lies within about two of those, 19 times in 20. Deflated Sharpe: how confident we can be that the Sharpe beats the best that luck alone would give across all the strategies tried (Bailey & López de Prado 2014). Both are shown after 30 days; before that they mean nothing. The deflated Sharpe is strict: with 4614 strategies tried, 95% needs a Sharpe ratio (return for the risk taken) above about 7.6 after six months, 5.3 after one year, 3.1 after three and 2.4 after five; a very good strategy has about 1. A low number is not a verdict against a strategy; it says the record is still too short.
