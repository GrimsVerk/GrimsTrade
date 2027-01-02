# Backtest (hindsight, NOT the record)

The live strategies replayed over the stored price history with the same gym rules (next-open fills, fees, slippage, T-bill interest on cash). This is hindsight: the strategies were chosen knowing roughly how such rules did in the past. Only the forward record in `scoreboard.md` counts as evidence.

## All stored history

Strategies that need a year of history sit in cash at first.

| Strategy | Since | Days | Equity (USD) | Return | Sharpe | Deflated Sharpe | Max drawdown | Turnover/yr |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| buy_hold_spy | 2024-12-12 | 751 | 12,223 | +22.2% | 0.42 ±0.7 | 0% | 18.7% | 0.44 |
| crypto_mean_reversion | 2024-12-12 | 751 | 11,514 | +15.1% | 0.34 ±0.7 | 0% | 8.2% | 9.84 |
| vol_target_spy | 2024-12-12 | 751 | 11,417 | +14.2% | 0.29 ±0.7 | 0% | 11.4% | 4.97 |
| sixty_forty | 2024-12-12 | 751 | 11,126 | +11.3% | 0.17 ±0.7 | 0% | 11.2% | 0.81 |
| own_vol_70 | 2024-12-12 | 751 | 10,907 | +9.1% | 0.09 ±0.7 | 0% | 4.4% | 1.10 |
| preset_middle | 2024-12-12 | 751 | 10,796 | +8.0% | 0.02 ±0.7 | 0% | 7.9% | 4.14 |
| ts_momentum | 2024-12-12 | 751 | 10,764 | +7.6% | -0.02 ±0.7 | 0% | 6.4% | 3.80 |
| preset_careful | 2024-12-12 | 751 | 10,612 | +6.1% | -0.10 ±0.7 | 0% | 7.5% | 4.88 |
| risk_parity | 2024-12-12 | 751 | 9,645 | -3.5% | -0.48 ±0.7 | 0% | 14.5% | 1.06 |
| equal_weight | 2024-12-12 | 751 | 9,034 | -9.7% | -0.27 ±0.7 | 0% | 28.8% | 1.48 |
| xs_momentum | 2024-12-12 | 751 | 6,874 | -31.3% | -0.90 ±0.7 | 0% | 41.6% | 2.27 |
| buy_hold_btc | 2024-12-12 | 751 | 4,690 | -53.1% | -0.66 ±0.7 | 0% | 65.5% | 0.56 |

## Last 365 days

With under two years stored, a strategy needing a year of history may still start this window in cash.

| Strategy | Since | Days | Equity (USD) | Return | Sharpe | Deflated Sharpe | Max drawdown | Turnover/yr |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| buy_hold_spy | 2026-01-02 | 365 | 10,656 | +6.6% | 0.24 ±1.0 | 0% | 11.5% | 0.95 |
| own_vol_70 | 2026-01-02 | 365 | 10,419 | +4.2% | 0.08 ±1.0 | 0% | 4.4% | 2.19 |
| vol_target_spy | 2026-01-02 | 365 | 10,328 | +3.3% | 0.01 ±1.0 | 0% | 7.4% | 5.96 |
| preset_middle | 2026-01-02 | 365 | 10,301 | +3.0% | -0.01 ±1.0 | 0% | 7.9% | 7.45 |
| ts_momentum | 2026-01-02 | 365 | 10,299 | +3.0% | -0.04 ±1.0 | 0% | 6.5% | 6.44 |
| crypto_mean_reversion | 2026-01-02 | 365 | 10,244 | +2.4% | -0.14 ±1.0 | 0% | 3.9% | 8.90 |
| sixty_forty | 2026-01-02 | 365 | 10,155 | +1.5% | -0.16 ±1.0 | 0% | 6.8% | 1.31 |
| preset_careful | 2026-01-02 | 365 | 10,131 | +1.3% | -0.19 ±1.0 | 0% | 7.5% | 8.90 |
| risk_parity | 2026-01-02 | 365 | 9,139 | -8.6% | -0.77 ±1.0 | 0% | 14.5% | 1.79 |
| equal_weight | 2026-01-02 | 365 | 8,033 | -19.7% | -0.97 ±1.0 | 0% | 25.1% | 2.10 |
| xs_momentum | 2026-01-02 | 365 | 7,270 | -27.3% | -1.16 ±1.0 | 0% | 34.6% | 4.66 |
| buy_hold_btc | 2026-01-02 | 365 | 5,218 | -47.8% | -1.13 ±1.0 | 0% | 55.6% | 1.26 |

Strategies tried so far (the record's plus the research lane's): 6114. Sharpe: daily, 365 days/yr, above what idle cash earned in the gym (the 13-week T-bill rate; zero before the first stored rate, and in the live record a rate counts only from the day after it was stored), with its standard error (±): the true value lies within about two of those, 19 times in 20. Deflated Sharpe: how confident we can be that the Sharpe beats the best that luck alone would give across all the strategies tried (Bailey & López de Prado 2014). Both are shown after 30 days; before that they mean nothing. The deflated Sharpe is strict: with 6114 strategies tried, 95% needs a Sharpe ratio (return for the risk taken) above about 7.7 after six months, 5.4 after one year, 3.1 after three and 2.4 after five; a very good strategy has about 1. A low number is not a verdict against a strategy; it says the record is still too short.
