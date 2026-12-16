# Backtest (hindsight, NOT the record)

The live strategies replayed over the stored price history with the same gym rules (next-open fills, fees, slippage, T-bill interest on cash). This is hindsight: the strategies were chosen knowing roughly how such rules did in the past. Only the forward record in `scoreboard.md` counts as evidence.

## All stored history

Strategies that need a year of history sit in cash at first.

| Strategy | Since | Days | Equity (USD) | Return | Sharpe | Deflated Sharpe | Max drawdown | Turnover/yr |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| buy_hold_spy | 2024-12-12 | 734 | 11,597 | +16.0% | 0.28 ±0.7 | 0% | 18.7% | 0.46 |
| crypto_mean_reversion | 2024-12-12 | 734 | 11,491 | +14.9% | 0.35 ±0.7 | 0% | 8.2% | 10.08 |
| vol_target_spy | 2024-12-12 | 734 | 11,218 | +12.2% | 0.22 ±0.7 | 0% | 11.4% | 4.99 |
| sixty_forty | 2024-12-12 | 734 | 11,006 | +10.1% | 0.13 ±0.7 | 0% | 11.2% | 0.81 |
| own_vol_70 (fixed 70%) | 2024-12-12 | 734 | 10,749 | +7.5% | -0.04 ±0.7 | 0% | 4.4% | 1.12 |
| preset_middle | 2024-12-12 | 734 | 10,548 | +5.5% | -0.12 ±0.7 | 0% | 7.9% | 4.23 |
| ts_momentum | 2024-12-12 | 734 | 10,547 | +5.5% | -0.15 ±0.7 | 0% | 6.4% | 3.88 |
| preset_careful | 2024-12-12 | 734 | 10,454 | +4.5% | -0.19 ±0.7 | 0% | 7.5% | 4.93 |
| risk_parity | 2024-12-12 | 734 | 9,558 | -4.4% | -0.53 ±0.7 | 0% | 14.4% | 1.06 |
| equal_weight | 2024-12-12 | 734 | 8,728 | -12.7% | -0.34 ±0.7 | 0% | 28.7% | 1.50 |
| xs_momentum | 2024-12-12 | 734 | 6,496 | -35.0% | -1.05 ±0.7 | 0% | 41.6% | 2.31 |
| buy_hold_btc | 2024-12-12 | 734 | 4,385 | -56.2% | -0.75 ±0.7 | 0% | 65.5% | 0.57 |

## Last 365 days

With under two years stored, a strategy needing a year of history may still start this window in cash.

| Strategy | Since | Days | Equity (USD) | Return | Sharpe | Deflated Sharpe | Max drawdown | Turnover/yr |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| own_vol_70 (fixed 70%) | 2025-12-16 | 365 | 10,332 | +3.3% | -0.03 ±1.0 | 0% | 4.4% | 2.19 |
| vol_target_spy | 2025-12-16 | 365 | 10,261 | +2.6% | -0.05 ±1.0 | 0% | 7.4% | 5.80 |
| crypto_mean_reversion | 2025-12-16 | 365 | 10,243 | +2.4% | -0.14 ±1.0 | 0% | 3.9% | 8.91 |
| buy_hold_spy | 2025-12-16 | 365 | 10,229 | +2.3% | -0.02 ±1.0 | 0% | 11.6% | 0.94 |
| ts_momentum | 2025-12-16 | 365 | 10,171 | +1.7% | -0.17 ±1.0 | 0% | 6.5% | 7.08 |
| preset_middle | 2025-12-16 | 365 | 10,151 | +1.5% | -0.14 ±1.0 | 0% | 7.9% | 8.21 |
| sixty_forty | 2025-12-16 | 365 | 10,116 | +1.2% | -0.19 ±1.0 | 0% | 6.8% | 1.29 |
| preset_careful | 2025-12-16 | 365 | 10,071 | +0.7% | -0.24 ±1.0 | 0% | 7.5% | 9.65 |
| risk_parity | 2025-12-16 | 365 | 9,179 | -8.2% | -0.74 ±1.0 | 0% | 14.5% | 1.72 |
| equal_weight | 2025-12-16 | 365 | 7,920 | -20.8% | -1.04 ±1.0 | 0% | 25.0% | 2.02 |
| xs_momentum | 2025-12-16 | 365 | 7,070 | -29.3% | -1.26 ±1.0 | 0% | 34.7% | 4.77 |
| buy_hold_btc | 2025-12-16 | 365 | 4,994 | -50.1% | -1.25 ±1.0 | 0% | 55.6% | 1.20 |

Strategies tried so far (the record's plus the research lane's): 6114. Sharpe: daily, 365 days/yr, above what idle cash earned in the gym (the 13-week T-bill rate; zero before the first stored rate, and in the live record a rate counts only from the day after it was stored), with its standard error (±): the true value lies within about two of those, 19 times in 20. Deflated Sharpe: how confident we can be that the Sharpe beats the best that luck alone would give across all the strategies tried (Bailey & López de Prado 2014). Both are shown after 30 days; before that they mean nothing. The deflated Sharpe is strict: with 6114 strategies tried, 95% needs a Sharpe ratio (return for the risk taken) above about 7.7 after six months, 5.4 after one year, 3.1 after three and 2.4 after five; a very good strategy has about 1. A low number is not a verdict against a strategy; it says the record is still too short.

Rows marked fixed 70%: the book holds `tsmom12` at a fixed 70% until its own volatility estimate exists, so this replay never ran the own-vol rule: own_vol_70 (fixed 70%) (DECISIONS 2026-12-07).
