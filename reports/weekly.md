# Weekly summary: the week to Tuesday 29 December 2026

**In short:** 5 of 7 strategies are ahead of every yardstick so far; no strategy has shown real skill yet; keep watching.

**Note:** 1 run this week reported problems (a price source or a strategy failing); see the end of `scoreboard.md`.

Fake money on real prices. Every strategy started with 10,000 USD; all figures are after trading fees and slippage. Fund dividends are paid in as cash on the ex-dividend day; cash earns the 3-month US Treasury bill rate. A strategy only matters if it beats the yardsticks below.

## Yardsticks

| Yardstick | Now (USD) | This week | Since start |
|---|---:|---:|---:|
| Hold Bitcoin | 6,568 | +2.1% | -34.3% |
| Hold the US stock market (SPY) | 9,825 | +1.4% | -1.8% |
| 60% stocks, 40% bonds | 9,883 | +0.7% | -1.2% |
| Equal parts of all six (also the Bold preset) | 8,825 | +1.0% | -11.7% |

## Strategies

| Strategy | Now (USD) | This week | Since start | Beats yardsticks* | How sure** |
|---|---:|---:|---:|---|---|
| Buy sharp crypto dips in an uptrend | 10,038 | +0.1% | +0.4% | 4 of 4 | too early to tell |
| Trend following: hold what rose over the last year | 10,013 | +0.5% | +0.1% | 4 of 4 | no sign of skill yet (0%) |
| Middle preset: trend, 10% per coin | 9,966 | +0.6% | -0.3% | 4 of 4 | no sign of skill yet (0%) |
| Careful preset: trend, calmed when wild, 5% per coin | 9,956 | +0.6% | -0.4% | 4 of 4 | no sign of skill yet (0%) |
| Stocks, but less of them when markets are wild | 9,918 | +0.6% | -0.8% | 4 of 4 | no sign of skill yet (0%) |
| Winners: hold the best risers of the last 6 months | 9,514 | +1.3% | -4.9% | 2 of 4 | no sign of skill yet (0%) |
| Balanced risk: less of the wild assets, more of the calm | 9,411 | +0.7% | -5.9% | 2 of 4 | no sign of skill yet (0%) |
| Trend at a fixed 70% (own-vol not active yet) | 10,210 | +0.4% | +2.1% | - | not judged: fixed 70%, not the rule |

**"Trend, sized by its own swings (aims at 70% in)" holds a fixed 70% until its own volatility estimate exists.** It holds `tsmom12` at 70% until 52 weeks of its own `tsmom12` returns give it a sigma (about 2027-01; DECISIONS 2026-11-24). The row "Trend at a fixed 70% (own-vol not active yet)" is that stretch (its whole record so far, since 2026-11-25), shown apart: it is not the own-vol rule, has no deflated Sharpe and is not judged against the yardsticks. The own-vol record (row "Trend, sized by its own swings (aims at 70% in)", restarted with fresh cash) has not started: it starts at the book's first decision with an active sigma (DECISIONS 2026-12-07).

\* Compared with each yardstick started afresh at the moment the strategy started (same first prices, same costs).  
\*\* How confident we can be that its return for the risk taken is real and not luck, allowing for all 6114 strategies we have tried (deflated Sharpe). It does not by itself mean it beats the yardsticks. Real money is only discussed after 6 months, beating every yardstick, and strong evidence (95%+).  
Strong evidence takes years, not months: with 6114 strategies tried, 95% needs a Sharpe ratio (return for the risk taken) above about 7.7 after six months, 5.4 after one year, 3.1 after three and 2.4 after five; a very good strategy has about 1. Until then "no sign of skill yet" is what an honest table says about a good strategy too.

Details: `scoreboard.md`. Backtests (hindsight, not evidence): `backtest.md`.
