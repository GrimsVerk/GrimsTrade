# forward-record-power-1: on R1's pooled per-year scale the live forward record needs about 11 years (IR 0.50) to 120 years (IR 0.15) for an even chance of confirming an edge at one-sided 5%, and 41 to 458 years at the research bar; every book has 0.05-0.09 years

Methods lane `forward-record-power-1`, 2026-12-15 (UTC), lead 4 (WIDER; input for the purpose
question "decide the purpose and let the forward paper record run"). Branch from `main`
3cdc0cc5, PR #594. Card [`cards/forward-record-power-1.md`](cards/forward-record-power-1.md), a
design note pushed before any number (c582e234). **No gate, no verdict, nothing re-scored, no
count change, no download.** SUMMARY and BAR are not edited.

- Code: `research/lib/fwdpower1.py`; tests `tests/test_fwdpower1.py` (6, offline).
- Numbers: [`results/forward-record-power-1.md`](results/forward-record-power-1.md) / `.json`
  (every cell, every simulated critical value).
- Data: synthetic series for the power part. For the record part, the **public** `paper-trail`
  branch only, read with `git show origin/paper-trail:<path>`: the per-book equity in
  `state/portfolio.json` at each of the 34 daily-run commits (last run marked 2026-12-14) and the
  scoreboard's "Since" column. No bar row, no price, no cache, nothing under the private ledger;
  no P2 row (private mode is off). No mean, Sharpe or t of any book was computed.
- Runs under the P8 open-audit hook; at most 3 processes, one BLAS thread each; no GPU. The
  whole simulation (88 null cells of 100,000 draws, power checks of 20,000) took about 40 s.

## Plainly

The question "how long must the forward record run before it could confirm a real edge" has an
answer that hardly depends on the book or on how often it trades: on R1's scale the mean t grows
as IR x sqrt(years), so the years needed are about ((c + z_power) / IR)^2. **For a 50% chance at
one-sided 5%, a book with a paper-size edge (pooled IR 0.30) needs about 30 years of forward
record; with a realistic live edge (0.15) about 120 years; with a large one (0.50) about 11. At
the research bar (z 3.209, p < 0.10 / 150) the same figures are 114, 458 and 41 years; for 80%
power multiply roughly by 1.6 to 2.3.** Every live book has 0.05 to 0.09 years. Pooling all
books helps little, because they move together: leaving out the one book that has been all in
cash so far (the card's rule), the mean correlation of the other 11 books' daily returns is
0.80, about 1.2 independent books, so the equal-weight pool still needs about 24.5 years at IR
0.30 per book for 50% at 5%. Measured against their yardsticks the 7 books are nearly as
correlated (0.66, about 1.4 independent books: 21.4 years). (With the all-cash book kept the
figures would be 0.67 and 0.70; its "returns" are only the cash accrual.)

So, read as a test, the forward record cannot confirm or refute an edge of any plausible size
within the project's horizon, at either level: not in this decade, and at the research bar,
for an edge of IR 0.30 or less, not in this century (at IR 0.50 the bar needs 41 years for an
even chance, 66 for 80%). It can still do other things: show that the books run as written (no
look-ahead, fills, costs, data faults), catch a broken or disastrous rule quickly (a large
negative surprise needs far less evidence than a small positive one), and keep an honest
out-of-sample trail. If the purpose is "confirm an edge", it is a decades-long project; the
purpose that the record can meet in years is "operate the books correctly and catch failures".
This is a plain consequence of the effect sizes, not a finding about any book: even buying the
US stock market, whose long-run Sharpe is about 0.3-0.4, would need about 17-30 years of record
for a 50% chance at 5%.

Applying the research bar (the family bar p < 0.10 / 150, built for the project's many
mechanism gates) to a single forward test of one book is a convention for comparison with the
gates' power tables, not a rule: a forward test of a book chosen in advance needs at most a
correction for the number of books and looks.

## 1. Years needed (pooled per-year IR; daily record, normal noise, no autocorrelation)

The same for every book, against zero (a) and against its yardstick (b) alike: (b)'s IR is the
active return's IR, and the years depend only on the IR (and, a little, on sampling and
rounding, below).

| pooled IR | 50% at 5% | 80% at 5% | 50% at bar 3.209 | 80% at bar 3.209 |
|---:|---:|---:|---:|---:|
| 0.15 | 120 | 275 | 458 | 729 |
| 0.30 | 30.1 | 68.7 | 114 | 182 |
| 0.50 | 10.8 | 24.7 | 41.2 | 65.6 |

- Every daily figure lies past the daily grid (5 years), so it is the analytic value with the
  normal z; for the table's own cells (normal noise, no autocorrelation) the daily null critical
  values at 1-5 years are 1.65-1.68 at 5% and 3.19-3.36 at the bar, converging to z (all daily
  cells, t(4) and rho 0.10 included: 1.65-1.72 and 3.19-3.46; results section 3).
- **Pick bar** (register, z 4.84; analytic): IR 0.15 1,041 / 1,435 years, IR 0.30 260 / 359,
  IR 0.50 94 / 129 (50% / 80%).

## 2. Per book: years so far against years needed

Years needed at IR 0.30 (paper size) unless said; (a) against zero, (b) against the yardstick.
Years so far: last published run (2026-12-14) minus the book's first published day (equal to
the scoreboard's "Since" for every book).

| Book | record sampling | yardstick (b) | years so far | needed, 50% at 5% (IR 0.50 / 0.30 / 0.15) | needed, 80% at bar (IR 0.30) | share of the shortest (10.8 y) done |
|---|---|---|---:|---|---:|---:|
| buy_hold_btc | daily, 365 | - (a only) | 0.090 | 10.8 / 30.1 / 120 | 182 | 0.8% |
| buy_hold_spy | daily, 252 | - (a only) | 0.090 | 10.8 / 30.1 / 120 | 182 | 0.8% |
| sixty_forty | daily, 252 | - (a only) | 0.090 | 10.8 / 30.1 / 120 | 182 | 0.8% |
| equal_weight | daily, 365 | - (a only) | 0.090 | 10.8 / 30.1 / 120 | 182 | 0.8% |
| ts_momentum | daily, 365 | equal_weight | 0.088 | 10.8 / 30.1 / 120 | 182 | 0.8% |
| xs_momentum | daily, 365 (monthly cohorts) | equal_weight | 0.088 | 10.8 / 30.1 / 120 | 182 | 0.8% |
| vol_target_spy | daily, 252 | buy_hold_spy | 0.088 | 10.8 / 30.1 / 120 | 182 | 0.8% |
| risk_parity | daily, 365 | equal_weight | 0.088 | 10.8 / 30.1 / 120 | 182 | 0.8% |
| crypto_mean_reversion | daily, 365 (monthly whole percent public in private mode) | buy_hold_btc | 0.088 | 11.6 / 31.2 / 120 (monthly) | 182 | 0.8% |
| preset_careful | daily, 365 | equal_weight | 0.085 | 10.8 / 30.1 / 120 | 182 | 0.8% |
| preset_middle | daily, 365 | equal_weight | 0.085 | 10.8 / 30.1 / 120 | 182 | 0.8% |
| own_vol_70 | daily, 365 (decides Fridays) | equal_weight | **0** for the own-vol rule (starts about 2027-01); 0.052 fixed-70% stretch, not the rule | 10.8 / 30.1 / 120 | 182 | 0% |
| **Equal-weight pool of 11 books, (a)** (all-cash book left out) | daily | - | 0.09 | 8.8 / 24.5 / 98 (each book at that IR; K_eff 1.23) | 149 | 1.0% |
| **Equal-weight pool of 7 books, (b)** (all-cash book left out) | daily | own yardsticks | 0.09 | 7.7 / 21.4 / 86 (K_eff 1.40) | 130 | 1.2% |

- "Record sampling" is the book's own daily record. In private mode (off today) the ETF books
  would publish no performance at all, so a test of them would run on the full private daily
  record; only coin-only books (crypto_mean_reversion, buy_hold_btc) publish monthly
  whole-percent returns, so their public test would be monthly (row shows the monthly figures
  for the IR 0.50 and 0.30 cells; section 3).
- The yardsticks themselves have no (b); against zero their "edge" is the asset's own premium.

## 3. Where sampling, fat tails, autocorrelation and rounding matter

- **Monthly** (simulated null critical values of the Newey-West t, 100,000 draws): at the bar,
  5.9 on 1 year (12 months), 4.1 on 3, 3.7 on 5, 3.46 on 10, 3.40 on 20, 3.30-3.31 on 40-80
  years (normal noise, no autocorrelation; the t(4) and rho 0.10 cells run 3.26-6.5). At 5%:
  2.24 on 1 year, 1.78 on 5, 1.66-1.70 on 20-80. This adds a little where the needed horizon is
  short: IR 0.50 at 5% 50%: 11.6 years monthly against 10.8 (12.4 with rho 0.10); at the bar
  50%: 43.5 against 41.2 (45.4 with rho 0.10).
- **Weekly**: only one cell falls inside the weekly grid (IR 0.50, 5%, 50%): 11.0-11.6 years.
- **Direct check**: at every solved horizon inside a grid the simulated power with the IR
  planted is 50.3-54.5% (targets 50%) and 80.0-81.9% (targets 80%), so the solved years are at
  most slightly long.
- **Fat tails (t(4))** move nothing material at these horizons. **Autocorrelation** (rho 0.10
  per period) adds up to about 2 years at the monthly short horizons through the critical value.
  The IR is on the long-run scale; a naive per-period Sharpe of a series with autocorrelation
  rho overstates it, and the years then grow by (1 + rho) / (1 - rho) (1.22 at rho 0.10).
- **Whole-percent monthly rounding** (multiplier on the years): 1.25 / 1.50 (one / both sides)
  at an annual SD or tracking error of 2%, 1.04 / 1.08 at 5%, 1.01 / 1.02 at 10%, nil above.
  It only matters for a low-volatility, low-tracking-error pair; the coin-only books that would
  publish monthly have large SD and tracking error.

## 4. The combined line (descriptive, not a gate)

- Mean pairwise correlation of the books' published daily returns over the record so far, the
  all-cash book left out (card: "a book with zero variance in the record, e.g. one all in cash
  so far, is left out"): **(a) 0.80** over 11 books (fewest common days 19), K_eff 1.23
  (participation ratio 1.41); **(b) 0.66** over 7 books' active returns, K_eff 1.40 (1.55). At
  c_bar -0.2 / +0.2 K_eff is 1.58 / 1.00 (a) and 1.85 / 1.13 (b).
- The book left out: crypto_mean_reversion, which has held no instrument in any published
  snapshot (`fwdpower1.all_cash_books`: empty positions every day). Its published "returns" are
  the cash rate's accrual only (zero on some days, about 1e-4 on others), so its correlation
  with the others (0.06) is an accrual-timing artefact. The first version of this lane kept it,
  because the code's cut-off was exact zero variance; the review of #594 applied the card's own
  example, and the code now tests for an all-cash book. With it kept: (a) 0.67 over 12, K_eff
  1.43; (b) 0.70 over 8, K_eff 1.36. own_vol_70 enters with its fixed-70% stretch (19 common
  days).
- **This is a descriptive statistic of our own published results, not a gate, and reads no
  outcome beyond what is public.** About a month of data makes it noisy; the books share most
  of their assets, so a high correlation is expected on any sample.
- The pool's years are each book's divided by K_eff, *if every book carries the same IR*. If the
  pool as a whole carries IR theta, the correlation does not matter and it needs the
  single-book years (section 1).

## Limits

- Synthetic noise: normal or t(4), AR(1) at most 0.10, no volatility clustering, no skew, no
  regime changes. Real return series have heavier and more clustered tails; the critical values
  here are floors in R1's sense.
- Past each grid's end the normal z is used (card). The Newey-West t's own critical value at the
  grid's end is a bit above z (monthly 80 years: 1.66-1.69 at 5%, 3.26-3.31 at the bar), so
  figures past the grid read slightly short: holding the last grid value instead would make IR
  0.30 at the bar 50% about 122 years monthly rather than 114. Nothing in the conclusion moves.
- One test per book. Looking at 12 books, or at a book many times as the record grows, raises
  the bar further (sequential looks need a stricter boundary; not modelled).
- The IR is assumed constant through the record. An edge that decays after publication, as the
  literature reports for many anomalies, would need longer still.
- Years so far are calendar spans of the published record, not trading days.

## Follow-ups

- For the lead / purpose question: the numbers above suggest stating the forward record's
  purpose as operational (rules run as written, failure detection, honest out-of-sample trail)
  rather than edge confirmation; a "kill switch" rule (how bad must a book look to be stopped)
  is a question the record can answer in months, and could be carded (WIDER).
- DEEPER (optional): a sequential design (e.g. a one-sided SPRT or alpha spending over yearly
  looks) for the books, to replace "look whenever" with a fixed schedule.

## Rows in `tries.md`

One `note` row (no configuration run through the harness, no gate; as power-calib-1,
power-floor-1 and gate-power-2/3/4 log theirs), added after the review of #594.
