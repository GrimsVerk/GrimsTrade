# fastcap-stocks-1: the fast cap and the re-share timetable on single stock markets, pooled

Lane `fastcap-stocks-1` (WIDER, Lane queue item 11(b)), 2026-12-02 (UTC). Branch
`fastcap-stocks-1`, PR #266. Research only: fake money, cached keyless data (no download: the
23 Yahoo index files of insure-2 and the French 10 industries from the local cache; IWM, VNQ,
EFA, EEM dividend-adjusted closes copied into the git-ignored `research/data/adj/` from an older
lane worktree, 2.3 MB), no change to the gym, the daily runner, the scoreboard, the workflows,
the live strategies or the `own_vol_70` paper book. Nothing after 2025-10-31 read; the held-out
year untouched. Card (pushed at 16:35 UTC before any number, not amended; its "~16:40" is a
clock estimate, the commit time is the record): [`cards/fastcap-stocks-1.md`](cards/fastcap-stocks-1.md).
Tables: [`results/fastcap-stocks-1.md`](results/fastcap-stocks-1.md) (+ `.json`). Code:
`lib/fastcap_stocks1.py` (imports `fastcap1.py`, `reshare1.py`, `pooled1.py`, all unchanged);
tests `tests/test_fastcap_stocks1.py`. One run. Own-vol reset frequency (item 11(a)) is lane
`vol-reset-1`'s and is not touched here.

**What is new.** fastcap-1 (#253) and reshare-1 (#256) found the fast (10-day EWMA) cap on the
`tsmom12` sleeve dead on the six and on the US market 1930-1993, but holding on the US market
1994-2025 (seen after their verdicts, shown only), with the Sharpe drag concentrated in the coin
years. Neither looked at any other stock market. This lane runs the same books on single stock
markets: the **test is the 23 non-US stock indices** of pooled-1 (independent of the US-1994
sighting); every US series (10 US industries, IWM, VNQ) and the two baskets of the test indices
(EFA, EEM) are shown only.

## The answer on one screen

**Dead by the card's kill rule, both books, each narrowly and each on a different condition.**
On single non-US stock markets the fast cap does what it did not do on the six: it cuts the
fast-crash loss by over a quarter **and keeps a net gain through the rebound**, and its pooled
Sharpe is within one SE of slow own-vol. But it is behind in 15 of 23 markets (K4 needs 9 ahead,
it has 8). The re-share timetable is level on Sharpe and wins the breadth count (10 of 23 is
enough), but by holding more in the falls it cuts the crash loss by only 23% (K1 needs 25%).
All books at a mean daily share of 0.66; 23 markets, 429 fast-crash windows, mostly 1990-2025
(Japan from 1967):

| Non-US 23 (`nonus23`, deciding) | `fc-ewma10` | `rs-42` | Slow twin `slow-d` |
|---|---:|---:|---:|
| Crash loss, summed over 429 windows | 19.00 | 20.28 | 26.47 |
| Ratio to the twin (K1 needs <= 0.75) | **0.72** | **0.77** | |
| Crash + rebound (peak to trough + 91), summed | -14.29 | -14.85 | -18.79 |
| Rebound gain (trough + 1..91), summed | 4.72 | 5.43 | 7.67 |
| Pooled D against the twin (SE, joint bootstrap) | -0.029 (0.032) | -0.013 (0.018) | |
| D / SE (K3 needs >= -1) | -0.89 | -0.73 | |
| Median per-market d | -0.055 | -0.011 | |
| Markets with d > 0 (K4 needs >= 9 of 23) | **8** | 10 | |
| Mean Sharpe per market | 0.441 | 0.456 | 0.470 |
| Calm-day excess a year (mean over markets) | 6.7% | 7.1% | 8.9% |
| Median worst drawdown | 22.9% | 21.3% | 29.5% |
| Turnover a year | 3.39 | 2.50 | 0.23 |

- `fc-ewma10`: K1 holds (0.72), K2 holds (-14.29 against -18.79), K3 holds (-0.89 SE), **K4
  kills** (8 of 23 markets ahead). 11 of 23 markets pass K1-K3 on their own.
- `rs-42`: **K1 kills** (0.77), K2 holds (-14.85), K3 holds (-0.73 SE), K4 holds (10 of 23).
  10 of 23 pass K1-K3 on their own.
- The 260-day block check gives the same SEs (0.032 and 0.018).

**Nothing changes anywhere.** The live book holds coins, where the cap failed, and a pass here
would have been description only.

## What it shows (descriptive)

- **On single stock markets the rebound no longer eats the whole crash saving.** On the six,
  fastcap-1 found the fast cap's crash saving (0.09) and its rebound shortfall (0.11) about
  cancel. Here the fast cap saves 7.46 log points summed over the windows and gives back 2.95
  in the rebounds, a net gain of 4.5 (rs-42: 6.19 saved, 2.25 given back, net 3.9). Both books
  also cut the median worst drawdown by about a quarter (23% and 21% against 30%).
- **The calm-market drag is still there and it is what decides.** On calm days the fast cap
  earns 2.2 points a year less than the twin (6.7% against 8.9%; rs-42 1.8 points less), the
  same channel fastcap-1 found on the six (2.9 points): it cuts after volatility spikes in calm
  markets and the sleeve's return after them is not lower. On Sharpe the two effects nearly
  offset: pooled D -0.029 and -0.013, both inside one SE, neither positive.
- **It is not a coin-only drag, then, but it is smaller without coins.** The six's fast cap was
  -0.13 (SE 0.07) against its twin with the same k rule; on single non-US stock markets the
  average is -0.03 (SE 0.03). Whether the six's extra cost is "coins" or "a multi-asset sleeve"
  this lane cannot say (no bond or commodity market was in scope).
- **The sign is mixed by region (shown only, set on the card; not a test).** Developed (DEV13): D -0.047 (SE
  0.036) for the fast cap, ahead in 3 of 13 (Japan, Hong Kong, Austria); wider markets (WIDE10):
  D -0.005 (SE 0.035), ahead in 5 of 10. rs-42: -0.024 (0.022) and +0.000 (0.019).
- **The US sighting does not carry to the US industries (shown only).** On the 10 French US
  industries 1928-2025 (486 windows): fast cap D -0.034 (SE 0.029, -1.16 SE), ahead in 4 of 10,
  crash ratio 0.77 (K1 fails); rs-42 D -0.023 (SE 0.022), ahead in 3 of 10, ratio 0.81. This
  matches fastcap-1 and reshare-1 on the US market 1930-1993 (K3 fails), not their 1994-2025
  sighting. IWM and VNQ: fast cap +0.017, rs-42 +0.050 (2 markets, SE 0.05-0.06). EFA and EEM
  (baskets of the test indices): fast cap +0.077 (SE 0.066), rs-42 -0.017.
- **The timetable helps the plain cap a little, as on the six.** rs-42 against fc-ewma10: +0.015
  (SE 0.023), ahead in 13 of 23 (six +0.069, SE 0.043). It halves the Sharpe gap to the twin
  (-0.013 against -0.029) and trims the calm drag (1.8 against 2.2 points a year), but gives up
  part of the crash cut (0.77 against 0.72 of the twin's loss), which is what K1 catches.

## Card against run (deviations and disclosures)

- None in the data, sleeve, forecasts, books, k rule, windows, measures, pooling or kill rule.
- No market was dropped: every one of the 37 has at least 5 scored years and was invested.
- The crash-window rule (15% below the 92-day high, fastcap-1's US rule) fires often on single
  indices: 429 windows on the 23 test markets (4 in New Zealand to 39 in Japan), 486 on the US
  industries. Rebound legs can overlap the next window, so some days count twice in K2 (as in
  fastcap-1's US sets); this hits every book alike. Markets with many windows weigh more in K1
  and K2 (the card's "each market weighted by its windows").
- The indices are price indices in local currency, not cleaned (pooled-1's caveat), with cash
  at 0: the Sharpe ratios are of the price return of the sleeve. Each affects the books alike.
- K4's threshold (9 of 23) was set on the card from a binomial argument with an allowance for
  correlation; it is the condition that kills `fc-ewma10`, by one market. With 9 the fast cap
  would have passed as "description only". The record states that plainly: a threshold of 8
  would not have been chosen after seeing 8.
- The k of every book is solved in-sample per market (reshare-1's rule; not tradable as it
  stands, same for every book).
- The joint bootstrap resamples calendar days on one grid for all markets; a market's draw uses
  only the resampled days inside its own scored window, so the oldest market (Japan, from 1967)
  is resampled on its own early years.

## Counts

18 rows in `tries.md`: 2 `variant` (`fc-ewma10@nonus23`, `rs-42@nonus23`), 1 `baseline`
(`slow-d@nonus23`), 15 `robustness` (the three books on `dev13`, `wide10`, `us10`, `etf-us`,
`efa-eem`). Sharpe cell = mean per-market Sharpe, total and drawdown = per-market medians. The
project bar (`research/register/BAR.md`) is not approached; `register/BAR.md` not edited.

## Caveats

- Stock markets share crash dates (1987, 1997-98, 2000-02, 2008, 2020): 23 markets are far fewer
  independent samples (pooled-1: the SE floor is about sqrt(0.3) of one market's). The joint
  bootstrap keeps that correlation; crash sums carry no SE.
- K1 and K4 decide by a hair (0.77 against 0.75; 8 against 9). The reading that matters more:
  neither book has a positive pooled Sharpe difference, so even a pass would have been a
  drawdown dial at a small Sharpe cost, not an improvement.
- Single-index sleeves (Sharpe 0.3-0.9) are not the six's book; the calm drag in points a year
  is on a lower base.

## Do not redo

fastcap-1's 10-day EWMA cap, with or without reshare-1's 42-weekday re-share, on single stock
markets (23 non-US indices, 10 US industries, IWM, VNQ, EFA, EEM) at matched exposure against
slow own-vol: dead (fast cap on breadth, 8 of 23 ahead; re-share on the crash cut, 0.77). On
stocks it cuts crashes and drawdowns and keeps a net gain through the rebound, but its calm-day
drag (about 2 points a year) leaves Sharpe -0.01 to -0.03 behind. The US-1994 sighting does not
generalise, not even to the US industries.

Later check (kfair-1, PR #267, 2026-12-02, methods check): re-scored with a tradable expanding
monthly k (one-year warm-up at 0.66) instead of the in-sample constant k, `fc-ewma10` is ahead
in 9 of 23 markets (Italy turns from -0.010 to +0.009), so K4 no longer kills and it would pass
this card as description only; pooled D is unchanged (-0.029, SE 0.032). `rs-42` stays dead (K1
0.90, K3 -1.09 SE, K4 8 of 23). The verdict here is not changed; see `kfair-1.md`.

Later (calm-drag-2, #269): the calm drag measured directly on the same markets. After a fast-vol
spike the sleeve's next 1-6 months are not worse (higher in weak trends and on the US
industries), while its forward vol really is 1.6-1.8 times sigma52 (post hoc): the cap cuts real
risk whose return is not lower. A fast cap gated on spike AND weak trend ties slow own-vol (D
-0.004, SE 0.015): dead.
