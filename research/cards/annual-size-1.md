# Card annual-size-1: size and power of the pre-1939 JST world gate rules for persistent annual doses

Lane `annual-size-1` (2026-12-02, UTC; DEEPER methods lane, simulation). Methodology study: no
strategy, no backtest, no new gate, **no verdict changes, nothing adopted** (descriptive only).
**Card written and pushed before any number of this lane is computed.**

## Question

wide-41 (W68, #295) and wide-42 (W69, #300) gated world doses on JST 1880/1889-1934 with
overlapping 3-year outcomes (37 and 46 rows, a gap 1910-1918, one era step between pre-war and
interwar). Because no dose exists before the gate, both used an **outcome-forward
shifted-calendar** family (the true dose years t against out(t+k+2), controls of t+k,
k = 3..42; outcome years reach 1980) and, at dose acf1 >= 0.8, also 40 **IAAFT** surrogates of
the gate-span dose ("both"). W69's IAAFT null had SD 3.95 and 62% of |t| >= 2; its forward
null leaned hard (median -1.51). For persistent doses (acf1 0.70-0.95) on these designs:

1. What is the size (false-pass rate under no effect) of (i) the NW t alone (|t| >= 2 and
   one-sided t >= 2 on the predicted side), (ii) t plus rank <= 2 of 41 among the
   outcome-forward calendars, (iii) t plus rank <= 2 of 41 among IAAFT surrogates, (iv) t plus
   both ranks, and (v) the status-quo rule (ii if the dose's gate-span acf1 < 0.8, else iv)?
2. How do the sizes move with a pre-war/interwar step in the dose's mean, which lines up with the
   real outcomes' own era shift (W68's dry run: outcome 0.38 SD lower after 1914; W69's: 1.27 SD
   higher)?
3. What power do these rules have against W68- and W69-sized effects?

Not redone: gate-null-2 (#207) simulated shifted calendars vs phase surrogates on long monthly
designs (T 300-600); gate-null-4 a post-2008 regime break on 1991-2024 monthly US rows;
gate-null-5 slow panel doses; gate-null-6 weekly spike doses; acf-rule-1 the acf trigger. None
simulated the outcome-forward calendar (wide-41's variant) or a 37-46-row annual design with a
WWI gap and an era step; this card does.

W62 and W65 (named in the lead's brief) are post-1950 designs (66-69 rows, one-year outcome,
ordinary earlier-dose calendars, acf1 0.42/0.65); they are not simulated here. The nearest cell
is phi 0.70 without a step; the record says so and does not extrapolate.

## Data and code

No new download. Cached JST R6 only (`JSTdatasetR6.xlsx`, CC BY-NC-SA 4.0: statistics only).
Code `research/lib/annualsize1.py` (pure functions plus a cached-data runner), offline tests
`tests/test_annualsize1.py`. Reused: `wide41.window_mean/controls/fit_forward`, `wide36.fit`,
`wide36.world_mean`, `jstgates1` drop list, `gatenull2.iaaft_surrogates`, `gatenull4.nw_t_cols`
(the vectorised copy of `gatepower.dk_fit`, tested here again against `wide41.fit_forward` on
synthetic data with the WWI gap and the forward shift). `wide42.py` is taken unchanged from
branch `wide-42` (PR #300, not merged at the start) for the real W69 dose (cell R below).

## Design

**Outcomes (real, fixed, rebuilt exactly as the gates did):**

- O68: mean equal-weight JST world log return of equities minus government bonds over t+2..t+4;
  controls Y(t+1), Y(t), world GDP growth of t; NW 3; gate dose years 1889-1934 (37 rows);
  the gate's predicted sign b < 0.
- O69: the same shape with government bonds minus bills; dose years 1880-1934 (46 rows); the
  gate's predicted sign b > 0.

Check before any simulation: the rebuilt designs reproduce the gates' dry-run counts (37 / 46
rows; forward-calendar rows 26-35 / 35-44). If not, stop and say so.

**Doses (synthetic, independent of the outcome):** AR(1) with unit marginal SD (stationary
start) on dose years from the gate's first year to 1976 (forward calendars need doses only on
the gate span; the later years exist only to carry a planted effect into the forward outcomes,
see power), phi in {0.70, 0.80, 0.90, 0.95}, plus an era step of delta in {0, +1.5} AR SDs on
dose years >= 1914 (about the size of W68's and W69's 1.1-1.2 gate-row SD steps once the step
itself is in the SD; the record prints the realised step on gate rows and the realised gate-span
acf1, which the step raises). 2 outcomes x 4 phis x 2 steps = 16 null cells.

**Cell R (real-dose spectrum, shown):** the dose of each draw is a fresh IAAFT surrogate of the
real gate-span dose (W68's B on O68, W69's B on O69): their values and spectrum, random timing.
**No real dose is fitted against the real outcome at the real alignment in this lane**; the real
B series are built only to be resampled. Null only (no dose exists after 1934 to carry a planted
effect into the forward outcomes). 2 null cells.

**Per draw:** the true t (dose(t) on out(t+2)), 40 outcome-forward calendars (k = 3..42, same
rows logic as `wide41.fit_forward`, NaN t skipped as in the gates' ranks), 40 IAAFT surrogates
of the draw's gate-span dose (`gatenull2.iaaft_surrogates`, 100 iterations), all through one NW
statistic. Ranks as the gates count them (strict: 1 + number of placebo t beyond the true t on
the predicted side).

**Draws and seeds:** 2,000 per null cell (MC SE of a 5% rate about 0.49 points), 1,000 per
power cell (SE of 50% about 1.6 points). numpy `default_rng([4310, cell fields])`; fixed in the
code before the first run. MC SEs printed next to every rate.

**Power (planted-signal controls, protocol.md rule; `control` rows in tries.md):** on the AR
cells, the regression's outcome becomes y3(t+2) + beta z(t) for every dose year t to 1976 (so
the forward calendars see the echo of a real effect through the dose's persistence), z the dose
standardised on the gate span, controls unchanged. beta in the gate's predicted sign at 1x and 2x
the gate's own estimate per dose SD: O68 -0.0225 log points a year (W68: -0.102 x 0.221), O69
+0.0182 (W69: +0.101 x 0.180). 2 outcomes x 4 phis x 2 steps x 2 sizes = 32 power cells. The
W69 estimate is itself suspect (it failed its IAAFT rank); "W69-sized" means only "an effect of
that slope".

## What is reported (fixed now)

Per cell and per predicted sign (b < 0 and b > 0 for nulls; the gate's sign for power): the rate
of (i) one-sided t, and |t| >= 2 (two-sided, once per cell); (ii) F = t and forward rank <= 2;
(iii) I = t and IAAFT rank <= 2; (iv) B = t and both; (v) SQ = status quo by the acf rule;
rank-only rates for F and I; the share of draws whose gate-span acf1 >= 0.8; mean forward-null
and IAAFT-null SD and median; the realised step (gate-row Delta / SD) and acf1.

## Labels (descriptive, fixed now; no rule is adopted by this lane)

- Nominal rank level 2/41 = 4.9%. A rule **keeps its size** in a cell if its false-pass rate is
  <= 7.3% (gate-null-2's mis-size line), **oversized** above it; for the step cells the two signs
  are labelled separately (the step's favoured sign is the one the real era shift favours: O68
  b < 0, O69 b > 0 with an upward dose step).
- A power gap between two rules is **material** if > 5 points (#207's line).
- No verdict changes: W68 and W69 stay FAIL, R68/R69 stay not run, whatever the table says.

## Guess (before any number)

NW t alone oversized everywhere at phi >= 0.8 (one-sided 10-25%). Forward rank alone oversized
with persistence (neighbouring k echo the true pairing) but F with the t condition near 5-9%.
IAAFT-alone near nominal without a step (it matches the AR spectrum) and "both" 2-4%. With the
step, the favoured sign's F and I both oversized (neither family keeps the dose's step aligned
with the outcome's 1914 shift: the forward calendars move the outcome, IAAFT moves the step),
"both" 6-12%; the disfavoured sign under 1%. Power at 1x: 15-35% for "both", lower at phi 0.95;
at 2x 40-70%.
