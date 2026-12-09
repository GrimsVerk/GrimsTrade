# gate-power-4: six more open gates in the power table. The two-way designs W121, W125, W126 and W127 had real power on the table's per-row scale, W128 moderate and W115 large only. W123 / R123 pass rule (d) in almost every draw at r 1%. On the pooled IR scale, which the guard now uses, no new row reaches 80% at IR 0.30 (post hoc)

**Verdict, plainly:**
- The two-way gates W121, W125, W126 and W127 could see an effect of r 1% (partial R^2 per row):
  power by rule (b) was 91.5%, 83.5%, 100% and 58.0%. W128 had 40.9% ("moderate"). W115
  had 29.9% ("large only"). Read on
  the pooled scale the guard now uses (post hoc), these gates are weaker. At a pooled IR of 0.30
  they had 22-77% power: W125 76.7%, W128 65.7%, W121 51.8%, W115 36.1%, W127 24.8% and W126
  22.3%. The W126 and W127 figures are coarse readings and likely too low.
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

- Code: `research/lib/gatepower4.py` (two-way row capture and adapter, W115's design, the
  own-statistic path for early gates, runs, report), records
  `research/results/gate-power-4-records.json`, offline tests `tests/test_gatepower4.py` (7).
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
3. **Early own-statistic gates: none reported.** The adapters for W19, W31, W37 and weather-2
   (each gate's own HC1 or Newey-West function wrapped) are in the code. But every cheap
   candidate reads the held price bars (P0) for its outcome: W19, W31, W37 and seasonal-20y
   through the harness, and weather-2 through a cached file of the old price host. This lane
   does not count a power simulation, which uses those rows as the noise of new draws, as a
   reproduction. So all of them stay out, as the card did for W3 / W16. weather-2's adapter had
   been built (t reproduced) and its draws run before this was applied to it. No figure of it is
   reported or kept in a committed file.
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
- **With gate-power-4 rows** (the aggregate line; all kept rows of gate-power-2, -3 and -4:
  **90 gates**, held and withdrawn rows out as gate-power-custody): median main-rule power at r 1%
  **42.2%** (custody's 84 kept rows: 41.5%, reproduced here). Classes realistic / moderate /
  large only 37 / 17 / 36. Expected passes 4.9 / 30.9 / 42.7 / 56.6 / 69.5 at r 0 / 0.5 / 1 / 2 /
  4%. Size above 6% at r 0 on 27 rows. All per-row scale. Earlier aggregate lines are unchanged.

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

## Not run, and why

| Gate | reason |
|---|---|
| weather-2 | its outcome is a cached price file of the old price host (held price bars, P0); adapter built and draws run before this was applied; no figure reported |
| W19, W31, W37, seasonal-20y | outcome rows are the held price bars (P0, reproduction only); a power simulation is not counted as a reproduction here |
| W3, W16 | card: held price bars (P0) |
| ann-1 | a two-sample Welch test of event windows: no dose column to plant on |
| critical-slowing, W12 | the record gives no regression t |
| W13, W14, W15, W17, weather-1 | the record gives no predicted side (not guessed) |
| rule (d) for W126 | cost (17,445 rows with month effects, about 40-60 minutes on the one worker); its rule (b) power is 100% from r 0.5% |
| rule (d) for W115 | own design: gate-power-3's rule for own-statistic rows |
| 14 held rows, W82 and W90 included | held-rows-rebuild-1 (#561) owns them |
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
- WIDER: W19, W31, W37, seasonal-20y and weather-2 if the lead counts a power simulation on held
  P0 rows as reproduction use (one line of local config; the adapters are in place).
- The held rows stay with held-rows-rebuild-1 (#561).
