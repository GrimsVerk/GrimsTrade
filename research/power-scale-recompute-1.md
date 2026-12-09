# power-scale-recompute-1: the power tables' IR columns were already on the pooled per-period scale; at the bar and on that scale the kept gates had a median power of about @A30@% at IR 0.30 (@A15@% at 0.15), and against each design's own null critical value about @B30@% (@B15@%)

Methods lane `power-scale-recompute-1`, 2026-12-09 (UTC). Branch from `main` e5ebb488, PR #578.
Card [`cards/power-scale-recompute-1.md`](cards/power-scale-recompute-1.md), pushed before any
number (216b4de2). **Post hoc by construction** (every row is a past gate): no gate, no verdict,
nothing re-scored, **no count change** (150 mechanisms, 132 gates, ten kill-only passes; bar
0.10 / 150, z 3.209), no download. CPU: 3 worker processes, one BLAS thread each, under the
audit hook. Context: power-calib-1 (PR #575, not merged; read with `git show`, nothing copied)
and the CoS ruling of 2026-12-09 (about 19:58 UTC): the guard is stated on the pooled per-period
portfolio scale, and each card reports its design's own simulated null critical value.

- Code: `research/lib/powerscale1.py`; tests `tests/test_powerscale1.py` (6, offline).
- Numbers: [`results/power-scale-recompute-1.md`](results/power-scale-recompute-1.md) / `.json`.
  Per-draw t's in `<cache>/power-scale-recompute-1/` (not committed).

## Verdict, plainly

@VERDICT@

## 1. Which scale the tables are on (from the code)

`gatepower2.ir_at` divides the mean planted shift of the gate's DK t (predicted side, paired
within draws) by `sqrt(years)`, and `gatepower2.years_of` is the calendar years spanned by the
gate's DK periods; the number of markets or rows never enters. gate-power-3 and the custody
recompute reuse both functions unchanged. This is tally-4's yardstick: the annual IR of the
gate's pooled position as its DK t sees it (mean t = IR x sqrt(years)). **So the IR columns of
gate-power-2, gate-power-3 and gate-power-custody are on the pooled per-period scale, not per
row**; they do not overstate power on that scale, and the SUMMARY / layman-guide sentence the
brief asked for in the per-row case is not needed. The per-row (market-year) scale is the cards'
analytic guard formula (P = Phi(IR x sqrt(N_eff) / 1.08 - z), N_eff in unit-years). A dated
note saying this is appended to each of the three records.

What the old columns give is the gates' kill-only rule (|t| >= 2 with the shifted rank, an
upper bound), not power at the bar. That is what the recompute adds.

## 2. The recompute (card method, as run)

@RECOMPUTE@

## 3. The short-panel DK t

**The short-panel DK t over-rejects: about 1% of null draws reach a 3.2 bar on about 22 annual
periods (power-calib-1's tails: 0.61-1.02% at 3.209 on 22-24 periods, 9-15 x the nominal 0.067%;
carbon-xc-1 step 1b: 1.1% on its real rows), so past kill-only passes on short annual panels were
likelier to be noise than stated; no count changes** (all ten kill-only passes were killed by
their replications anyway). @DKROWS@

## 4. Re-read of the guards passed on the per-row scale (dated notes added; results stand)

Cards grepped for the re-test guard: W125 (invest-rate-xc-1) and W126 (policy-rate-xc-1) passed
it; carbon-xc-1 step 1b met its power bar (and the conditional re-test line); country-risk-xc-1,
top-share-xc-1, turnover-xc-1 and trilemma-shock-xc-1 failed or stopped (nothing to re-read);
demography-xc-1 had no guard. On the pooled scale, with power-calib-1's analytic form
P = Phi(IR x sqrt(years) - z) (before any small-sample correction, so if anything high):

| Use | per-row figure on the card | years | pooled analytic at IR 0.30 (0.15) | on the pooled scale |
|---|---:|---:|---|---|
| W125 invest-rate-xc-1 | 0.83 | 125 | 0.558 (0.063) | below 0.70 (still > 2 x W101's 12.8%) |
| W126 policy-rate-xc-1 | 0.759 | 29.75 | 0.058 (0.008) | far below 0.70 |
| carbon-xc-1 step 1b | 1.000 (simulated) | 22 | 0.036 (0.006); simulated 0.088 (its reviewer) | far below 0.70 |

W125's guard also set the per-row 0.83 beside earlier gates' figures that were already on the
pooled scale (W48 18.8%, W101 12.8%): two different effect sizes. W101's and W48's cached draws
are refused by the code gate (W101: `snaps.GP2_UNTOUCHED_P8_RUN`; W48 held), so no new figure
for them here. **Results stand and count as counted (W125 and W126: +1 gate each, both failed;
carbon-xc-1: no gate has run)**; whether past guards are re-stated, and whether CX1 may run, is
the lead's call. Notes: `invest-rate-xc-1.md`, `policy-rate-xc-1.md`, `carbon-xc-1.md` and their
cards.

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
- 7 kept rows have no period calendar (no pooled figure, as before); @REFUSED@

## Follow-ups

- DEEPER (lead's call): state the re-test guard and the 0.70 bar on the pooled scale with the
  design's own null critical value (`powercalib1.design_power` once #575 merges), and decide
  whether W125's and W126's guards are re-stated in the record (counts stay).
- DEEPER: a finer r grid (r 0.01-0.1%) for the sparse event rows W41, W40, W18.
- WIDER: pooled figures for the refused rows when the lead decides how their draws come back
  (a rebuild alone from the as-run code, as gate-power-custody did for W95 and W98-W101).
