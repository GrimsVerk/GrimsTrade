# gate-power-4: six more open gates in the power table. The two-way designs W121, W125, W126 and W127 had real power on the table's per-row scale, W128 moderate and W115 large only. W123 / R123 pass rule (d) in almost every draw at r 1%. On R1's scale (pooled per-year IR, lower of the mean-t and direct-Sharpe readings, own critical value with the synthetic floor) none reaches 30% at IR 0.30 (post hoc; amended 2026-12-15)

**Verdict, plainly:**
- The two-way gates W121, W125, W126 and W127 could see an effect of r 1% (partial R^2 per row):
  power by rule (b) was 91.5%, 83.5%, 100% and 58.0%. W128 had 40.9% ("moderate"). W115
  had 29.9% ("large only"). Read on
  the pooled scale the guard now uses (post hoc), these gates are weaker. At a pooled IR of 0.30
  they had 22-77% power: W125 76.7%, W128 65.7%, W121 51.8%, W115 36.1%, W127 24.8% and W126
  22.3%. The W126 and W127 figures are coarse readings and likely too low.
- **R1 reading (amendment 2026-12-15).** On the guard's scale under CoS ruling R1, the six rows
  are weak. This reading uses the pooled per-year IR, simulated, and takes the lower of the
  mean-t and direct-Sharpe readings. The critical value is the larger of the design's real-null
  value (20,000 draws) and its synthetic value (100,000 draws). At IR 0.30, power was W126 26.4%,
  W125 27.6%, W128 26.3%, W115 3.5%, W121 3.0% and W127 1.4% (median 14.9%). At IR 0.15 it was
  0.7-13.2% (median 2.5%). At the bar 3.209 the IR 0.30 figures were 5.3-58.3% (median 20.9%).
  These replace the kill-only IR figures above as the reading a guard would use (section "R1
  reading").
- W123 and R123 (daily rows) pass rule (d) in 99.6% and 100% of draws at r 1%, with size 1.9%
  and 1.6%. As gate-power-3 said, a partial R^2 of 1% on 2,500-7,200 days is a very large effect,
  so these figures say nothing about a plausible effect.
- **Scales (CoS ruling, power-calib-1 #575):** every r column in this lane is **per row**: it
  is a planted partial R^2 for each row of the gate's own design. On designs with many rows per
  year, these columns **overstate power on the pooled scale** the guard now uses. Only the IR
  columns are on the pooled scale. The cards' analytic powers are on the per-market scale.
  Neither can be compared with the other at the same number.
- This lane gives no gate a new verdict, re-scores nothing and changes no count. No guard is
  re-cited here.

Method / meta lane `gate-power-4`, 2026-12-09 (UTC; descriptive, **post hoc by construction**;
desktop cache). Branch `gate-power-4` from `main` 24681687, PR #570. Card
[`cards/gate-power-4.md`](cards/gate-power-4.md), pushed before any number (3ade5478). No download
(0 bytes; network blocked in-process). Every capture and every draw ran under the P8 open-audit
hook (`p8audit.py`) with `GRIMSTRADE_P8_REPRODUCE` unset, and none was refused. One worker
process, one BLAS thread. Per-draw summaries are in the local cache (`gate-power-4/`).

- Code: `research/lib/gatepower4.py` (two-way row capture and adapter, W115's design, runs,
  R1 pooled rows, report; the own-statistic path for early gates was removed 2026-12-15), records
  `research/results/gate-power-4-records.json`, offline tests `tests/test_gatepower4.py` (11).
- Table: a dated section appended to [`results/gate-power.md`](results/gate-power.md) (every
  earlier part unchanged), numbers in `results/gate-power-4.json`.

## What was done

1. **Two-way gates (W121, W125-W128).** These gates take out country and period effects before
   the DK fit, so the captured `dk_fit` call holds no market ids (gate-power-3's reason for
   leaving W121 / W125 out). Here the gate module's own row-level `fit(rows, ...)` was wrapped
   instead. The true fit is the first call with the gate's own arguments whose t equals the
   record t. Its rows became a `gatenull5.Panel` whose projection holds the market dummies and
   the period dummies (`TwoWayPanel`: an exact two-way projection, rank-checked, built per shift).
   Shifts came from the gate's own calendar fits (`gatepower2.infer_shift`). **Departure from
   the card's wording, made before any draw:** each recovered shift uses exactly the rows of the
   gate's own calendar at that shift, not every row whose shifted dose exists. W127's calendars
   also drop rows by first-publication date, so the two differ there. W127's dose year also
   differs from its return year by market, so its panel reads the dose on the dose year (`dt`)
   and keeps DK periods and year effects on the return year.
2. **W115.** lendstd1's own design was used: market intercepts, market-specific c12 / rv slopes,
   no period effects. The dose is divided by each market's SD on the rows of every calendar (as
   `lendstd1.calendars`). The planted dose is the dose as the gate enters it at k = 0. A first
   draw run planted the raw dose and gave 100% at r 0.5%. That was a scale bug found on reading
   the table. It was fixed and re-run before anything was written, with a test added.
3. **Early own-statistic gates: none reported.** Adapters for W19, W31, W37 and weather-2
   (each gate's own HC1 or Newey-West function wrapped) were written. They were removed from the code
   on 2026-12-15 under the CoS ruling below. But every cheap
   candidate reads the held price bars (P0) for its outcome: W19, W31, W37 and seasonal-20y
   through the harness, and weather-2 through a cached file of the old price host. This lane
   does not count a power simulation, which uses those rows as the noise of new draws, as a
   reproduction. So all of them stay out, as the card did for W3 / W16. weather-2's adapter had
   been built (t reproduced) and its draws run before this was applied to it. No figure of it is
   reported or kept in a committed file. **CoS ruling (binding, applied 2026-12-15):** a power
   simulation on held old-host (P0) rows is a new computation, not a reproduction. So these rows
   stay out of every power table unless an open route exists. The adapters and the four record
   lines were removed from the code and results. The captures and weather-2's 1,000 draws, which
   are this lane's own outputs, were moved (not deleted) to a held folder in the lane's cache with
   a note. They are read by nothing. No downloaded file was touched.
4. **Draws and rules** follow gate-power-2: shared-phase surrogates of the gate's own dose grid,
   the real outcome as noise, planted partial R^2 r on the predicted side, r 0 .. 4%, and 1,000
   draws with seed [4417, crc32(gate)]. The two-way rows are computed shift by shift over all
   draws. These are the same draws as gate-power-2's batch order.
5. **Rule (d)** was run for W123 and R123 (`gatepower3`'s path and captures, draws in this
   lane's cache; 6 and 18 minutes), and for W121, W125, W127 and W128. It was not run for W126
   (see "Not run").

## Reproduction

| Gate | rows | periods | markets | record t | adapter t (= captured) | shifts kept | note |
|---|---:|---:|---:|---:|---:|---:|---|
| W121 | 9,225 | 564 months | 18 | +0.52 | +0.519978 | 40 | |
| W125 | 1,585 | 125 years | 16 | -1.31 | -1.305117 | 40 | |
| W126 | 17,445 | 357 months | 57 | -2.07 | -2.066654 | 36 | 4 calendars not inferred |
| W127 | 1,170 | 23 years | 84 | -1.40 | -1.397654 | 20 | dose year per row |
| W128 | 801 | 109 years | 62 | +0.19 | +0.191111 | 37 | 3 calendar fits off by > 0.01 |
| W115 | 243 | 142 quarters | 2 | -1.31 | -1.314568 | 40 | |

Adapter t equals the captured t to about 1e-14 everywhere. Kept calendar t's are within 2e-12 or
better.

## Result (main rule; per-row r scale except where marked)

| Gate | rule | size r 0 | r 0.5% | r 1% | r 2% | r 4% | rule (d) r 0 / 1% / 4% | class | pooled IR at r 1% | power at pooled IR 0.15 / 0.30 / 0.50 | card's analytic power, per-market IR 0.30 |
|---|---|---:|---:|---:|---:|---:|---|---|---:|---|---:|
| W121 | (b), 40 shifts | 2.6 | 66.1 | **91.5** | 98.6 | 99.8 | 1.6 / 86.2 / 99.8 | realistic | 0.55 | 27.2 / 51.8 / 83.7 | - |
| W125 | (b), 40 | 7.6 | 60.8 | **83.5** | 97.4 | 100 | 3.4 / 75.0 / 100 | realistic | 0.33 | 42.0 / 76.7 / 97.8 | 0.83 |
| W126 | (b), 36 | 3.1 | 100 | **100** | 100 | 100 | not run | realistic (per-row scale) | 2.15 | 12.7 / 22.3 / 35.0 (coarse) | 0.759 |
| W127 | (b), 20 | 3.7 | 38.0 | **58.0** | 77.9 | 91.7 | 1.8 / 48.1 / 84.6 | realistic | 0.69 | 14.2 / 24.8 / 39.1 (coarse) | 0.536 |
| W128 | (b), 37 | 6.3 | 27.8 | **40.9** | 61.6 | 85.2 | 2.7 / 33.1 / 81.0 | moderate | 0.20 | 30.4 / 65.7 / - | - |
| W115 | (b), 40 | 5.2 | 19.7 | **29.9** | 45.9 | 73.4 | not run | large only | 0.26 | 17.2 / 36.1 / 69.2 | - |
| W123 (rule (d) only) | (d) | 1.9 | 86.0 | **99.6** | 100 | 100 | - | (gate-power-3's row stands) | | | |
| R123 (rule (d) only) | (d) | 1.6 | 100 | **100** | 100 | 100 | - | (gate-power-3's row stands) | | | |

Scales: the r columns, rule (d) and the classes are **per row** (they overstate power on the
pooled scale); the IR columns are **pooled** (the guard's scale, power-calib-1); the last column is
**per market** (the cards' formula). Full table with N, N_eff, the 3.19 column and r50 / r80:
`results/gate-power.md`, section "gate-power-4".

- **This lane's rows** (6): median main-rule power at r 1% **70.8%**. Expected passes if every
  gate had r 1%: 4.0 (r 0: 0.3). Observed: none passed its own gate.
- **With gate-power-4 rows** (the aggregate line; all kept rows of gate-power-2, -3 and -4,
  held and withdrawn rows out as in gate-power-custody, **W96 back in** on its open copy after
  held-rows-rebuild-3 (#589): **91 gates**, recomputed from code on 2026-12-15): median main-rule
  power at r 1% **42.3%** (the 85 kept rows before this lane: 42.2%, as #589 has it). Classes
  realistic / moderate / large only 38 / 17 / 36. Expected passes 5.0 / 31.3 / 43.3 / 57.5 / 70.4
  at r 0 / 0.5 / 1 / 2 / 4%. Size above 6% at r 0 on 27 rows. All per-row scale. Earlier
  aggregate lines are unchanged. (The 2026-12-09 version of this line, before W96 came back:
  90 gates, 42.2%.)

## Reading

- **Scale first.** W126's "realistic" class (100% at r 0.5%) comes from the per-row scale. A
  partial R^2 of 0.5% on 17,445 market-months is a pooled IR above 1. On the pooled scale W126
  is weak: about 22% at IR 0.30 (coarse).
- **Pooled IR, post hoc** (tally-4's yardstick, the scale power-calib-1 names). At IR 0.15 no new
  row reaches 50%; W125 comes closest at 42%. At IR 0.30, W125 (76.7%), W128 (65.7%) and W121
  (51.8%) reach 50%.
- **Cards' analytic powers are per market.** W125's card had 0.83 at IR 0.30, W126's 0.759 and
  W127's 0.536. They are not on the pooled scale. Power-calib-1 found the formula conservative on
  its own (per-market) scale and the pooled yardstick about 2.4 times the per-market IR on an
  R106-shaped panel. So a per-market 0.30 is a much larger pooled effect, and the gap between
  these numbers and this lane's pooled column is mostly a matter of scale. No guard is re-cited.

## R1 reading (card amendment 2026-12-15; post hoc)

Amendment pushed before any number of it (e675cf38). Method: `powerscale1`'s, unchanged, on this
lane's six designs. It uses 20,000 shared-phase draws per design, and the first 1,000 are this
lane's draws. The reproduction check (share with t >= 3.19 at r 1% and 4%) equals the recorded
column in all six rows. The real outcome serves as noise. Only the true-position t is used: no
rank and no #284 condition. Pooled per-year IR per r is read two ways: the mean-t yardstick (mean
t shift / sqrt(years), years = the calendar span of the DK periods, as gate-power-2) and the
direct annual Sharpe of the implied portfolio (equal weight per period). Per row the lower power
counts. Critical values: (a) the bar 3.209; (b) c_own, the real-null quantile of the 20,000 draws;
(c) R1's value, the larger of c_own and c_syn. c_syn is `powercalib1.design_power`'s null critical
value on the design's own dose grid, from **100,000** synthetic null draws. It is computed by an
exact dummy projection that equals design_power draw for draw (offline test). Controls are not
carried. Three worker processes, one BLAS thread each, all under the open-audit hook (exit 0), about
4 minutes in all.

| Gate | years | c_own | c_syn | R1 value | IR at r 1%: mean-t / direct | (a) bar 0.15 / 0.30 | (b) c_own 0.15 / 0.30 | **(c) R1 0.15 / 0.30** |
|---|---:|---:|---:|---:|---|---|---|---|
| W121 | 47.0 | 3.40 | 3.54 | 3.54 | 0.55 / 1.25 | 2.7 / 5.3 | 2.0 / 3.8 | **1.5 / 3.0** |
| W125 | 141.0 | 4.51 | 3.50 | 4.51 | 0.33 / 0.30 | 18.1 / 58.3 | 3.5 / 27.6 | **3.5 / 27.6** |
| W126 | 29.8 | 3.67 | 3.68 | 3.68 | 2.14 / 1.66 | 13.8 / 27.4 | 13.2 / 26.4 | **13.2 / 26.4** |
| W127 | 24.0 | 4.34 | 5.04 | 5.04 | 0.69 / 0.50 | 6.8 / 12.9 | 1.9 / 3.7 | **0.7 / 1.4** |
| W128 | 144.0 | 4.74 | 4.15 | 4.74 | 0.20 / 0.08 | 21.2 / 56.3 | 4.2 / 26.3 | **4.2 / 26.3** |
| W115 | 35.5 | 4.30 | 3.74 | 4.30 | 0.26 / 0.19 | 4.2 / 14.5 | 0.7 / 3.5 | **0.7 / 3.5** |

Power in %, lower of the two readings. Both readings per row and the aggregates are in
`results/gate-power.md` ("R1 reading") and `results/gate-power-4.json` (`r1_pooled`).

- **Six rows, lower reading, at IR 0.30:** median 20.9% at the bar, 15.1% against c_own and
  **14.9%** against R1's value. No row reaches 50% against c_own or R1's value. At IR 0.15 the
  medians are 10.3%, 2.7% and **2.5%**.
- **With power-scale-recompute-1's 67 rows** (read as recorded; 73 rows), lower reading at IR
  0.30: median 13.2% at the bar and 3.0% against c_own (recorded 67: 12.8% and 2.6%). R1's value
  is not available for the 67 (no c_syn; follow-up).
- **Short panel:** W127 (24 years) has the highest synthetic value (5.04, above its real-null
  4.34), as R1 (d) expects for a short DK panel.
- **Against the kill-only IR column above:** W126's coarse 22.3% was low. At the bar and on the
  finer grid it is 27.4%, and against R1's value 26.4%. W125 and W128 fall from 76.7% and 65.7%
  (kill-only, |t| >= 2) to 27.6% and 26.3% (R1). These are different rules, not a correction of
  the earlier numbers.
- The guards of W125, W126 and W128 are not re-stated (R1 (c): dated notes only, already written
  by power-scale-recompute-1). Results and counts stand.
- Dated note 2026-12-15 (power-floor-1, #591, after its review): **W126's 26.4% at IR 0.30 (13.2% at
  0.15) is a coarse-grid upper bound.** Its first coarse step (r 0.25%) is at mean-t IR 1.07 with
  93.7% power, and the figure is a linear chord across that step. On a fine r grid (16 points down
  to r 1e-6, the same 20,000 draws, t's equal to the cached ones) W126 has **4.7%** against R1's
  value at IR 0.30 (0.7% at 0.15; lower of mean-t 4.7% and direct 10.4%). The six rows' R1 median
  at IR 0.30 is then 4.1% (was 14.9%). The other five rows are unaffected.

## Rule (d) for W123 / R123 against DECISIONS as merged (2026-12-15)

Checked against `docs/DECISIONS.md` on main 2026-12-15. No new draw was made.

- Rule (d) is rule (b) plus an IAAFT rank <= 2 of 41 plus |t| above the S null's 95% line. Its
  last condition is the kill-only #284 condition (DECISIONS 2026-12-02). So rule (d) can only
  remove passes, as adopted.
- R1 (a): guards are stated on the pooled per-year IR. The rule (d) figures (99.6% / 100% at r 1%)
  are on the **per-row** r scale. They are marked as overstating power, enter no guard and give
  no verdict. Consistent.
- W123 and R123 have no period calendar (daily shared-fit rows). power-scale-recompute-1 lists
  them among the 7 kept rows without a pooled figure. So no R1 reading exists for them here
  either, and none is invented.
- R1 (d) (short-panel DK oversize) does not bear on them: 2,525 and 7,238 daily rows.
- Nothing in DECISIONS names W123 or R123 otherwise. Their recorded results (W123 kill-only pass,
  killed by R123) stand.

## Not run, and why

| Gate | reason |
|---|---|
| weather-2 | its outcome is a cached price file of the old price host (held price bars, P0). The CoS ruling keeps it out: a power simulation on P0 rows is a new computation. Its adapter and draws, made before the ruling was applied, were removed from the code; the cache copies are held, unused |
| W19, W31, W37, seasonal-20y | outcome rows are the held price bars (P0). CoS ruling: out unless an open route exists |
| W3, W16 | card: held price bars (P0) |
| ann-1 | a two-sample Welch test of event windows: no dose column to plant on |
| critical-slowing, W12 | the record gives no regression t |
| W13, W14, W15, W17, weather-1 | the record gives no predicted side (not guessed) |
| rule (d) for W126 | cost (17,445 rows with month effects, about 40-60 minutes on the one worker); its rule (b) power is 100% from r 0.5% |
| rule (d) for W115 | own design: gate-power-3's rule for own-statistic rows |
| 13 held rows, W82 and W90 included | the held-rows lanes own them (#561, #589); W96 was cured by #589 and is back in the aggregate line |
| R36, W50, W53-W55 | withdrawn (P8-origin) |

## Checks

1. Reproduction: the table above. Offline tests (`tests/test_gatepower4.py`) cover the
   rank-checked basis, the two-way build on a synthetic unbalanced panel (adapter and every
   calendar t equal to the gate-style fit within 1e-9, also with a separate dose period), the
   all-draw statistic against `gatenull5.dk_t`, and the rescaled planted dose.
2. The aggregate "before" line reproduces gate-power-custody's kept set (84 rows, median 41.5%
   at r 1%).
3. P8: every run was under the hook, with no refusal (exit 0). The cache files read were the
   gates' own open inputs, plus gate-power-3's captures for W123 / R123.

## Limits

gate-power-2's and -3's limits apply. Rule (b) and rule (a) are upper bounds on each gate's own
rule: the two-way gates also had a joint shared-phase null, which is not carried. The planted
effect is a lag-0 linear effect, and N_eff is summed over markets. The IR readings interpolate
linearly on the r grid. Where the target IR lies below the r 0.5% point they are coarse.

## Follow-ups

- DEEPER: put these rows on the pooled scale with a finer r grid near r 0 (W126, W127, W115), or
  let the pooled-scale lane read them. That lane is separate, per the CoS
  ruling.
- WIDER: W19, W31, W37, seasonal-20y and weather-2 only if an open route for their outcome rows
  appears (CoS ruling). The adapters would have to be rewritten. The held cache copies show how
  they were built.
- R1 aggregates over every kept row need c_syn for power-scale-recompute-1's 67 rows (this lane
  computed it for its six only; about a minute per design with `gatepower4.syn_crit`).
  Done 2026-12-15 by power-floor-1 (#591): 73 kept rows, median 2.0% at IR 0.30 against R1's value. The same lane made
  `pooled_report`'s reproduction check an exact count; the six rows pass it, so "equals" above stands.
- The held rows stay with the held-rows lanes (#561, #589).

## Dated note 2026-12-15 (gate-power-5, #615)

With W97 and W102 back in on their open copies (held-rows-cure-4, #613), the per-row aggregate
line above (91 gates, median main-rule power at r 1% 42.3%) becomes **93 gates, 43.1%**;
expected passes at r 1% 43.3 to 44.6; realistic / moderate / large only 40 / 17 / 36. Per-row r
scale, as before. The R1 column over every kept row (power-floor-1's) is now 75 rows, median 2.2%
at IR 0.30. Details: [`gate-power-5.md`](gate-power-5.md).
