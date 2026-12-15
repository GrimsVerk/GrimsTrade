# cabinet-uk-short-1 (card, amendment A and step 1; GO): design A1 for W41's re-test holds R1's power guard on the untouched leg 1721-1920 plus 1960-1975, lowest 73.5% at pooled IR 0.30 over four cells, both readings, four seeds and both probes, also with the placebo rank deciding (amendment A); a narrow margin; no outcome read, step 2 not run

Lane `cabinet-uk-short-1` (lead 4), 2026-12-15 (UTC). Branch `cabinet-uk-short-1` from `main`
450535f3, PR #621. Card [`cards/cabinet-uk-short-1.md`](cards/cabinet-uk-short-1.md), pushed
4c0d0579 (21:39 UTC) before any number; **amendment A** 008c848a (22:03 UTC), after the review of
#621 and the lead's ruling (the placebo rank decides), before the re-run; the card closes the step-2 forks from the start, in the form of
#616's card plus its amendment A. **Card and step 1 only: no share return, no short rate and no
statistic involving the outcome was read or computed; the Bank of England workbook was not
opened (its file bytes were hashed for the card, nothing parsed); no cached file was read by the
step-1 code** (the dose is #607's transcribed event list in `cabinetuklong1`). No gate ran; no gate
id was reserved. Counts unchanged (150 mechanisms, 30 tested, 132 gates, ten kill-only passes;
bar 0.10 / 150 = 0.000667, z 3.209; after merging `main` with #620, W132, 133 gates, the bar unchanged). Code `research/lib/cabinetukshort1.py` (run under
`p8audit.py`, exit 0; reuses `longdatashorthold1`, `cabinetuklong1` and
`shortrateuklong1.guard_power` unchanged); tests `tests/test_cabinetukshort1.py` (4, offline,
synthetic); numbers [`results/cabinet-uk-short-1-step1.md`](results/cabinet-uk-short-1-step1.md) /
`.json`, and `-step1-rank.json` (amendment A's re-run, binding). 3 worker processes, 21:40-21:47
UTC and 22:04-22:11 UTC (about 7 minutes each). No new host, no download.

## In plain words

- **What this is.** The lead chose, before any outcome, one design for W41's re-test
  (`cabinet-collapse`, b > 0: higher UK share excess return after a change of Prime Minister
  outside a general election): **A1**, #607's event month held one month (month m+2 only), on
  #607's untouched years 1721-1920 and 1960-1975 (216.0 years, 2,592 months). The event rule, the
  42 event months, the leg, the outcome and the controls are #607's, unchanged; **only the dose
  changes** (one held month instead of six). A2 and A3 are never carded; only this design may go
  to step 2.
- **The card fixes everything step 2 needs**, every fork #616's review listed closed on the card
  itself: the 1914 closure (months kept as the workbook gives them, dropped only where a needed
  value is missing), the bootstrap helper, seeds and block, `dk_bt` with 12 lags on Frisch-Waugh
  residuals, the files with sha256 and the pinned sheets and columns (M13 column 23; M9 columns
  4-14), no CSV mirror, an abort under 2,556 kept rows, aborts book no gate, and the critical value
  = the largest of z on the day, the own simulated value and the real-null bootstrap value.
- **Step 1 passes, narrowly.** R1's guard: power at a pooled per-year IR of 0.30, on this design's
  own dose, synthetic outcomes, four noise cells (Gaussian, t(4), slow20, stale), both readings
  (mean t and the direct annualised Sharpe), four seeds, twice: with the engine's 500-draw ratio
  probe and with #614's 50,000-draw seed-stable probe (binding). The lower of the two per seed:
  **1313: 74.2%, 9071: 76.2%, 5557: 73.5%, 2468: 75.3%**. Every one of the eight figures is above
  0.70, and far above twice the earlier best (W41 10.5%: 21.0%). **GO**: step 2 may run, after a
  fresh review of the card, in a later lane with a gate id from the lead.
- **The seed-stable probe did not move A1 down.** The 50,000-draw probe gives 75.5 / 76.8 / 73.7 /
  75.3% (lowest 73.7%, seed 5557, slow20, mean-t); the 500-draw run reproduces #612's figures
  exactly on its three seeds (74.2 / 76.2 / 73.5%). The binding cell is the mean-t reading in
  slow20 (in t(4) for 9071; stale in the probe run for 2468). The direct-Sharpe reading is far
  higher (93-97%): for this sparse dose it is not the binding one.
- **The margin is 3.5 points.** It holds on every seed and both probes, but it needs the stale
  1721-1825 years for its length (#612: 20.5% from 1825-04 alone; the binding cell is slow20,
  not stale, and the review of #621 found other stale specs no worse than slow20), on 42 held months, and on controls (c1, c12)
  that step 1 does not model. The own simulated null critical value is **3.608** (the largest over
  16 cells and seeds; the probe does not move it), well above z 3.209: the sparse binary dose has a
  fat-tailed null. A wider real null at step 2 can only lower power.
- **A GO is a power reading, not a prediction.** The card's prior for an effect this size is
  under 5%: a pooled IR of 0.30 from 42 held months means a very large return in those months,
  and W41 failed with the wrong sign on 18 markets 1976-2022. Step 2, if it runs, most likely
  fails.

## Amendment A: the placebo rank decides (lead's ruling, 2026-12-15 about 22:01 UTC)

- **The review of #621 (FIX)** found that the card dropped #607's placebo rank from the decision,
  against `research/gate-null.md` step 4, W41's own card (`wide-25`) and #607. The lead ruled that
  precedent stands: **a pass needs t >= c AND rank <= 2 of 41** among #607's 40 earlier-dose
  calendars, no exemption for re-tests. Amendment A (008c848a, card only, before any new number)
  fixes the calendars (D(t-2-k), k = 25, 27, ..., 103; a row whose shifted dose month is undefined
  drops from that calendar only, rows 1721-01 .. 1724-09 at most), the rank rule (strictly above
  counts; ties and undefined calendars in the true calendar's favour), the dk_bt argument order,
  corrects 17 article pages to 16, and keeps #607's "Neal's years alone" and "no skip" cells as
  shown only.
- **Step 1 re-run with the rank modelled** (`cabinetukshort1.rank_power`: `powercalib1.calendars_bt`
  with the 40 calendars on the synthetic grid, the same noise draw in every calendar; the same
  plants, probes, cells, seeds, 2,000 power and 100,000 null draws as step 1, in the same random
  order). The t >= c figures reproduce step 1 exactly (0 mismatches over 16 cells x 2 runs x 3 IRs;
  null critical values identical).
- **The rank costs no power here: in every cell, seed, run and reading the power with the rank
  equals the power at c alone** (to the draw). Once t >= c (3.38-3.61), two of the 40 calendars
  beating it is very rare: their t are close to null draws (rank <= 2 at IR 0: 4.8-6.5%, near
  2/41 = 4.9%). Size of the joint rule at IR 0: 0.00-0.20% (2,000 draws; nominal 0.067%).
- **Lower reading per seed with the rank (500 / 50,000 draws): 1313 74.2 / 75.5, 9071 76.2 /
  76.8, 5557 73.5 / 73.7, 2468 75.3 / 75.3.** Guard 73.5%; every seed at least 0.70 in both runs;
  twice the earlier best 21.0%: **GO stands.** Own critical value 3.608, unchanged.

## Step 1 (dose-only power; synthetic outcomes)

Position P(t) = D(t-2) on outcome months 1721-01 .. 1920-12 and 1960-01 .. 1975-12: 2,592 rows,
216.0 years; non-zero in 42 rows (1.62%); acf1 0.008, acf2 -0.016, acf3 -0.016, acf12 0.008.
100,000 null draws and 2,000 power draws per cell and seed. Power in %.

| Seed | Run (A) 500-draw probe: lowest (cell, reading) | Run (B) 50,000-draw probe: lowest (cell, reading) | Lower | Range over the 8 readings at IR 0.30, (A) / (B) | Own null crit range | At least 0.70 |
|---:|---|---|---:|---|---|---|
| 1313 | 74.2 (slow20, mean-t) | 75.5 (slow20, mean-t) | **74.2** | 74.2-96.9 / 75.5-96.5 | 3.378-3.508 | yes |
| 9071 | 76.2 (t(4), mean-t) | 76.8 (t(4), mean-t) | **76.2** | 76.2-95.7 / 76.8-96.0 | 3.448-3.497 | yes |
| 5557 | 73.5 (slow20, mean-t) | 73.7 (slow20, mean-t) | **73.5** | 73.5-96.3 / 73.7-96.1 | 3.410-3.591 | yes |
| 2468 | 75.3 (slow20, mean-t) | 75.3 (stale, mean-t) | **75.3** | 75.3-95.5 / 75.3-95.3 | 3.430-3.608 | yes |

- **Guard figure (lowest over seeds and both runs): 73.5%** (seed 5557, slow20, mean-t, run (A));
  run (B) alone 73.7%. Every seed at least 0.70 in both runs: yes. Twice the earlier best: 21.0%.
  Shown, never deciding: twice #607's step-1 figure (no gate ran there) = 93.6%, not reached.
- Plant ratios: mean-t 1.027-1.076, direct-Sharpe 0.825-0.859 (500 draws); 1.028-1.068 and
  0.832-0.850 (50,000 draws). The 50,000-draw probe narrows the direct-Sharpe ratio; the mean-t
  ratio's spread barely changes, so the seed spread of the binding reading (73.5-76.8) comes mostly
  from the null critical value (3.38-3.61) and the power draws, not from the probe.
- Analytic figure at the own critical value: 78.8-84.9%. IR 0.15: 9-16% (mean-t); IR 0.50:
  99-100%.
- **Own simulated null critical value for step 2: 3.608** (`crit_own_max` in the JSON; seed 2468,
  slow20). The two runs give identical null critical values (same seed, same null draws).
- **Verdict: GO.** No outcome read.

Full table: [`results/cabinet-uk-short-1-step1.md`](results/cabinet-uk-short-1-step1.md).

## What step 2 must do (from the card; nothing new here)

1. Check the page manifest's own sha256 and its entries, run `cabinetuklong1.check_sources()`,
   and check the workbook's sha256; read only the files the card's rule (f) names (the CSV mirror
   is not read). A mismatch or any stop before the outcome enters a statistic is an abort: no gate
   booked, recorded as an abort (rule (g)).
2. Count the kept rows first: under 2,556 (more than 36 of 2,592 months lost) is an abort (rule
   (h)).
3. Use the bar on `main` on the day; get a gate id from the lead.
4. Build #607's outcome (M13 column 23 simple return minus R(t-1)/12, R as-known from M9 column 14
   with sources 4-13, no usury drop) and controls c1, c12; 1914 months as rule (a); no other drop
   (rule (e)); P(t) = D(t-2), demeaned; t = `powercalib1.dk_bt`, 12 lags, no small-sample factor,
   on the Frisch-Waugh residuals on [1, c1, c12]; one-sided b > 0.
5. Critical value = the largest of z on the day, 3.608 and the real-null value from
   `aqrcentury1.stationary_indices` ((y, c1, c12) resampled jointly, circular, mean block 12, leg
   rows only, ten chunks of 10,000, seeds 20261215 + k, the same t in each resample) (rule (b)).
6. One of the card's three verdict phrases, **pass = t >= c AND rank <= 2 of 41** among the 40
   earlier-dose calendars (amendment A (1)-(3)); the random-month surrogates, "Neal alone" and
   "no skip" shown only (A (7)); +1 gate in N whatever it finds; a pass is kill-only.

## Limits

- The margin (3.5 points) is narrow; a fifth seed could land below 0.70. The card fixed four seeds
  and both probes before any number; no further seed is run.
- The guard clears only with the stale 1721-1825 years in; the stale cell models their
  autocorrelation, not their era-specific volatility or thin coverage. About half of the 42 events
  sit in those years.
- Step 1 models no controls (c1, c12 need the outcome) and assumes every outcome month 1721-1975 is
  present (#607's coverage from earlier records); synthetic outcomes are unit-scale.
- The slow20 cell is a stress cell; how slow the real noise is was not measured (that would read
  the outcome).
- Whether a one-month hold is still W41's mechanism is settled by the lead's decision (one design
  for W41: A1).

## Follow-ups

- NEXT (lead): W41 A1 step 2 after a fresh review of the card (`cards/cabinet-uk-short-1.md`); a
  gate id from the lead; the bar on `main` on that day.
- A step-1 stop books no gate (DECISIONS 2026-12-15); moot here (GO).

## Step 2 (gate W133; lane `cabinet-uk-short-1-step2`, PR #623)

- **Gate id W133, assigned by the lead 2026-12-15 about 22:18 UTC, before any outcome read.**
  Mechanism: `cabinet-collapse` (W41's), re-test with design A1; counted under W41's mechanism,
  +1 gate in N whatever it finds.
- Bar on `main` on the day (3f91d262, recounted with `ledgerconsistency1`): 150 mechanisms,
  133 gates, 0.10 / 150 = 0.000667, z 3.209.
- Code `research/lib/cabinetukshort1step2.py` (tests `tests/test_cabinetukshort1step2.py`, offline,
  synthetic) pushed before the outcome run. It follows the card and amendment A step by step: the
  step-1 guard and own critical value (3.607974) re-read from the step-1 JSON (both probes) and the
  rank run's JSON; the dose manifest's sha256, every manifest entry, `check_sources()` and the
  workbook's sha256 before any parse; only sheet M13 column 23 and sheet M9 columns 4-14; the
  2,556-row abort before any t; Frisch-Waugh on [1, c1, c12] and `powercalib1.dk_bt` 12 lags
  (z = the position's residual); the 40 earlier-dose calendars and the strict rank (deciding);
  the real-null bootstrap with `aqrcentury1.stationary_indices` (ten chunks of 10,000, seeds
  20261215 + k, (y, c1, c12) jointly, P fixed); c = the largest of the three terms; the card's
  three verdict phrases. One run, under `p8audit.py` with the P8 flag unset; the script refuses a
  second run once its results file exists.

### Step 2 result (one run, 22:22 UTC, code 54a165ef; results eb5f7127)

W133 fails: **"Fail: W41 stays dead"**. +1 gate in N (133 to 134); mechanisms unchanged (150).

- Order: the code and the W133 id (54a165ef) were pushed at 22:22:21 UTC and confirmed on GitHub;
  the run started at 22:22:27 and wrote its results at 22:22:42 (exit 0).
- Checks before the outcome: the step-1 guard re-read from the step-1 JSON (both probes) and the
  rank run's JSON (16 figures, lowest 73.5%, every seed at least 0.70; twice the earlier best,
  21.0%: held); own critical value 3.607974004780206 as carded; the dose manifest's sha256, all 19
  manifest entries, `check_sources()` (16 pages, 62 appointments, 54 elections) and the workbook's
  sha256 all matched; only sheet M13 column 23 and sheet M9 columns 4-14 were parsed (the CSV
  mirror was not read). The run went under `p8audit.py` with the P8 flag unset: exit 0, no refusal.
- Rows: **2,589 of 2,592 kept**; lost 1798-02, 1798-03, 1798-04 (a needed index or rate value is
  missing there; rule (a): no fill); above the 2,556 abort line. The 1914-08 .. 1914-12 closure
  months are kept. 42 held rows (P = 1).
- Gate: b +0.437 (% a month in a held month), **t +2.197** (Frisch-Waugh on [1, c1, c12],
  `powercalib1.dk_bt`, Newey-West 12 lags, no small-sample factor). The predicted sign.
- Critical value c = max(z 3.209, own 3.608, real-null 3.351) = **3.608**; the own simulated value
  binds. Real null: 100,000 stationary-bootstrap resamples (all finite), t* median -0.013, SD
  1.037, 5% / 95% -1.700 / +1.690.
- Placebo rank (deciding): **2 of 41** (one earlier-dose calendar above the true t; calendar t
  median +0.35, min -1.82, max +3.00; all 40 finite; 2,544 .. 2,589 rows per calendar). Met.
- Verdict: t is below c, so the gate fails although the rank condition is met.
- Shown, never deciding: random-month surrogates (seed 2721) rank 2 of 41 (median -0.03, max
  +2.58); t without controls +2.44; 3-lag t +2.17; outcome months from 1825-04 (1,341 rows, 21
  held) t +1.48; #607's strict leg (2,542 rows) t +2.44; Neal's years alone, to 1811-02 (1,079
  rows, 20 held) t +2.73; no skip, P(t) = D(t-1), t +1.64.
- Said plainly, shown only: under #607's old kill-only rule (b > 0, t >= 2, rank <= 2 of 41, the
  bar only beside it) these numbers would have read as a kill-only pass. This card's rule (t >= c
  AND rank) was fixed before the outcome and decides; nothing is re-read under the old rule.
  Shown cells by era: t is weaker after 1825 because the sample halves; the slope is the same
  (from 1825-04: b +0.439, t +1.48, 1,341 rows, 21 held; full leg b +0.437). Neal's years alone
  give b +0.632, t +2.73.
- In plain words: share returns in the month held after a change of Prime Minister outside an
  election were higher on average, as predicted, but not by enough to clear the bar for 150
  mechanisms (t 2.2 against 3.6). The gate did not reject; with 73.5% power at pooled IR 0.30,
  an effect of that size would likely have been detected; a smaller effect is not ruled out. W41 stays dead; nothing is re-run under
  another lag, hold, window, control set or leg.
- Numbers: [`results/cabinet-uk-short-1-step2.md`](results/cabinet-uk-short-1-step2.md) / `.json`
  (statistics only). Gate row and count: `gate-null.md` "W133" and "Count after W133"; `tries.md`
  row 2026-12-15 22:22.
