# policy-surprise-1: W105 `policy-surprise-drift` (bond drift after FOMC policy surprises)

Card: [`cards/policy-surprise-1.md`](cards/policy-surprise-1.md) (pushed in 3cc61d47 at 00:43 UTC
before any number). Code: `research/lib/polsurp1.py`, tests `tests/test_polsurp1.py`. Results
file (written by the real run): [`results/policy-surprise-1.md`](results/policy-surprise-1.md).
Lane `policy-surprise-1`, desktop lead 2026-12-08; first lane of a new input class
(market-implied policy surprises, inputs-map-1 class 5, rank 1). Lead's F1 waiver for this
information-class lane; placebo gate and family bar unchanged.

## In plain words

- **Question.** When the 2-year Treasury yield jumps on a scheduled Fed meeting day (the market
  reading the decision as more hawkish than expected), do long bonds keep losing over the next
  four weeks, as if the news soaks in slowly?
- **Answer: no.** Over 253 scheduled meetings 1994-2025 the slope is zero (t +0.00). The
  day-0 move says nothing about the long bond's return from day +2 to day +20. Neither placebo
  family (40 shifted meeting calendars, 40 sets of ordinary days with the same weekdays) puts it
  anywhere near the edge (ranks 24 and 31 of 41). **W105 fails; the idea is dead in this form.**
- **Nothing shown beside it looks like a lead.** The 2-year bond itself (the surprise's own
  maturity), the 10-year, TLT, US stocks, a 3-month-bill dose, eras, a shorter window and
  controls all give abs(t) of 1.14 or less.
- **What it means for the project.** The first test of what markets expect the Fed to do,
  read as a daily stand-in, finds no drift. A cleaner surprise (fed funds futures, 30-minute
  windows) was not in this lane's cache, and the daily measure's noise lowers power (Limits);
  the lead's one follow-up re-tests with published 30-minute surprises (Follow-ups).

## Result

| Gate W105 | b (% per pp of 2-year change) | HC1 t | Rank S (shifted calendars) | Rank R (same-weekday days) | Verdict |
|---|---:|---:|---:|---:|---|
| 20-year par bond excess return, days +2 .. +20, 253 events | +0.014 (+0.001 % per 10 bp) | **+0.00** (predicted < 0) | 24 of 41 | 31 of 41 | **FAIL** (t, both ranks) |

- **Null widths.** Family S: SD 1.06, share abs(t) >= 2 2%, 5/50/95% -1.81 / -0.26 / +1.36,
  min -2.00, max +1.73. Family R: SD 0.80, share abs(t) >= 2 5%, 5/50/95% -1.92 / -0.69 / +0.56,
  min -2.72, max +1.12. Both nulls sit a little below zero (median -0.26 and -0.69): ordinary
  days with a 2-year rise are followed by slightly weaker long bonds, the side the gate
  predicted; the FOMC days are not.
- **Regime line (#272):** no flag (dose post-2008 shift -0.12 SD, outcome -0.06 SD).
- Every shift's t is in the results file.

**Shown cells (not gating; HC1 t; none changes the verdict):**

| # | Cell | b (% per pp) | t | n |
|---|---|---:|---:|---:|
| 1 | 2-year par bond excess return | +0.339 | +0.62 | 253 |
| 2 | 10-year par bond excess return | -0.005 | -0.00 | 253 |
| 3 | TLT excess return (cached Yahoo), events from 2002-08-13 | -1.036 | -0.27 | 185 |
| 4 | US market (French Mkt-RF), no sign predicted | -1.780 | -0.41 | 253 |
| 5 | dose: 3-month bill change | +7.474 | +1.14 | 253 |
| 6 | events 1994-2007 | +1.076 | +0.24 | 112 |
| 6 | events 2008-2025 | -1.032 | -0.24 | 141 |
| 6 | events 2019-2025 | -1.157 | -0.18 | 53 |
| 7 | without the 5 largest abs(dose) | +1.243 | +0.33 | 248 |
| 8 | window +2 .. +10 | -1.444 | -0.74 | 253 |
| 9 | controls: own return -20 .. -1, 20y - 3m spread at day -1 | -0.314 | -0.10 | 253 |

The 2-year cell (1), the most direct read of "yields drift in the surprise's direction", has
the wrong sign. The 3-month-bill dose (5) is the largest abs(t), also the wrong sign, and well
inside both nulls' widths (step 6: noted only).

## Dry run (printed and pushed before the real run; no b, no t)

`GRIMSTRADE_DATA=<cache> uv run python -I research/lib/polsurp1.py dry`, 2026-12-08:

```
sessions 8219 1993-01-04 .. 2025-11-07
events 253 1994-02-04 .. 2025-09-17
finite dose 253, finite outcome 253
dose SD 0.068 pp, acf1 across events +0.062
events with abs(dose) >= 0.25: 2
outcome SD 3.25 %
family S events per calendar: min 131 max 253
family R events per draw: min 253 max 253; shortfall 0
W105 regime check: dose post-2008 shift -0.12 SD, outcome -0.06 SD, r_break +0.002; favours b > 0, predicted b < 0: no flag.
```

- 253 events as carded. Dose acf1 +0.06 (below 0.8): no surrogate family, the end gap is not
  used (card). Family R needed no borrowing from other years.
- Family S keeps 131-253 events per calendar: shifts near the meeting spacing (about 30-40
  sessions) land within 2 sessions of the next or previous meeting for many events, which the
  card's rule drops. Noted, not changed.
- Outcome check (outcome only, no dose): the 20-year par bond's daily excess return correlates
  0.95 with TLT's daily return (5,814 shared sessions 2002-2025), SD ratio 0.87.

## Limits

- **The dose is a noisy surprise.** A close-to-close 2-year change on the meeting day mixes the
  decision with the day's other news and with the expected part of the decision. Errors in the
  dose bias b toward 0. Among the five largest doses is 2022-06-15 (-0.25 pp on a day the Fed
  raised its rate by 0.75 points, its largest hike since 1994): the 2-year fell, so the dose read
  the day as dovish. The standard surprises (fed funds futures, Kuttner 2001; 30-minute windows
  around the statement, Gürkaynak, Sack and Swanson 2005) need intraday or futures data that are
  not free (a published 30-minute series, USMPD, was cached later by data-wide-3, #401; see
  Follow-ups). A pass would have needed them for a replication anyway; a fail on the noisy dose
  says the free version has no use, not that the published effect is zero.
- **Power.** The dose's SD is 0.068 pp, and only 2 of 253 events moved the 2-year by 0.25 or
  more (the guess was about 20). With the outcome's SD of 3.25%, the standard error of b is about
  3.25 / (0.068 x sqrt(253)) = 3.0% per pp, so the 95% interval is about +-6% per pp, or about
  +-0.4% over the window for a one-SD surprise. Rough comparison: if long yields move half as
  much as the 2-year on the day, a 20-year bond's day-0 price effect is about -6.5% per pp
  (duration about 13). The test can rule out only a drift about as large as the whole day-0
  effect; a drift of a third of it (closer to the published sizes `[memory]`) is not ruled out.
- **Look-ahead.** None found: the dose is known at the day-0 close (the par curve is read in
  the late afternoon, after the 14:00-14:15 ET statement); the window starts after the day +1
  close. No Treasury row after 2025-11-07 was loaded by the gate code.
- **Held-out disclosure.** Before the card, one header-and-first-row print of the 2025 Treasury
  file showed the 2025-12-31 row (held-out year; yields only, no test number). It touched no
  number here.
- **The 20-year par bond is a model return** (carry, duration and convexity from the par yield,
  constant maturity), not a traded fund. It tracks TLT closely (daily correlation 0.95, SD
  ratio 0.87; dry run), and cell 3 on TLT itself agrees (t -0.27).
- **Scheduled meetings only.** Unscheduled moves (2001, 2008, 2020) are not in the gate and were
  not shown separately (the cached list is of scheduled days only). The cancelled 2020-03-18 was
  dropped as carded.
- **Literature facts are from memory** (Brooks, Katz and Lustig, NBER w25127, 2018; Cieslak, RFS
  2018; Kuttner 2001; Gürkaynak, Sack and Swanson 2005). Not checked in this lane.
- **Family S's coverage varies** (131-253 events per calendar), because shifts near the meeting
  spacing land next to other meetings and the card's rule drops those events. A calendar with
  fewer events gives a wider t spread; this widens the null a little. It cannot turn this fail:
  t +0.00 is on the wrong side of zero.

## Counting (lead's call)

- **W105 counted new: "policy-news drift"** (lead's call after review, Desktop lead 2026-12-07,
  reversible by the owner). The weeks after a signed policy surprise are a different mechanism
  from `ann-1`'s announcement-day premium, which is about the day itself. The card had proposed
  new, with `ann-1`'s mechanism or bond time-series momentum as reviewer options.
- Recount on `main` after #394 (wide-62: W103 and W104, both counted under earlier mechanisms):
  137 mechanisms, 29 tested by a strategy, none passed; 102 gates. **With W105: 138 mechanisms, 29
  tested by a strategy, none passed; 103 gates, six kill-only passes (W32, W36, W45, W53, W73,
  W99; five killed by their replications, W99 pending R99); bar 0.10 / 138 = 0.00072.** If #405
  (R99) merges first, its gate adds one (104 gates); the mechanism count and bar do not change.
  (The card's and the first tries note's 101 gates counted from main after #391; superseded by a
  tries note.)
- Nothing changes in the book. Downloads 0 bytes; no request to any host (no Yahoo, no FRED, no
  federalreserve.gov fetch: all inputs were in the cache).
- Do not redo: other windows, maturities, the bill or 10-year as gate doses, other placebo
  steps, or the 2-year as outcome, on the same events. They were either shown here or are the
  forking paths the card closed.

## Follow-ups

- **WIDER (decided by the lead): ONE carded re-test, `policy-surprise-2`,** under W105's
  mechanism with a cleaner surprise measure: the USMPD / Bauer-Swanson 30-minute-window
  surprises cached by data-wide-3 (PR #401; the lane waits for #401 on `main`). Allowed because
  this card's Limits named the measurement noise of the daily dose before any number. It counts
  toward N (a new gate under W105's mechanism); no further variants after it. Do not re-gate this
  class on daily yields.
- **WIDER:** inputs-map-1's next classes (central-bank text with a fixed dictionary, survey
  return expectations) are independent of this result.
- **DEEPER (optional, cheap):** both placebo nulls sit below zero (median -0.26 / -0.69): a
  descriptive look at whether ordinary-day 2-year moves predict long-bond returns over the next
  month (general short-horizon yield momentum). That is bond time-series momentum's class, mostly
  spent; low priority.
