# Backtest (hindsight, NOT the record)

The live strategies replayed over the stored price history with the same gym rules (next-open fills, fees, slippage, T-bill interest on cash). This is hindsight: the strategies were chosen knowing roughly how such rules did in the past. Only the forward record in `scoreboard.md` counts as evidence.

## All stored history

Strategies that need a year of history sit in cash at first.

| Strategy | Since | Days | Equity (USD) | Return | Sharpe | Deflated Sharpe | Max drawdown | Turnover/yr |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| buy_hold_spy | 2024-12-12 | 728 | 12,206 | +22.1% | 0.44 ±0.7 | 0% | 18.7% | 0.46 |
| crypto_mean_reversion | 2024-12-12 | 728 | 11,483 | +14.8% | 0.35 ±0.7 | 0% | 8.2% | 10.17 |
| vol_target_spy | 2024-12-12 | 728 | 11,429 | +14.3% | 0.31 ±0.7 | 0% | 11.4% | 5.01 |
| sixty_forty | 2024-12-12 | 728 | 11,274 | +12.7% | 0.24 ±0.7 | 0% | 11.2% | 0.80 |
| own_vol_70 (fixed 70%) | 2024-12-12 | 728 | 10,862 | +8.6% | 0.07 ±0.7 | 0% | 4.4% | 1.13 |
| preset_middle | 2024-12-12 | 728 | 10,737 | +7.4% | -0.00 ±0.7 | 0% | 7.9% | 4.27 |
| ts_momentum | 2024-12-12 | 728 | 10,705 | +7.0% | -0.04 ±0.7 | 0% | 6.4% | 3.91 |
| preset_careful | 2024-12-12 | 728 | 10,585 | +5.8% | -0.11 ±0.7 | 0% | 7.5% | 4.97 |
| risk_parity | 2024-12-12 | 728 | 9,886 | -1.1% | -0.38 ±0.7 | 0% | 13.5% | 1.07 |
| equal_weight | 2024-12-12 | 728 | 9,234 | -7.7% | -0.23 ±0.7 | 0% | 28.1% | 1.51 |
| xs_momentum | 2024-12-12 | 728 | 6,818 | -31.8% | -0.95 ±0.7 | 0% | 41.4% | 2.32 |
| buy_hold_btc | 2024-12-12 | 728 | 4,999 | -50.0% | -0.62 ±0.7 | 0% | 65.5% | 0.57 |

## Last 365 days

With under two years stored, a strategy needing a year of history may still start this window in cash.

| Strategy | Since | Days | Equity (USD) | Return | Sharpe | Deflated Sharpe | Max drawdown | Turnover/yr |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| buy_hold_spy | 2025-12-10 | 365 | 10,684 | +6.8% | 0.27 ±1.0 | 0% | 11.4% | 0.95 |
| own_vol_70 (fixed 70%) | 2025-12-10 | 365 | 10,429 | +4.3% | 0.10 ±1.0 | 0% | 4.4% | 2.19 |
| vol_target_spy | 2025-12-10 | 365 | 10,395 | +3.9% | 0.07 ±1.0 | 0% | 7.4% | 5.84 |
| preset_middle | 2025-12-10 | 365 | 10,308 | +3.1% | -0.00 ±1.0 | 0% | 7.9% | 8.25 |
| ts_momentum | 2025-12-10 | 365 | 10,278 | +2.8% | -0.06 ±1.0 | 0% | 6.4% | 7.60 |
| sixty_forty | 2025-12-10 | 365 | 10,266 | +2.7% | -0.05 ±1.0 | 0% | 6.8% | 1.28 |
| crypto_mean_reversion | 2025-12-10 | 365 | 10,242 | +2.4% | -0.14 ±1.0 | 0% | 3.9% | 8.92 |
| preset_careful | 2025-12-10 | 365 | 10,163 | +1.6% | -0.15 ±1.0 | 0% | 7.5% | 9.66 |
| risk_parity | 2025-12-10 | 365 | 9,453 | -5.5% | -0.56 ±1.0 | 0% | 13.6% | 2.10 |
| equal_weight | 2025-12-10 | 365 | 8,162 | -18.4% | -0.92 ±1.0 | 0% | 24.4% | 2.14 |
| xs_momentum | 2025-12-10 | 365 | 7,121 | -28.8% | -1.24 ±1.0 | 0% | 34.5% | 4.79 |
| buy_hold_btc | 2025-12-10 | 365 | 5,435 | -45.7% | -1.10 ±1.0 | 0% | 55.6% | 1.25 |

Strategies tried so far (the record's plus the research lane's): 6080. Sharpe: daily, 365 days/yr, above what idle cash earned in the gym (the 13-week T-bill rate; zero before the first stored rate, and in the live record a rate counts only from the day after it was stored), with its standard error (±): the true value lies within about two of those, 19 times in 20. Deflated Sharpe: how confident we can be that the Sharpe beats the best that luck alone would give across all the strategies tried (Bailey & López de Prado 2014). Both are shown after 30 days; before that they mean nothing. The deflated Sharpe is strict: with 6080 strategies tried, 95% needs a Sharpe ratio (return for the risk taken) above about 7.7 after six months, 5.4 after one year, 3.1 after three and 2.4 after five; a very good strategy has about 1. A low number is not a verdict against a strategy; it says the record is still too short.

Rows marked fixed 70%: the book holds `tsmom12` at a fixed 70% until its own volatility estimate exists, so this replay never ran the own-vol rule: own_vol_70 (fixed 70%) (DECISIONS 2026-12-07).
