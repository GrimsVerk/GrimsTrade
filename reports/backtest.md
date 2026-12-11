# Backtest (hindsight, NOT the record)

The live strategies replayed over the stored price history with the same gym rules (next-open fills, fees, slippage, T-bill interest on cash). This is hindsight: the strategies were chosen knowing roughly how such rules did in the past. Only the forward record in `scoreboard.md` counts as evidence.

## All stored history

Strategies that need a year of history sit in cash at first.

| Strategy | Since | Days | Equity (USD) | Return | Sharpe | Deflated Sharpe | Max drawdown | Turnover/yr |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| buy_hold_spy | 2024-12-12 | 729 | 11,848 | +18.5% | 0.35 ±0.7 | 0% | 18.7% | 0.46 |
| crypto_mean_reversion | 2024-12-12 | 729 | 11,484 | +14.8% | 0.35 ±0.7 | 0% | 8.2% | 10.15 |
| vol_target_spy | 2024-12-12 | 729 | 11,301 | +13.0% | 0.26 ±0.7 | 0% | 11.4% | 5.02 |
| sixty_forty | 2024-12-12 | 729 | 11,103 | +11.0% | 0.17 ±0.7 | 0% | 11.2% | 0.81 |
| own_vol_70 (fixed 70%) | 2024-12-12 | 729 | 10,783 | +7.8% | -0.00 ±0.7 | 0% | 4.4% | 1.13 |
| preset_middle | 2024-12-12 | 729 | 10,607 | +6.1% | -0.08 ±0.7 | 0% | 7.9% | 4.26 |
| ts_momentum | 2024-12-12 | 729 | 10,595 | +6.0% | -0.12 ±0.7 | 0% | 6.4% | 3.91 |
| preset_careful | 2024-12-12 | 729 | 10,497 | +5.0% | -0.16 ±0.7 | 0% | 7.5% | 4.97 |
| risk_parity | 2024-12-12 | 729 | 9,648 | -3.5% | -0.48 ±0.7 | 0% | 13.6% | 1.07 |
| equal_weight | 2024-12-12 | 729 | 8,909 | -10.9% | -0.30 ±0.7 | 0% | 28.1% | 1.51 |
| xs_momentum | 2024-12-12 | 729 | 6,616 | -33.8% | -1.01 ±0.7 | 0% | 41.4% | 2.32 |
| buy_hold_btc | 2024-12-12 | 729 | 4,645 | -53.5% | -0.70 ±0.7 | 0% | 65.5% | 0.57 |

## Last 365 days

With under two years stored, a strategy needing a year of history may still start this window in cash.

| Strategy | Since | Days | Equity (USD) | Return | Sharpe | Deflated Sharpe | Max drawdown | Turnover/yr |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| own_vol_70 (fixed 70%) | 2025-12-11 | 365 | 10,352 | +3.5% | -0.00 ±1.0 | 0% | 4.4% | 2.19 |
| buy_hold_spy | 2025-12-11 | 365 | 10,326 | +3.3% | 0.04 ±1.0 | 0% | 11.4% | 0.95 |
| vol_target_spy | 2025-12-11 | 365 | 10,243 | +2.4% | -0.06 ±1.0 | 0% | 7.4% | 5.86 |
| crypto_mean_reversion | 2025-12-11 | 365 | 10,242 | +2.4% | -0.14 ±1.0 | 0% | 3.9% | 8.92 |
| preset_middle | 2025-12-11 | 365 | 10,183 | +1.8% | -0.11 ±1.0 | 0% | 7.9% | 8.25 |
| ts_momentum | 2025-12-11 | 365 | 10,171 | +1.7% | -0.16 ±1.0 | 0% | 6.4% | 7.60 |
| sixty_forty | 2025-12-11 | 365 | 10,149 | +1.5% | -0.16 ±1.0 | 0% | 6.7% | 1.34 |
| preset_careful | 2025-12-11 | 365 | 10,077 | +0.8% | -0.23 ±1.0 | 0% | 7.5% | 9.66 |
| risk_parity | 2025-12-11 | 365 | 9,253 | -7.5% | -0.69 ±1.0 | 0% | 13.7% | 2.11 |
| equal_weight | 2025-12-11 | 365 | 7,862 | -21.4% | -1.07 ±1.0 | 0% | 24.4% | 2.07 |
| xs_momentum | 2025-12-11 | 365 | 6,915 | -30.9% | -1.34 ±1.0 | 0% | 34.4% | 4.85 |
| buy_hold_btc | 2025-12-11 | 365 | 5,022 | -49.8% | -1.25 ±1.0 | 0% | 55.6% | 1.26 |

Strategies tried so far (the record's plus the research lane's): 6080. Sharpe: daily, 365 days/yr, above what idle cash earned in the gym (the 13-week T-bill rate; zero before the first stored rate, and in the live record a rate counts only from the day after it was stored), with its standard error (±): the true value lies within about two of those, 19 times in 20. Deflated Sharpe: how confident we can be that the Sharpe beats the best that luck alone would give across all the strategies tried (Bailey & López de Prado 2014). Both are shown after 30 days; before that they mean nothing. The deflated Sharpe is strict: with 6080 strategies tried, 95% needs a Sharpe ratio (return for the risk taken) above about 7.7 after six months, 5.4 after one year, 3.1 after three and 2.4 after five; a very good strategy has about 1. A low number is not a verdict against a strategy; it says the record is still too short.

Rows marked fixed 70%: the book holds `tsmom12` at a fixed 70% until its own volatility estimate exists, so this replay never ran the own-vol rule: own_vol_70 (fixed 70%) (DECISIONS 2026-12-07).
