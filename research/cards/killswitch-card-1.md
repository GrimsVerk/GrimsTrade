# Card: killswitch-card-1 (a stop rule for the live paper books: how bad a book's forward record must look before the book is stopped)

Design lane `killswitch-card-1`, 2026-12-15 (UTC), lead 4 (WIDER, purpose question; follow-up
of forward-record-power-1, #594). Branch from `main` cc7b99e4, PR #601. A design note, committed
and pushed **before any number of this lane is computed**. **No gate, no verdict, nothing
re-scored, no count change, no download, no runner or scoreboard change.** The rule is **not
applied to any book** here; applying it is a runner change, listed as a follow-up for a runner
slot.

## Why

#594 found that the forward record cannot confirm an edge of plausible size within decades
(about 30 years for an even chance at one-sided 5% at pooled IR 0.30). What it can do in years
is operational: catch a book that does not run as written or that loses far worse than its
design implies. Today nothing says when a live book is stopped: `docs/DECISIONS.md` has rules for
closing a book that leaves `LIVE` (one final `close` line, private-publish-3) and for changing a
rule (a changed rule is a new book, CoS 2026-12-08 22:22 UTC), but no rule for *when* a book is
stopped for its results. Without a rule fixed in advance, a stop would be decided after looking,
which is the forking path the project's protocol exists to avoid. This card fixes the rule and
measures, on synthetic series only, how often it stops a healthy book and how fast it stops a
bad one.

## Data rule

- No agent reads P2 rows; private mode is off. **This lane reads no book's record at all**: no
  equity, no return, no mean, Sharpe or t of any book. Synthetic series only. The only facts
  about the books it uses are their names, rules and yardsticks from `strategies.LIVE` / `NOTES`
  and #594's published card and record (start dates; no outcome).

## Scope: which books, on what series

- The rule watches the **active return**: the book's calendar-month return minus its
  yardstick's calendar-month return over the same month (simple returns, both after costs and
  cash interest, as the runner records them). Yardsticks as fixed on #594's card: equal_weight
  for ts_momentum, xs_momentum, risk_parity, preset_careful, preset_middle, own_vol_70;
  buy_hold_spy for vol_target_spy; buy_hold_btc for crypto_mean_reversion. Why active, not
  against zero: a market fall hits a book and its yardstick alike; stopping a book because its
  market fell is not a failure of the book.
- **The four yardsticks** (buy_hold_btc, buy_hold_spy, sixty_forty, equal_weight) **are exempt**
  from this rule: they are the market being measured, and a stop would mean "stop measuring the
  market". Their failure modes (not holding what they should) are the daily reconcile check's job
  (`grimstrade.reconcile`, DECISIONS 2026-11-24), not a performance rule's.
- Record start for the rule: the first complete calendar month after the book's start (for
  own_vol_70, after its own-vol rule starts, about 2027-01; its fixed-70% stretch does not
  count). Month k is the k-th complete calendar month of that record.

## The rule

A one-sided repeated test of H0 "the book's true active IR is at least 0.30" (paper size, the
level the books were chosen at; R1's pooled per-year IR on the long-run scale) against lower
values (H1 of interest: IR at or below 0).

1. **Statistic at look k**: t_k, the one-sided t of the mean of the k monthly active returns,
   Newey-West (Bartlett) standard error with `L = floor(4 (k / 100)^(2/9))` lags (the rule of
   #594, `fwdpower1.nw_t`).
2. **Looks**: at every month end from **k = 6 to k = 120** (115 looks, ten years); evaluated by
   the first daily run after the month closes.
3. **Thresholds**: stop at the first look where t_k <= T_k. T_k is the q-quantile of t_k for a
   book whose true active IR is exactly 0.30 (normal, independent monthly noise; simulated, at
   least 200,000 paths), the **same q at every look** (equal per-look false-stop chance, so the
   short, noisy early looks get thresholds as far out as their own spread needs).
4. **q is fixed by the false-stop rate**: the largest q (on a fine grid) for which the chance of
   any stop within 120 months, for a book with true active IR 0.30, is **at most 5% in each of
   four noise cells**: normal or Student-t(4) innovations, AR(1) rho 0 or 0.10 per month (the IR
   planted on the long-run scale, as `fwdpower1.series`). The thresholds T_k come from the
   normal independent cell; only q is set by the worst cell. Calibration draws use a separate
   seed from the draws that report the operating figures below.
5. **End**: the schedule ends at month 120. A book still running then needs a new card (by then
   the record also says more), not a silent continuation.
6. **What a stop does** (for the runner slot that applies it, not done here): the book trades to
   cash at the next decision, leaves `LIVE` and gets its one final `close` line (DECISIONS,
   private-publish-3, "Closing"); its record stays as it is. A stop opens a check lane: did the
   book run as written (reconcile, code, data)? A bug found is fixed only in a **new** book with
   a new name and start date (DECISIONS 2026-12-08 22:22 UTC); a stopped book is never revived
   under its old name.
7. The rule is published as a discrete state (running / stopped at month k), never as the t_k
   or the threshold distance. In private mode, whether that one bit needs the inverting review
   (STANDING REVIEW RULE, 2026-12-09) is the runner slot's to settle; it is a function of P2
   prices only through a one-time crossing.

## Simulation (synthetic only)

- Paths of 120 monthly active returns, `fwdpower1.series` noise (long-run SD 1), mean
  IR / sqrt(12) per month.
- **Calibration**: 200,000 paths at IR 0.30 in the normal independent cell for the marginal
  quantiles (seed 4343); 200,000 paths per noise cell for q (seeds 4344-4347).
- **Operating figures**, 20,000 fresh paths per cell (seed 4348 family), all four noise cells,
  true active IR in {0.50, 0.30, 0.15, 0, -0.30, -1.0} and a **broken book**: a mean loss of
  2 monthly SD per month (pooled per-year IR -2 sqrt(12) = -6.93). Reported per cell: the share
  stopped by 1, 2, 3, 5 and 10 years; the median month of stopping among paths stopped; the
  month by which half of all paths are stopped (or "not within 10 years").
- **Headline**: false-stop rate at IR 0.30 (and 0.15, 0.50) over 10 years; time-to-stop at IR 0,
  -0.30 and the broken book. Normal independent cell first, the other three beside it.
- One extra line (descriptive): the expected number of false stops over 10 years among the 8
  books the rule covers if every one has true IR 0.30 (8 x the per-book rate; an upper bound
  under positive correlation).
- At most 3 processes, one BLAS thread each; no GPU. Deterministic seeds.

## What to expect (stated before any number, so the record can be read against it)

A stop rule can only catch **large** failures within years. On R1's scale the t grows as
IR x sqrt(years); the gap between IR 0.30 and IR 0 over 10 years is 0.3 x sqrt(10), about 0.95
of a t unit, less than the width of any threshold that keeps healthy books alive. So a book with
true IR 0 (or -0.30) will often *not* be stopped within 10 years, and that is a property of the
effect sizes, not of the rule. Only gross failures (a broken book, IR far below -1) are caught
within months to a year or two. The record says so plainly.

## Output

`research/killswitch-card-1.md` (card summary, the threshold table T_k at selected looks, the
simulation table and a plain paragraph), `research/results/killswitch-card-1.json` / `.md` (every
T_k, every cell), code `research/lib/killswitch1.py`, offline tests
`tests/test_killswitch1.py`. One `note` row in `tries.md` (no configuration run through the
harness, no gate; precedent power-calib-1, forward-record-power-1). Follow-up: applying the rule
is a runner change for a runner slot (dry run, fresh review, inverting review for private mode).
