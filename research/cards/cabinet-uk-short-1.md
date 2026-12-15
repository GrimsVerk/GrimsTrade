# Card cabinet-uk-short-1: the month of a change of Prime Minister outside a general election, held one month, and the UK share excess return, 1721-1920 and 1960-1975 (re-test of `cabinet-collapse`, W41; design A1; card and step 1)

Lane `cabinet-uk-short-1` (lead 4), 2026-12-15 (UTC). Branch `cabinet-uk-short-1` from `main`
450535f3, PR #621. **Written and pushed before any number of this lane is computed.** This lane
writes the card and runs **step 1 only** (dose-only power by simulation, synthetic outcomes). **No
share return, no short rate and no statistic involving the outcome is read or computed by this
lane; the Bank of England workbook is not opened (its file bytes are hashed below, nothing
parsed).** Step 2 is run by a later lane, only after a fresh review of this card and only if step
1 allows it (below).

Template: `cards/drought-uk-short-1.md` (#616 -> W132, #620) with its amendment A, followed in
form: every fork step 2 could settle after seeing the outcome is closed here. Event rule, event
list, leg, outcome and controls: `cards/cabinet-uk-long-1.md` (#607), unchanged. **The only change
from #607 is the dose: the event month, held one month (month m+2 only), instead of six months
(m+2 .. m+7)**, as fixed by `longdata-shorthold-1` (#612, design A1) and chosen by the lead.

Known before this card: #607's step-1 stop (six-month hold, acf1 0.83: guard 46.8% in the slow20
cell, direct-Sharpe reading; 42 event months in the leg's dose span); #612's planning figures for
A1 (lowest at pooled IR 0.30 over four cells and both readings: 74.2% seed 1313, 76.2% seed 9071,
73.5% seed 5557 in the review of #612, all slow20 mean-t, 500-draw ratio probe; acf1 0.008; from
1825-04 only, 111.8 years: 20.5%); W41's and W41n's recorded results (W41 t -1.74, b > 0
predicted, dead; W41n t -1.27, b < 0 predicted, dead); `power-floor-1`'s R1 lower readings (W41
10.5%, W41n 2.7%); #616's step 1 and amendment A (B1, a different mechanism). No value of the
share index, the short rate or any share return has been looked at by this lane, by #607 or by
#612.

## Lead's decision (2026-12-15, before any outcome)

DECISIONS 2026-12-15 (lane `longdata-shorthold-1`, #612; booking confirmed on #616): **W41 gets
design A1 only, and only if its step 1 clears on the seed-stable probe** (`r1-persistence-map-1`,
#614, on `main`). A2 (two-month event hold) and A3 (three-month) are never carded for W41. **Only
one design per mechanism may go to step 2**: for W41 that is this card. #607's design stopped at
step 1 and never reached step 2. A1 is a border case on the 500-draw probe (73.5-76.2% over three
seeds) and clears only with the stale 1721-1825 years in (20.5% from 1825-04).

## Counting

- A **re-test of `cabinet-collapse`** (W41, dead; W41n counted under it) under the re-test rule
  (DECISIONS 2026-12-09, as amended by R1). No new mechanism.
- **N: if step 2 runs, this card counts +1 gate in N, whatever it finds** (a pass, a fail and a
  wrong-sign result all count the same). **A step-1 stop books no gate** (DECISIONS 2026-12-15),
  and an abort before the outcome enters a statistic books none (amendment-A rule (g) below).
- A pass is only a **kill-only pass** and needs its own replication on untouched data before
  anything else.
- Counts on `main` at the branch point (450535f3, `ledgerconsistency1.py` recount): 150
  mechanisms, 30 tested, 132 gates, ten kill-only passes; bar p < 0.10 / 150 = 0.000667, one-sided
  z 3.209. **Step 2 uses the bar on `main` on the day it runs.** No gate id is reserved by this
  lane; step 2 needs one from the lead.

## Mechanism and sign (W41's, as #607's card, unchanged)

A change of government between general elections raises uncertainty about policy and about the
new ministry's life; political uncertainty is priced (Pastor and Veronesi, JF 2012; JFE 2013
`[memory]`), so prices fall as it rises and holders earn a premium afterwards. **Predicted: the UK
share excess return over the short rate is HIGHER in the month held after such a change, b > 0,
one-sided.** Fixed now, not changed after any number.

A long shot, said plainly: 42 event months in 216 years; a position that is non-zero in about 42
months reaches a pooled IR of 0.30 only if the excess return in those months is very large (R1
anchors every design at the same pooled IR, so the guard credits it; whether such an effect is
plausible is the long shot, not the power). W41 failed with the wrong sign on 18 markets
1976-2022. Prior that a real effect of that size exists: low (under 5%).

## Data (all on disk; no new host, no new fetch)

| Role | Source | Path under the cache root | sha256 |
|---|---|---|---|
| Dose | English Wikipedia article pages (CC BY-SA 4.0; only dates, historical facts, used), fetched once by #607 on 2026-12-15 with revision ids in `cabinetuklong1.SOURCES`; the dates are transcribed in `cabinetuklong1.APPOINTMENTS` and `ELECTIONS`, and `cabinetuklong1.check_sources()` re-reads the cached pages and fails if a revision id or a transcribed date is not on its page | `cabinet-uk-long-1/wikipedia/2026-12-15/` (16 article pages, two robots files and the Terms page; corrected from 17 by amendment A (6)) | `MANIFEST.sha256` itself: `73106c263afd2ae6fdad94a11e0efc43c1bd17f99bef9603841d4c925d9f6119`; its entries checked with `sha256sum -c` by this lane, 2026-12-15 (all OK) |
| Outcome (step 2 only) | Bank of England, "A millennium of macroeconomic data" v3.1 (free to download; the Bank's website terms allow personal or internal non-commercial use; reuse or republication needs permission; open in our sense, not OGL; no series republished) | `insure-1709-1/boe/millennium.xlsx` | `4c23dd392a498691eac92659aec283fb43f28118bd80511dc87fc595974195eb` (file bytes hashed 2026-12-15 by this lane; not opened) |

Step 1 reads no cached file: the dose is the transcribed list in code. Step 2 checks the
manifest's own hash, `sha256sum -c` on its entries, `check_sources()`, and the workbook's hash
before any parse; a mismatch is an abort (rule (g)). No file is committed.

## Dose and position (exactly)

- ym index: m = year x 12 + (month - 1).
- **Event month** (#607's rule, unchanged; card `cabinet-uk-long-1`, "The event rule" and its
  amendment A): a change of Prime Minister is an event unless the new head's appointment lies on or
  after a general election's first polling day and no later than 90 days after the parliament it
  elected first met, a death in office always being an event. D(m) = 1 if month m holds at least
  one event, else 0. Code: `cabinetuklong1.event_months()` (42 event months in the leg's dose
  span, listed in `research/cabinet-uk-long-1.md`; no month holds two).
- **Position in outcome month t: P(t) = D(t-2)** (event month m held in month m+2 only: the
  one-month skip of #607 kept, a one-month hold), **demeaned over the leg's rows** (the
  intercept). Code: `longdatashorthold1.cabinet_grid(dm, cabinetuklong1.LEG, 1)` (P = 1 per event
  month among t-2 .. t-2; NaN where t-2 is outside the defined dose span, which never happens on
  the leg: dose months 1720-11 .. 1920-10 and 1959-11 .. 1975-10 are all defined).
- No other window, lag, skip or hold is selectable. Nothing is tuned after any number.

## Outcome and controls (#607's, unchanged; step 2 only)

- **S(t)** = the workbook's sheet **M13** ("M13. Mthly share prices 1709+ "), **column 23** (0-based;
  the spliced monthly share price index, `insure1709.M13_COLS["spliced"]`), read by
  `insure1709.xlsx_sheet` + `insure1709.m13_columns(rows, last=ym(1975, 12))` (not its default
  `last` of 1866-12).
- **R(t)** = the as-known prime short-term paper rate, % a year, built exactly as
  `cards/short-rate-uk-long-1.md` rules 1-2 build it: sheet **M9** ("M9. Mthly short-term rates"),
  spliced **column 14** and the source columns **4-13**, read by `insure1709.xlsx_sheet` +
  `shortrateuklong1.m9_columns(rows, [14, 4, 5, ..., 13])`; source of each month by
  `shortrateuklong1.source_of`; as-known value by `shortrateuklong1.as_known` (end-quarter and
  April-only observations carried). **No usury drop** (the rate enters only as the bill return
  subtracted, as #607's card says). Bank Rate (column 2) is not used.
- **Outcome y(t) = 100 x (S(t) / S(t-1) - 1) - R(t-1) / 12**, % a month (price return, no income).
- **Controls** (F2: governments fall after bad markets; #607's): **c1(t) = 100 x ln(S(t-1) /
  S(t-2))**, **c12(t) = 100 x ln(S(t-1) / S(t-13))**.

## Leg, rows, skip

- **Untouched leg: outcome months 1721-01 .. 1920-12 and 1960-01 .. 1975-12** (#607's; W41 used
  1976-2022, W41n 1921-1959). 2,592 rows if nothing is missing, 216.0 years. Disclosure (#607):
  W41's controls reached back to 1975-02 and W41n's to 1918; those years stay in the leg as ruled.
- Seen-years ruling (lead, 2026-12-15): years our own gates have seen are seen whatever the sign;
  W41's 1976-2022 and W41n's 1921-1959 are cut. No other gate in `research/gate-null.md` read UK
  share returns on these years with a political dose (checked by #607 and #612).
- Skip: one month (event month m, held in m+2).
- The stale index (1721-1825: Neal's three shares to 1811-02, Gayer-Rostow-Schwartz to 1825-03)
  is **in**, with #607's adjustments: the skip, Newey-West 12 lags, and the stale power cell.

## Step 2: statistic, critical value and verdict words (fixed now)

- **OLS y(t) = a + b P(t) + g1 c1(t) + g12 c12(t) + e** over the kept rows. **t of b by
  `powercalib1.dk_bt`, 12 lags, no small-sample factor**, on the Frisch-Waugh residuals: y and P
  each minus their least-squares fit (numpy `lstsq`) on [1, c1, c12] over the kept rows, passed
  as (T, 1, 1) arrays (one series, M = 1, so Driscoll-Kraay by month = Newey-West, Bartlett).
  Same b as the full OLS; the residuals are the full regression's. Not statsmodels' HAC.
- **Critical value c = the LARGEST of:** (1) z at the bar on `main` on the day (3.209 today);
  (2) the design's own simulated null critical value from step 1 = the largest `null_crit` over the
  four cells and four seeds of step 1 (100,000 null draws each; the 500-draw and the 50,000-draw
  probe runs share the null draws), recorded as `crit_own_max` in
  `results/cabinet-uk-short-1-step1.json`; (3) the real-null critical value of rule (b) below.
- **Verdict words (exactly one):**
  - **"Kill-only pass (re-test of W41; needs its own replication on untouched data)"** if t >= c.
  - **"Fail: W41 stays dead"** if 0 < t < c.
  - **"Fail, wrong sign: W41 stays dead"** if t <= 0.
  Either way the gate counts +1 in N. Nothing is re-run under another lag, hold, skip, window,
  control set, event rule or leg.
- **(Superseded by amendment A: the placebo rank DECIDES.)** **#607's placebo conditions do not decide here.** #607's kill-only rule also asked t >= 2 and
  rank <= 2 of 41 among earlier-dose calendars. Here the verdict is the bar alone (B1's form; c >=
  3.209 implies t >= 2): step 1's power does not model a calendar rank, so a deciding rank would
  make the gate's power lower than the guard measured. Fixed now, before any number.
- **Shown at step 2 beside the verdict, never deciding:** #607's 40 earlier-dose calendars D(m -
  k), k = 25, 27, ..., 103 (rows where the shifted dose is undefined drop from that calendar only),
  rank of the true t (most positive = 1); #607's 40 random-month surrogates (event months moved to
  dose months drawn uniformly without replacement, seed 2721), rank; t without controls; t with
  Newey-West 3 lags; outcome months from 1825-04 (stale years out); #607's strict leg (to 1917-12
  and 1960-01 .. 1975-01).

## R1 power guard (step 1) and the stop rule

- R1 (DECISIONS 2026-12-09 and its dated note): power at the **pooled per-year IR** of the
  tradable portfolio the statistic implies (one series: P(t) times the outcome), simulated on this
  design's own dose with synthetic outcomes (`shortrateuklong1.guard_power` via
  `powercalib1.design_power`, ppy 12, Newey-West 12 lags, constant only; c1 and c12 involve the
  outcome and are not modelled, as #607), against the design's own simulated null critical value
  at 0.10 / 150 (never below z). Two readings: (i) mean t / sqrt(years); (ii) the direct
  annualised Sharpe of the implied position. The lower counts.
- **Four cells** (as #607 and #612): Gaussian; Student-t(4); slow20 (a fifth of the noise variance
  in a slow AR(1), annual autocorrelation 0.5); stale (unit-variance AR(1) 0.5 on outcome rows
  before 1825-04, `cabinetuklong1`'s cell; here not a stress cell: the index was stale then).
- **Seeds: 1313 (engine default), 9071, 5557 and 2468** (four; the first three are #612's and its
  review's, 2468 as #616). Each cell and seed: 100,000 null draws, 2,000 power draws.
- **Two runs, both binding:** (A) the engine's 500-draw ratio probe (`guard_power` defaults);
  (B) **the seed-stable probe** of `r1-persistence-map-1` (#614, on `main`):
  `guard_power(..., probe_draws=50_000, probe_seed=<run seed>)`, everything else as (A).
- **Lower reading per seed and run** = the lowest power at pooled IR 0.30 over the four cells and
  both readings. **Guard figure** = the lowest of these over all seeds and both runs.
- **GO only if every seed's lower reading is at least 0.70 in run (A) AND in run (B)** (eight
  figures, the lower counts), **and the guard figure is at least twice the earlier best** on the
  same yardstick: `power-floor-1`'s R1 lower readings at pooled IR 0.30 for the mechanism's
  earlier gates, W41 10.5% and W41n 2.7%, so twice the best is **21.0%**. (#607 ran no gate, so its
  46.8% is not an earlier gate; shown: twice it is 93.6%, never deciding.)
- **STOP at step 1 if any of the eight lower readings is below 0.70.** A stop books no gate and
  closes W41's short-hold route (one design per mechanism). No outcome is read either way at step
  1. If it holds, the record says GO and this lane stops: step 2 runs only after a fresh review of
  this card, by a later lane, with a gate id from the lead.
- Shown, never deciding: IR 0.15 and 0.50; the analytic figure at each own critical value; the
  position's rows, acf1, acf2, acf3, acf12 and share of non-zero rows; #612's 500-draw figures.

## Rules closing the step-2 forks (amendment-A items of #616, written here from the start)

**(a) The 1914 exchange closure (1914-08 .. 1914-12).** The workbook's S(t) and R(t) are used as
the workbook gives them: a month where the index or rate is present (flat or not) is **kept**; a
month whose y, c1, c12 or P cannot be formed because S(t), S(t-1), S(t-2), S(t-13) or R(t-1) is
missing is **dropped** (counted and listed in the record). No interpolation, no fill. Why: a keep
or drop chosen after seeing the index's shape over the closure would be a choice made on the
outcome. All five months lie in the leg; none is an event month or a held month (the nearest
event months are 1908-04 and 1916-12, held in 1908-06 and 1917-02), so P(t) = 0 there either way.

**(b) The real-null critical value (step 2).** Helper: `aqrcentury1.stationary_indices`
(Politis-Romano stationary bootstrap, circular wrap, geometric blocks of mean 12 months). Unit:
the rows (y, c1, c12) of the leg's kept rows only, in calendar order (the two leg pieces
concatenated, 1721-01 .. 1920-12 then 1960-01 .. 1975-12), n = the kept row count, resampled
**jointly**; no month outside the leg enters. P(t) stays fixed on its rows; each resample sets
(y*, c1*, c12*) = (y, c1, c12)[idx] and computes **the same t as the gate** (Frisch-Waugh on [1,
c1*, c12*], `dk_bt`, 12 lags). 100,000 resamples in ten chunks of 10,000: chunk k (k = 0 .. 9)
uses `stationary_indices(n, 10_000, 12, 20261215 + k)`. Real-null critical value = the 1 - 0.10 /
mechanisms quantile (mechanisms on `main` on the day) of t* (the predicted side, b > 0), numpy's
default linear quantile. It is one of the three terms of c above; it never replaces c.

**(c) Seed-stable probe: BINDING** (stated above under the guard; run (B)).

**(d) The t function.** `powercalib1.dk_bt`, 12 lags, no small-sample factor, as stated under
the statistic: the same function as step 1's simulated floor, the real-null resamples (b) and the
gate's own t. The shown 3-lag t uses the same function with 3 lags.

**(e) Row rules.** No interpolated-source drop, no stale-suspect flag, no usury drop, no splice
dummies. The only rows dropped are months where y, c1, c12 or P is missing (rule (a)).

**(f) Files read at step 2 (and nothing else).**
- `<cache_root>/cabinet-uk-long-1/wikipedia/2026-12-15/MANIFEST.sha256` (sha256 above) and the
  pages it lists, through `sha256sum -c`-equivalent hashing and `cabinetuklong1.check_sources()`
  only; the dose itself is the code's transcribed list.
- `<cache_root>/insure-1709-1/boe/millennium.xlsx`, sha256
  `4c23dd392a498691eac92659aec283fb43f28118bd80511dc87fc595974195eb`: sheet M13 column 23 and
  sheet M9 columns 4-14, by the functions named above.
- **The CSV mirror (`jst-autocorr-2/boe/monthly.csv`) is NOT read: step 2 does not call
  `insure1709.load` or `xtsmomuklong1.load_all`.** No cross-check against it.

**(g) Aborts.** A hash mismatch, a missing file, a `check_sources()` failure, a loader error, or
any stop before the outcome enters a statistic: step 2 stops, **no gate is booked**, and the
record and a tries note row say "abort" with the reason. Once the gate's t has been computed, the
gate counts +1 whatever it finds.

**(h) Row count, in plain words.** Step 1 assumes 2,592 rows (every outcome month of the leg
present; #607's coverage from `insure-1709-1` and `short-rate-uk-long-1`: the index from 1709-04,
the rate from 1718). Step 2 first counts the kept rows (presence of y, c1, c12 and P only, before
any t or slope). **If fewer than 2,556 rows are kept (more than 36 months lost), step 2 aborts
under (g)**: the coverage assumption behind step 1 was wrong, and power must be re-checked
dose-only on the real row mask in a new card note before any t. With 2,556 or more rows, step 2
goes on, and the record states the count and which months were lost.

## Risks (fixed before numbers)

- Very sparse dose: 42 held months in 2,592. The own critical value per cell measures the fatter
  null tails of a sparse binary position; the real null at step 2 may be wider still, which can
  only lower power.
- About half the events sit in 1721-1825, on a three-share (then 63-company, smoothed) index; the
  stale cell models its autocorrelation, not its era-specific volatility or its thin coverage.
- The short rate before 1825 is East India bond yields (quarter-end), not bills.
- The controls c1 and c12 are not modelled in step 1 (they need the outcome); if they absorb part
  of the event-month return, step 2's power is lower than step 1's.
- Guess before any number: the 500-draw run lands near #612's 73.5-76.2% (slow20 mean-t binds);
  the 50,000-draw probe moves the mean-t reading by a few points either way; with a margin of
  about 4 points, **STOP is about as likely as GO**; if step 2 runs, it most likely fails.

## Amendment A (2026-12-15, after the review of #621 and the lead's ruling of about 22:01 UTC; dose only, no outcome read, pushed before any further number)

Written after step 1's numbers (power only; synthetic outcomes) and the review's findings,
**before any outcome is read and before the step-1 re-run below**. Where this amendment and the
text above differ, this amendment holds.

**(1) The placebo rank DECIDES (lead's ruling: precedent stands; `research/gate-null.md` step 4,
W41's own card `cards/wide-25.md`, and #607 all make it decide; no exemption for re-tests).** The
verdict words become:
- **"Kill-only pass (re-test of W41; needs its own replication on untouched data)"** if **t >= c
  AND rank <= 2 of 41**.
- **"Fail: W41 stays dead"** if t > 0 and not both conditions hold.
- **"Fail, wrong sign: W41 stays dead"** if t <= 0.
c is unchanged (the largest of z on the day, the own simulated value and the real-null value).
The sentence "#607's placebo conditions do not decide here" above is withdrawn.

**(2) The calendars, exactly (#607's, at A1's dose).** Forty earlier-dose calendars, k = 25, 27,
29, ..., 103 (odd k, W41's set). Calendar k's position: **P_k(t) = D(t - 2 - k)**, D =
`cabinetuklong1.event_months()` (> 0 = 1), defined where `cabinetuklong1.dose_defined(t - 2 - k)`
(dose months 1716-01 .. 1920-12 and 1950-01 .. 1975-12); on the gate's kept rows, a row whose
shifted dose month is undefined drops **from that calendar only** (only rows early in 1721-1724
drop; every 1960-1975 row keeps its calendars, since t - 2 - 103 >= 1951-04). Each calendar's t is
**the gate's t on its own rows**: the same outcome y(t) and controls c1(t), c12(t) at t, the
Frisch-Waugh residuals of y and P_k on [1, c1, c12] over that calendar's rows, `powercalib1.dk_bt`,
12 lags, no small-sample factor.

**(3) The rank rule.** rank = 1 + the number of calendars whose t is **strictly above** the true
t (the predicted side, b > 0); a tie counts in the true calendar's favour; a calendar whose t is
undefined (no event month on its rows, zero variance) counts as not above. Pass needs rank <= 2
of 41 (1 true + 40 calendars). The 40 random-month surrogates (seed 2721) stay shown only.

**(4) Step 1 is re-run with the rank modelled.** For each of the four seeds (1313, 9071, 5557,
2468), four cells and both probes (500 and 50,000 draws, as above), the power at each planted
pooled IR is the share of draws with **t >= the own simulated null critical value AND rank <= 2
of 41**, the 40 calendars built on the synthetic grid exactly as (2) (`powercalib1.calendars_bt`:
the same synthetic noise draw enters the true calendar and every calendar, the plant on the true
calendar's rows). The plant, the probes, the noise cells, the 2,000 power draws and the 100,000
null draws are step 1's, in the same random order, so the own critical values (3.608 at most) and
the t >= c figures reproduce step 1 exactly; the rank is the only addition. The c1 and c12
controls are still not modelled. **Lower reading per seed and run** = the lowest such power at
pooled IR 0.30 over the four cells and both readings. **GO only if all eight are at least 0.70**
and the lowest is at least twice the earlier best (21.0%); **otherwise STOP at step 1**: no gate is
booked, and "W41 A1 stopped at step 1; W41's short-hold route closed".

**(5) The dk_bt argument order.** `dk_bt(z, y, lags)` with **z = the position's Frisch-Waugh
residual** (P or P_k on [1, c1, c12]) and **y = the outcome's Frisch-Waugh residual** (y on [1,
c1, c12]), both (T, 1, 1); the same in the real-null resamples (rule (b)), where the controls
and y are resampled jointly and P's residual is re-formed on the resampled controls. In the real
null the calendars are not resampled: the rank decides on the real data only, the bootstrap sets
c only.

**(6) Wording.** The dose cache holds 16 article pages (`cabinetuklong1.SOURCES`), two robots files
and the Terms page: 19 manifest entries. The manifest hash pins the set; "17" above is corrected.

**(7) #607's shown cells "Neal's years alone" and "no skip": KEPT, shown only, never deciding.**
Step 2 shows t for outcome months to 1811-02 only (Neal's three shares), and t with the no-skip
dose P(t) = D(t-1) (W41's own one-month lag), beside the verdict. Reason: the card claims #607
unchanged except the dose; dropping its shown cells would be an unstated change. Neither decides.

