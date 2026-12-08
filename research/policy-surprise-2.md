# policy-surprise-2: W109 `policy-surprise-drift-hf` (W105 re-tested on a 30-minute FOMC surprise)

Card: [`cards/policy-surprise-2.md`](cards/policy-surprise-2.md) (pushed in 37a73b48 at 01:08 UTC
before any number). Code: `research/lib/polsurp2.py` (reuses `research/lib/polsurp1.py`
unchanged), tests `tests/test_polsurp2.py`. Results file (written by the real run):
[`results/policy-surprise-2.md`](results/policy-surprise-2.md). Lane `policy-surprise-2`, desktop
lead 2026-12-08: the one carded DEEPER re-test of W105 (`policy-surprise-1`, PR #410).

## In plain words

- **Question.** W105 asked whether long bonds keep falling for four weeks after a Fed meeting
  that surprised hawkishly, and found nothing, but its surprise (the day's 2-year yield change)
  was noisy. Does a clean surprise, measured in the 30 minutes around the statement, find the
  drift?
- **Answer: no.** Over the same 253 scheduled meetings 1994-2025 the slope has the predicted
  sign but is small against its noise (t -0.71). Both placebo families put it in the middle
  (ranks 14 and 12 of 41). **W109 fails.** As the lead's brief fixed in advance, this closes
  the class (market-implied policy surprises predicting later bond returns) for daily outcomes.
- **Why "closed" does not mean "proven zero".** The surprise does move the 20-year bond on the
  day itself, but only modestly (t -2.37). A drift as large as that whole day-0 move would show
  as t of about -0.5 here: the test cannot see a drift even as large as the day-0 move itself.
  Policy surprises are too small and too rare relative to a month of bond noise.
- **Nothing beside the gate is a lead.** The other series (Bauer-Swanson) -0.90; 10-year -0.72,
  TLT -1.37, 2008-2025 -1.55, without the five largest surprises -1.91: all on the predicted side,
  none past abs(t) 2, all post hoc (step 6).

## Result

| Gate W109 | b (% per pp of one-year yield) | HC1 t | Rank S (shifted, carried dose) | Rank R (same-weekday, carried dose) | Verdict |
|---|---:|---:|---:|---:|---|
| 20-year par bond excess return, days +2 .. +20, 253 events, USMPD 30-minute statement surprise | -6.29 (-0.19 % per one-SD surprise of 0.030 pp) | **-0.71** (predicted < 0) | 14 of 41 | 12 of 41 | **FAIL** (t, both ranks) |

- **Null widths.** Family S: SD 0.97, share abs(t) >= 2 2%, 5/50/95% -1.40 / -0.33 / +1.42, min
  -2.06, max +1.70. Family R: SD 0.85, share 0%, 5/50/95% -1.56 / -0.17 / +1.40, min -1.74, max
  +1.68. Permutation null (cell 9, descriptive): rank 10 of 41, median +0.09, SD 0.88.
- **Family S by shift** (results file): k +19 .. +49 mostly positive (+0.14 .. +1.70), k +53 ..
  +97 mostly negative (down to -2.06 at +85): a slow wave across shifts (neighbouring calendars
  share most windows), described only.
- **Regime line (#272):** no flag (dose post-2008 shift +0.14 SD, outcome -0.06 SD).

**Shown cells (not gating; HC1 t; none changes the verdict):**

| # | Cell | b (% per pp) | t | n |
|---|---|---:|---:|---:|
| 1 | dose: Bauer-Swanson MPS (pp of ED4), events to 2023-12-13 | -4.57 | -0.90 | 239 |
| 2 | outcome: 2-year par bond excess return | -0.02 | -0.02 | 253 |
| 3 | outcome: 10-year par bond excess return | -4.45 | -0.72 | 253 |
| 4 | outcome: TLT excess return (cached Yahoo), events from 2002-08-13 | -15.43 | -1.37 | 185 |
| 5 | events 1994-2007 | +5.65 | +0.51 | 112 |
| 5 | events 2008-2025 | -23.93 | -1.55 | 141 |
| 5 | events 2019-2025 | -20.90 | -0.88 | 53 |
| 6 | without the 5 largest abs(dose) | -17.14 | -1.91 | 248 |
| 7 | window +2 .. +10 | -3.00 | -0.52 | 253 |
| 8 | day-0 reaction: 20-year bond excess return on day 0 | -4.41 | -2.37 | 253 |
| 9 | permutation null rank of the gate t | | rank 10 of 41 | 253 |

- Unlike W105 (t +0.00, the 2-year cell +0.62), every long-maturity cell here is on the
  predicted side. That is what a cleaner dose would do to a small real effect, but the cells
  share the dose and their outcomes are highly correlated, so they are close to one draw; the
  gate and both placebo ranks say it is not distinguishable from noise. Cell 6 (-1.91) drops the
  five largest surprises (four in 1995-2007, where cell 5 is +0.51, and 2008-12-16): largely the
  era split seen again, post hoc. Not a lead (step 6); the brief closes the class, so no
  follow-up gate.
- The 2-year cell (2), the surprise's own maturity, is flat (-0.02).

## Dry run (printed and pushed before the real run; no b, no t of any outcome)

`GRIMSTRADE_DATA=<cache> uv run python -I research/lib/polsurp2.py dry`, 2026-12-08 01:10 UTC:

```
W105 events 253; matched 253 1994-02-04 .. 2025-09-17
unmatched W105 dates: none
PCA rows (statements <= 2025-11-09, all of MP1, MP2, ED2, ED3, ED4 finite) 272; PC1 share of variance 0.79; scale regression rows 270; scale sign -
dose SD 0.0296 pp, acf1 across events -0.085
events with abs(dose) >= 0.10 pp: 3
corr(rebuilt, published mps.csv STMT) +1.000 over 253 events
corr(rebuilt, W105 day-0 2-year change) +0.561 over 253 events
corr(rebuilt, Bauer-Swanson MPS) +0.976 over 239 events
finite outcome 253; outcome SD 3.25 %
family S events per calendar: min 131 max 252
family R events per draw: min 253 max 253; shortfall 0
W109 regime check: dose post-2008 shift +0.14 SD, outcome -0.06 SD, r_break -0.002; favours b < 0, predicted b < 0: no flag.
```

- All 253 W105 events have a scheduled USMPD statement surprise: the gate sample is W105's.
- The train-only rebuild is the published series up to scale (correlation +1.000 to three
  decimals over the events): the post-cut rows in SF Fed's own estimate change nothing that
  matters. "Scale sign -" is the sign of the scale coefficient on SVD's arbitrary PC1 sign; the
  resulting surprise rises with the one-year yield (positive = hawkish), as carded.
- Correlation with W105's daily 2-year change +0.56 (guess 0.4-0.6): about two-thirds of the daily
  change's variance is unrelated to the 30-minute surprise (r^2 0.31).
- Bauer-Swanson MPS: 239 of the events (to 2023-12-13), correlation +0.98 with the primary.
- Dose acf1 -0.09 (below 0.8): no surrogate family, no end gap (card).
- Family S keeps 131-252 events per calendar (W105's "within 2 sessions of a true FOMC day0"
  rule drops shifts landing next to later meetings); family R needed no borrowing.

## Limits

- **Power is low, and now measured.** The SE of b is about 8.9 % per pp (b / t), or 0.26 % per
  one-SD surprise over the window. The day-0 reaction of the same bond is -4.41 % per pp, 0.13 %
  per one-SD surprise (cell 8). So a drift as large as the whole day-0 move would give t about
  -0.5, and the 95% interval of b (about -24 .. +11 % per pp) still holds drifts of more than
  five times the day-0 move. The cleaner dose removed W105's noise in x (r with the daily change
  +0.56), but most meetings carry tiny surprises (SD 0.030 pp; 3 of 253 at 0.10 pp or more),
  and the outcome's noise over 19 sessions (SD 3.25%) dominates. A fail here says the drift is
  not usable on daily data at this sample size, not that it is zero.
- **Placebo design changed from W105 (carded).** A 30-minute FOMC surprise exists only on FOMC
  days, so each placebo event carries its true event's surprise; family S uses k = +19 .. +97
  (W105's +-3 .. +-41 would put the event's own day-0 reaction into negative-shift windows or
  reuse the true window at small positive shifts), family R excludes draws whose window touches
  the event's own days 0 .. +20. Positive-only shifts share any drift lasting beyond day +20;
  the S null's median (-0.33) is near zero, so this did not decide the verdict.
- **The rebuilt surprise is the published one up to scale** (correlation +1.000 over the events),
  built on rows to 2025-11-09 only. Its scale uses the Treasury par 1-year yield, not GSW's
  (not cached): b's units differ slightly from SF Fed's; t and ranks do not depend on scale.
- **Look-ahead.** None found: the surprise is known 20 minutes after the statement; the window
  starts at the day +1 close. No surprise row after 2025-11-09 and no Treasury row after
  2025-11-07 is used.
- **Licensed data.** SF Fed (USMPD, Bauer-Swanson): statistics only; no surprise value was
  printed or committed. Cite Acosta, Ajello, Bauer, Loria and Miranda-Agrippino (FRBSF WP
  2025-30) and Bauer and Swanson (NBER Macroeconomics Annual 2023).
- **Model return.** The 20-year par bond return is W105's model return (daily correlation 0.95
  with TLT); cell 4 on TLT agrees in sign (-1.37).
- **Scheduled meetings only**, W105's event list; unscheduled moves are not in the gate.
- **Literature facts from memory** (Brooks, Katz and Lustig 2018; the predictability of the
  surprise from prior news, Bauer and Swanson 2023, used only to justify positive-only shifts).

## Counting (lead's call)

- **Lead's call (Desktop lead 2026-12-07, after review, reversible by the owner):** W109 counted
  under W105's mechanism (policy-news drift; +0 mechanisms, +1 gate); W105 counted new (as
  #410's call). On `main` after R99 (137 mechanisms, 29 tested by a strategy, 103 gates, bar
  0.10 / 137 = 0.00073): with W105 (+1 mechanism, +1 gate) and W109 (+1 gate), **138
  mechanisms, 29 tested by a strategy, none passed; 105 gates, six kill-only passes, all six
  killed by their replications; bar 0.10 / 138 = 0.00072.** W106-W108 (#411-#413) had not
  merged at review and are not included. The class is closed for daily outcomes (as carded).
  The carried-dose placebo change (family S k = +19 .. +97 odd, family R own-window exclusion)
  is accepted: carded in 37a73b48 before any number. The card's proposal follows.
- **W109 under W105's mechanism (policy-news drift):** +0 mechanisms, +1 gate. Counted from
  `gate-null.md` on `main` at 01:20 UTC (after R99, #405): 137 mechanisms, 103 gates, six
  kill-only passes (all six killed by their replications), bar 0.10 / 137 = 0.00073. With W105
  as proposed (new, #410 pending) and W109 under it: **138 mechanisms, 105 gates; bar 0.10 / 138
  = 0.00072.** If the lead counts W105 under ann-1's mechanism: 137 / 105 / 0.00073. W106-W108
  (other lanes, pending) not included.
- Nothing changes in the book. Downloads 0 bytes; no request to any host.
- **Do not redo:** this class for daily outcomes (lead's brief): no other surprise series (ME, PC,
  MP1 alone, MPS_ORTH, Bauer-Swanson as gate), windows, maturities, event lists or placebo steps
  on these events.

## Follow-ups

- None in this class on daily outcomes (closed).
- WIDER (only if ever wanted, low priority): intraday outcomes (a drift measured in hours after
  the statement) would need intraday bond data, which the project does not have free; not
  recommended.
- The ECB EA-MPD (cached by data-wide-3) would have been W105/W109's replication sample; with no
  pass, it is not needed for this class.
