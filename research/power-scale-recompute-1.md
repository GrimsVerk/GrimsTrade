# power-scale-recompute-1: the power tables' IR columns were already on the pooled per-period scale; at the bar and on that scale the kept gates had a median power of about 16% at IR 0.30 (5% at 0.15), and against each design's own null critical value about 5% (1%); on the lower of the mean-t and direct-Sharpe readings (the lead's clarification of R1) 13% (4%) and 3% (1%)

Methods lane `power-scale-recompute-1`, 2026-12-09 (UTC). Branch from `main` e5ebb488, PR #578.
Card [`cards/power-scale-recompute-1.md`](cards/power-scale-recompute-1.md), pushed before any
number (216b4de2). **Post hoc by construction** (every row is a past gate): no gate, no verdict,
nothing re-scored, **no count change** (150 mechanisms, 132 gates, ten kill-only passes; bar
0.10 / 150, z 3.209), no download. CPU: 3 worker processes, one BLAS thread each, under the
audit hook. Context: power-calib-1 (PR #575, merged 2026-12-09 23:10 UTC while this lane ran; read before its merge with `git show`, nothing copied)
and the CoS ruling R1 of 2026-12-09 (about 19:58 UTC; `docs/DECISIONS.md`, with the lead's dated note on the direct Sharpe below it, added by this lane): the guard is stated on the pooled per-period
portfolio scale, and each card reports its design's own simulated null critical value.

- Code: `research/lib/powerscale1.py`; tests `tests/test_powerscale1.py` (8, offline).
- Numbers: [`results/power-scale-recompute-1.md`](results/power-scale-recompute-1.md) / `.json`.
  Per-draw t's in `<cache>/power-scale-recompute-1/` (not committed).

## Verdict, plainly

1. **The IR columns of gate-power-2, gate-power-3 and the custody recompute are on the pooled
   per-period scale**, not per row (read from the code: section 1). They do not overstate power on
   the scale of the CoS ruling the way a per-row reading would. The per-row scale is the cards'
   analytic guard formula. On the direct per-year Sharpe reading (point 4, section 2b) the
   mean-t yardstick reads far high for sparse event and single-series rows (IR at r 1%: W40 8.09
   against 0.49, W18 8.99 against 1.46, W118 0.60 against 0.10; the weekly W84, W85, W87) and low
   for the survey panels (W114, R114, W117, R117); median power at the bar falls 15.9% -> 12.8%
   on the lower of the two.
2. **At the bar, on that scale, the gates were much weaker than the old columns read.** Over the
   67 kept rows that could be rebuilt (77 with a period calendar, less 10 whose cached draws the
   code gate refuses), at a pooled IR of 0.30: median power **36.5%** on the old column (the
   kill-only rule |t| >= 2 with the rank, 60 rows reaching the IR), **15.9%** at the bar 3.209
   (rule (a)), **5.0%** against each design's own null critical value (rule (b)). At IR 0.15:
   20.2% / **5.2%** / **1.2%**. If every gate had carried a pooled IR of 0.30, about **12.3**
   passes at the bar would have been expected (6.3 against the designs' own critical values),
   against 22.4 kill-only passes on the old column; at IR 0.15, 4.2 (1.4) against 13.7. One gate
   of 67 (W35, 153 years of monthly rows) had 50% at the bar at IR 0.30.
3. **The designs' own (real-null) critical values are above the nominal bar in 60 of 67 rows** (median
   3.99, range 2.42-10.68): under no effect the DK t reaches 3.209 in a median 0.5% of draws (8 x
   the nominal 0.067%); summed over the 67 rows, about 1.1 false passes at the bar against 0.04
   nominal. Short panels are worse (under 25 years of periods: median c_own 4.24, size 0.95%).
4. **Direct Sharpe (card amendment, the lead's clarification of R1):** read on the per-period
   Sharpe of the portfolio each statistic implies (equal weight per period) and taking, per row,
   the LOWER of the two powers, the medians at pooled IR 0.30 are **12.8%** at the bar and
   **2.6%** against the own critical value (IR 0.15: **4.1%** and **0.7%**); expected passes at
   IR 0.30 9.8 and 5.2. No row reaches 50% at the bar on the lower reading (section 2b).
5. **Guards passed on the per-row scale fail on the pooled one** (W125 0.558, W126 0.058,
   W128 0.469, carbon-xc-1 0.036-0.088 at IR 0.30); the stopped step-1 guards still fail. Results stand, counts unchanged (section 4).
6. Plainly: the record's "0 real passes in 132 gates" says even less about small effects than
   gate-power-2 said. At a realistic live pooled IR of 0.15 a typical gate had about a 1-5%
   chance of clearing the bar. Nothing is re-scored and no count changes.

## 1. Which scale the tables are on (from the code)

`gatepower2.ir_at` divides the mean planted shift of the gate's DK t (predicted side, paired
within draws) by `sqrt(years)`, and `gatepower2.years_of` is the calendar years spanned by the
gate's DK periods; the number of markets or rows never enters. gate-power-3 and the custody
recompute reuse both functions unchanged. This is tally-4's yardstick: the annual IR of the
gate's pooled position as its DK t sees it (mean t = IR x sqrt(years); #575's review: on 22-24
periods this yardstick runs about 15% above the true pooled Sharpe, so short-panel IRs read a
little high). **So the IR columns of
gate-power-2, gate-power-3 and gate-power-custody are on the pooled per-period scale, not per
row**; they do not overstate power on that scale the way a per-row reading would (but see
section 2b: on the direct per-year Sharpe the mean-t yardstick reads far high for sparse event
and single-series rows and low for the survey panels), and the SUMMARY / layman-guide sentence the
brief asked for in the per-row case is not needed. The per-row (market-year) scale is the cards'
analytic guard formula (P = Phi(IR x sqrt(N_eff) / 1.08 - z), N_eff in unit-years). A dated
note saying this is appended to each of the three records.

What the old columns give is the gates' kill-only rule (|t| >= 2 with the shifted rank, an
upper bound), not power at the bar. That is what the recompute adds.

## 2. The recompute (card method, as run)

Per row, from the gate-power-2 / -3 design (adapter unchanged): 20,000 shared-phase surrogates
of the gate's own dose (the design's own seed: the first 1,000 are gate-power-2's draws), the
real outcome as noise, planted r = 0, 0.25, 0.5, 1, 2, 4, 8, 16%; true-position t only (the shared
DK fit; W79 its own Newey-West). Pooled IR per r = mean planted shift / sqrt(years). (a) share
with t >= 3.209; (b) share with t >= c_own, the (1 - 0.10/150) quantile of the 20,000 null t's.
Power at pooled IR 0.15 / 0.30 by linear interpolation in IR. In the terms of CoS ruling R1
(`docs/DECISIONS.md`), c_own is the **real-null
critical value** (real outcome, the gate's own dose, 20,000 >= 15,000 surrogates); R1's synthetic
design value (`powercalib1.design_power`, 100,000 draws) is a **floor** under it and a gate is
judged against the larger of the two. The floor is not computed here, so (b) can only fall if it
were added. The cost rule (40 minutes) never
bound: the two daily panels took about 4 minutes each.

**Reproduction:** in all 67 rows the share of the first 1,000 draws with t >= 3.19 at r 1% and
4% equals the recorded `bar_family` figures exactly.

**Rows not computed.** 7 kept rows have no period calendar (W105, W109, W110, W120, W123, R123,
W124; no pooled figure before either). 10 kept rows were refused by the code gate when their
design was loaded: W56 and W74 (gate-power-2's draws refused since p8-slip-3) and the eight of
`snaps.GP2_UNTOUCHED_P8_RUN` (W58, W91, W95, W98, W99, W100, W101, W108: untouched by the custody
audit, but their capture runs also read P8 copies, and gate-power-cure-1's rulings refuse their
cached designs). As the card says, a refusal is reported, not worked around; their recorded
figures stand.

| set (rows) | pooled IR | old: main rule, median (expected; rows reaching) | (a) bar 3.209: median (expected) | (b) own c_own: median (expected) |
|---|---:|---|---|---|
| gate-power-2 (55) | 0.15 | 19.3% (10.8; 55) | 4.4% (3.1) | 1.3% (1.3) |
| gate-power-2 (55) | 0.30 | 34.3% (18.0; 49) | 15.3% (9.7) | 5.5% (5.7) |
| gate-power-3 (12) | 0.15 | 24.6% (2.9; 12) | 7.8% (1.2) | 0.6% (0.1) |
| gate-power-3 (12) | 0.30 | 37.5% (4.4; 11) | 18.6% (2.5) | 2.2% (0.6) |
| **all (67)** | **0.15** | **20.2% (13.7; 67)** | **5.2% (4.2)** | **1.2% (1.4)** |
| **all (67)** | **0.30** | **36.5% (22.4; 60)** | **15.9% (12.3)** | **5.0% (6.3)** |

On the same 60 rows the old column reaches at IR 0.30 (added after the first look, presentation
only): (a) 15.2% (10.4), (b) 4.8% (5.5). Rows with power >= 50% at IR 0.30: old 10, (a) 1, (b) 1
(W35 both: 65.5% / 89.1%; its own c_own is 2.42, below the bar). The old figures are the custody
recompute's IR figures restricted to these 67 rows (65 + 19 kept rows recorded 19.8% / 36.6% at
IR 0.15 / 0.30). Seven rows have c_own below 3.209 (W35 2.42, W68 2.67, R32 2.88, W103 3.02, W32
3.07, W41 3.17, W106 3.18), where (b) is the higher of the two. Every row:
`results/power-scale-recompute-1.md`.

Reading (post hoc): the old columns measured the gates' kill-only rule at |t| >= 2, which no
gate could turn into a project pass; at the bar that a pass would be read at, and with the
design's own null, a median kept gate had about a 1-in-20 chance at an in-sample paper-size
pooled IR of 0.30, and about 1-in-100 at a realistic live 0.15.

## 2b. Card amendment: the direct Sharpe of the implied portfolio (post hoc to the first recompute)

The lead's clarification of R1 (CoS confirmed 2026-12-09, message labelled 23:20 UTC; a dated note under R1 in
`docs/DECISIONS.md`): the pooled IR is the per-year (annualised) Sharpe of the tradable portfolio
the statistic implies (equal weight per period), whatever the sampling frequency;
where period sizes are uneven, mean t / sqrt(T) and that Sharpe differ, and the guard takes the
lower of the two powers. Amendment pushed before any direct number (60d48378). On the same draws:
per period P_t = sum x~ (y + beta w) / sum |x~| (x~ the dose residualised on the design's controls
and dummies, predicted side; single series: x~ (y + beta w)); direct IR(r) = mean over draws of
Sharpe(P(r)) - Sharpe(P(0)), annualised by periods per year (so a per-year IR, as R1 means it;
the mean-t IR is per year too: mean t / sqrt(years)). Rules (a) / (b) unchanged.

| all 67 rows | pooled IR | (a) bar: mean-t / direct / **lower** (expected, lower) | (b) own c: mean-t / direct / **lower** (expected, lower) |
|---|---:|---|---|
| median | 0.15 | 5.2 / 4.9 / **4.1%** (3.7) | 1.2 / 1.3 / **0.7%** (1.2) |
| median | 0.30 | 15.9 / 13.4 / **12.8%** (9.8) | 5.0 / 4.3 / **2.6%** (5.2) |

(Direct medians over the 61 rows whose direct grid reaches 0.30; "lower" over all 67, the mean-t
figure where the direct grid does not reach the target: W62, W65, W68, W69, W71, W87.) Rows with
50% at IR 0.30 on the lower reading: none at the bar, one against the own critical value (W35,
68.0%). Where the two scales part most (direct IR at r 1% against mean-t IR): the sparse event
panels W40 (0.49 against 8.09) and W18 (1.46 against 8.99), the uneven monthly panel W118 (0.10
against 0.60), and the weekly single series W84, W85, W87 (0.06-0.12 against 0.40-0.51; the
dose's size co-moves with the outcome's volatility, so the timing position's Sharpe is far below
t / sqrt(T)); the other way, the survey panels W114, R114, W117, R117 (0.40-0.59 against
0.26-0.36). Every row: `results/power-scale-recompute-1.md`, "Card amendment".

## 3. The short-panel DK t

**The short-panel DK t over-rejects: about 1% of null draws reach a 3.2 bar on about 22 annual
periods (power-calib-1's tails: 0.61-1.02% at 3.209 on 22-24 periods, 9-15 x the nominal 0.067%;
carbon-xc-1 step 1b: 1.1% on its real rows), so past kill-only passes on short annual panels were
likelier to be noise than stated; no count changes** (all ten kill-only passes were killed by
their replications anyway). In this recompute the same holds for the past gates' own designs: on the 25 kept rows with
fewer than 25 years of periods the median null size at 3.209 is 0.95% and the median own critical
value 4.24 (the 42 longer rows: 0.41%, 3.95); among the kill-only passes' rows, W45 (15 years)
4.61, W114 and W117 (19 years) 5.47 and 5.21, against W32 3.07, W36 3.78, W111 3.53. The gates'
kill-only rule read |t| >= 2 (with the rank, and the #284 condition from its adoption), so the
oversize there is the #284 question, already measured; at the bar it is larger.

## 4. Re-read of the guards passed on the per-row scale (dated notes added; results stand)

Cards grepped for the re-test guard (R1 (c) asks for W125, W126 and the step-1 guards since):
W125 (invest-rate-xc-1) and W126 (policy-rate-xc-1) passed it; carbon-xc-1 step 1b met its power
bar (and the conditional re-test line); W128 (top-share-xc-2) met the lead's per-row 0.60 rule;
trilemma-shock-xc-1, top-share-xc-1, turnover-xc-1 and country-risk-xc-1 failed or stopped at
step 1 (re-read too, to check the stop holds on the pooled scale); demography-xc-1 had no guard. On the pooled scale, with power-calib-1's analytic form
P = Phi(IR x sqrt(years) - z) (before any small-sample correction, so if anything high):

| Use | per-row figure on the card | years | pooled analytic at IR 0.30 (0.15) | on the pooled scale |
|---|---:|---:|---|---|
| W125 invest-rate-xc-1 | 0.83 | 125 | 0.558 (0.063) | below 0.70 (still > 2 x W101's 12.8%) |
| W126 policy-rate-xc-1 | 0.759 | 29.75 | 0.058 (0.008) | far below 0.70 |
| carbon-xc-1 step 1b | 1.000 (simulated) | 22 | 0.036 (0.006); simulated 0.088 (its reviewer) | far below 0.70 |
| W128 top-share-xc-2 (lead's >= 0.60 rule) | 0.826 | 109 | 0.469 | below 0.60 and 0.70 |
| trilemma-shock-xc-1 (stopped) | 0.80 vs R106 0.89 | 136 (upper bound) vs 88 | 0.615 vs R106 0.348 (R106 simulated here: 40.2% bar, 28.0% own c) | still fails (< 0.70); stop stands |
| turnover-xc-1 step 1 (conditional guard) | 0.66 | 24 | 0.041 | fails on both scales |
| country-risk-xc-1 step 1 | at most 0.69 | 2 as-known | about nil | fails on both scales |

W125's guard also set the per-row 0.83 beside earlier gates' figures that were already on the
pooled scale (W48 18.8%, W101 12.8%): two different effect sizes. W101's and W48's cached draws
are refused by the code gate (W101: `snaps.GP2_UNTOUCHED_P8_RUN`; W48 held), so no new figure
for them here. Under R1 these guards would be stated by simulating each card's design with a
100,000-draw synthetic floor; not done here (the analytic figures are before any small-sample
correction, so if anything high). **Results stand and count as counted (W125, W126 and W128: +1
gate each, all failed; the stops stand; carbon-xc-1: no gate has run)**. **Lead's rulings
(2026-12-09, review of #578):** W125 and W126 get these dated re-read notes only, no re-statement
of their guards (results and counts stand); **CX1 (carbon-xc-1) does not run** (the pooled bar is
not met); the 10 code-gate-refused rows stay out until a held-rows rebuild gives an open dose.
Notes: `invest-rate-xc-1.md`, `policy-rate-xc-1.md`, `carbon-xc-1.md` (and these
three cards), `top-share-xc-2.md`, `trilemma-shock-xc-1.md`, `top-share-xc-1-step1.md`,
`turnover-xc-1-step1.md`, `country-risk-xc-1-step1.md`.

## Limits

- Rule (a) / (b) count the t only: no rank, no #284 condition, no replication. Gates never
  passed on t alone; these are the bar-level analogues of the old upper-bound columns.
- c_own is the (1 - 0.10/150) quantile of 20,000 draws: about 13 draws beyond it, a noisy
  estimate (more so where the null t is heavy-tailed, W64, W69).
- The planted alternative and the null are gate-power-2's (shared-phase surrogates of the gate's
  own dose, real outcome as noise, lag-0 linear effect); its limits carry over.
- Power at a pooled IR is interpolated linearly in IR along the r grid. For the sparse event
  doses (W41, W40, W18) the first grid step (r 0.25%) is already far above IR 0.30, so their
  figures at 0.15 / 0.30 are linear guesses across a wide gap (rough; probably high).
- `years` is the calendar span of the DK periods; on panels with gaps it is a span, not a count.
- 7 kept rows have no period calendar (no pooled figure, as before); 10 were refused by the code gate (section 2); the 14 held rows and R36 are out by the custody rules.

## Follow-ups

- DEEPER: state the re-test guard and the 0.70 bar on the pooled scale with the design's own
  null critical value (`powercalib1.design_power`, now on main) in new cards (R1).
- For the lead / CoS: the direct-Sharpe reading moves the sparse-event and weekly single-series
  rows most; which of the two scales a guard should plant on for such doses (the note plants on
  the direct one) is now in DECISIONS as the lead's call.
- DEEPER: a finer r grid (r 0.01-0.1%) for the sparse event rows W41, W40, W18. Done 2026-12-15 by power-floor-1 (#591):
  against R1's value at IR 0.30, 10.5 / 1.8 / 1.7% (coarse 38.6 / 7.5 / 6.7%); R1's synthetic floor for these rows is there too.
  Note (power-floor-1): W59's design is refused since p8-gap-3 (33b1bfa0), after this lane's draws; its figures here stand.
- WIDER: pooled figures for the 10 refused rows (W56, W74 and the eight of
  `snaps.GP2_UNTOUCHED_P8_RUN`) once a held-rows rebuild gives each an open dose (lead's ruling:
  they stay out until then).
