# Backtest (hindsight, NOT the record)

The live strategies replayed over the stored price history with the same gym rules (next-open fills, fees, slippage, T-bill interest on cash). This is hindsight: the strategies were chosen knowing roughly how such rules did in the past. Only the forward record in `scoreboard.md` counts as evidence.

## All stored history

Strategies that need a year of history sit in cash at first.

| Strategy | Since | Days | Equity (USD) | Return | Sharpe | Deflated Sharpe | Max drawdown | Turnover/yr |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| buy_hold_spy | 2024-12-12 | 743 | 12,506 | +25.1% | 0.49 ±0.7 | 0% | 18.7% | 0.45 |
| vol_target_spy | 2024-12-12 | 743 | 11,543 | +15.4% | 0.35 ±0.7 | 0% | 11.4% | 5.02 |
| crypto_mean_reversion | 2024-12-12 | 743 | 11,503 | +15.0% | 0.34 ±0.7 | 0% | 8.2% | 9.95 |
| sixty_forty | 2024-12-12 | 743 | 11,389 | +13.9% | 0.27 ±0.7 | 0% | 11.2% | 0.82 |
| own_vol_70 (fixed 70%) | 2024-12-12 | 743 | 10,966 | +9.7% | 0.15 ±0.7 | 0% | 4.4% | 1.11 |
| preset_middle | 2024-12-12 | 743 | 10,901 | +9.0% | 0.08 ±0.7 | 0% | 7.9% | 4.19 |
| ts_momentum | 2024-12-12 | 743 | 10,849 | +8.5% | 0.05 ±0.7 | 0% | 6.4% | 3.84 |
| preset_careful | 2024-12-12 | 743 | 10,707 | +7.1% | -0.04 ±0.7 | 0% | 7.5% | 4.93 |
| risk_parity | 2024-12-12 | 743 | 9,873 | -1.3% | -0.37 ±0.7 | 0% | 14.5% | 1.06 |
| equal_weight | 2024-12-12 | 743 | 9,242 | -7.6% | -0.22 ±0.7 | 0% | 28.8% | 1.49 |
| xs_momentum | 2024-12-12 | 743 | 7,027 | -29.7% | -0.85 ±0.7 | 0% | 41.6% | 2.29 |
| buy_hold_btc | 2024-12-12 | 743 | 4,875 | -51.3% | -0.62 ±0.7 | 0% | 65.5% | 0.56 |

## Last 365 days

With under two years stored, a strategy needing a year of history may still start this window in cash.

| Strategy | Since | Days | Equity (USD) | Return | Sharpe | Deflated Sharpe | Max drawdown | Turnover/yr |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| buy_hold_spy | 2025-12-25 | 365 | 10,837 | +8.4% | 0.35 ±1.0 | 0% | 11.5% | 0.96 |
| own_vol_70 (fixed 70%) | 2025-12-25 | 365 | 10,423 | +4.2% | 0.09 ±1.0 | 0% | 4.4% | 2.18 |
| vol_target_spy | 2025-12-25 | 365 | 10,378 | +3.8% | 0.05 ±1.0 | 0% | 7.4% | 5.96 |
| ts_momentum | 2025-12-25 | 365 | 10,322 | +3.2% | -0.01 ±1.0 | 0% | 6.4% | 7.12 |
| sixty_forty | 2025-12-25 | 365 | 10,301 | +3.0% | -0.02 ±1.0 | 0% | 6.8% | 1.26 |
| preset_middle | 2025-12-25 | 365 | 10,300 | +3.0% | -0.01 ±1.0 | 0% | 7.9% | 8.22 |
| crypto_mean_reversion | 2025-12-25 | 365 | 10,245 | +2.5% | -0.14 ±1.0 | 0% | 3.9% | 8.91 |
| preset_careful | 2025-12-25 | 365 | 10,116 | +1.2% | -0.20 ±1.0 | 0% | 7.5% | 9.78 |
| risk_parity | 2025-12-25 | 365 | 9,328 | -6.7% | -0.63 ±1.0 | 0% | 14.5% | 1.71 |
| equal_weight | 2025-12-25 | 365 | 8,298 | -17.0% | -0.83 ±1.0 | 0% | 25.1% | 2.10 |
| xs_momentum | 2025-12-25 | 365 | 7,605 | -24.0% | -0.99 ±1.0 | 0% | 34.6% | 4.87 |
| buy_hold_btc | 2025-12-25 | 365 | 5,594 | -44.1% | -1.00 ±1.0 | 0% | 55.6% | 1.21 |

Strategies tried so far (the record's plus the research lane's): 6114. Sharpe: daily, 365 days/yr, above what idle cash earned in the gym (the 13-week T-bill rate; zero before the first stored rate, and in the live record a rate counts only from the day after it was stored), with its standard error (±): the true value lies within about two of those, 19 times in 20. Deflated Sharpe: how confident we can be that the Sharpe beats the best that luck alone would give across all the strategies tried (Bailey & López de Prado 2014). Both are shown after 30 days; before that they mean nothing. The deflated Sharpe is strict: with 6114 strategies tried, 95% needs a Sharpe ratio (return for the risk taken) above about 7.7 after six months, 5.4 after one year, 3.1 after three and 2.4 after five; a very good strategy has about 1. A low number is not a verdict against a strategy; it says the record is still too short.

Rows marked fixed 70%: the book holds `tsmom12` at a fixed 70% until its own volatility estimate exists, so this replay never ran the own-vol rule: own_vol_70 (fixed 70%) (DECISIONS 2026-12-07).
