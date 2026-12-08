# halving-score-1: forward score of BTC's 2025-10-19..2026-10-18 window

Script `lib/halvingscore1.py`; card `cards/halving-score-1.md`. Window score = equity at the close of 2026-10-18 over the close of 2025-10-18, minus 1 (gym fees, cash 0).

| Source | Rule | Window score | Run Sharpe | Run max DD | Mean exposure |
|---|---|---:|---:|---:|---:|
| Coin Metrics | halving-alone | +2.9% | 0.66 | 2.7% | 2% |
| Coin Metrics | tsmom12 | -21.4% | -1.74 | 26.5% | 10% |
| Coin Metrics | bh | -23.5% | -0.40 | 48.9% | 100% |
| Coinbase | halving-alone | +2.9% | 0.70 | 2.7% | 2% |
| Coinbase | tsmom12 | -21.3% | -1.75 | 26.4% | 10% |
| Coinbase | bh | -23.5% | -0.39 | 48.9% | 100% |

## Pass line (card)

- Coin Metrics (primary): F1 rule >= tsmom12 PASS (+24.3%); F2 rule >= bh PASS (+26.5%)
- Coinbase (cross-check): F1 rule >= tsmom12 PASS (+24.2%); F2 rule >= bh PASS (+26.4%)

**Verdict: not contradicted.**

## Shown: BTC over the window

- Coin Metrics: close 2025-10-18 107,144, close 2026-10-18 81,935; log return -0.268; max drawdown in the window 48.9%; highest close 2024-04-19..2026-10-18 on 2025-10-06 (535 days after the halving; folklore 365-548)
- Coinbase: close 2025-10-18 107,209, close 2026-10-18 82,007; log return -0.268; max drawdown in the window 48.9%; highest close 2024-04-19..2026-10-18 on 2025-10-06 (535 days after the halving; folklore 365-548)

## Source differences (Coinbase against Coin Metrics, daily closes)

| Span | Common days | Median close gap | Largest abs gap | Daily return corr | Log return CM / CB |
|---|---:|---:|---:|---:|---:|
| train days both cover, 2024-09-13..2025-11-10 | 424 | +0.002% | 0.755% | 0.9961 | +0.5610 / +0.5599 |
| window 2025-10-18..2026-10-18 | 366 | +0.001% | 1.141% | 0.9966 | -0.2682 / -0.2680 |
| held-out year and after, 2025-11-11..2026-11-12 | 367 | +0.002% | 1.592% | 0.9958 | -0.3679 / -0.3524 |
