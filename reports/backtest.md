# Backtest (hindsight, NOT the record)

The live strategies replayed over the stored price history with the same gym rules (next-open fills, fees, slippage, T-bill interest on cash). This is hindsight: the strategies were chosen knowing roughly how such rules did in the past. Only the forward record in `scoreboard.md` counts as evidence.

## All stored history

Strategies that need a year of history sit in cash at first.

| Strategy | Since | Days | Equity (USD) | Return | Sharpe | Deflated Sharpe | Max drawdown | Turnover/yr |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| buy_hold_spy | 2024-12-12 | 748 | 12,440 | +24.4% | 0.47 ±0.7 | 0% | 18.7% | 0.45 |
| vol_target_spy | 2024-12-12 | 748 | 11,517 | +15.2% | 0.33 ±0.7 | 0% | 11.4% | 4.98 |
| crypto_mean_reversion | 2024-12-12 | 748 | 11,510 | +15.1% | 0.34 ±0.7 | 0% | 8.2% | 9.88 |
| sixty_forty | 2024-12-12 | 748 | 11,340 | +13.4% | 0.25 ±0.7 | 0% | 11.2% | 0.82 |
| own_vol_70 (fixed 70%) | 2024-12-12 | 748 | 10,952 | +9.5% | 0.13 ±0.7 | 0% | 4.4% | 1.10 |
| preset_middle | 2024-12-12 | 748 | 10,873 | +8.7% | 0.06 ±0.7 | 0% | 7.9% | 4.16 |
| ts_momentum | 2024-12-12 | 748 | 10,827 | +8.3% | 0.03 ±0.7 | 0% | 6.4% | 3.82 |
| preset_careful | 2024-12-12 | 748 | 10,683 | +6.8% | -0.06 ±0.7 | 0% | 7.5% | 4.90 |
| risk_parity | 2024-12-12 | 748 | 9,775 | -2.2% | -0.42 ±0.7 | 0% | 14.5% | 1.06 |
| equal_weight | 2024-12-12 | 748 | 9,117 | -8.8% | -0.25 ±0.7 | 0% | 28.8% | 1.48 |
| xs_momentum | 2024-12-12 | 748 | 6,969 | -30.3% | -0.87 ±0.7 | 0% | 41.6% | 2.28 |
| buy_hold_btc | 2024-12-12 | 748 | 4,760 | -52.4% | -0.65 ±0.7 | 0% | 65.5% | 0.56 |

## Last 365 days

With under two years stored, a strategy needing a year of history may still start this window in cash.

| Strategy | Since | Days | Equity (USD) | Return | Sharpe | Deflated Sharpe | Max drawdown | Turnover/yr |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| buy_hold_spy | 2025-12-30 | 365 | 10,834 | +8.3% | 0.35 ±1.0 | 0% | 11.5% | 0.95 |
| own_vol_70 (fixed 70%) | 2025-12-30 | 365 | 10,487 | +4.9% | 0.18 ±1.0 | 0% | 4.4% | 2.19 |
| preset_middle | 2025-12-30 | 365 | 10,413 | +4.1% | 0.08 ±1.0 | 0% | 7.9% | 7.86 |
| ts_momentum | 2025-12-30 | 365 | 10,407 | +4.1% | 0.07 ±1.0 | 0% | 6.4% | 6.80 |
| vol_target_spy | 2025-12-30 | 365 | 10,407 | +4.1% | 0.08 ±1.0 | 0% | 7.4% | 5.95 |
| sixty_forty | 2025-12-30 | 365 | 10,308 | +3.1% | -0.02 ±1.0 | 0% | 6.8% | 1.25 |
| crypto_mean_reversion | 2025-12-30 | 365 | 10,246 | +2.5% | -0.14 ±1.0 | 0% | 3.9% | 8.91 |
| preset_careful | 2025-12-30 | 365 | 10,231 | +2.3% | -0.09 ±1.0 | 0% | 7.5% | 9.34 |
| risk_parity | 2025-12-30 | 365 | 9,309 | -6.9% | -0.65 ±1.0 | 0% | 14.6% | 1.76 |
| equal_weight | 2025-12-30 | 365 | 8,232 | -17.7% | -0.87 ±1.0 | 0% | 25.1% | 2.14 |
| xs_momentum | 2025-12-30 | 365 | 7,550 | -24.5% | -1.02 ±1.0 | 0% | 34.7% | 4.89 |
| buy_hold_btc | 2025-12-30 | 365 | 5,387 | -46.1% | -1.07 ±1.0 | 0% | 55.6% | 1.24 |

Strategies tried so far (the record's plus the research lane's): 6114. Sharpe: daily, 365 days/yr, above what idle cash earned in the gym (the 13-week T-bill rate; zero before the first stored rate, and in the live record a rate counts only from the day after it was stored), with its standard error (±): the true value lies within about two of those, 19 times in 20. Deflated Sharpe: how confident we can be that the Sharpe beats the best that luck alone would give across all the strategies tried (Bailey & López de Prado 2014). Both are shown after 30 days; before that they mean nothing. The deflated Sharpe is strict: with 6114 strategies tried, 95% needs a Sharpe ratio (return for the risk taken) above about 7.7 after six months, 5.4 after one year, 3.1 after three and 2.4 after five; a very good strategy has about 1. A low number is not a verdict against a strategy; it says the record is still too short.

Rows marked fixed 70%: the book holds `tsmom12` at a fixed 70% until its own volatility estimate exists, so this replay never ran the own-vol rule: own_vol_70 (fixed 70%) (DECISIONS 2026-12-07).
