# killswitch-card-1: a carded stop rule for the live paper books; it stops a healthy book (active IR 0.30) at most 5% of the time in 10 years, a broken book in about two thirds of cases at the first look (month 6) and 99.6% within a year, half of books with IR -1.0 within about 3.6 years, but a book with IR 0 only 14% of the time in 10 years

Design lane `killswitch-card-1`, 2026-12-15 (UTC), lead 4 (WIDER, purpose question; follow-up of
forward-record-power-1, #594). Branch from `main` cc7b99e4, PR #601. Card
[`cards/killswitch-card-1.md`](cards/killswitch-card-1.md), pushed before any number (9207a203).
**No gate, no verdict, nothing re-scored, no count change, no download. The rule is not applied
to any book, and no runner, scoreboard or `src/` file is changed.**

- Code: `research/lib/killswitch1.py`; tests `tests/test_killswitch1.py` (5, offline).
- Numbers: [`results/killswitch-card-1.md`](results/killswitch-card-1.md) / `.json` (all 115
  thresholds, every cell).
- Data: synthetic series only. **No book's record was read**: no equity, no return, no mean,
  Sharpe or t of any book. The only facts about the books used are their names, rules and
  yardsticks (`strategies.LIVE` / `NOTES`, #594's card), and one position fact from #594's record
  (crypto_mean_reversion all in cash so far; not a return statistic). No P2 row, no cache, no
  paper-trail read.
- Run under the P8 open-audit hook (exit 0); 3 processes, one BLAS thread each; no GPU; about
  25 s of wall time (1.56 million simulated 10-year paths).

## The rule (as carded)

**A covered book is stopped at the first month end k (k = 6 to 120) at which the one-sided
Newey-West t of its mean monthly active return (book minus yardstick) is at or below T_k, the
threshold that a book with true active IR 0.30 crosses at that look with chance q = 0.00393;
q is set so that such a book is stopped within ten years at most 5% of the time in each of four
noise cells.**

- Covered: the 8 books with a yardstick (ts_momentum, xs_momentum, risk_parity, preset_careful,
  preset_middle and own_vol_70 against equal_weight; vol_target_spy against buy_hold_spy;
  crypto_mean_reversion against buy_hold_btc). The four yardsticks are exempt: they are the
  market being measured, and their failure (not holding what they should) is the daily
  reconcile check's job.
- Active, not against zero: a market fall hits a book and its yardstick alike and is not a
  failure of the book.
- Record: calendar-month active returns from the first complete month after the book's start
  (own_vol_70: after its own-vol rule starts, about 2027-01).
- IR scale: R1's pooled per-year IR on the long-run scale (#594). H0 "true active IR >= 0.30"
  (the paper size the books were chosen at); the operating figures show what it does at IR 0
  and below.
- The schedule ends at month 120; a book still running then needs a new card.
- On a stop (runner slot, not here): the book trades to cash, leaves `LIVE` with its one final
  `close` line, keeps its record; a check lane asks whether it ran as written; a fix becomes a
  new book with a new name (DECISIONS 2026-12-08 22:22 UTC). Published as a state only
  (running / stopped at month k), never t_k.

### Thresholds (selected looks; all 115 in the JSON)

| month k | 6 | 9 | 12 | 18 | 24 | 36 | 48 | 60 | 84 | 120 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| T_k (t of the mean active return) | -6.15 | -4.42 | -3.77 | -3.09 | -2.80 | -2.58 | -2.37 | -2.21 | -2.00 | -1.83 |
| about that measured active IR (T_k / sqrt(years)) | -8.7 | -5.1 | -3.8 | -2.5 | -2.0 | -1.5 | -1.2 | -1.0 | -0.76 | -0.58 |

The second row is a reading aid: a t of T_k after k months corresponds to a measured
(annualised) active IR of about T_k / sqrt(k / 12). Early looks need a disaster; at ten years a
measured active IR of about -0.6 suffices.

### Calibration (200,000 paths per cell)

| noise cell | q that alone gives 5% | false stop in 10 y at the rule's q (calibration draws) |
|---|---:|---:|
| normal, no autocorrelation | 0.00490 | 4.2% |
| t(4), no autocorrelation | 0.00645 | 3.2% |
| normal, AR 0.10 | **0.00393** (binds) | 5.0% |
| t(4), AR 0.10 | 0.00525 | 4.0% |

Method note: the card asks for "the largest q on a fine grid"; the code takes the exact
empirical value instead (per path the smallest per-look tail share, q = its 5% point;
`killswitch1.q_for_rate`), which is the limit of that grid. The thresholds T_k are the
marginal sample's values at that share; the false-stop column above is recomputed with the
T_k themselves on the same draws.

## Operating figures (20,000 fresh paths per cell; normal noise without autocorrelation first, range over the four noise cells in brackets)

| true active IR | stopped by 1 y | by 2 y | by 3 y | by 5 y | by 10 y | half stopped by |
|---|---:|---:|---:|---:|---:|---|
| 0.50 | 0.9% | 1.3% | 1.5% | 1.7% | **1.9%** [1.4-2.2] | never in 10 y |
| **0.30 (false-stop rate)** | 1.1% | 2.1% | 2.6% | 3.3% | **4.1%** [3.1-5.1] | never in 10 y |
| 0.15 (realistic live edge) | 1.8% | 3.1% | 3.8% | 5.3% | **7.5%** [6.5-8.8] | never in 10 y |
| 0 | 2.1% | 4.1% | 5.7% | 8.3% | **13.6%** [12.9-15.4] | never in 10 y |
| -0.30 | 3.6% | 7.6% | 11.7% | 19.3% | **37.5%** [37.5-40.7] | never in 10 y |
| -1.0 | 10.1% | 25.6% | 41.1% | 67.7% | **95.0%** [95.0-95.9] | month 43 [37-43] |
| broken: mean loss 2 monthly SD a month (IR -6.93) | **99.6%** [98.7-99.8] | 100% | 100% | 100% | 100% | month 6 (the first look) in every cell |

- Broken book, share stopped **at** month 6 (the first look): 65.2% (normal), 71.7% (t(4)),
  70.8% (normal, AR 0.10), 76.2% (t(4), AR 0.10); by month 8 91-93%; by month 12 98.7-99.8%
  (same seeds as the table, re-counted after the review of #601). "Half stopped by month 6"
  in the table means at least half, not all. In the AR 0.10 cells the planted loss is 2
  long-run SD a month, about 2.2 monthly SD (the monthly SD is 0.905 of the long-run SD).
- The 5.1% of the normal AR 0.10 cell at IR 0.30 is the fresh draws' sampling noise around the
  calibrated 5.0% (20,000 paths: standard error 0.15 points).
- Among the 8 covered books, if each has true IR 0.30, the expected number of false stops in
  ten years is 0.33 (worst noise cell 0.40); that is also an upper bound on the chance of at
  least one. (The card's phrase "an upper bound under positive correlation" was wrong for the
  mean: the mean count is 8 times the per-book rate whatever the correlation; correlation only
  makes the count lumpier.)

## Plainly

The rule is a tripwire, not a judge. It keeps healthy books running: a book with the edge it was
chosen for (active IR 0.30) is stopped by mistake about 4% of the time over ten years, and a book
with a realistic smaller edge (0.15) about 7-9%. It stops a broken book (one that loses two
months' worth of normal swings every month) at the first look, month 6, about two times in
three, and within a year 99.6% of the time; a book that trails
its yardstick badly (active IR -1.0) within about three and a half years for half of such books.
It does **not** stop a book that merely has no edge: with true active IR 0, only about 14% are
stopped within ten years, and with IR -0.30 (a clear but modest loser) only about 38%. That is
not a weakness of this rule that a cleverer rule could fix: over ten years an IR of 0.30 and an
IR of 0 differ by under one unit of t, less than the room any rule must leave to keep healthy
books alive. **A stop rule on results can only catch large failures within years.** Small and
moderate failures, the common case, stay indistinguishable from bad luck for decades, as #594
found for edges. Faster catches of a book "not running as written" belong to the daily reconcile
check (fills, costs, state rebuilt to the cent), which sees a code or data fault on the day it
happens, not to a rule on returns. The month-6 first look also sets the floor for the broken
book: the rule cannot stop anything earlier.

## Limits

- Synthetic noise: normal or t(4), AR(1) at most 0.10, no volatility clustering, no regime
  breaks. Real active returns have heavier and more clustered tails; a crisis month can push an
  early t far out. The early thresholds are wide (-6.15 at month 6) partly for that reason, but
  a real null could still stop more often than 5%.
- The t is scale-free: a book that takes far more risk than designed (a leverage or sizing bug)
  with a mean near zero is **not** caught. A second leg comparing the book's realised tracking
  error with its design's would catch it, but needs a design tracking error per book fixed in
  advance (follow-up).
- A book whose active return is mostly one sign by construction (for example a book in cash
  while its yardstick rises) reads as a loser on this rule; that is a property of the book
  against its yardstick, not a fault the rule invents. crypto_mean_reversion, all in cash so far
  (#594's record, section 4), is such a book: whether its yardstick (buy_hold_btc) is the right one is a design
  question for the runner slot, fixed before the rule is applied.
- Ten years of monthly looks only; a book still running at month 120 needs a new card.
- Per book. Across the 8 books the false-stop chance adds up (0.33 expected in ten years). A
  family-wise version (per-book 5% / 8) is a one-line change of the rate; not carded.
- The rule protects H0 at IR 0.30. If a book was chosen at a lower expected IR, it is stopped
  slightly more often (7.5% at 0.15).

## Follow-ups

- **Runner slot (the lead's):** apply the rule in the daily runner: monthly active returns per
  covered book, t_k and T_k from `results/killswitch-card-1.json`, the stop as a state, the close
  line, a check lane on each stop; dry run, fresh review, and the inverting review for private
  mode (STANDING REVIEW RULE 2026-12-09). Before it: confirm crypto_mean_reversion's yardstick.
  A DECISIONS entry when it is adopted.
- WIDER (optional): a tracking-error leg (risk far above design), carded with each book's
  design tracking error fixed before any look.
- DEEPER (optional): a family-wise rate across the 8 books, or a faster first look (month 3)
  with a separate disaster threshold.

## Rows in `tries.md`

One `note` row (no configuration run through the harness, no gate; precedent power-calib-1 and
forward-record-power-1).

## Corrections

- 2026-12-15 (review of #601, F1): the title, "Plainly", the PR body and the next-steps line said
  the broken book is stopped at month 6 ("99.6% at month 6"). 99.6% is the share stopped within
  12 months; at month 6 it is 65-76% by noise cell (Operating figures). Wording fixed; the tries
  row stands, with a correction note row after it. Nits: the AR 0.10 broken loss in monthly SD,
  and the all-cash note cited to #594's record.
