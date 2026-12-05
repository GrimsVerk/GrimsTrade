# Backtest (hindsight, NOT the record)

The live strategies replayed over the stored price history with the same gym rules (next-open fills, fees, slippage, T-bill interest on cash). This is hindsight: the strategies were chosen knowing roughly how such rules did in the past. Only the forward record in `scoreboard.md` counts as evidence.

## All stored history

Strategies that need a year of history sit in cash at first.

| Strategy | Since | Days | Equity (USD) | Return | Sharpe | Deflated Sharpe | Max drawdown | Turnover/yr |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| buy_hold_spy | 2024-12-12 | 723 | 12,262 | +22.6% | 0.45 ±0.7 | 0% | 18.7% | 0.46 |
| crypto_mean_reversion | 2024-12-12 | 723 | 11,476 | +14.8% | 0.35 ±0.7 | 0% | 8.2% | 10.24 |
| vol_target_spy | 2024-12-12 | 723 | 11,439 | +14.4% | 0.32 ±0.7 | 0% | 11.4% | 5.02 |
| sixty_forty | 2024-12-12 | 723 | 11,255 | +12.6% | 0.23 ±0.7 | 0% | 11.2% | 0.81 |
| own_vol_70 | 2024-12-12 | 723 | 10,865 | +8.7% | 0.08 ±0.7 | 0% | 4.4% | 1.14 |
| preset_middle | 2024-12-12 | 723 | 10,745 | +7.4% | 0.01 ±0.7 | 0% | 7.9% | 4.30 |
| ts_momentum | 2024-12-12 | 723 | 10,711 | +7.1% | -0.03 ±0.7 | 0% | 6.4% | 3.94 |
| preset_careful | 2024-12-12 | 723 | 10,587 | +5.9% | -0.10 ±0.7 | 0% | 7.5% | 4.99 |
| risk_parity | 2024-12-12 | 723 | 9,720 | -2.8% | -0.46 ±0.7 | 0% | 13.4% | 1.07 |
| equal_weight | 2024-12-12 | 723 | 8,953 | -10.5% | -0.30 ±0.7 | 0% | 26.9% | 1.49 |
| xs_momentum | 2024-12-12 | 723 | 6,755 | -32.5% | -0.97 ±0.7 | 0% | 41.4% | 2.32 |
| buy_hold_btc | 2024-12-12 | 723 | 4,503 | -55.0% | -0.76 ±0.7 | 0% | 63.6% | 0.57 |

## Last 365 days

With under two years stored, a strategy needing a year of history may still start this window in cash.

| Strategy | Since | Days | Equity (USD) | Return | Sharpe | Deflated Sharpe | Max drawdown | Turnover/yr |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| buy_hold_spy | 2025-12-05 | 365 | 10,713 | +7.1% | 0.29 ±1.0 | 0% | 11.4% | 0.95 |
| own_vol_70 | 2025-12-05 | 365 | 10,437 | +4.4% | 0.12 ±1.0 | 0% | 4.4% | 2.19 |
| vol_target_spy | 2025-12-05 | 365 | 10,392 | +3.9% | 0.07 ±1.0 | 0% | 7.4% | 5.79 |
| preset_middle | 2025-12-05 | 365 | 10,321 | +3.2% | 0.01 ±1.0 | 0% | 7.9% | 8.25 |
| ts_momentum | 2025-12-05 | 365 | 10,288 | +2.9% | -0.04 ±1.0 | 0% | 6.4% | 7.60 |
| sixty_forty | 2025-12-05 | 365 | 10,247 | +2.5% | -0.07 ±1.0 | 0% | 6.8% | 1.18 |
| crypto_mean_reversion | 2025-12-05 | 365 | 10,241 | +2.4% | -0.14 ±1.0 | 0% | 3.9% | 8.92 |
| preset_careful | 2025-12-05 | 365 | 10,170 | +1.7% | -0.14 ±1.0 | 0% | 7.5% | 9.62 |
| risk_parity | 2025-12-05 | 365 | 9,321 | -6.8% | -0.66 ±1.0 | 0% | 13.4% | 2.08 |
| equal_weight | 2025-12-05 | 365 | 8,076 | -19.2% | -0.99 ±1.0 | 0% | 23.0% | 2.02 |
| xs_momentum | 2025-12-05 | 365 | 7,316 | -26.8% | -1.14 ±1.0 | 0% | 34.4% | 4.80 |
| buy_hold_btc | 2025-12-05 | 365 | 5,043 | -49.6% | -1.31 ±1.0 | 0% | 53.1% | 1.20 |

Strategies tried so far (the record's plus the research lane's): 5424. Sharpe: daily, 365 days/yr, above what idle cash earned in the gym (the 13-week T-bill rate; zero before the first stored rate, and in the live record a rate counts only from the day after it was stored), with its standard error (±): the true value lies within about two of those, 19 times in 20. Deflated Sharpe: how confident we can be that the Sharpe beats the best that luck alone would give across all the strategies tried (Bailey & López de Prado 2014). Both are shown after 30 days; before that they mean nothing. The deflated Sharpe is strict: with 5424 strategies tried, 95% needs a Sharpe ratio (return for the risk taken) above about 7.7 after six months, 5.4 after one year, 3.1 after three and 2.4 after five; a very good strategy has about 1. A low number is not a verdict against a strategy; it says the record is still too short.
