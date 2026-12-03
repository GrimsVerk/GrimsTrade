# Backtest (hindsight, NOT the record)

The live strategies replayed over the stored price history with the same gym rules (next-open fills, fees, slippage, T-bill interest on cash). This is hindsight: the strategies were chosen knowing roughly how such rules did in the past. Only the forward record in `scoreboard.md` counts as evidence.

## All stored history

Strategies that need a year of history sit in cash at first.

| Strategy | Since | Days | Equity (USD) | Return | Sharpe | Deflated Sharpe | Max drawdown | Turnover/yr |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| buy_hold_spy | 2024-12-12 | 722 | 12,449 | +24.5% | 0.50 ±0.7 | 0% | 18.7% | 0.46 |
| vol_target_spy | 2024-12-12 | 722 | 11,493 | +14.9% | 0.35 ±0.7 | 0% | 11.4% | 5.03 |
| crypto_mean_reversion | 2024-12-12 | 722 | 11,475 | +14.7% | 0.35 ±0.7 | 0% | 8.2% | 10.26 |
| sixty_forty | 2024-12-12 | 722 | 11,321 | +13.2% | 0.26 ±0.7 | 0% | 11.2% | 0.81 |
| own_vol_70 | 2024-12-12 | 722 | 10,920 | +9.2% | 0.13 ±0.7 | 0% | 4.4% | 1.14 |
| preset_middle | 2024-12-12 | 722 | 10,834 | +8.3% | 0.06 ±0.7 | 0% | 7.9% | 4.31 |
| ts_momentum | 2024-12-12 | 722 | 10,787 | +7.9% | 0.02 ±0.7 | 0% | 6.4% | 3.95 |
| preset_careful | 2024-12-12 | 722 | 10,637 | +6.4% | -0.07 ±0.7 | 0% | 7.5% | 5.00 |
| risk_parity | 2024-12-12 | 722 | 10,013 | +0.1% | -0.32 ±0.7 | 0% | 13.4% | 1.06 |
| equal_weight | 2024-12-12 | 722 | 9,558 | -4.4% | -0.16 ±0.7 | 0% | 24.8% | 1.47 |
| xs_momentum | 2024-12-12 | 722 | 7,026 | -29.7% | -0.89 ±0.7 | 0% | 41.4% | 2.32 |
| buy_hold_btc | 2024-12-12 | 722 | 5,835 | -41.7% | -0.51 ±0.7 | 0% | 53.1% | 0.57 |

## Last 365 days

With under two years stored, a strategy needing a year of history may still start this window in cash.

| Strategy | Since | Days | Equity (USD) | Return | Sharpe | Deflated Sharpe | Max drawdown | Turnover/yr |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| buy_hold_spy | 2025-12-04 | 365 | 10,892 | +8.9% | 0.40 ±1.0 | 0% | 11.4% | 0.95 |
| own_vol_70 | 2025-12-04 | 365 | 10,490 | +4.9% | 0.19 ±1.0 | 0% | 4.4% | 2.19 |
| vol_target_spy | 2025-12-04 | 365 | 10,452 | +4.5% | 0.12 ±1.0 | 0% | 7.4% | 5.79 |
| preset_middle | 2025-12-04 | 365 | 10,408 | +4.1% | 0.08 ±1.0 | 0% | 7.9% | 8.25 |
| ts_momentum | 2025-12-04 | 365 | 10,362 | +3.6% | 0.03 ±1.0 | 0% | 6.4% | 7.60 |
| sixty_forty | 2025-12-04 | 365 | 10,312 | +3.1% | -0.01 ±1.0 | 0% | 6.8% | 1.27 |
| crypto_mean_reversion | 2025-12-04 | 365 | 10,241 | +2.4% | -0.14 ±1.0 | 0% | 3.9% | 8.92 |
| preset_careful | 2025-12-04 | 365 | 10,219 | +2.2% | -0.10 ±1.0 | 0% | 7.5% | 9.62 |
| risk_parity | 2025-12-04 | 365 | 9,619 | -3.8% | -0.45 ±1.0 | 0% | 13.4% | 2.06 |
| equal_weight | 2025-12-04 | 365 | 8,515 | -14.8% | -0.77 ±1.0 | 0% | 20.8% | 2.02 |
| xs_momentum | 2025-12-04 | 365 | 7,448 | -25.5% | -1.08 ±1.0 | 0% | 34.5% | 4.79 |
| buy_hold_btc | 2025-12-04 | 365 | 6,335 | -36.6% | -0.91 ±1.0 | 0% | 39.6% | 1.24 |

Strategies tried so far (the record's plus the research lane's): 5424. Sharpe: daily, 365 days/yr, above what idle cash earned in the gym (the 13-week T-bill rate; zero before the first stored rate, and in the live record a rate counts only from the day after it was stored), with its standard error (±): the true value lies within about two of those, 19 times in 20. Deflated Sharpe: how confident we can be that the Sharpe beats the best that luck alone would give across all the strategies tried (Bailey & López de Prado 2014). Both are shown after 30 days; before that they mean nothing. The deflated Sharpe is strict: with 5424 strategies tried, 95% needs a Sharpe ratio (return for the risk taken) above about 7.7 after six months, 5.4 after one year, 3.1 after three and 2.4 after five; a very good strategy has about 1. A low number is not a verdict against a strategy; it says the record is still too short.
