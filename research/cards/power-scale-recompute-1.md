# Card: power-scale-recompute-1 (which IR scale the power tables use; gate-power-2 / -3 on the pooled per-period scale, against the nominal bar and each design's own null critical value)

Methods lane `power-scale-recompute-1`, 2026-12-09 (UTC). Branch from `main` e5ebb488. Descriptive
and **post hoc by construction** (every row is a past gate). No gate, no verdict, nothing
re-scored, **no count change**, no download. Committed and pushed **before any number of this
lane is computed**.

## Why

power-calib-1 (PR #575, not merged when this card was written; read with `git show
origin/power-calib-1:...`, nothing copied) found that the cards' analytic power guard reads IR
**per row** (per market-year: P = Phi(IR x sqrt(N_eff) / 1.08 - z), N_eff in unit-years), while
the 0.15 / 0.30 anchors are Sharpe ratios of a tradable, **pooled** position. CoS ruling
(2026-12-09 about 19:58 UTC, confirmed): the guard is stated on the **pooled per-period portfolio
scale**, computed by simulating the card's own design with the analytic figure beside it, and each
card reports its design's own simulated null critical value; a gate is judged against that value
when it differs from the nominal one.

## Step 1, already read from the code (no number)

Which scale are the IR columns of gate-power-2, gate-power-3 and the custody recompute on?
`research/lib/gatepower2.py`: `ir_at(z, years)` = the mean planted shift of the gate's DK t on the
predicted side (paired within draws, against r 0) divided by `sqrt(years)`, and `years_of(g)` =
the calendar years spanned by the gate's DK **periods** (`pmax - pmin + 1` annual, /4 quarterly,
/12 monthly, /365.25 day ordinals, /52.18 weeks). The number of markets or rows never enters.
`gatepower3.report` and `gpcustody_recompute.ir_of` reuse `gp2.ir_at` / `gp2.years_of`
unchanged (`gatepower3.ir_power` only interpolates power along that IR). This is tally-4's
yardstick (`tally4.py`: IR = delta / sqrt(Y), Y the years of DK periods), the annual IR of the
gate's pooled position as its DK t sees it (mean t = IR x sqrt(years); power-calib-1's pooled
check). **So the three tables' IR columns are already on the pooled per-period scale, not per
row.** Task (2) of the brief (a SUMMARY sentence that the tables overstate power on the pooled
scale) is therefore not triggered; the dated notes say which scale they are on. What these
tables lack is power **at the bar** and against each design's **own null critical value** on
that scale: that is the recompute below.

## Rows (fixed here)

- The **84 kept rows** of gate-power-custody (65 gate-power-2, 19 gate-power-3), i.e. not the 14
  held rows (W48, W51, W63, W66, W73, R73, W78, W82, W83, W90, W96, W97, W102, R99), not R36
  (withdrawn), not W50 / W53-W55 (withdrawn by p8-slip-3). W39 stays in the counts as its "not
  used" row, as in the custody recompute.
- Pooled IR needs a period calendar: the **77 kept rows with a `years` value** in the result
  files get figures; the 7 without (W105, W109, W110, W120, W123, R123, W124) are listed with no
  pooled figure, as in the old IR columns.
- **P8 rule (lane-common).** Each row's design is rebuilt only through `gatepower2.load` /
  `gatepower3.load` (they call `snaps.p8_guard` on the row's cache folder and draw files), only
  for rows the custody audit marked untouched or did not list; a held or withdrawn id is refused by
  this lane's script before any load. The script runs under the audit hook (`uv run python -I
  research/lib/p8audit.py research/lib/powerscale1.py ...`). A refusal stops the run and is
  reported, never worked around. The nine untouched rows whose cached gate-power-2 draws came from
  runs that also read P8 copies beside the row (W58, W74, W91, W95, W98, W99, W100, W101, W108)
  are included (custody: untouched) unless the hook refuses them.

## Method (fixed here)

Per row, from its own gate-power design (adapter as built by gate-power-2 / -3, unchanged):

1. **Draws.** N = **20,000** shared-phase surrogates of the gate's own dose grid
   (`panelpower1.outer_batches(d, "PS", N)`, the design's own seed, so the first 1,000 are
   gate-power-2's draws), the real outcome as noise. Planted grid r = 0, 0.25, 0.5, 1, 2, 4, 8,
   16% (partial R^2, `panelpower1.beta_for`, predicted side), the same draws for every r. Only the
   true-position t is computed (no shifted fits: no rank condition). Statistic: the shared DK fit
   (`panelpower1.dk_lin`), or the gate's own statistic for W79 (`gatepower3.refit_fn`).
2. **Pooled IR** at each r: `gatepower2.ir_at` on these draws (mean planted shift / sqrt(years)).
3. **(a) Nominal bar:** power = share of draws whose predicted-side t >= **3.209** (one-sided z of
   0.10 / 150; 150 mechanisms, "Count after summary-33").
4. **(b) Own null critical value:** c_own = the (1 - 0.10/150) quantile of the predicted-side t
   over the 20,000 r-0 draws (`numpy.quantile`, linear; about 13 draws beyond it, so a noisy
   estimate, said so beside it); power = share of draws with t >= c_own. c_own is used whichever
   side of 3.209 it falls, as the ruling says.
5. **Power at pooled IR 0.15 and 0.30:** linear interpolation in IR along the r grid
   (`gatepower3.ir_power`); "not reached" if IR at r 16% is below the target (listed, out of the
   medians, as in the old columns).
6. Also per row: size at 3.209 (r-0 false-pass rate), null t SD, c_own.
7. **Cost rule:** if a row's first batch projects more than 40 minutes on one worker, that row
   uses N = 5,000 (c_own then rests on about 3 draws: marked "low precision").
8. **Reproduction check:** the share of the first 1,000 draws with t >= 3.19 at r 1% and 4% must
   equal the recorded `bar_family` figures (same draws) within 0.1 point; a row that fails is
   reported and kept out of the aggregates.

CPU: at most 3 worker processes (`multiprocessing`, set explicitly), one BLAS thread each. Per-draw
summaries stay in the local cache (`<cache>/power-scale-recompute-1/`), never committed.

## Aggregates (fixed here)

Over the rows with figures (and split gate-power-2 / gate-power-3): at pooled IR 0.15 and 0.30,
the number reaching the target, rows with power >= 50%, the **median power** and the **expected
passes** (sum of power: the passes expected if every gate had that pooled IR) under (a) and (b),
**beside the old figures** on the same rows: the main rule's (rule (b) / (a), |t| >= 2 with the
rank, an upper bound) power at the same pooled IR from the result files as recorded
(`gpcustody_recompute.ir_of`). Also: median c_own, rows with c_own above 3.209, median size at
3.209.

## Notes this lane writes (no number changes elsewhere)

1. A dated note in `gate-power-2.md`, `gate-power-3.md` and `gate-power-custody.md`: the IR
   columns are on the pooled per-period scale (from the code, above), and where the new figures
   at the bar live.
2. One sentence in this lane's record and in SUMMARY's methods bullet: the short-panel DK t
   over-rejects (about 1% of null draws reach a 3.2 bar on about 22 annual periods:
   power-calib-1's tails, carbon-xc-1 step 1b), so past kill-only passes on short annual panels
   were likelier to be noise than stated; no count change.
3. Dated re-read notes on the guards passed on the per-row scale: W125 (invest-rate-xc-1), W126
   (policy-rate-xc-1), and carbon-xc-1 step 1b's power bar (others found by grepping the cards for
   the re-test guard: country-risk-xc-1, top-share-xc-1, turnover-xc-1 and trilemma-shock-xc-1
   failed or stopped, so nothing to re-read). Each note gives the pooled-scale analytic figure
   P = Phi(0.30 x sqrt(years) - 3.209) (power-calib-1's form) for the card's years, and where an
   earlier gate of the mechanism has a row here, its (a) power at pooled IR 0.30. **Results stand,
   counts unchanged**; whether a guard needs re-stating is the lead's call.

## What would change a reading

Nothing here changes a verdict or a count. If (b) differs much from (a) on short annual rows, the
record says which rows, and that a kill-only pass on such a design was likelier noise.

## Amendment 2026-12-09 (lead's clarification of R1, from the review of #562; written and pushed before any direct-Sharpe number; post hoc with respect to the first recompute, whose numbers had been seen)

Lead: "Pooled IR in R1 means the per-period Sharpe of the tradable portfolio the card's statistic
implies (equal weight per period). Where the design's period sizes are very uneven, mean t /
sqrt(T) and that direct Sharpe differ: a card simulates both, plants the effect on the direct-Sharpe
scale, and the guard uses the LOWER of the two powers."

Added for the same 67 rows, on the same draws (same seeds, so the same surrogates and planted
grid):

1. **The implied portfolio.** At k = 0, x~ = the surrogate dose residualised on the design's
   controls and dummies (the statistic's own projection, `gatenull5.sub(p, 0).q`). Per period t:
   P_t(r) = sum_i x~_it (y_it + beta_r w_it) / sum_i |x~_it| for designs with more than one market
   (equal gross weight per period, dollar-neutral after period effects); for single-series
   designs (M = 1) P_t(r) = x~_t (y_t + beta_r w_t) (the linear timing position; all periods have
   one row). Periods with no row are skipped.
2. **Direct pooled IR** at each r: the mean over draws of [Sharpe(P(r)) - Sharpe(P(0))], Sharpe =
   mean / SD of P_t times sqrt(periods per year), periods per year = periods with rows / years.
3. **Power on the direct scale:** rules (a) and (b) unchanged (the same t and c_own), interpolated
   at direct IR 0.15 and 0.30 (linear in IR).
4. **Lower of the two:** per row and rule, min(power at mean-t IR, power at direct IR); the
   aggregates (median, rows >= 50%, expected passes) are reported for the direct scale and for
   the lower of the two, beside the first recompute. A row whose direct grid does not reach the
   target is "not reached" on that scale and its "lower" figure is the mean-t one only if the
   direct one is missing (marked).
5. Same CPU cap (3 workers), same audit hook, per-draw Sharpes in the cache only.
