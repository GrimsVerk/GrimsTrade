# Backtest (hindsight, NOT the record)

The live strategies replayed over the stored price history with the same gym rules (next-open fills, fees, slippage, T-bill interest on cash). This is hindsight: the strategies were chosen knowing roughly how such rules did in the past. Only the forward record in `scoreboard.md` counts as evidence.

## All stored history

Strategies that need a year of history sit in cash at first.

| Strategy | Since | Days | Equity (USD) | Return | Sharpe | Deflated Sharpe | Max drawdown | Turnover/yr |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| buy_hold_spy | 2024-12-12 | 720 | 12,447 | +24.5% | 0.50 ±0.7 | 0% | 18.7% | 0.47 |
| vol_target_spy | 2024-12-12 | 720 | 11,490 | +14.9% | 0.35 ±0.7 | 0% | 11.4% | 5.04 |
| crypto_mean_reversion | 2024-12-12 | 720 | 11,472 | +14.7% | 0.35 ±0.7 | 0% | 8.2% | 10.29 |
| sixty_forty | 2024-12-12 | 720 | 11,320 | +13.2% | 0.26 ±0.7 | 0% | 11.2% | 0.80 |
| own_vol_70 | 2024-12-12 | 720 | 10,913 | +9.1% | 0.13 ±0.7 | 0% | 4.4% | 1.15 |
| preset_middle | 2024-12-12 | 720 | 10,825 | +8.3% | 0.05 ±0.7 | 0% | 7.9% | 4.32 |
| ts_momentum | 2024-12-12 | 720 | 10,778 | +7.8% | 0.02 ±0.7 | 0% | 6.4% | 3.96 |
| preset_careful | 2024-12-12 | 720 | 10,632 | +6.3% | -0.07 ±0.7 | 0% | 7.5% | 5.01 |
| risk_parity | 2024-12-12 | 720 | 9,969 | -0.3% | -0.34 ±0.7 | 0% | 13.4% | 1.06 |
| equal_weight | 2024-12-12 | 720 | 9,530 | -4.7% | -0.16 ±0.7 | 0% | 24.8% | 1.48 |
| xs_momentum | 2024-12-12 | 720 | 7,032 | -29.7% | -0.89 ±0.7 | 0% | 41.4% | 2.26 |
| buy_hold_btc | 2024-12-12 | 720 | 5,911 | -40.9% | -0.49 ±0.7 | 0% | 53.1% | 0.57 |

## Last 365 days

With under two years stored, a strategy needing a year of history may still start this window in cash.

| Strategy | Since | Days | Equity (USD) | Return | Sharpe | Deflated Sharpe | Max drawdown | Turnover/yr |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| buy_hold_spy | 2025-12-02 | 365 | 10,968 | +9.7% | 0.45 ±1.0 | 0% | 11.4% | 0.95 |
| vol_target_spy | 2025-12-02 | 365 | 10,502 | +5.0% | 0.16 ±1.0 | 0% | 7.4% | 5.79 |
| own_vol_70 | 2025-12-02 | 365 | 10,486 | +4.9% | 0.18 ±1.0 | 0% | 4.4% | 2.19 |
| preset_middle | 2025-12-02 | 365 | 10,402 | +4.0% | 0.08 ±1.0 | 0% | 7.9% | 8.26 |
| ts_momentum | 2025-12-02 | 365 | 10,357 | +3.6% | 0.03 ±1.0 | 0% | 6.4% | 7.60 |
| sixty_forty | 2025-12-02 | 365 | 10,348 | +3.5% | 0.02 ±1.0 | 0% | 6.7% | 1.32 |
| crypto_mean_reversion | 2025-12-02 | 365 | 10,240 | +2.4% | -0.14 ±1.0 | 0% | 3.9% | 8.92 |
| preset_careful | 2025-12-02 | 365 | 10,216 | +2.2% | -0.10 ±1.0 | 0% | 7.5% | 9.63 |
| risk_parity | 2025-12-02 | 365 | 9,579 | -4.2% | -0.48 ±1.0 | 0% | 13.4% | 2.06 |
| equal_weight | 2025-12-02 | 365 | 8,585 | -14.2% | -0.74 ±1.0 | 0% | 20.9% | 1.95 |
| xs_momentum | 2025-12-02 | 365 | 7,584 | -24.2% | -1.01 ±1.0 | 0% | 34.5% | 4.67 |
| buy_hold_btc | 2025-12-02 | 365 | 6,477 | -35.2% | -0.86 ±1.0 | 0% | 39.6% | 1.22 |

Strategies tried so far (the record's plus the research lane's): 5187. Sharpe: daily, 365 days/yr, above what idle cash earned in the gym (the 13-week T-bill rate; zero before the first stored rate, and in the live record a rate counts only from the day after it was stored), with its standard error (±): the true value lies within about two of those, 19 times in 20. Deflated Sharpe: how confident we can be that the Sharpe beats the best that luck alone would give across all the strategies tried (Bailey & López de Prado 2014). Both are shown after 30 days; before that they mean nothing. The deflated Sharpe is strict: with 5187 strategies tried, 95% needs a Sharpe ratio (return for the risk taken) above about 7.7 after six months, 5.4 after one year, 3.1 after three and 2.4 after five; a very good strategy has about 1. A low number is not a verdict against a strategy; it says the record is still too short.
