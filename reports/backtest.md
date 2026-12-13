# Backtest (hindsight, NOT the record)

The live strategies replayed over the stored price history with the same gym rules (next-open fills, fees, slippage, T-bill interest on cash). This is hindsight: the strategies were chosen knowing roughly how such rules did in the past. Only the forward record in `scoreboard.md` counts as evidence.

## All stored history

Strategies that need a year of history sit in cash at first.

| Strategy | Since | Days | Equity (USD) | Return | Sharpe | Deflated Sharpe | Max drawdown | Turnover/yr |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| buy_hold_spy | 2024-12-12 | 731 | 11,879 | +18.8% | 0.35 ±0.7 | 0% | 18.7% | 0.46 |
| crypto_mean_reversion | 2024-12-12 | 731 | 11,487 | +14.9% | 0.35 ±0.7 | 0% | 8.2% | 10.13 |
| vol_target_spy | 2024-12-12 | 731 | 11,313 | +13.1% | 0.26 ±0.7 | 0% | 11.4% | 5.01 |
| sixty_forty | 2024-12-12 | 731 | 11,132 | +11.3% | 0.18 ±0.7 | 0% | 11.2% | 0.81 |
| own_vol_70 (fixed 70%) | 2024-12-12 | 731 | 10,804 | +8.0% | 0.02 ±0.7 | 0% | 4.4% | 1.13 |
| preset_middle | 2024-12-12 | 731 | 10,640 | +6.4% | -0.06 ±0.7 | 0% | 7.9% | 4.25 |
| ts_momentum | 2024-12-12 | 731 | 10,624 | +6.2% | -0.10 ±0.7 | 0% | 6.4% | 3.90 |
| preset_careful | 2024-12-12 | 731 | 10,517 | +5.2% | -0.15 ±0.7 | 0% | 7.5% | 4.95 |
| risk_parity | 2024-12-12 | 731 | 9,709 | -2.9% | -0.45 ±0.7 | 0% | 13.6% | 1.07 |
| equal_weight | 2024-12-12 | 731 | 8,980 | -10.2% | -0.28 ±0.7 | 0% | 28.1% | 1.50 |
| xs_momentum | 2024-12-12 | 731 | 6,665 | -33.3% | -0.99 ±0.7 | 0% | 41.4% | 2.31 |
| buy_hold_btc | 2024-12-12 | 731 | 4,718 | -52.8% | -0.68 ±0.7 | 0% | 65.5% | 0.57 |

## Last 365 days

With under two years stored, a strategy needing a year of history may still start this window in cash.

| Strategy | Since | Days | Equity (USD) | Return | Sharpe | Deflated Sharpe | Max drawdown | Turnover/yr |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| buy_hold_spy | 2025-12-13 | 365 | 10,389 | +3.9% | 0.08 ±1.0 | 0% | 11.4% | 0.95 |
| own_vol_70 (fixed 70%) | 2025-12-13 | 365 | 10,370 | +3.7% | 0.02 ±1.0 | 0% | 4.4% | 2.19 |
| vol_target_spy | 2025-12-13 | 365 | 10,283 | +2.8% | -0.03 ±1.0 | 0% | 7.4% | 5.81 |
| crypto_mean_reversion | 2025-12-13 | 365 | 10,242 | +2.4% | -0.14 ±1.0 | 0% | 3.9% | 8.92 |
| ts_momentum | 2025-12-13 | 365 | 10,233 | +2.3% | -0.10 ±1.0 | 0% | 6.4% | 7.11 |
| preset_middle | 2025-12-13 | 365 | 10,213 | +2.1% | -0.09 ±1.0 | 0% | 7.9% | 8.25 |
| sixty_forty | 2025-12-13 | 365 | 10,164 | +1.6% | -0.15 ±1.0 | 0% | 6.8% | 1.20 |
| preset_careful | 2025-12-13 | 365 | 10,094 | +0.9% | -0.22 ±1.0 | 0% | 7.5% | 9.65 |
| risk_parity | 2025-12-13 | 365 | 9,264 | -7.4% | -0.68 ±1.0 | 0% | 13.6% | 1.73 |
| equal_weight | 2025-12-13 | 365 | 8,019 | -19.8% | -0.99 ±1.0 | 0% | 24.3% | 2.04 |
| xs_momentum | 2025-12-13 | 365 | 7,094 | -29.1% | -1.25 ±1.0 | 0% | 34.5% | 4.84 |
| buy_hold_btc | 2025-12-13 | 365 | 5,230 | -47.7% | -1.16 ±1.0 | 0% | 55.6% | 1.23 |

Strategies tried so far (the record's plus the research lane's): 6080. Sharpe: daily, 365 days/yr, above what idle cash earned in the gym (the 13-week T-bill rate; zero before the first stored rate, and in the live record a rate counts only from the day after it was stored), with its standard error (±): the true value lies within about two of those, 19 times in 20. Deflated Sharpe: how confident we can be that the Sharpe beats the best that luck alone would give across all the strategies tried (Bailey & López de Prado 2014). Both are shown after 30 days; before that they mean nothing. The deflated Sharpe is strict: with 6080 strategies tried, 95% needs a Sharpe ratio (return for the risk taken) above about 7.7 after six months, 5.4 after one year, 3.1 after three and 2.4 after five; a very good strategy has about 1. A low number is not a verdict against a strategy; it says the record is still too short.

Rows marked fixed 70%: the book holds `tsmom12` at a fixed 70% until its own volatility estimate exists, so this replay never ran the own-vol rule: own_vol_70 (fixed 70%) (DECISIONS 2026-12-07).
