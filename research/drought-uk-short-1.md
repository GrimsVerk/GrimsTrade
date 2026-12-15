# drought-uk-short-1 (card, step 1 GO, step 2 gate W132: FAIL): design B1 for W32's re-test held R1's power guard on the untouched leg 1767-1961 (lowest 80.0% at pooled IR 0.30, binding 50,000-draw probe), and the gate fails: t -0.353 against c 3.311 on 2,336 rows, "Fail: W32 stays dead"; +1 gate in N (133)

Lane `drought-uk-short-1` (lead 4), 2026-12-15 (UTC). Branch `drought-uk-short-1` from `main`
81114e7f, PR #616. Card [`cards/drought-uk-short-1.md`](cards/drought-uk-short-1.md), pushed
dd1ef194 (committed 20:48:11, pushed 20:48:12 UTC) before any number;
**amendment A** pushed 750c5f6f (21:10 UTC), after the review of #616 and before the probe re-run. **Card and step 1 only: no consol return, no short
rate and no statistic involving the outcome was read or computed; the Bank of England workbook
was not opened (its file bytes were hashed for the card, nothing parsed).** No gate ran; no gate
id was reserved. Counts unchanged (150 mechanisms, 30 tested, 132 gates, ten kill-only passes;
bar 0.10 / 150 = 0.000667, z 3.209). Code `research/lib/droughtukshort1.py` (run under
`p8audit.py`; reuses `longdatashorthold1` and `shortrateuklong1.guard_power` unchanged); tests
`tests/test_droughtukshort1.py` (4, offline, synthetic); numbers
[`results/drought-uk-short-1-step1.md`](results/drought-uk-short-1-step1.md) / `.json` (500-draw probe) and
`-step1-probe.json` (50,000-draw probe, binding). 3 worker processes, about 2 and 4 minutes of
wall time. No new host, no download.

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
- **The seed-stable probe is binding (amendment A (c)).** The first run (20:48-20:50 UTC) used the
  engine's 500-draw ratio probe, because `r1-persistence-map-1` (#614) merged only at 20:58 UTC.
  After amendment A was pushed, step 1 was re-run on all four seeds with the 50,000-draw probe:
  lowest per seed **1313: 81.6%, 9071: 81.7%, 5557: 80.0%, 2468: 80.8%**; **binding guard figure
  80.0%** (seed 5557, t(4), mean-t), the same as the review's own probe run on seeds 1313 and
  5557. Both runs pass on every seed: **GO stands.** The probe does not move the null critical
  values, so 3.311 stays.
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
- 500-draw run verdict: GO. No outcome read.

**Binding run (amendment A (c)): 50,000-draw probe seeded by the run seed, everything else
equal.**

| Seed | Lowest at IR 0.30 (cell, reading) | Range over the 8 readings at IR 0.30 | Plant ratios t / s | At least 0.70 |
|---:|---|---|---|---|
| 1313 | **81.6** (stale, mean-t) | 81.6-85.5 | 1.001-1.013 / 0.990-0.997 | yes |
| 9071 | **81.7** (stale, mean-t) | 81.7-84.2 | 0.996-1.005 / 0.991-0.996 | yes |
| 5557 | **80.0** (t(4), mean-t) | 80.0-82.5 | 0.999-1.010 / 0.993-0.996 | yes |
| 2468 | **80.8** (Gaussian, mean-t) | 80.8-84.5 | 0.996-1.006 / 0.991-0.997 | yes |

- **Binding guard figure: 80.0%**; every seed at least 0.70 in both runs; twice the earlier best
  1.2%. Own critical value unchanged, **3.311**. **Verdict: GO.** No outcome read.

Full table: [`results/drought-uk-short-1-step1.md`](results/drought-uk-short-1-step1.md).

## What step 2 must do (from the card and amendment A; nothing new here)

1. Check both sha256 values; read only the two files amendment A (f) names (the CSV mirror is not
   read). A hash mismatch or any stop before the outcome enters a statistic is an abort: no gate
   booked, recorded as an abort (A (g)).
2. Count the kept rows first: under 2,300 (more than 36 of 2,336 months lost) is an abort (A (h)).
3. Use the bar on `main` on the day; get a gate id from the lead.
4. Build #604's outcome unchanged, 1914-08 .. 1914-12 kept (A (a)); no interpolation drop, no
   stale-suspect flag (A (e)); position P(t) = D1(t-2); t = `powercalib1.dk_bt`, 12 lags, no
   small-sample factor (A (d)); one-sided b < 0.
5. Critical value = the largest of z on the day, 3.311 and the real-null value from
   `aqrcentury1.stationary_indices` (circular, mean block 12, leg rows only, ten chunks of 10,000,
   seeds 20261215 + k, same dk_bt t in each resample) (A (b)).
6. One of the card's three verdict phrases; +1 gate in N whatever it finds; a pass is kill-only.

## Limits

- The 500-draw run preceded #614's merge; the binding run uses its 50,000-draw probe (A (c)).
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
- Done (amendment A (c), binding): step 1 re-run with `r1-persistence-map-1`'s 50,000-draw probe on
  all four seeds, lowest 80.0%.
- A step-1 stop books no gate (DECISIONS 2026-12-15); moot here (GO).

## Step 2 (gate W132; lane `drought-uk-short-1-step2`, PR #620)

- **Gate id W132, assigned by the lead 2026-12-15 about 21:23 UTC, before any outcome read.** A fresh
  W number (W130 and W131 were reserved for #585 / #586 and released unused; not reused).
  Mechanism: `drought-inflation` (W32's), re-test; counted under W32's mechanism, +1 gate in N
  whatever it finds.
- Bar on `main` on the day (2252de69, recounted with `ledgerconsistency1`): 150 mechanisms,
  0.10 / 150 = 0.000667, z 3.209.
- Code `research/lib/droughtukshort1step2.py` (tests `tests/test_droughtukshort1step2.py`, offline,
  synthetic) pushed before the outcome run. It follows the card and amendment A step by step: the
  step-1 guard and own critical value re-read from the step-1 JSONs, both sha256 values, only the
  pinned sheets and columns, the 2,300-row abort before any t, `powercalib1.dk_bt` 12 lags, the
  real-null bootstrap with `aqrcentury1.stationary_indices` (ten chunks of 10,000, seeds
  20261215 + k), c = the largest of the three terms, the card's three verdict phrases. One run,
  under `p8audit.py`; the script refuses a second run once its results file exists.

### Step 2 result (one run, 21:26 UTC, code f7d56e18; results e8b90495)

W132 fails: **"Fail: W32 stays dead"**. +1 gate in N (132 to 133); mechanisms unchanged (150).

- Checks before the outcome: the step-1 guard re-read from both step-1 JSONs (every seed at
  least 0.70 in both runs; binding 80.0% against twice the earlier best, 1.2%: held); own critical
  value 3.311158786775505 as carded; both sha256 values matched; only sheet M10 column 10 and
  sheet M9 columns 2 and 14 were parsed (the CSV mirror was not read). The run went under
  `p8audit.py` with the P8 flag unset: exit 0, no refusal.
- Rows: **2,336 of 2,336 kept** (outcome months 1767-05 .. 1961-12), none lost; the 1914-08 ..
  1914-12 closure months kept as amendment A (a) says.
- Gate: OLS of y_out on P(t) = D1(t-2): b -0.0081 (outcome units per SD of one month's rain),
  **t -0.353** (`powercalib1.dk_bt`, Newey-West 12 lags, no small-sample factor). The sign is the
  predicted one; the size is nowhere near the bar.
- Critical value c = max(z 3.209, own 3.311, real-null 3.211) = **3.311**; the own simulated value
  binds. Real null: 100,000 stationary-bootstrap resamples (all finite), t* median -0.008, SD 1.008,
  5% / 95% -1.653 / +1.654.
- Shown, never deciding: 3-lag t -0.357; outcome months to 1846-06 (950 rows) t -0.36, from 1846-07
  (1,386 rows) t -0.16; whole span 1767-05 .. 2015-06 (2,978 rows, includes years W32 and R32
  saw) t -0.10.
- In plain words: one month's English rain, held one month, tells nothing about the consol's
  excess return over 1767-1961. With 80% power at a pooled IR of 0.30, an effect of that size is
  unlikely; a smaller one is not ruled out. W32 stays dead; nothing is re-run under another lag,
  hold, window or leg.
- Numbers: [`results/drought-uk-short-1-step2.md`](results/drought-uk-short-1-step2.md) / `.json`
  (statistics only). Gate row and count: `gate-null.md` "W132" and "Count after W132"; `tries.md`
  row 2026-12-15 21:26.
