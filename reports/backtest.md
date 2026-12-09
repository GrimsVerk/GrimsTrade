# Backtest (hindsight, NOT the record)

The live strategies replayed over the stored price history with the same gym rules (next-open fills, fees, slippage, T-bill interest on cash). This is hindsight: the strategies were chosen knowing roughly how such rules did in the past. Only the forward record in `scoreboard.md` counts as evidence.

## All stored history

Strategies that need a year of history sit in cash at first.

| Strategy | Since | Days | Equity (USD) | Return | Sharpe | Deflated Sharpe | Max drawdown | Turnover/yr |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| buy_hold_spy | 2024-12-12 | 727 | 12,200 | +22.0% | 0.44 ±0.7 | 0% | 18.7% | 0.46 |
| crypto_mean_reversion | 2024-12-12 | 727 | 11,481 | +14.8% | 0.35 ±0.7 | 0% | 8.2% | 10.18 |
| vol_target_spy | 2024-12-12 | 727 | 11,426 | +14.3% | 0.31 ±0.7 | 0% | 11.4% | 5.02 |
| sixty_forty | 2024-12-12 | 727 | 11,232 | +12.3% | 0.22 ±0.7 | 0% | 11.2% | 0.81 |
| own_vol_70 (fixed 70%) | 2024-12-12 | 727 | 10,853 | +8.5% | 0.07 ±0.7 | 0% | 4.4% | 1.13 |
| preset_middle | 2024-12-12 | 727 | 10,722 | +7.2% | -0.01 ±0.7 | 0% | 7.9% | 4.27 |
| ts_momentum | 2024-12-12 | 727 | 10,692 | +6.9% | -0.05 ±0.7 | 0% | 6.4% | 3.92 |
| preset_careful | 2024-12-12 | 727 | 10,576 | +5.8% | -0.11 ±0.7 | 0% | 7.5% | 4.98 |
| risk_parity | 2024-12-12 | 727 | 9,729 | -2.7% | -0.45 ±0.7 | 0% | 13.5% | 1.07 |
| equal_weight | 2024-12-12 | 727 | 8,991 | -10.1% | -0.29 ±0.7 | 0% | 28.1% | 1.51 |
| xs_momentum | 2024-12-12 | 727 | 6,731 | -32.7% | -0.98 ±0.7 | 0% | 41.4% | 2.32 |
| buy_hold_btc | 2024-12-12 | 727 | 4,687 | -53.1% | -0.70 ±0.7 | 0% | 65.5% | 0.57 |

## Last 365 days

With under two years stored, a strategy needing a year of history may still start this window in cash.

| Strategy | Since | Days | Equity (USD) | Return | Sharpe | Deflated Sharpe | Max drawdown | Turnover/yr |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| buy_hold_spy | 2025-12-09 | 365 | 10,719 | +7.2% | 0.29 ±1.0 | 0% | 11.4% | 0.95 |
| vol_target_spy | 2025-12-09 | 365 | 10,421 | +4.2% | 0.09 ±1.0 | 0% | 7.4% | 5.84 |
| own_vol_70 (fixed 70%) | 2025-12-09 | 365 | 10,421 | +4.2% | 0.09 ±1.0 | 0% | 4.4% | 2.19 |
| preset_middle | 2025-12-09 | 365 | 10,295 | +3.0% | -0.01 ±1.0 | 0% | 7.9% | 8.25 |
| sixty_forty | 2025-12-09 | 365 | 10,282 | +2.8% | -0.04 ±1.0 | 0% | 6.8% | 1.27 |
| ts_momentum | 2025-12-09 | 365 | 10,266 | +2.7% | -0.07 ±1.0 | 0% | 6.4% | 7.60 |
| crypto_mean_reversion | 2025-12-09 | 365 | 10,242 | +2.4% | -0.14 ±1.0 | 0% | 3.9% | 8.92 |
| preset_careful | 2025-12-09 | 365 | 10,155 | +1.6% | -0.16 ±1.0 | 0% | 7.5% | 9.66 |
| risk_parity | 2025-12-09 | 365 | 9,334 | -6.7% | -0.65 ±1.0 | 0% | 13.4% | 2.11 |
| equal_weight | 2025-12-09 | 365 | 7,948 | -20.5% | -1.05 ±1.0 | 0% | 24.3% | 2.12 |
| xs_momentum | 2025-12-09 | 365 | 7,035 | -29.6% | -1.29 ±1.0 | 0% | 34.5% | 4.85 |
| buy_hold_btc | 2025-12-09 | 365 | 5,058 | -49.4% | -1.27 ±1.0 | 0% | 55.6% | 1.26 |

Strategies tried so far (the record's plus the research lane's): 5949. Sharpe: daily, 365 days/yr, above what idle cash earned in the gym (the 13-week T-bill rate; zero before the first stored rate, and in the live record a rate counts only from the day after it was stored), with its standard error (±): the true value lies within about two of those, 19 times in 20. Deflated Sharpe: how confident we can be that the Sharpe beats the best that luck alone would give across all the strategies tried (Bailey & López de Prado 2014). Both are shown after 30 days; before that they mean nothing. The deflated Sharpe is strict: with 5949 strategies tried, 95% needs a Sharpe ratio (return for the risk taken) above about 7.7 after six months, 5.4 after one year, 3.1 after three and 2.4 after five; a very good strategy has about 1. A low number is not a verdict against a strategy; it says the record is still too short.

Rows marked fixed 70%: the book holds `tsmom12` at a fixed 70% until its own volatility estimate exists, so this replay never ran the own-vol rule: own_vol_70 (fixed 70%) (DECISIONS 2026-12-07).
