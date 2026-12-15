# Card drought-uk-short-1: one month's England and Wales rainfall, held one month, and the consol excess return, 1767-1961 (re-test of `drought-inflation`, W32; design B1; card and step 1)

Lane `drought-uk-short-1` (lead 4), 2026-12-15 (UTC). Branch `drought-uk-short-1` from `main`
81114e7f. **Written and pushed before any number of this lane is computed.** This lane writes the
card and runs **step 1 only** (dose-only power by simulation, synthetic outcomes). **No consol
return, no short rate and no statistic involving the outcome is read or computed by this lane;
the Bank of England workbook is not opened (its file bytes are hashed below, nothing parsed).**
Step 2 is run by a later lane, only after a fresh review of this card and only if step 1 allows it
(below).

Template: `cards/drought-uk-long-1.md` (#604): same mechanism, same sign, same leg, same data,
same outcome. The only change is the dose and its hold, as fixed by `longdata-shorthold-1`
(#612, design B1) and chosen by the lead.

Known before this card: #604's step-1 stop (6-month dose, quarterly hold, acf1 0.94: guard 38.5%
in the slow20 cell, direct-Sharpe reading); #612's planning figures for B1 (lowest at pooled IR
0.30 over four cells and both readings: 80.7% on seeds 1313 and 9071, 80.3-81.7% over three seeds
with seed 5557 in the review of #612; dose acf1 0.046); W32's and R32's recorded results (W32 TLT
on -PDSI t -3.71, kill-only pass; R32 10-year yield 1962-2002 t -0.19: W32 dead);
`power-floor-1`'s R1 lower readings (W32 0.6%, R32 0.5%). No value of any consol yield, short
rate or consol return has been looked at by this lane or by #604 or #612.

## Lead's decision (2026-12-15, before any outcome)

Fixed by the lead on dose-only power and dose properties, before any outcome was read
(`longdata-shorthold-1.md`, "In plain words"): **W32 gets design B1.** B2 (June-August rainfall
held in October) and B3 (two-month hold) are never carded for W32. **Only one design per
mechanism may go to step 2**: for W32 that is this card. #604's design stopped at step 1 and never
reached step 2.

## Counting

- A **re-test of `drought-inflation`** (W32, dead after R32) under the re-test rule (DECISIONS
  2026-12-09, as amended by R1). No new mechanism. The wet sign is W32's channel with the English
  weather that did the harm, as #604's card fixed it and the lead accepted (one design for W32).
- **N: this card counts +1 gate in N, whatever it finds** (the lead's rule for each re-test card,
  2026-12-15): a pass, a fail and a wrong-sign result all count the same. The gate is booked when
  step 2 runs; a step-1 stop books no gate (DECISIONS 2026-12-15). (Wording changed by
  amendment A; see there.)
- A pass is only a **kill-only pass** and needs its own replication on untouched data before
  anything else.
- Counts on `main` at the branch point (81114e7f): 150 mechanisms, 30 tested, 132 gates, ten
  kill-only passes; bar p < 0.10 / 150 = 0.000667, one-sided z 3.209. **Step 2 uses the bar on
  `main` on the day it runs.** No gate id is reserved by this lane; step 2 needs one from the lead.

## Mechanism and sign (as #604's card, section "The sign (F1)", unchanged)

A wet English summer damaged the wheat harvest; dearer grain raised the price level and, in the
gold-standard and war-finance eras, turned the trade balance, drained bullion and raised short
rates. Consols then earn less over bills in the months after the damaging weather, if the market
did not price the weather fully when it was seen. Sources and the F1 reasoning: #604's card
(Martinez-Gonzalez 2015; Solomou and Wu 1999; Brunt 2004, 2015).

**Sign: wet positive. D1 > 0 means more rain than normal for that calendar month. The predicted
slope of the consol excess return on the position is NEGATIVE (b < 0), one-sided.** Fixed now,
not changed after any number.

A long shot, said plainly: one month's rain is a weaker harvest signal than a season; prices were
less harvest-sensitive after about 1800 and imports grew after 1846; consol yields were moved
mostly by war finance, conversions and the monetary regime. A position held one month after one
month's rain needs a large effect in that month to reach a pooled IR of 0.30. Prior that a real
effect of that size exists: low (under 10%).

## Data (both already on disk; no new host, no new fetch)

| Role | Source | Path under the cache root | sha256 |
|---|---|---|---|
| Dose | Met Office HadUKP, England and Wales monthly precipitation (HadEWP), monthly totals (mm), 1766-01 onward; Open Government Licence; cite Alexander, L.V. and Jones, P.D. (2001), Atmospheric Science Letters, doi:10.1006/asle.2001.0025, source www.metoffice.gov.uk/hadobs | `drought-uk-long-1/hadukp/HadEWP_monthly_totals.txt` (fetched by #604, 2026-12-15T15:50:39Z; its MANIFEST.sha256 beside it) | `b2dbd4449d5907cb9ae376c0e78e879734e3df0e3f0cee41029153763bb2f158` |
| Outcome (step 2 only) | Bank of England, "A millennium of macroeconomic data" v3.1 (free to download; the Bank's website terms allow personal or internal non-commercial use; reuse or republication needs permission; open in our sense, not OGL; no series republished) | `insure-1709-1/boe/millennium.xlsx` | `4c23dd392a498691eac92659aec283fb43f28118bd80511dc87fc595974195eb` (file bytes hashed 2026-12-15 by this lane; not opened) |

Step 2 checks both hashes before reading; a mismatch stops step 2 (no substitute file). Neither
file is committed. Source tiers: Met Office `/hadobs/` is open to agents (robots read by #604:
not disallowed, no AI agent named); the BoE file is a held copy, no fetch needed.

## Dose and position (exactly)

- ym index: m = year x 12 + (month - 1).
- R(m) = the HadEWP monthly total of month m (a negative value such as -99.9 is missing).
- **D1(m) = (R(m) - mu_c) / sd_c**, c = m's calendar month, mu_c and sd_c the mean and SD
  (ddof 1) of R over all months of calendar month c among dose months **1767-01 .. 1961-10** (the
  climatology of #604, unchanged). Code: `droughtuklong1.standardise(droughtuklong1.rolling_sum(rain,
  1), CLIM_LO, CLIM_HI)` = `longdatashorthold1.rain_month`.
- **Position in outcome month t: P(t) = D1(t-2)** (month m's rain treated as known at the end of
  month m+1, the skip; held in month m+2 only; a one-month hold). Code:
  `longdatashorthold1.b_position("B1", ...)`.
- No other window, lag or hold is selectable. Nothing is tuned after any number.

## Outcome and its transform (#604's, unchanged; step 2 only)

- Consol yield y(t): M10 spliced, corrected for the 1888 Goschen conversion; cash rate c(t): the
  prime short-term paper rate (M9 spliced; Bank Rate where missing); both built exactly as
  `cards/xtsmom-uk-long-1.md` builds them (% a year).
- Consol monthly excess log return: **r_B(t) = ln(y(t-1) / y(t) + y(t-1) / 1200) - ln(1 + c(t-1) /
  1200)** (perpetuity priced from its yield).
- **Outcome y_out(t) = r_B(t) / s_B(t-2)**, s_B(t-2) = SD of r_B over months t-37 .. t-2 (at least
  24 present), its as-known volatility.

## Leg, rows, skip

- **Untouched leg: outcome months 1767-05 .. 1961-12** (dose months 1767-03 .. 1961-10 enter the
  position; every dose and outcome month inside 1767-1961). 2,336 rows if nothing is missing,
  194.7 years. Same leg as #604 and #612's B1.
- Seen-years ruling (lead, 2026-12-15): years our own gates have seen are seen whatever the market
  or sign, so W32's 2002-2025 and R32's 1962-2002 are cut. No gate in `research/gate-null.md` used
  English rainfall or UK consols with a weather dose (re-checked by #604 and #612).
- Skip: one month (month m's rain, held in m+2).
- A month with a missing outcome or position is dropped (expected: none, from #585's splice
  table); the 1914-08 .. 1914-12 consol closure: see amendment A (a).

## Step 2: statistic, critical value and verdict words (fixed now)

- **OLS y_out(t) = a + b P(t) + e** over the rows; **t of b by Newey-West (Bartlett, 12 lags)**
  (the lags the power engine used for B1). No controls (F2 passes outright: rainfall does not
  follow prices).
- **Critical value c = the LARGEST of:** (1) z at the bar on `main` on the day (3.209 today);
  (2) the design's own simulated null critical value from step 1 = the largest `null_crit` over
  the four cells and all seeds of step 1's guard runs (100,000 null draws each), recorded in
  `results/drought-uk-short-1-step1.json` as `crit_own_max`; (3) the real-null critical value at
  gate time: 100,000 stationary block-bootstrap resamples of the outcome months (mean block 12),
  the position fixed, the one-sided 1 - 0.10 / mechanisms quantile of -t.
- **Verdict words (exactly one):**
  - **"Kill-only pass (re-test of W32; needs its own replication on untouched data)"** if
    t <= -c.
  - **"Fail: W32 stays dead"** if -c < t < 0.
  - **"Fail, wrong sign: W32 stays dead"** if t >= 0.
  Either way the gate counts +1 in N. Nothing is re-run under another lag, hold, window or leg.
- Shown at step 2 beside the verdict, never deciding: t with Newey-West 3 lags (W32's own lags);
  outcome months to 1846-06 and after (Corn Law repeal); the whole span 1767-2015 (includes years
  W32 / R32 saw). `gatenull6.dry_run_line` / regime rule (b) do not apply: the rows end in 1961
  (no 2009 break) and the position's acf1 is far below 0.9.

## R1 power guard (step 1) and the stop rule

- R1 (DECISIONS 2026-12-09 and its dated note): power at the **pooled per-year IR** of the
  tradable portfolio the statistic implies (here one series: position P(t) times the outcome),
  simulated on this design's own dose with synthetic outcomes (`shortrateuklong1.guard_power` via
  `powercalib1.design_power`), against the design's own simulated null critical value at
  0.10 / 150 (never below z). Two readings: (i) mean t / sqrt(years); (ii) the direct annualised
  Sharpe of the implied position. The lower counts.
- **Four cells** (as #612): Gaussian; Student-t(4); slow20 (a fifth of the noise variance in a
  slow AR(1), phi 0.5); stale (unit-variance AR(1) 0.5 on outcome rows before 1825-04,
  `cabinetuklong1`'s cell; a stress cell here, consols were quoted daily).
- **Seeds: 1313 (engine default), 9071, 5557 and 2468** (four; the first three are #612's and its
  review's, 2468 is new). Each cell and seed: 100,000 null draws, 2,000 power draws.
- **Lower reading per seed** = the lowest power at pooled IR 0.30 over the four cells and both
  readings for that seed. **Guard figure** = the lowest of these over all seeds.
- **R1 bar: step 2 runs only if the lower reading is at least 0.70 on EVERY seed checked**, and the
  guard figure is at least **twice the earlier best** on the same yardstick. Earlier best:
  `power-floor-1`'s R1 lower readings at pooled IR 0.30 for every earlier gate of the mechanism,
  W32 0.6% and R32 0.5%, so twice the best is 1.2%. (#604 ran no gate, so its step-1 figure is not
  an earlier gate; shown beside it: twice 38.5% is 77.0%, never deciding.)
- `r1-persistence-map-1`'s seed-stable probe: used too (shown beside the engine's figures, the
  lower counts) if its option is on `main` when step 1 runs; otherwise the record says it was not
  available.
- **STOP at step 1 if any seed's lower reading is below 0.70.** No outcome is read either way at
  step 1. If it holds, the record says GO and this lane stops: step 2 runs only after a fresh
  review of this card, by a later lane, with a gate id from the lead.
- Shown, never deciding: IR 0.15 and 0.50; the analytic figure at each own critical value; the
  position's acf1, acf2, acf3, acf12.

## Risks (fixed before numbers)

- One month's rain mixes harmless and harmful months (winter rain may even help); the design does
  not pick summer months (that would be B2, not carded). Expect a diluted effect.
- Early HadEWP (before 1873) rests on few gauges: a noisier dose.
- Consol callability and conversions (1888 Goschen), averaged consol sources, the 1914 closure.
- The slow20 and stale cells are stress cells; how slow the real noise is was not measured.
- Guess before any number: step 1 lands near #612's 80-82% on every seed (GO), and step 2, if it
  runs, most likely fails.

## Amendment A (2026-12-15, after the review of #616; dose only, no outcome read, pushed before any further number)

Written after step 1's numbers (power only; synthetic outcomes) and the card review's findings,
**before any outcome is read and before the probe re-run below**. It closes every fork step 2
could otherwise settle after seeing the outcome. Nothing above changes except two pointers (the
step-1-stop wording in "Counting", and the closure line in "Leg, rows, skip", which now point
here). Where this amendment and the text above differ, this amendment holds.

**(a) The 1914-08 .. 1914-12 consol closure: KEPT.** The five months stay as rows, with the
spliced M10 yield as the workbook gives it (flat over the closure, "unmatched and flat" in
#585's splice table), so r_B in those months is carry only (the coupon yield minus the bill rate)
and the 1915-01 return carries the whole move at reopening. Why: #585 kept them; dropping them
would be a choice made on the outcome's shape. Effect on the volatility scaling: the five
near-zero price changes enter s_B(t-2) for outcome months 1914-10 .. 1918-01 (windows t-37 ..
t-2 that touch 1914-08 .. 1914-12), lowering s_B a little there, so those outcome months carry
slightly more weight; nothing else is adjusted.

**(b) The real-null critical value (step 2).** Helper: `aqrcentury1.stationary_indices`
(Politis-Romano stationary bootstrap, circular wrap, geometric blocks of mean 12 months). Unit:
the outcome series y_out on the leg's kept rows only (outcome months 1767-05 .. 1961-12, in
calendar order, n = the kept row count); no month outside the leg enters. The position P(t)
stays fixed on its months; each resample sets y* = y_out[idx] and computes **the same t as the
gate** (item d). 100,000 resamples in ten chunks of 10,000: chunk k (k = 0 .. 9) uses
`stationary_indices(n, 10_000, 12, 20261215 + k)`. Critical value = the 1 - 0.10 / mechanisms
quantile (mechanisms on `main` on the day) of -t* (the predicted side, b < 0), numpy's default
linear quantile.

**(c) Seed-stable probe: BINDING.** `r1-persistence-map-1` (#614) is on `main` (merged 20:58 UTC,
after step 1 ran). Step 1 is re-run, after this amendment is pushed, with
`shortrateuklong1.guard_power(..., probe_draws=50_000, probe_seed=<run seed>)` on all four seeds
(1313, 9071, 5557, 2468) and all four cells, everything else as step 1. **Binding guard figure =
the lowest at pooled IR 0.30 over the four cells, both readings and four seeds of the 50,000-draw
probe run; step 2 runs only if every seed's lower reading is at least 0.70 in that run AND in
the recorded 500-draw run** (the lower counts). The probe does not change the null critical
values (same seed, same null draws), so 3.311 stays the own critical value. The review's own
50,000-draw figures (seeds 1313 and 5557: lowest 80.0%) are shown beside it.

**(d) The t function.** `powercalib1.dk_bt` on the within-transformed (demeaned: the intercept)
y_out and P(t), one series (M = 1), so Driscoll-Kraay by month = Newey-West, Bartlett, **12
lags, no small-sample factor**: the same statistic as step 1's simulated floor (3.311), the
real-null resamples (b) and the gate's own t. (W32's 3-lag t shown at step 2 uses the same
function with 3 lags.) Not statsmodels' HAC.

**(e) Row rules inherited from `xtsmom-uk-long-1`.** Interpolated-source drop: **no** (it targets
the share index's interpolated annual column; no consol-yield or cash-rate source is interpolated,
and #585 found no consol month to drop). Stale-suspect flag: **no** (a report-only flag of #585
for source segments with many zero changes; not computed or reported here). The only rows dropped
are months where the outcome or the position is missing.

**(f) Files read at step 2 (and nothing else).**
- `<cache_root>/drought-uk-long-1/hadukp/HadEWP_monthly_totals.txt`, sha256
  `b2dbd4449d5907cb9ae376c0e78e879734e3df0e3f0cee41029153763bb2f158`.
- `<cache_root>/insure-1709-1/boe/millennium.xlsx`, sha256
  `4c23dd392a498691eac92659aec283fb43f28118bd80511dc87fc595974195eb`, read by
  `insure1709.xlsx_sheet` + `xtsmomuklong1.sheet_columns`: sheet M10 column 10 (the spliced
  consol yield corrected for Goschen) and sheet M9 columns 2 (Bank Rate) and 14 (spliced prime
  paper); cash = `xtsmomuklong1.cash_rate`; r_B = `xtsmomuklong1.consol_returns`; s_B =
  `xtsmomuklong1.vol_and_z12`'s s at t-2.
- **The CSV mirror (`jst-autocorr-2/boe/monthly.csv`) is NOT read: step 2 does not call
  `xtsmomuklong1.load_all`.** No cross-check against it.

**(g) Aborts.** A hash mismatch, a missing file, a loader error, or any stop before the outcome
enters a statistic: step 2 stops, **no gate is booked**, and the record and a tries note row say
"abort" with the reason. Once the gate's t has been computed, the gate counts +1 whatever it
finds.

**(h) Row count, in plain words.** Step 1 assumed 2,336 rows (every month 1767-05 .. 1961-12
present, from #585's splice table). Step 2 first counts the kept rows (presence of the outcome
and the position only, before any t or slope). **If fewer than 2,300 rows are kept (more than 36
months lost), step 2 aborts under (g)**: the coverage assumption behind step 1 was wrong, and
power must be re-checked dose-only on the real row mask in a new card note before any t. With
2,300 or more rows, step 2 goes on, and the record states the count and which months were lost.
