# Weekly summary: the week to Wednesday 23 December 2026

**In short:** 5 of 7 strategies are ahead of every yardstick so far; no strategy has shown real skill yet; keep watching.

**Note:** 3 runs this week reported problems (a price source or a strategy failing); see the end of `scoreboard.md`.

Fake money on real prices. Every strategy started with 10,000 USD; all figures are after trading fees and slippage. Fund dividends are paid in as cash on the ex-dividend day; cash earns the 3-month US Treasury bill rate. A strategy only matters if it beats the yardsticks below.

## Yardsticks

| Yardstick | Now (USD) | This week | Since start |
|---|---:|---:|---:|
| Hold Bitcoin | 6,433 | +9.1% | -35.7% |
| Hold the US stock market (SPY) | 9,694 | +5.0% | -3.1% |
| 60% stocks, 40% bonds | 9,812 | +2.3% | -1.9% |
| Equal parts of all six (also the Bold preset) | 8,734 | +4.8% | -12.7% |

## Strategies

| Strategy | Now (USD) | This week | Since start | Beats yardsticks* | How sure** |
|---|---:|---:|---:|---|---|
| Buy sharp crypto dips in an uptrend | 10,031 | +0.1% | +0.3% | 4 of 4 | too early to tell |
| Trend following: hold what rose over the last year | 9,962 | +1.7% | -0.4% | 4 of 4 | no sign of skill yet (0%) |
| Middle preset: trend, 10% per coin | 9,906 | +2.0% | -0.9% | 4 of 4 | no sign of skill yet (0%) |
| Careful preset: trend, calmed when wild, 5% per coin | 9,899 | +1.4% | -1.0% | 4 of 4 | no sign of skill yet (0%) |
| Stocks, but less of them when markets are wild | 9,860 | +1.8% | -1.4% | 4 of 4 | no sign of skill yet (0%) |
| Winners: hold the best risers of the last 6 months | 9,390 | +5.8% | -6.1% | 2 of 4 | no sign of skill yet (0%) |
| Balanced risk: less of the wild assets, more of the calm | 9,347 | +2.4% | -6.5% | 2 of 4 | no sign of skill yet (0%) |
| Trend at a fixed 70% (own-vol not active yet) | 10,170 | +1.2% | +1.7% | - | not judged: fixed 70%, not the rule |

**"Trend, sized by its own swings (aims at 70% in)" holds a fixed 70% until its own volatility estimate exists.** It holds `tsmom12` at 70% until 52 weeks of its own `tsmom12` returns give it a sigma (about 2027-01; DECISIONS 2026-11-24). The row "Trend at a fixed 70% (own-vol not active yet)" is that stretch (its whole record so far, since 2026-11-25), shown apart: it is not the own-vol rule, has no deflated Sharpe and is not judged against the yardsticks. The own-vol record (row "Trend, sized by its own swings (aims at 70% in)", restarted with fresh cash) has not started: it starts at the book's first decision with an active sigma (DECISIONS 2026-12-07).

\* Compared with each yardstick started afresh at the moment the strategy started (same first prices, same costs).  
\*\* How confident we can be that its return for the risk taken is real and not luck, allowing for all 6114 strategies we have tried (deflated Sharpe). It does not by itself mean it beats the yardsticks. Real money is only discussed after 6 months, beating every yardstick, and strong evidence (95%+).  
Strong evidence takes years, not months: with 6114 strategies tried, 95% needs a Sharpe ratio (return for the risk taken) above about 7.7 after six months, 5.4 after one year, 3.1 after three and 2.4 after five; a very good strategy has about 1. Until then "no sign of skill yet" is what an honest table says about a good strategy too.

Details: `scoreboard.md`. Backtests (hindsight, not evidence): `backtest.md`.
