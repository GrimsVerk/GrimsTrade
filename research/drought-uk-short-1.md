# drought-uk-short-1 (card and step 1; GO): design B1 for W32's re-test holds R1's power guard on the untouched leg 1767-1961, lowest 80.3% at pooled IR 0.30 over four cells, both readings and four seeds; no outcome read, step 2 not run

Lane `drought-uk-short-1` (lead 4), 2026-12-15 (UTC). Branch `drought-uk-short-1` from `main`
81114e7f, PR #616. Card [`cards/drought-uk-short-1.md`](cards/drought-uk-short-1.md), pushed
dd1ef194 (20:48:11 UTC) before any number. **Card and step 1 only: no consol return, no short
rate and no statistic involving the outcome was read or computed; the Bank of England workbook
was not opened (its file bytes were hashed for the card, nothing parsed).** No gate ran; no gate
id was reserved. Counts unchanged (150 mechanisms, 30 tested, 132 gates, ten kill-only passes;
bar 0.10 / 150 = 0.000667, z 3.209). Code `research/lib/droughtukshort1.py` (run under
`p8audit.py`; reuses `longdatashorthold1` and `shortrateuklong1.guard_power` unchanged); tests
`tests/test_droughtukshort1.py` (3, offline, synthetic); numbers
[`results/drought-uk-short-1-step1.md`](results/drought-uk-short-1-step1.md) / `.json`. 3 worker
processes, under 2 minutes of wall time. No new host, no download.

## In plain words

- **What this is.** The lead chose, before any outcome, one design for W32's re-test
  (`drought-inflation`, wet sign as #604's card): **B1**, one month's England and Wales rainfall
  (standardised by calendar month), held one month after a one-month skip, against the consol's
  monthly excess return over bills, on the untouched years 1767-1961 (194.7 years, 2,336 months).
  B2 and B3 are never carded; only this design may go to step 2.
- **The card fixes everything step 2 needs**: the dose and position rule, #604's outcome and its
  volatility scaling unchanged, the leg and skip, the Newey-West 12-lag t with predicted slope
  negative, the critical value (the largest of z on the day, the own simulated value 3.311 from
  this step, and a real-null block bootstrap at gate time), three verdict phrases, the N count
  (+1 gate whatever it finds) and the two data files with their sha256.
- **Step 1 passes.** R1's guard: power at a pooled per-year IR of 0.30, on this design's own dose,
  synthetic outcomes, four noise cells, both readings (mean t and the direct annualised Sharpe),
  four seeds. The lowest per seed: **1313: 80.7%, 9071: 81.7%, 5557: 80.3%, 2468: 80.7%**. Every
  seed is above 0.70, and far above twice the earlier best (W32 0.6%, R32 0.5%: 1.2%). **GO**:
  step 2 may run, after a fresh review of the card, in a later lane with a gate id from the lead.
- Seeds 1313 and 9071 reproduce #612's B1 figures exactly; 5557 matches its review's 80.3%; 2468
  is new. The two readings' plant ratios stay within 0.975-1.017 in every cell and seed: the
  one-month hold keeps the implied position's monthly returns close to independent even with
  slow noise, unlike #604's quarterly-held six-month dose (38.5%).
- **`r1-persistence-map-1`'s seed-stable probe was not available**: its PR (#614) was open, not on
  `main`, when step 1 ran. B1's margin over 0.70 (10.3 points at the lowest) is about seven times
  the seed spread seen here (1.4 points), so the probe is unlikely to change the call; the next
  lead may re-run with it if it has merged by then.
- **A GO is a power reading, not a prediction.** The card's own prior for an effect of this size
  is under 10%; one month's rain mixes harmless and harmful months, and English prices were less
  harvest-sensitive after about 1800. Step 2 most likely fails.

## Step 1 (dose-only power; synthetic outcomes)

Position P(t) = D1(t-2) on outcome months 1767-05 .. 1961-12: 2,336 rows, 194.7 years; acf1
0.046, acf2 -0.012, acf3 0.009, acf12 -0.014. Cells: Gaussian, t(4), slow20 (w_slow 0.2, phi
0.5), stale (AR(1) 0.5 on outcome rows before 1825-04; a stress cell here). 100,000 null draws
and 2,000 power draws per cell and seed. Power in %.

| Seed | Lowest at IR 0.30 (cell, reading) | Range over the 8 readings at IR 0.30 | Own null crit range | At least 0.70 |
|---:|---|---|---|---|
| 1313 | **80.7** (slow20, direct-Sharpe) | 80.7-85.5 | 3.198-3.262 | yes |
| 9071 | **81.7** (t(4), mean-t) | 81.7-85.3 | 3.243-3.262 | yes |
| 5557 | **80.3** (t(4), mean-t) | 80.3-84.4 | 3.255-3.311 | yes |
| 2468 | **80.7** (Gaussian, mean-t) | 80.7-83.2 | 3.228-3.265 | yes |

- **Guard figure (lowest over seeds): 80.3%** (seed 5557, t(4), mean-t). Every seed at least
  0.70: yes. Twice the earlier best: 1.2%. Shown, never deciding: twice #604's step-1 figure
  (no gate ran there) = 77.0%, also cleared.
- Analytic figure at the own critical value: 80.9-83.8%. IR 0.15: 11.5-15.8%; IR 0.50: 100.0%.
- **Own simulated null critical value for step 2: 3.311** (the largest over the 16 cells and seeds,
  `crit_own_max` in the JSON). It sits above z 3.209; the spread 3.198-3.311 is sampling noise of a
  tail quantile at p 0.000667 from 100,000 draws (about 67 draws past it).
- **Verdict: GO.** No outcome read.

Full table: [`results/drought-uk-short-1-step1.md`](results/drought-uk-short-1-step1.md).

## What step 2 must do (from the card; nothing new here)

1. Check both sha256 values on the card; a mismatch stops step 2.
2. Use the bar on `main` on the day; get a gate id from the lead.
3. Build #604's outcome unchanged, the position P(t) = D1(t-2), OLS with Newey-West 12 lags,
   one-sided b < 0; critical value = the largest of z on the day, 3.311 and the real-null
   (100,000 stationary block-bootstrap resamples, mean block 12) value.
4. One of the card's three verdict phrases; +1 gate in N whatever it finds; a pass is kill-only.

## Limits

- The seed-stable probe was not used (not on `main`); the engine's 500-draw ratio probe was.
- The coverage mask assumes the outcome exists in every month 1767-1961 (#585's splice table, as
  #604 and #612); synthetic outcomes are unit-scale, so the as-known volatility scaling is not
  modelled.
- The slow20 and stale cells are stress cells; how slow the real noise is was not measured (that
  would read the outcome).
- Whether a one-month dose and hold is still W32's mechanism is settled by the lead's decision
  (one design for W32: B1); the sign rests on #604's F1 reading.

## Follow-ups

- NEXT (lead): step 2 after a fresh review of the card (`cards/drought-uk-short-1.md`); a gate id
  from the lead; the bar on `main` on that day.
- Optional before step 2: re-run step 1 with `r1-persistence-map-1`'s seed-stable probe once #614
  merges (shown beside these figures; the lower counts).
