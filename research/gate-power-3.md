# gate-power-3: 20 more gates in the power table; the new rows look like gate-power-2's (median 36% power at r 1%, most "moderate" or "large only"), and R106, the gate the re-test rule leans on, has 52% at r 1% and about 71% at IR 0.30 (post hoc; simulated upper bound, against the analytic 0.89)

**Custody (gate-power-custody, 2026-12-09):** a run-time audit found 15 rows whose capture read
P8-origin copies after #406 on the row's own path. **Held** (figures below kept, marked here, out
of every aggregate until an open copy is on disk and a cure lane rebuilds them): W48, W51, W63,
W66, W73, R73, W78, W82, W83, W90, W96, W97, W102, R99. **Withdrawn** (no open route): R36.
W50 and W53-W55 are withdrawn by p8-slip-3. The aggregates below are as first recorded; the
recomputed ones (65 gate-power-2 rows: median 46.3% at r 1%, 17 of 65 above 6% at r 0, classes
29 / 10 / 26, expected passes 3.1 / 21.7 / 30.7 / 41.2 / 50.2, rule (d) median 28.6%; 19
gate-power-3 rows; all 84 kept rows 41.5%) and the audit table are in
`research/gate-power-custody.md`.

**Verdict, plainly:** the gates gate-power-2 could not re-run were no stronger than the ones it
did. Of 20 new rows, 4 could have passed an effect of realistic size on the card's reading, and two
of those four (W123 and R123, daily rows) only because a partial R^2 of 1% on thousands of days is
a very large effect. A third (W64) owes its class to a t that is far too large under no effect. R106
stays the strongest gate of its mechanism, so the re-test rule's call on trilemma-shock-xc-1 does
not change.

Method / meta lane `gate-power-3`, 2026-12-09 (UTC; descriptive, **post hoc by construction**;
desktop cache). Branch `gate-power-3` from `main` b91da7df, PR #518. The WIDER follow-up of
`gate-power-2` (#489). Research only: no strategy, no new gate, **nothing re-scored, no verdict or
count change, nothing adopted**. No download (0 bytes; network blocked in-process). Held price
bars (P0) were not needed for any gate run here. Per-draw summaries in the local cache
(`gate-power-3/`).

- Card [`cards/gate-power-3.md`](cards/gate-power-3.md), pushed before any number (2c43e772).
- Code: `research/lib/gatepower3.py` (imports `gatepower2` unchanged; adds a capture that also wraps
  a gate's own fit, an own-statistic adapter and a two-way market split), records
  `research/results/gate-power-3-records.json`, offline tests `tests/test_gatepower3.py` (7).
- Table: a new section appended to [`results/gate-power.md`](results/gate-power.md)
  (gate-power-2's part unchanged), numbers in `results/gate-power-3.json`.
- Machine: at most 4 processes, one BLAS thread each; rule (b) seconds per gate, rule (d) a few
  minutes per gate.

## What was done

1. **Capture** of 18 gate entries (the 13 merged gates, R36 and W61 through their own subcommands,
   and the five HC1 event gates and W79 with their own fit wrapped); W106 / R106, W114, W64 and
   R64 reuse gate-power-2's captures.
2. **Record match and adapter** as gate-power-2 (record t within 0.005, adapter t equal to the
   captured t within 1e-6, own placebo t's within 0.01). All 20 rows reproduce: adapter t equals
   the captured t to about 1e-12 and every kept placebo to about 1e-11 or better.
3. **Own statistic** (W105, W109, W110, W120, W124: the HC1 OLS `polsurp1.ols_hc1`; W79: its own
   Newey-West `spreadunseen1.nw`): every t, true, shifted and drawn, is the gate's own function on
   the design with the dose replaced and y + beta w.
4. **Two-way** (W64, R64: year dummies holding the constant, first-dropped market dummies): split
   into markets plus period-dummy controls; the t reproduces.
5. **Draws and rules** exactly as gate-power-2: 1,000 shared-phase draws per r, r 0 .. 4%, rule (b)
   with at least 20 recovered shifts, rule (a) otherwise; rule (d) for the shared-fit rows (W123 /
   R123's daily rule (d) was stopped unfinished after about 10 minutes for cost and is shown `-`).

## Step 0: why gate-power-2 found no fit with the record t (R36, W61, R106)

- **R106**: a sign convention, not a missing fit. money-growth-1 feeds jstgates1's machinery the
  negated dose (z = -d, so that jstgates1's "b < 0" means "money growth predicts higher returns")
  and flips the printed signs back. The fit itself has t **+1.0852** on the feed, which the record
  prints as t -1.09 (predicted > 0). gate-power-2 searched for -1.09 and found the nearest -1.10.
  With the record read on the feed (t +1.09, predicted < 0) the gate's own call (1,095
  country-years, 15 markets, 88 years) reproduces, with 25 of its earlier-dose calendars.
- **R36** and **W61**: the gate is run through a subcommand of its module (`wide22.py r36`,
  `wide35.py w61`), and gate-power-2 captured only the default entry (W36's and W60's runs).
  Captured through their own entries both reproduce (t -0.3197 and +0.6918; 40 shifts each).
  R36's run also needed the gitignored `research/macro.local.json` (cache root only), copied
  into the worktree, not committed.

## Result (main rule; full table appended to `results/gate-power.md`)

| Gate | rows | main rule | size r 0 | power r 1% | power r 4% | rule (d) r 1% | class |
|---|---|---|---:|---:|---:|---:|---|
| R106 | 1,095 country-years | (b), 25 shifts | 2.8 | **51.6** | 97.8 | 45.3 | realistic |
| R36 | withdrawn (P8-origin, p8-exit-1) | | | | | | |
| W61 | 405 months | (b) | 4.2 | 17.6 | 39.2 | 10.2 | large only |
| W64 | 1,056 market-years | (a) | **28.7** | 63.8 | 89.6 | 30.0 | realistic (size artefact) |
| R64 | 157 market-years | (a) | 11.6 | 31.0 | 53.8 | 10.7 | large only |
| W112 | 151 months | (b) | 5.6 | 11.2 | 20.0 | 4.9 | large only |
| W114, R114, W117, R117 | 2,486-2,873 country-months | (a) | 11-17 | 34-42 | 56-71 | 10.0-13.5 | large only |
| W118 | 2,034 market-months | (b) | 10.4 | 40.9 | 80.4 | 22.2 | moderate |
| W122 | 527 months | (a) | 9.7 | 23.6 | 46.5 | 6.6 | large only |
| W123, R123 | 2,525 / 7,238 days | (b) | 2.5 / 1.8 | 99.7 / 100 | 100 | not finished | realistic (daily rows) |
| W105, W109, W110, W120, W124 | 222-334 events | (a), own HC1 | 1.9-3.1 | 30-47 | 87-96 | not run | moderate |
| W79 | 457 months | (b), own NW | 4.9 | 21.7 | 45.0 | not run | large only |

- **Classes (this lane's 20)**: realistic 4 (R106, W64, W123, R123), moderate 7, large only 9.
  Median main-rule power at r 1%: **36%** (gate-power-2's 83: 46%; all 103: 42%).
- **Expected passes** (sum of the main-rule power): if all 20 gates had a true effect of r 1%,
  about 8.4 would pass (14.7 at r 4%); with no effect at all, about 1.5 would pass by chance
  (raised by the oversized rule (a) rows). Observed: 3 passed their own gate (W114, W117, W123,
  kill-only passes), each then killed by its replication; no real pass. A rough comparison only
  (the gates' own rules are not the simulated main rule): 3 is nearer the 1.5 of no effect than the
  8.4 of an r 1% effect everywhere. Over all 103 rows: 5.6 at r 0, 47.0 at r 1%.
- **Post hoc, IR yardstick** (gate-power-2's table; not on the card's classes): at IR 0.15 no new
  row reaches 50% (median 24% over the 13 rows with a calendar span); at IR 0.30, 2 of 12
  (W64, R106).

## R106 and the re-test rule

R106 on gate-power-2's method: rule (b) power **51.6% at r 1%** (rule (d) 45.3%), 97.8% at r 4%;
r 1% is an annual IR of 0.23 on tally-4's yardstick (96 years), so post hoc its power is **about
26% at IR 0.15 and about 71% at IR 0.30** (interpolated on its own r grid; an upper bound on its own
rule, which also had an AR(1) bootstrap). trilemma-shock-xc-1 used the analytic **0.89** at IR 0.30.
The two differ in method (the simulation keeps the real outcome as noise, the real dose's spectrum
and the shifted-rank condition; the analytic number assumes a clean t on N_eff), not in the
conclusion: either way R106 is the mechanism's best earlier gate, and the rule's "at least twice the
best earlier gate" cannot be met by any design (2 x 0.71 > 1). The re-test rule itself is not
touched here; which power number a guard should cite is a call for the lead (follow-up below).

## Reading the new rows

- **Size problems on rule (a) rows.** W64 (28.7% false passes at r 0), W117 (17%), R117 (16%),
  W114 (12%), R64 (12%), R114 (11%) and W122 (10%) have oversized DK t's on these designs; their
  own gates used a permutation or joint shared-phase null for exactly this reason, which this
  method does not carry over (rule (a) only). Their power columns overstate what the gates could
  do; W64's "realistic" class is mostly this size (power minus size about 35 points at r 1%;
  its rule (d), whose nested-S line corrects the size to 4.9%, gives 30.0% at r 1%).
- **Daily rows.** W123 / R123 behave like W40 / W18 in gate-power-2: a partial R^2 of 0.5% on
  2,500-7,200 daily rows is a huge per-day effect, so 100% power says nothing about a plausible
  effect.
- **Event gates** (the HC1 rows): 30-47% at r 1% by rule (a), an upper bound because their shifted
  calendars move the outcome windows, not the dose (no shift family recoverable) and their
  same-weekday draws are not applied.
- W112 (151 months, a kill-only-looking t -3.21 that failed its surrogate rank) had about 11%
  power at r 1%: its strong t was not something its design could produce often under a true effect
  of that size.

## Not re-run, and why

- **W121, W125**: the captured fit is a two-way within-transformed design (no constant, no dummies,
  no market id in the call), so the dose grid cannot be rebuilt from the capture. W125's card already
  showed an analytic power (0.83 at IR 0.30). Needs an adapter on the gates' own row builders.
- **W115**: its own DK fit with market-specific control slopes on a row object (`lendstd1.fit`) is
  not wrapped here.
- **15 early own-statistic gates** (ann-1, critical-slowing, W3, W12-W17, W19, seasonal-20y,
  weather-1, weather-2, W31, W37): not run in this lane (the card's stop rule: the lane's time went to
  the merged gates, step 0, the two-way and the HC1 / NW adapters first). Several have no regression
  t or no predicted side in the record at all; W3 / W16 read the held bars (P0, reproduction only,
  allowed). No number is estimated for them.
- Skipped by the card: W20 / W21 (code stops on the held bars), W70 / W76 / R76 (quarantined input;
  tally-6's rule (d) at r 1%: 23.3 / 16.1 / 19.3%), W80 / W81 (snapshot not on this machine).

## Checks

1. Reproduction: 20 of 22 attempted ids reproduce the record t (within 0.005) and the adapter
   reproduces the captured t to about 1e-12; kept placebo gaps at most 1.3e-11 (W118).
2. Own statistic: `hc1_t` equals `polsurp1.ols_hc1` and the NW shim equals `spreadunseen1.nw` on
   random data (tests); the adapter's t through the gate's own function reproduces the captured t.
3. Two-way: the split is tested on W64's layout (tests); W64 and R64 reproduce their t.
4. Tests: `tests/test_gatepower3.py` (7) plus `tests/test_gatepower2.py`, `tests/test_no_downloaded_data.py`.

## Limits

gate-power-2's limits all apply (rule (b) / (a) are upper bounds; a lag-0 linear planted effect; N_eff
summed over markets). In addition: rule (a) on rows whose gate used a permutation or joint null
inherits the DK t's oversize; the HC1 event rows treat the event sequence as the time axis for the
surrogates; rule (d) was not run for the own-statistic rows.

## Follow-ups

- WIDER: adapters on the row builders of W121 / W125 (within-transformed two-way) and W115; the 15
  early own-statistic gates (most need a dose definition first: several records give no t or side).
- DEEPER (lead's call): the re-test guard cites analytic power; for R106 the simulated upper bound
  at IR 0.30 is 0.71 against the analytic 0.89. A guard could state both, or fix one method.

## Scale note (power-scale-recompute-1, 2026-12-09)

**Which IR scale the IR columns here are on, read from the code: the pooled per-period scale,
not per row.** `research/lib/gatepower2.py`: `ir_at` divides the mean planted shift of the gate's
DK t (predicted side, paired within draws) by `sqrt(years)`, and `years_of` is the calendar years
spanned by the gate's DK periods; the number of markets or rows never enters. gate-power-3
(`gatepower3.report`, `ir_power`) and the custody recompute (`gpcustody_recompute.ir_of`) reuse
these two functions unchanged. This is tally-4's yardstick: the annual IR of the gate's pooled
position as its DK t sees it (mean t = IR x sqrt(years)), the scale of the 0.15 / 0.30 anchors
and of the CoS ruling R1 of 2026-12-09 (`docs/DECISIONS.md`, power-calib-1, #575). So these
columns do **not** overstate power on the pooled scale the way a per-row reading would. One
caveat from #575's review: on 22-24 periods the DK-t yardstick runs about 15% above the true
Sharpe of the pooled position, so on short panels an IR read here is a slightly high reading of
the true pooled Sharpe (power at a true pooled IR is a little lower than the column says).
The per-row (market-year) scale belongs to the cards' analytic guard formula. What the
columns give is the gate's kill-only rule (|t| >= 2 with the rank, an upper
bound), not power at the bar. Power at pooled IR 0.15 / 0.30 at the bar (3.209) and against
each design's own null critical value from 20,000 real shared-phase surrogates (R1 (b)'s
real-null value; R1's synthetic value is a floor under it, not computed there), for the kept rows:
`research/power-scale-recompute-1.md`. On the direct per-year Sharpe of the implied portfolio (the lead's clarification of R1, a
dated note under R1 in `docs/DECISIONS.md`) the mean-t yardstick reads far high for sparse event
and single-series rows (IR at r 1%: W40 8.09 against 0.49, W18 8.99 against 1.46, W118 0.60
against 0.10; the weekly W84, W85, W87) and low for the survey panels (W114, R114, W117, R117);
median power at the bar at pooled IR 0.30 falls from 15.9% to 12.8% on the lower of the two
readings (`research/power-scale-recompute-1.md`, section 2b). Nothing here is re-scored; counts unchanged.
