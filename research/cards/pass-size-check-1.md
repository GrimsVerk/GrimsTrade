# Card: pass-size-check-1 (size of five recorded PASS rules under null noise with a slow part)

Methods lane `pass-size-check-1`, 2026-12-15 (UTC), lead 4 (follow-up of gate-size-persist-1,
#618, section 5). Branch from `main` c71100ee. Simulation only, on synthetic worlds shaped by each
pass's own recorded design (counts, spans, step, rule, blocks, nulls, thresholds); **no data file
loaded at all** (no outcome, no dose panel, no private file, nothing from the cache); no gate, no
verdict, nothing re-scored, **no count change, no SUMMARY figure changed**, no download. This card
is committed and pushed **before any number of this lane is computed**.

## Question

#618 left five recorded PASS rows NOT CHECKED because each rests partly on a plain value or a
short-memory null. For each: would the pass rule as recorded pass by chance more often than its
nominal level if the outcome has a slow part? The worlds hold no effect: the outcome is pure noise
in one of four cells; size = the share of worlds in which the recorded pass condition holds.

## Noise cells (as #614 and #618)

Common share 0.40 across the series of one calendar step, the rest idiosyncratic; unit variance.

- **Gaussian** (control, the row's own Gaussian size): independent normal noise.
- **t(4)**: as Gaussian, t(4) innovations scaled to unit variance.
- **slow20 (STRESS cell, reported apart)**: a fifth of the variance in an AR(1) with annual
  autocorrelation 0.5 (per step 0.5^(1/ppy)), the rest white.
- **stale**: 60% of the variance in an AR(1) with monthly autocorrelation 0.5 (per step
  0.5^(12/ppy)), the rest white.

## Rows and the condition simulated (each pass's own design, from its record and card)

1. **breadth-1** (weekly wide coin book, `turnover`). Condition 1 of its card: mean rank IC
   t >= 3.0 (mean / sd x sqrt(dates)) and the same sign in both halves. Design: 89 coins a date,
   345 weekly dates (2019-03 to 2025-11, train), one-week holding, no overlap. The dose grid
   (the coins' turnover signal) is NOT loaded in this lane (time); its persistence is bracketed by
   a per-coin AR(1) signal with weekly acf 0.90 and 0.98 (a 30-day mean of a log ratio is highly
   persistent week to week). Condition 2 (20-day block-bootstrap Sharpe, p < 0.10) is not
   simulated; the pass needed both, so the IC condition's size bounds the pass rule's size from
   above. 20,000 worlds per cell and bracket. Nominal one-sided 0.135%; t >= 2 shown beside it.
2. **reentry-lean-1** (test A, the descriptive replication that carried the PASS). J25: 25
   monthly series on their recorded spans (4 pre-1927 stock markets 1868-1927, 21 bonds and
   currencies 1956-2025; the 11 daily-step series are simulated monthly, a simplification).
   Outcome = drift (annual Sharpe 0.3, fixed here) plus noise; the `tsmom12` long/flat sleeve
   (sign of the trailing 12-month return, one-month lag, cost 2 bps a side); re-entry = invested
   month after >= 1 flat month; phase = that month and the next 5; a_i = Sharpe_phase -
   Sharpe_other (annualised, invested months only), series with >= 2 re-entries; D = mean a_i;
   SE = joint circular bootstrap of 12-month calendar blocks (200 draws, the record used 2,000).
   Pass: D / SE >= 1.645 (nominal 5%). 2,000 worlds per cell.
3. **p1-bonds-1** (timing condition, the claim "beyond autocorrelation"). 54 segments, 10,795
   scored months in 1870-1926 (about 200 each, starts spread over the calendar), 12 warm-up
   months, monthly log returns mean 0, sd 0.04 (fixed here). The record's own code on each world
   (`insure1709.build_seg`, `pairs_of`, `timing`; `p1bonds1` ladder, threshold rule, `null_gaps`
   with per-segment AR(1) and stationary bootstrap, mean block 3 months). Pass: the larger of the
   two null p-values < 0.05 and rule S above fixed-exposure S (the record's "Holds, timing beyond
   autocorrelation" branch; the insurance condition is not required, so this bounds the full
   verdict from above). 200 null worlds per null (the record used 1,000), 200 outer worlds per cell.
4. **p1-joint-null-1**: the same design with the joint nulls (JAR1 / JBB, `p1jointnull1`) if
   that code runs on synthetic segments without a data file; otherwise "not simulated (time)".
5. **p1-railway-issuer-1**: 311 segments, 46,400 issuer-months, same timing condition, if time
   allows; otherwise "not simulated (time)".

Custody: no row needs a P8, P0 or P2 file, because no file is loaded. Cache-touching code (none
expected) runs under `research/lib/p8audit.py` with the P8 flag unset.

## What counts as flagged (fixed now)

- **Flagged**: the pass rule's size above **2 x nominal** in a **non-stress** cell (Gaussian,
  t(4) or stale), point estimate, Monte Carlo SE shown.
- **Stress note** (not a flag): slow20 above 2 x nominal, or above 2 x the row's own Gaussian
  size, with the non-stress cells under 2 x nominal.
- **Attribution** as #618: every cell is also given as a ratio to the row's own Gaussian size;
  a row already above 2 x nominal under Gaussian noise is a short-sample effect, not a slow part.
- A flag or note is a finding for the CoS: **no pass is re-judged here** and no verdict changes.

## Output

`research/pass-size-check-1.md` (this card's rule at the top), code `research/lib/passsizecheck1.py`
with offline tests, one tries.md methods-note row (eleven cells), a next-steps line under
"## Lead 4 2026-12-15". Not SUMMARY.
