# rulec-speed-1: how much does rule C (in-sample k) flatter a fast own-vol book on short histories? Synthetic series

Lane `rulec-speed-1` (DEEPER, methods; fastcap-twin-1 follow-up), card written 2026-12-07 ~15:05
UTC **before any number of this lane was computed** (no synthetic series simulated, no book
built, no Sharpe printed; the commit time is the record). Seen before writing: the records of
kfair-1 (#267), fastcap-nonstock-1 (#347), fastcap-twin-1 (#358, branch `fastcap-twin-1`, in
review), reentry-placebo-1 (#279), the "What it shows" and verdict tables of fastcap-1,
reshare-1, fastcap-stocks-1 and calm-drag-2, and the k convention (`docs/DECISIONS.md`,
2026-12-02; `research/protocol.md`). Research only: fake money, synthetic series plus the cached
dividend-adjusted closes of four commodity ETFs (CANE, CORN, CPER, SOYB; copied from #347's
git-ignored `research/data/adj/` in an older lane worktree, 1.3 MB; read as they are, no Yahoo
request), CPU only, no change to the gym, the daily runner, the scoreboard, the workflows, the
live strategies or the `own_vol_70` paper book. Nothing after 2025-10-31 is read; the held-out
year is not touched. Nothing is re-scored: every old record's verdict stands as written.

## Question

On #347's non-stock markets, rule C (one constant k per book, matched over the whole scored
window so that the book's mean daily share is 0.66) raised the fast book's (`fc-ewma10`) own
Sharpe by 0.068 over rule X (k re-solved each month from the book's own earlier sigmas), but the
slow twin's (`slow-d`, sigma52) by only 0.020, and most of it sat in four short commodity ETFs
(10-19 scored years). fastcap-twin-1 read this, post hoc, as rule C's in-sample advantage being
larger for a fast forecast on short histories. **How large is that advantage, as a function of
forecast speed and series length, on series where it can be measured against a known truth?**

1. Under the **null** (no true edge: the series' expected excess return is 0), what is the
   expected rule-C-minus-rule-X Sharpe of each book, and of the pair difference fast minus slow,
   and how wide is its spread?
2. With a **small planted edge** (a constant positive drift), the same.
3. Which existing records used rule C on fast books with short history, and could the measured
   flattery change any of their verdicts (descriptive only)?

"Edge" here is the series' own expected return (the `tsmom12` sleeve's source of profit), not an
advantage of one forecast over the other. A GARCH series has real volatility clustering, so the
fast forecast is a better risk forecast by construction; that is a property of the data, not a
planted edge, and the measure is C minus X for the same forecast, not fast minus slow.

## Prediction (written before any number)

Under the null both books' expected Sharpe is about 0 under both rules (the shares depend on
absolute returns only, the sleeve's next return has mean 0 given everything known before it),
so the expected inflation should be close to 0 and only the spread is large. With a positive
edge, rule X's month-to-month changes in k vary the book's exposure in a way unrelated to
returns, which costs Sharpe; rule C's constant k does not. The noisier the expanding k (fast
forecast, few years), the larger that cost. So the expected flattery should be positive, larger
for the fast book, shrink with length, and scale with the edge.

## Design (fixed)

**Books: #347's code, unchanged and imported** (`fastcap_stocks1.market_frame`,
`scored_window`, `build_books`; `kfair1.expanding_k_x`, `x_share`; `fastcap1.overlay`,
`ewma_sigma`, `sharpe`; `reshare1.reshare_targets`, `lagged`, `share`, `match`). Per series: the
`tsmom12` paper sleeve (bill rate 0), calendar grid, lag 2 days, band 0.05, 5 bps a reset, scored
window from the first 1st at least 371 days after the first invested day, target mean share
0.66. Forecasts by speed: EWMA half-life 10 days (`fc-ewma10`, the records' fast book), 21 days
(`ew21`), 63 days (`ew63`), and `sigma52` (`slow-d`, 52 weekly returns). Plus `rs-42` (the
re-share timetable on `ewma10` and `sigma52`, reshare-1's book). Each book is built under
**rule C** (`build_books` for `slow-d`, `fc-ewma10`, `rs-42`; the same `reshare1.match` of a
constant k for `ew21`, `ew63`) and under **rule X** (`expanding_k_x` + `x_share` at 0.66, `rs-42`
from the two X shares, exactly as `fastcap_nonstock1.run_market`). A test checks, on one
synthetic series, that this lane's C and X books equal `build_books` and
`fastcap_nonstock1.run_market`'s books (Sharpe to 1e-12).

**Series (weekday sessions ending 2025-10-31; daily simple returns r = mu + sigma_t z_t):**

| DGP | Volatility | Innovations | Role |
|---|---|---|---|
| `iid` | constant, 25% a year | normal | reference: nothing to forecast |
| `garch` | GARCH(1,1), alpha 0.05, beta 0.94, long-run 25% a year | Student t, 5 df, unit variance | main |
| `garch-slow` | `garch` times exp(h_t - 0.09), h AR(1) in sessions with half-life 252 sessions and stationary SD 0.30 | as `garch` | main: the volatility level drifts over years (kfair-1's mechanism) |
| `real4` | the actual absolute demeaned daily returns of CANE, CORN, CPER or SOYB, each on its own dates, with i.i.d. random signs | the real magnitudes | the four ETFs' own volatility paths, edge removed |

Edge: mu = SR x sigma_ann / 252 per session with SR = 0 (**null**) or SR = 0.3 (**planted**,
buy-and-hold Sharpe 0.3 in sessions x sqrt(252); for `real4` sigma_ann is the ETF's own
realised session volatility x sqrt(252)). GARCH and the slow factor start from their stationary
values (GARCH variance at its long-run level, h drawn from N(0, 0.09)).

Lengths (synthetic): the series starts L + 2.1 years before 2025-10-31 for L = 10, 13, 16, 19
(the commodity ETFs' range), 30 and 50 (reference), so the scored window is about L years (the
realised mean is reported; series with no scored window or fewer than 5 scored years are
dropped and counted). `real4` uses each ETF's own dates.

**Draws:** 200 series per cell (`garch`, `garch-slow`: 2 edges x 6 lengths; `real4`: 4 ETFs x 2
edges), `iid` 100 per cell; seeds from `numpy.random.SeedSequence(20261207)` spawned per cell
and draw, so the run is reproducible. If a timing run (books built, no Sharpe looked at) shows
the whole run would take over 60 minutes with 4 worker processes, every cell drops to 100 draws
(`iid` 50) before any number is seen; the record says which. CPU, 4 processes at most, total RSS
under 3 GB.

**Quantities per draw:** own Sharpe of each book under C and X on the scored window
(`fastcap1.sharpe`, daily calendar returns, sqrt(365)); own flattery F_b = S_C(b) - S_X(b); pair
flattery G_b = F_b - F_slow-d for each faster book b (the change of d = b minus `slow-d` from
rule X to rule C, the quantity of #347's 0.047 gap); mean daily share of each X book (and C
books, which are 0.66 by construction). Per cell: mean, SD, SE of the mean (SD / sqrt(draws)),
5th, 50th and 95th percentile of F and G. For `real4`: each ETF's percentile of the real C-X gaps
(from #347's `results/fastcap-nonstock-1.json`, already published) within its own null and
planted distributions.

## What counts as material (fixed now)

kfair-1's largest same-rule gap was 0.026; half of it, **0.013**, is the threshold.

- **Material bias** of a book or pair in a cell: mean F (or G) above 0.013 and more than 2 SE
  above 0.
- **Material noise** for a record pooling N markets of about that length: SD(G) / sqrt(N) above
  0.013 (one rule-to-rule SD of the pooled pair difference, independent markets assumed; markets
  share shocks, so this understates it).
- **Short-history fast bias confirmed** if, in `garch-slow` with the planted edge, mean
  G(`fc-ewma10`) is material at 10-19 years and falls below 0.013 at 50; **not confirmed** if G
  is not material at any length under either edge; **mixed** otherwise (described as it comes).
- The `real4` reading: a real ETF gap is **ordinary** if it lies between the 5th and 95th
  percentile of its own planted-edge distribution, **unusual** otherwise.

## Records (part 3, descriptive)

Search the records for books with a fast forecast scored under rule C (at least fastcap-1,
reshare-1, fastcap-stocks-1; also conformal-1, vol-reset-1, calm-drag-2, ownvol-invested-1,
reentry-lean-1, fastcap-nonstock-1 and any other the search finds). Per record: data length
(scored years), markets pooled, which side used rule C, the deciding Sharpe or count condition
and its margin in Sharpe units, and the direction rule C pushes it. A condition **could change by
bias** if its margin is smaller than the mean G (or F, for a mixed-rule pair) of the nearest
cell (`garch-slow`, planted edge; the six and US-A use the 30-year and 50-year cells) and rule C
pushed toward the record's outcome; **could change within noise** if the margin is smaller than
mean + 2 SD / sqrt(N). Conditions where rule C pushed against the outcome (a kill under C that X
can only deepen) cannot change by bias. Where kfair-1 already re-scored the record under rule X
on the real data, its result is quoted beside. Crash, drawdown and breach conditions are
exposure questions (kfair-1, convention point 3) and are not covered.

## Logging

One `note` row in `research/tries.md` per DGP and edge (`iid`, `garch`, `garch-slow`, `real4` x
null, planted: 8 rows), each summarising F and G of `fc-ewma10` and `slow-d` over the lengths;
Sharpe, return, drawdown and turnover cells `-`. No `variant`, no gate, no mechanism. Code
`research/lib/rulecspeed1.py`, tests `tests/test_rulecspeed1.py`, tables
`research/results/rulec-speed-1.md` (+ `.json`), record `research/rulec-speed-1.md`.

## Caveats known now

- Synthetic GARCH series lack the trend-switching and crash structure of real markets; the
  `tsmom12` sleeve on them is long most of the time with a drift and half the time without.
- The planted edge is constant in time; a time-varying edge that co-moves with volatility (as on
  the six in the coin years, kfair-1) can make rule C's advantage larger or smaller.
- Only Sharpe conditions are covered; exposure-sensitive conditions are not.
