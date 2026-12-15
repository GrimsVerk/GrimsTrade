# Card: forward-record-power-1 (how many years of the live forward paper record each live book needs before it could confirm an edge, on R1's pooled per-year IR scale)

Methods lane `forward-record-power-1`, 2026-12-15 (UTC), lead 4 (WIDER; input for the purpose
question "decide the purpose and let the forward paper record run"). Branch from `main`
3cdc0cc5, PR #594. A design note, committed and pushed **before any number of this lane is
computed**. **No gate, no verdict, nothing re-scored, no count change, no download.**

## Why

The project has to decide what the live forward paper record is for. If it is meant to confirm
an edge, the question is how long it must run. R1 (`docs/DECISIONS.md`, 2026-12-09, and its
dated note) puts power on the pooled per-year (annualised) IR, where the mean t is about
IR x sqrt(years) whatever the sampling frequency. power-floor-1 (#591) found the kept gates'
median power at IR 0.30 to be 2.0%. This lane asks the same question of the forward record.

## Data rule

- **No agent reads P2 rows.** Private mode is off; the public `paper-trail` branch holds only
  public data. This lane reads only the public paper-trail record, with `git show
  origin/paper-trail:<path>` (never a checkout, never a write): the published per-book equity in
  `state/portfolio.json` at each daily-run commit, the scoreboard's "Since" dates, and
  `strategies.LIVE` / `NOTES` on `main` for the rules. It reads no bar row (`data/bars/`), no
  price, no cache file and nothing under the private ledger.
- The per-book daily returns are our own published results. They are used for two descriptive
  numbers only (years so far and the cross-book correlation for the combined line). They are
  **not a gate and not an outcome test**: no mean, Sharpe or t of any book is computed or shown,
  and nothing beyond what the public record already shows is read. No per-day series is
  committed; only the correlation summary.

## The books (fixed here, from `strategies.LIVE` on main 3cdc0cc5)

| Book | Rule (re-decision) | Instruments | Yardstick for (b) |
|---|---|---|---|
| buy_hold_btc | hold BTC | coin | itself a yardstick: (a) only |
| buy_hold_spy | hold SPY | ETF | itself a yardstick: (a) only |
| sixty_forty | 60/40 SPY/TLT, band rebalance | ETF | itself a yardstick: (a) only |
| equal_weight | equal parts of the six, band rebalance | both | itself a yardstick: (a) only |
| ts_momentum | sign of 12-month return, 40% vol scaling, daily | both | equal_weight |
| xs_momentum | top third by 6-month return, 6 monthly cohorts | both | equal_weight |
| vol_target_spy | SPY x min(1, 10% / 1-month vol), daily | ETF | buy_hold_spy |
| risk_parity | inverse 3-year vol, daily | both | equal_weight |
| crypto_mean_reversion | RSI(2) dip in uptrend, BTC/ETH, daily | coin | buy_hold_btc (the only live coin yardstick; the book's own BTC/ETH hold is not live) |
| preset_careful | trend + 20% swing cap, 5% per coin, daily | both | equal_weight |
| preset_middle | trend, 10% per coin, daily | both | equal_weight |
| own_vol_70 | `tsmom12` x own-vol share, Fridays; own-vol rule not active until about 2027-01 | both | equal_weight |

Yardstick choice: the buy-and-hold of the book's own universe where one is live
(equal_weight for the six-asset books, buy_hold_spy for the SPY book, buy_hold_btc for the coin
book), the scoreboard's comparison restarted at the book's start (`report.restarted`). The
four yardsticks themselves get (a) only.

## Statistic and scale

- (a) **against zero**: the book's daily return over the cash rate (the scoreboard's Sharpe
  basis). (b) **against its yardstick**: the book's daily return minus the yardstick's
  (restarted at the book's start). The IR is the annualised mean over the annualised long-run
  standard deviation of that series (R1's pooled per-year IR; for one series the mean-t reading
  and the direct-Sharpe reading coincide, so there is one reading).
- Test: one-sided t of the mean, Newey-West (Bartlett) standard error with
  `L = floor(4 (n / 100)^(2/9))` lags.
- **Levels**: one-sided 5% (z 1.645) and **the research bar, the mechanism bar
  p < 0.10 / 150 one-sided (z 3.209**, `research/gate-null.md` on main, `powercalib1.Z`). One
  line beside it (analytic): the register's pick bar z 4.84 (a new pick).
- **Effect sizes**: pooled per-year IR 0.15 (R1's "realistic live"), 0.30 ("paper size"),
  0.50. **Power targets**: 50% and 80%.

## Sampling frequencies (why frequency hardly matters, and where it does)

On R1's scale the years needed are about ((c + z_power) / IR)^2 at any frequency. Frequency
enters only through (i) the small-sample null of a t on few periods, (ii) autocorrelation, and
(iii) whole-percent rounding if only monthly whole-percent returns are public (private-mode
coin-only books; ETF books publish no performance in private mode, so their test runs on the
full private record, daily). So the simulation covers:

- sampling: daily 365 / year (coin-only books, and the scoreboard's calendar-day basis),
  daily 252 / year (ETF trading days), weekly 52, monthly 12;
- innovations: normal and Student-t(4) (fat tails, unit variance);
- AR(1) per period rho = 0 and 0.10 (the IR planted on the long-run scale, so a positive rho
  does not inflate it);
- **simulated null critical values** of the NW t at both levels, **100,000 null draws** per
  cell, on a horizon grid: monthly 1, 2, 3, 5, 10, 20, 40, 80 years; weekly 1, 2, 3, 5, 10, 20;
  daily 1, 2, 3, 5. Past the grid's end (n above about 1,000-1,800 periods) the critical value
  is taken as the normal z (CLT), and the grid shows the convergence;
- years needed: the smallest Y with Phi(IR sqrt(Y) - c(n(Y))) >= target, c interpolated in
  log n on the grid (z past it); a **direct power check** by simulation (20,000 draws, planted
  IR) at the solved Y for every cell with n inside the grid; it must land within 3 points of the
  target, else the simulated Y is reported instead;
- rounding: monthly returns rounded to whole percent (for (b), both sides rounded): the years
  multiplier 1 + (rounding variance) / (monthly variance), shown for annual SD / tracking error
  of 2, 5, 10, 20 and 60% (no book's own estimate is needed).
- Seed 4242 (as powercalib1). At most 3 processes, one BLAS thread each; no GPU.

## Years so far

Per book, from the latest published daily run on `paper-trail`: (last `marked_on` date minus
the book's first published equity date) / 365.25. own_vol_70's own-vol record has **0 years**
(not started); its fixed-70% stretch is shown beside it, not counted as the rule. The (b)
record of a book is as long as its own (the yardstick restarts with it).

## The combined line (descriptive, not a gate)

The equal-weight portfolio of all books. If every book carries the same IR theta and the same
SD, the portfolio's IR is theta x sqrt(K_eff), K_eff = K / (1 + (K - 1) c_bar), so its years
needed are each book's divided by K_eff. c_bar is the mean pairwise correlation of the books'
published daily returns over the record so far (pairwise over common days; a book with zero
variance in the record, e.g. one all in cash so far, is left out and named), for (a) over all
12 books and for (b) over the 8 books' active returns. The participation ratio of the same
matrix (`powercalib1.participation_ratio`) is shown beside it. **This is a descriptive statistic
of our own published results, not a gate, and reads no outcome beyond what is public.** With
about a month of data it is noisy; the record says so and shows K_eff at c_bar +- 0.2 too. If
instead the pool itself (not each book) carries IR theta, the correlation does not matter and the
pool needs the single-book years.

## Output

`research/forward-record-power-1.md` (table and a plain-words paragraph),
`research/results/forward-record-power-1.json` / `.md`, code `research/lib/fwdpower1.py`, offline
tests `tests/test_fwdpower1.py`. No tries.md row: no configuration is run through the harness
and no gate is run (protocol, "Counting tries").
