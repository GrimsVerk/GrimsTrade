# pass-size-check-1 (methods; no count change, no verdict change): the five recorded PASS rows #618 left NOT CHECKED, sized on synthetic null worlds shaped by their own designs: all three simulated rows are flagged by the card's rule, each on the stale cell (breadth-1, p1-bonds-1 as a point estimate, reentry-lean-1 at 89%; reentry-lean-1's Gaussian size is also about twice nominal, at the flag line); p1-joint-null-1 and p1-railway-issuer-1 not simulated (time). Every condition simulated is one part of a rule that needed more, and stale is far more persistent at short lags than these markets' returns, so the sizes are upper bounds on the full rules, not measurements; by the CoS ruling of 2026-12-15 (docs/DECISIONS.md) a size check flags only and changes no verdict, and a flagged PASS needs a replication before anyone leans on it

Methods lane `pass-size-check-1`, 2026-12-15 (UTC), lead 4 (follow-up of gate-size-persist-1,
#618, section 5), PR #625. Simulation only; **no data file loaded** (no outcome, no dose panel,
no private file, nothing from the cache); no gate, nothing re-scored, **no verdict, count or
SUMMARY figure changed**, no download. Code `research/lib/passsizecheck1.py` (offline tests
`tests/test_passsizecheck1.py`). Every run under `research/lib/p8audit.py` with the P8 flag unset,
exit 0, no refusal; 3 worker processes, one BLAS thread each.

## Card (pushed first: `research/cards/pass-size-check-1.md`, commit 4d1d4aaf, before any number)

- **Question.** Would each pass rule, as recorded, pass by chance more often than its nominal
  level if the outcome has a slow (or short-memory) part? The worlds hold no effect: the outcome
  is pure noise; size = the share of worlds in which the recorded pass condition holds.
- **Cells** (as #614 / #618, common share 0.40): Gaussian (control: the row's own Gaussian
  size), t(4), **slow20 (STRESS: a fifth of the variance in an AR(1) with annual autocorrelation
  0.5; lag-1 autocorrelation about 0.19 monthly, 0.20 weekly)**, stale (60% of the variance in an
  AR(1) with monthly autocorrelation 0.5; lag-1 autocorrelation 0.30 at a monthly step, **0.51
  at a weekly step**).
- **Flagged** (fixed on the card): size above **2 x nominal** in a **non-stress** cell (Gaussian,
  t(4) or stale). slow20 alone above 2 x nominal or 2 x the row's own Gaussian size = **stress
  note**, not a flag. Every cell is also given as a ratio to the row's own Gaussian size; a row
  above 2 x nominal under Gaussian noise is a short-sample or test-construction effect, not a slow
  part. A flag is a finding for the CoS: **no pass is re-judged here.**

## Result

Size in %, binomial Monte Carlo SE in brackets. Table from `passsizecheck1.py report`.

| row | condition | nominal | Gaussian | t(4) | stale | slow20 (stress) | x own Gaussian: t(4) / stale / slow20 | flagged (non-stress > 2 x nominal) |
|---|---|---:|---:|---:|---:|---:|---|---|
| breadth t3 | signal acf 0.9 | 0.135 | 0.14 (0.03) | 0.16 (0.03) | 7.77 (0.18) | 6.08 (0.16) | 1.1 / 56.3 / 44.0 | yes |
| breadth t2 | signal acf 0.9 | 2.275 | 2.17 (0.10) | 2.30 (0.10) | 15.02 (0.25) | 13.37 (0.23) | 1.1 / 6.9 / 6.2 | yes |
| breadth t3 | signal acf 0.98 | 0.135 | 0.13 (0.03) | 0.12 (0.02) | 10.67 (0.21) | 15.83 (0.25) | 0.9 / 80.0 / 118.7 | yes |
| breadth t2 | signal acf 0.98 | 2.275 | 2.21 (0.10) | 2.06 (0.10) | 17.04 (0.26) | 20.97 (0.28) | 0.9 / 7.7 / 9.5 | yes |
| reentry |  | 5.000 | 10.62 (0.67) | 9.90 (0.65) | 89.43 (0.67) | 0.00 (0.02) | 0.9 / 8.4 / 0.0 | yes |
| p1bonds |  | 5.000 | 7.78 (2.82) | 5.56 (2.41) | 14.44 (3.71) | 100.00 (0.56, SE floor 0.25/n) | 0.7 / 1.9 / 12.9 | yes |

- **breadth-1** (IC condition: mean rank IC t >= 3.0 and the same sign in both halves; 89 coins,
  345 weekly dates; 21,000 worlds per cell and signal bracket). Gaussian and t(4) hold the
  nominal size (0.14% and 0.16% at acf 0.90 against 0.135%). **Flagged by the card's rule, on
  stale**: 7.8% (acf 0.90) and 10.7% (acf 0.98), 56-80 x the own Gaussian size. slow20 (stress):
  6.1% and 15.8%. The plain IC t assumes independent dates; with a persistent signal and outcome
  noise that keeps any memory across weeks, the dates' ICs are autocorrelated and t >= 3 is far
  oversized. **Reading:** the stale cell at a weekly step means a weekly-return lag-1
  autocorrelation of 0.51, far above what the record found for this panel (0.2% zero-return days,
  "not stale prices"); a slow20-size slow part is the more plausible threat for coin returns. The
  pass also needed condition 2 (`TOP-TS` against `TS`, 20-day block bootstrap, p < 0.10),
  condition 3 (`TOP-TS` ahead in a majority of eras), condition 4 (`TOP` beats `EW`), condition 5
  (drawdown no more than 5 points worse) and a random-score placebo run through the same test;
  none is simulated here, so the IC
  condition's size bounds the pass rule's size from above, it does not measure it. breadth-1's
  result already did not survive dsr-1's project-wide correction (INDEX).
- **reentry-lean-1** (test A: D / SE >= 1.645, SE from the joint circular 12-month block
  bootstrap; 25 monthly series on the recorded spans; 2,100 worlds per cell). **Gaussian size
  about twice nominal, at the flag line:** 10.6% (SE 0.7) here (t(4) 9.9%); the review of #625
  reran the same test with the record's own code (`reentrylean1` `run_stats`, its calendar and
  blocks) at 9.1% (SE 1.0), 10.5% (SE 1.5, 2,000 bootstrap draws) and 8.3%, and this lane's code
  on a fresh seed at 7.7%; pooled with the record's code about 9.6% (SE 0.85), at or just under
  2 x nominal. By #618's attribution that part is the test's construction, not a slow part: the
  bootstrap SE is about right (z sd about 1.0 in the review's runs), and the null D is centred
  above zero (z mean about +0.3). **The flag rests on stale: 89.4%** (review, record's code:
  86.0%; 8.4 x its Gaussian size) (8.4 x its Gaussian size): short-memory momentum makes the months after a
  re-entry pay more by construction, and test A has no null for that; stale's monthly lag-1
  autocorrelation of 0.30 is far above real bond, currency or index returns, so this is an upper
  reach, not an estimate. In **slow20 0.0%** (stress note: the slow part works against the rule:
  at a re-entry the slow component has just turned up from a long low, so the phase pays less
  than later invested months). The record already reads the pass as "descriptive, not separated
  from a plain rebound", and its explicit lean book (test B) was not simulated.
- **p1-bonds-1** (timing condition "beyond autocorrelation": the larger of the per-segment AR(1)
  and 3-month stationary-bootstrap null p < 0.05 and rule S above fixed S; the record's own code
  `insure1709` / `p1bonds1` on 54 synthetic segments, 10,795 scored months 1870-1926, d 20%).
  90 worlds per cell, 100 null worlds per null, about 42 falls a world. Gaussian 7.8% (SE 2.8;
  consistent with 5%), t(4) 5.6%. **Flagged by the card's rule, on stale: 14.4% (SE 3.7; 1.9 x
  its own Gaussian size, 2.9 x nominal)**; with 90 worlds the stale point estimate is within 1.2
  SE of the 10% line, so the flag is a point-estimate flag, as the card fixed. **slow20 (stress):
  100% of 90 worlds** (12.9 x its Gaussian size): a slow part of this size makes a 12-month trend
  rule time 20% falls by construction, and the AR(1) and 3-month-block nulls do not carry a
  year-long memory, so they cannot tell it from skill (the record itself says long blocks would
  absorb the 12-month trend). Whether the 1870-1926 sovereign bond returns carry such a slow part
  is the open question this does not answer.
- **p1-joint-null-1**: **not simulated (time).** Its joint nulls (JAR1, JBB) keep the same short
  memory as p1-bonds-1's (AR(1), mean block 3 months), so p1-bonds-1's row is the nearest proxy;
  a run needs `p1jointnull1`'s panel structures on synthetic segments.
- **p1-railway-issuer-1**: **not simulated (time).** 311 segments, 46,400 issuer-months: about
  six times p1-bonds-1's cost per world; same nulls (plus the joint ones), so the same proxy.

## Departures from the card (all before the runs that produced the table)

- p1-bonds-1: the card's "ladder and threshold rule" was dropped for d = 20% fixed (the record's
  primary): on synthetic worlds with falls spread evenly over the calendar, single linkage chains
  the falls and the ladder fell to its last rung (5%) in a timing try. The monthly sd was set to
  0.025 (card: 0.04) so a world has about 42 falls at 20%, near the record's 41; chosen from fall
  counts only, before any size was computed. 90 outer worlds per cell and 100 null worlds per
  null (card: 200 and 200), 50 rotations per gap: time.
- Worlds: 21,000 per cell and bracket for breadth-1 and 2,100 per cell for reentry-lean-1 (card:
  20,000 and 2,000), to split evenly over 3 workers.
- breadth-1: the common part is one series per batch of worlds; it is equal across a date's
  coins and so leaves every rank, and the IC, unchanged.
- Every condition simulated is one part of a pass rule that needed more conditions, so each size
  here bounds the full rule's size from above; none measures it.

## What this does not say

- It does not say any of these passes is false: the worlds are synthetic, the stale and slow20
  cells are much more persistent than the real returns of these markets are known to be at short
  lags, and every pass needed further conditions. It says the plain or short-memory parts of
  these rules do not by themselves hold their size if the outcome carries memory of this kind.
- No verdict, count or SUMMARY figure changes. CoS ruling of 2026-12-15 (docs/DECISIONS.md):
  gate-size-persist-1 and its follow-ups flag only and change no verdict; a flagged PASS needs a
  replication before anyone leans on it. That applies to the three flags here (breadth-1,
  reentry-lean-1, p1-bonds-1); a replication could use an outcome-memory check or a long-block or
  AR-of-the-right-order null.

## Follow-ups

- DEEPER: p1-joint-null-1 and p1-railway-issuer-1 on their own designs (the code here takes a
  segment count and span; the joint nulls need `p1jointnull1`'s panel); reentry-lean-1 test B
  (the lean book against its own-vol twin); breadth-1 on its real dose grid (the coin panel's
  turnover signal, design only) instead of the AR(1) bracket, with condition 2 joined.
- reentry-lean-1 test A: its null D is centred above zero under Gaussian noise (z mean about
  +0.3, review of #625); why is not tested here. Worth a card (a null that reruns the rule on
  synthetic paths, for instance) if test A's reading is used again.
