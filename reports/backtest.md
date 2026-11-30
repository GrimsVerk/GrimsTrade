# Backtest (hindsight, NOT the record)

The live strategies replayed over the stored price history with the same gym rules (next-open fills, fees, slippage, T-bill interest on cash). This is hindsight: the strategies were chosen knowing roughly how such rules did in the past. Only the forward record in `scoreboard.md` counts as evidence.

## All stored history

Strategies that need a year of history sit in cash at first.

| Strategy | Since | Days | Equity (USD) | Return | Sharpe | Deflated Sharpe | Max drawdown | Turnover/yr |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| buy_hold_spy | 2024-12-12 | 718 | 12,266 | +22.7% | 0.46 ±0.7 | 0% | 18.7% | 0.47 |
| crypto_mean_reversion | 2024-12-12 | 718 | 11,469 | +14.7% | 0.35 ±0.7 | 0% | 8.2% | 10.32 |
| vol_target_spy | 2024-12-12 | 718 | 11,435 | +14.3% | 0.32 ±0.7 | 0% | 11.4% | 5.05 |
| sixty_forty | 2024-12-12 | 718 | 11,297 | +13.0% | 0.25 ±0.7 | 0% | 11.2% | 0.80 |
| own_vol_70 | 2024-12-12 | 718 | 10,854 | +8.5% | 0.08 ±0.7 | 0% | 4.4% | 1.15 |
| preset_middle | 2024-12-12 | 718 | 10,731 | +7.3% | 0.00 ±0.7 | 0% | 7.9% | 4.33 |
| ts_momentum | 2024-12-12 | 718 | 10,697 | +7.0% | -0.04 ±0.7 | 0% | 6.4% | 3.97 |
| preset_careful | 2024-12-12 | 718 | 10,578 | +5.8% | -0.10 ±0.7 | 0% | 7.5% | 5.03 |
| risk_parity | 2024-12-12 | 718 | 9,965 | -0.4% | -0.34 ±0.7 | 0% | 13.4% | 1.06 |
| equal_weight | 2024-12-12 | 718 | 9,505 | -4.9% | -0.17 ±0.7 | 0% | 24.8% | 1.48 |
| xs_momentum | 2024-12-12 | 718 | 6,892 | -31.1% | -0.94 ±0.7 | 0% | 41.4% | 2.26 |
| buy_hold_btc | 2024-12-12 | 718 | 5,943 | -40.6% | -0.49 ±0.7 | 0% | 53.1% | 0.58 |

## Last 365 days

With under two years stored, a strategy needing a year of history may still start this window in cash.

| Strategy | Since | Days | Equity (USD) | Return | Sharpe | Deflated Sharpe | Max drawdown | Turnover/yr |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| buy_hold_spy | 2025-11-30 | 365 | 10,837 | +8.4% | 0.37 ±1.0 | 0% | 11.4% | 0.94 |
| vol_target_spy | 2025-11-30 | 365 | 10,469 | +4.7% | 0.13 ±1.0 | 0% | 7.4% | 5.77 |
| own_vol_70 | 2025-11-30 | 365 | 10,431 | +4.3% | 0.11 ±1.0 | 0% | 4.4% | 2.20 |
| sixty_forty | 2025-11-30 | 365 | 10,335 | +3.4% | 0.01 ±1.0 | 0% | 6.8% | 1.25 |
| preset_middle | 2025-11-30 | 365 | 10,313 | +3.1% | 0.00 ±1.0 | 0% | 7.9% | 8.26 |
| ts_momentum | 2025-11-30 | 365 | 10,281 | +2.8% | -0.05 ±1.0 | 0% | 6.4% | 7.60 |
| crypto_mean_reversion | 2025-11-30 | 365 | 10,240 | +2.4% | -0.14 ±1.0 | 0% | 3.9% | 8.92 |
| preset_careful | 2025-11-30 | 365 | 10,166 | +1.7% | -0.15 ±1.0 | 0% | 7.5% | 9.63 |
| risk_parity | 2025-11-30 | 365 | 9,576 | -4.2% | -0.48 ±1.0 | 0% | 13.4% | 2.06 |
| equal_weight | 2025-11-30 | 365 | 8,614 | -13.9% | -0.71 ±1.0 | 0% | 20.9% | 2.00 |
| xs_momentum | 2025-11-30 | 365 | 7,447 | -25.5% | -1.06 ±1.0 | 0% | 34.5% | 4.59 |
| buy_hold_btc | 2025-11-30 | 365 | 6,579 | -34.2% | -0.81 ±1.0 | 0% | 39.6% | 1.21 |

Strategies tried so far (the record's plus the research lane's): 4614. Sharpe: daily, 365 days/yr, above what idle cash earned in the gym (the 13-week T-bill rate; zero before the first stored rate, and in the live record a rate counts only from the day after it was stored), with its standard error (±): the true value lies within about two of those, 19 times in 20. Deflated Sharpe: how confident we can be that the Sharpe beats the best that luck alone would give across all the strategies tried (Bailey & López de Prado 2014). Both are shown after 30 days; before that they mean nothing. The deflated Sharpe is strict: with 4614 strategies tried, 95% needs a Sharpe ratio (return for the risk taken) above about 7.6 after six months, 5.3 after one year, 3.1 after three and 2.4 after five; a very good strategy has about 1. A low number is not a verdict against a strategy; it says the record is still too short.
