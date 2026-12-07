# Card: ownvol-gap-1 (fixed 2026-12-07, before any number of this test)

Lane `ownvol-gap-1` (DEEPER, a diagnostic on a live-module discrepancy). Question from combo-3
(#352, `research/combo-3.md`, follow-up 3): the research form of own-vol (`ov-tsmom12`,
expanding k, target 0.70) on the six gives Sharpe 1.19 and worst loss 15.1% at cash 0, while
hedge-books-1's replay of the live module (`book/own_vol_70`, #175) gave 1.05 and 27.7%. Is
the live book running what was tested? Research only: cached bars, no new request to any host,
no edit to `src/grimstrade/strategies/` or the runner.

**What had been seen before this card** (code and records only, no new number): the live
module `src/grimstrade/strategies/own_vol.py`, risk-menu-3's `research/lib/riskmenu3_run.py`
(`vt_expanding`), combo-3's `research/lib/combo3.py` (`ov_shares`, `overlay`), hedge-books-1's
`research/lib/hedgebooks1.py` (`book_decisions`: the live `LIVE["own_vol_70"]` called once a
day at 22:30 UTC through `lagcost1.scheduled`, protocol costs, 1994-02-01..2025-10-31),
`docs/DECISIONS.md` 2026-11-24 (own-vol 70% paper book), and the paper-trail log, whose recent
daily reasons read "share 70% (no sigma yet)". Reading the code gave one leading hypothesis
(H1 below); it is written down here so the test can fail it.

## Candidate causes (each checked, in this order of prior suspicion)

- **H1, the prior window in a replay.** `plan()` uses `PRIOR` (research sigmas 1995-03..2025-10)
  only to solve k; the month's own sigma comes only from months *after* the prior. On any date
  up to 2025-10 there is no such month, so `plan()` returns the target: the replay would be a
  fixed 70% of `tsmom12` for the whole 1994-2025 window, not own-vol.
- k: fitted on the whole window (rule C) vs expanding (rule X); the k source (`PRIOR`, from
  risk-menu-3's costed sleeve over bills, vs the book's own sigmas).
- sigma: window (52 Monday-Sunday weeks), input returns (costed gym returns of `tsmom12` vs
  the live module's uncosted close-to-close returns), cash rate inside sigma, flat weeks as 0.
- Warm-up (24 sigmas, sigma unknown until 52 weeks after the first invested day) and start date.
- Decision timing and engine: daily 22:30 UTC decisions with the module's Friday rule
  (`lagcost1.scheduled`) vs the harness's weekly `common.weekly` plus monthly overlay; the month
  a share applies to; the gym's 1% band.
- Costs (protocol vs gym live), cash rate (0 vs bills) in the scored book.
- Window (1994-02-01..2025-10-31 vs combo-3's ..2025-11-09) and the asset set and data source
  (both use the same research train cache of the six).
- Look-ahead in either (a share or k that uses a sigma dated on or after its month's 1st).

## Decomposition (all on the six, train cache, cash 0, protocol costs unless stated)

Configurations, each logged as a `robustness` row of idea `ownvol-gap-1` (none is selectable;
this is a diagnostic, not a strategy search):

1. `live-replay`: hedge-books-1's replay of `LIVE["own_vol_70"]` (expected to reproduce 1.053 /
   27.7%).
2. `fixed70`: the live module's own `tsmom12` sleeve at a fixed 70%, same engine. If H1 holds,
   1 and 2 give the same daily returns.
3. `live-prioraware`: the live module's code with the month's sigma taken from `PRIOR` for
   months inside it (a sigma of 0 for the prior's gap months, so the share is kept, as in the
   research run), k as the module solves it. This is what the live rule would have done had its
   inputs existed; a wrapper in `research/lib`, the module itself untouched.
4. `live-noprior`: the live module's code with `prior=()`: its own sigmas from 1994 on, its own
   expanding k and 24-sigma warm-up.
5. `research-ov`: combo-3's `ov-tsmom12` (own sigmas from costed gym returns of `tsmom12`,
   weekly harness engine), re-run on the same window as 1-4.
6. Switches between 4 and 5, one at a time, as far as needed to close the gap: (a) the
   monthly shares of 4 applied in the research engine (isolates engine and timing from the
   share series); (b) the monthly shares of 5 applied in the live engine; plus a direct
   month-by-month comparison of the two share series (mean absolute difference, months that
   differ by more than 5 points).

For each: Sharpe (daily, 365), worst loss, growth a year, mean share. The record attributes the
1.05 -> 1.19 Sharpe and 27.7 -> 15.1% loss gap step by step in one table.

## What counts as what (fixed now)

- **"The live module does not implement the researched rule"** if config 4 or 3 (the module's
  own logic once its inputs exist) differs from the research form by more than 0.03 Sharpe or
  more than 2 points of worst loss, *and* the difference traces to the module's rule (sigma,
  k, warm-up, share timing), not to the documented small differences (uncosted close-to-close
  sigma, the gym's band) or to the replay setup. That is a report to the owner with file:line
  and effect, **not a code change**.
- **"The gap is a replay artifact"** if H1 holds (1 and 2 equal within 0.005 Sharpe) and 3 or
  4 land within 0.03 Sharpe and 2 points of the research form. Then the live module matches the
  rule, hedge-books-1's `book/own_vol_70` row measured the warm-up state and not own-vol, and
  the record says what the live book is actually running today (the paper-trail reasons) and
  until when.
- Anything between is reported as found, with the residual unexplained part stated.

No bar, no family count: nothing here is a candidate. The held-out year is not touched.
