# power-calib-1: on synthetic panels shaped like our recent gates, the analytic power formula understates power at the IR it is quoted for, and the "0.71 against 0.89" gap of R106 is a yardstick difference, not a formula error

Methods lane `power-calib-1`, 2026-12-09 (UTC). Branch `power-calib-1` from `main` 24681687, PR #575.
Card [`cards/power-calib-1.md`](cards/power-calib-1.md), pushed before any number (82e9f011); a post
hoc addendum (two slow-noise cells) pushed before the full run (5cd38ab4). **Synthetic panels only**:
no market data, no cache, no download, no outcome of any gate read or re-computed. No strategy, no
gate, nothing re-scored, no verdict or count change, nothing adopted. CPU: 2 processes, a few
minutes.

- Code: `research/lib/powercalib1.py` (engine, report, post hoc checks, and the helper
  `design_power` for cards); tests `tests/test_powercalib1.py` (8, offline, under 1 s).
- Numbers: `results/power-calib-1.md` / `.json` (the carded run: 5 shapes, 26 cells, 1,000 draws,
  IR 0 / 0.15 / 0.30 / 0.50) and `results/power-calib-1-posthoc.md` / `.json` (post hoc checks).

## Verdict, plainly

1. **At the IR the formula is quoted for, it understates power in every cell.** The cards' IR is
   "per independent unit-year"; the card made it operational as the annual Sharpe, in one market,
   of the dose-weighted position (dose and noise as they enter the fit). Planted at IR 0.30, the
   house DK t reached z 3.209 in 99-100% of draws in all five gate shapes (`base` cells), where the
   formula (card method F1) said 30-89%. At IR 0.15 the simulated power was 53-98% against the
   formula's 3-16%. Reading rule: **understates** in 5 of 5 `base` cells at IR 0.30 (gaps +10 to
   +70 points); it agrees only at IR 0.50, where both are about 100%.
2. **Why:** the formula takes information away for dose persistence (the cap rows x (1 - rho) /
   (1 + rho)) and for dose co-movement (M_eff from the dose's mean pairwise correlation). With
   one-period, non-overlapping outcomes whose noise is not persistent, neither costs the slope any
   information: Var(b) = sigma^2 / sum d^2 whatever d's autocorrelation, and period effects remove
   the common part of the noise. The effective N the simulations imply is close to the
   market-years (0.5-1.2 x market-years in the `base` cells, 570-1,620; 436-1,850 over all carded cells; the formula said 90-260). Dose persistence
   costs information only through outcome persistence: with 40% of the noise variance in a slow
   part (post hoc `slow40`) power at IR 0.15 falls to 38-90%, with 60% at annual autocorrelation
   0.9 (post hoc `heavy`) to 53-85%; at IR 0.30 it stays 96-100% everywhere.
3. **R106: both numbers are right for their own question.** gate-power-3's 0.71 is the gate's
   kill-only rule (t >= 2, rank, null) at IR 0.30 on tally-4's yardstick (the Sharpe of the whole
   pooled position); the analytic 0.89 is t >= 3.209 at a per-market IR 0.30. On the R106-shaped
   synthetic panel the pooled yardstick is 2.37 x the per-market IR; at a per-market IR of 0.127
   (yardstick 0.30) the synthetic gate rule passes in **72.3%** of draws (post hoc), against
   gate-power-3's **71.1%** on the real R106 design. At a per-market IR of 0.30 the synthetic t
   reaches 3.209 in 99.3% (formula 0.89). So the gap is the yardstick, and the formula's own
   error runs the other way (conservative).
4. **Lead's two questions (post hoc, answered in the section below):** the guard should cite the
   **pooled per-year portfolio IR**, and on about 22 annual periods the DK t needs a
   **small-sample correction** (its own simulated null critical value at the bar is 4.5-4.7, not
   3.209; a floor, since real nulls were wider). Both adopted by the CoS (R1, `docs/DECISIONS.md`). On that scale and with that correction a 22-24-year panel has about 1-2% power at
   IR 0.30 at the bar (7-10% against 3.209; about 20% for the gate's own kill-only rule).
5. **Consequence for guards:** a guard that sets an analytic number at the per-market IR beside a
   gate-power row read on tally-4's yardstick compares two different effect sizes, by a factor of
   2.4 to 7.2 in IR across these shapes (S106 2.37, S125 3.33, S126 5.87, S127 7.23, S128 2.47).
   Example (read only, nothing re-scored): W125's card set its analytic 0.83 against W48's 18.8%
   from gate-power-2's t >= 3.19 column at yardstick IR 0.30. Which comparisons are affected is
   a call for the lead.

## What was done

1. Card (grid, draws, the reading rule, the proposal rule) pushed first. A timing smoke run of
   20-100 draws per shape's `base` cell printed mean t's far above the formula's; seen before the
   addendum that added `slow20` / `slow40` to every shape (labelled post hoc everywhere).
2. Five balanced synthetic shapes: S106 (R106: 88 years x 12 markets, market effects only), S125
   (W125: 125 x 13, two-way), S126 (W126: 357 months x 49, two-way, 12 DK lags), S127 (W127: 24 x 49,
   two-way), S128 (W128: 109 x 7, two-way); dose AR(1) with the gates' rho (0.59 / 0.75 / 0.84 /
   0.39 / 0.56) and a global plus block factor structure (raw mean pairwise c 0.13-0.31); the
   gates' earlier-dose shift sets and rank needs. Measured on the draws: rho 0.31-0.83, c 0.13-0.31,
   so the formula's inputs are the cards' own (N_eff F1 255 / 257 / 93 / 160 / 230 against the
   cards' 257 / 226 / 197 (F2) / 141-169 / 223).
3. Per draw: house DK t (Bartlett, the gate's lags, `gatenull5.dk_t`'s formula; a test checks it
   against a direct loop), its 40 (S127: 20) earlier-dose t's, (A) t >= 3.209, (B) the gates' kill-
   only rule with the #284 condition taken from the cell's own IR-0 draws (an approximation of a
   shared-phase null of one dose). 1,000 draws per cell, the same worlds for every IR.

## Result (`base` cells; all cells in `results/power-calib-1.md`)

| Shape | formula F1 / F2 at IR 0.30 | sim (A) t >= 3.209 | sim (B) gate rule | IR 0.15: F1 / sim (A) | implied N_eff | null t SD (real gate's) | size (A) |
|---|---|---:|---:|---|---:|---|---:|
| S106 (R106) | 89.1 / 94.7 | 99.3 | 99.9 | 16.1 / 53.0 | 570 | 1.05 (-) | 0.2 |
| S125 (W125) | 89.4 / 89.5 | 100 | 100 | 16.4 / 98.3 | 1,620 | 1.04 (5% quantile -2.48) | 0.0 |
| S126 (W126) | 29.7 / 99.9 | 100 | 100 | 3.1 / 91.2 | 1,188 | 1.02 (1.07) | 0.0 |
| S127 (W127) | 62.0 / 94.8 | 100 | 100 | 7.3 / 92.6 | 1,464 | 1.28 (1.47) | **1.1** |
| S128 (W128) | 84.2 / 83.6 | 100 | 100 | 13.5 / 69.1 | 776 | 1.06 (1.54) | 0.1 |

Power in %. Implied N_eff = (mean planted t shift x 1.08 / IR)^2, in unit-years (S126: 1,458
market-years). Real gate's null SD: the shared-phase null of the recorded gate row in
`gate-null.md` (public record), a realism check.

- **Cards' stated power** (read only): W125 0.83, W126 0.758, W127 0.656 assumed / 0.536 measured,
  W128 0.826, R106 0.89, all at IR 0.30. The matching synthetic shapes give 99-100% for both (A)
  and (B). The cards were conservative at their own IR, before any outcome; their verdicts are
  untouched (all failed).
- **Hunts' assumed N_eff** (ideas-hunt-4/5/7, read only): they cut breadth for dose persistence
  ("a level dose at acf 0.98 has a cap of about 18 on 1,800 rows") and for dose co-movement. For
  one-period outcomes this calibration does not support either cut; what matters is outcome
  persistence and residual cross-market correlation of the outcome. Not tested here: doses near a
  unit root (acf 0.98) with persistent outcomes (the predictive-regression bias case), and
  overlapping multi-period outcomes, where the cap has a real basis. Rankings built on the cap
  (carbon-xc 200, country-risk-xc A 300, tax-wedge-xc 170 on 950-2,000 market-years) would move
  if re-read; nothing is re-ranked here.
- **gate-power rows**: gate-power-2 / -3 read IR on tally-4's yardstick, the pooled position's
  Sharpe; per-market IR = yardstick IR / 2.4-7.2 on these shapes. gate-power-4 (#570, head
  3ade5478) has only its card pushed; no rows to compare yet.
- **DK size**: (A)'s false-pass rate is 0.0-0.5% in every carded cell except S127 (24 years, 49
  markets: 0.5-1.3%, 8-19 x nominal 0.067%; null t SD 1.2-1.3); the post hoc `heavy` cells 0.7-1.4%. Short annual panels have an oversized DK t;
  the gates' #284 condition exists for this. (B) is 1.6-2.8% at IR 0 in every cell.
- **Realism**: the real gates' shared-phase null SDs (W127 1.47, W128 1.54, W125's 5% quantile
  -2.48) are wider than the `base` cells' (1.04-1.28), so the real outcomes carry more persistence
  or imbalance than `base`. The post hoc `heavy` cell (null SD 1.29-1.52) still gives 99-100% at
  IR 0.30 and 53-85% at IR 0.15.

## The lead's questions (2026-12-09 evening, after carbon-xc-1 step 1b; post hoc)

Numbers: `results/power-calib-1-tails.md` (DK t under no effect, 20,000 draws per cell) and
`results/power-calib-1-pooled.md` (power at a pooled IR, one synthetic dose per shape, 2,000
planted draws, the design's own null critical value from 20,000 draws). Shapes: S127 (24 years x
49 markets), Sc22 (carbon-xc-1 step 1b's shape: 22 years x 88 markets, dose rho 0.25), S128 (109
years x 7); `base` and `slow40` noise. **Review correction (#575 adversarial review):** the
pooled check runs through `design_power`, which has no regional block noise (eb = 0); its cells
labelled `base` therefore differ from the carded `base` (eb 0.10): they are eg 0.40, eb 0 (and
`slow40` the same with the slow part). The pooled / per-row ratios below depend on that setup:
the reviewer found 8.9 for Sc22 with eb 0.10 and 3.8-3.9 with strong regional blocks.

**1. Which IR scale should the guard cite? The pooled per-year portfolio IR (tally-4's yardstick),
not the per-row IR.** Reason: the anchors the guard uses, 0.15 "realistic live" and 0.30 "paper
size" (review-2, gate-power-2), are Sharpe ratios of a tradable position. A per-row IR of 0.30 on
a broad panel with period effects is a pooled position with an annual Sharpe of up to about
2.3-11 on the DK-t yardstick under weak residual cross-market correlation (pooled / per-row ratio:
S128 2.3-2.5, S106 2.4, S125 3.3, S126 5.9, S127 7.7-8.0, Sc22 10.7-10.9 in the eb 0 setup only;
8.9 with eb 0.10, 3.8-3.9 with strong regional blocks, reviewer). The range is an upper one: on
22-24 periods the DK-t yardstick runs about 15% above the true Sharpe (reviewer's oracle-SD
checks: Sc22 7.65 against DK 8.91; S127 6.30 against 7.20). Even the low end is beyond any
paper's effect, so 100% power at a per-row IR 0.30 says nothing. carbon-xc-1 step 1b's own scaling
(mean t about 1.4 at a per-year IR of 0.30 on 22 years) is reproduced: 1.46 on Sc22.
At a pooled IR of 0.30:

| shape | years | mean t | t >= 3.209 | t >= own null crit (crit) | gate kill-only rule (B) |
|---|---:|---:|---:|---|---:|
| Sc22 (carbon-xc-1) | 22 | 1.46 | 7.8-9.0% | 1.1-1.7% (4.61-4.68) | 19-23% |
| S127 (W127) | 24 | 1.41-1.51 | 7.3-9.7% | 1.2-2.1% (4.46-4.57) | 18-21% |
| S128 (W128) | 109 | 3.10-3.13 | 44-46% | 30-42% (3.29-3.77) | 79-82% |

On this scale the mean t is about IR x sqrt(years), whatever the number of markets, so the
analytic guard becomes **P = Phi(IR x sqrt(years) - c)**, c the design's null critical value at
the bar. 0.70 at IR 0.30 needs years >= ((3.21 + 0.52) / 0.30)^2, about **155 years**, before the
small-sample correction. No modern country panel (22-35 years) can meet a 0.70 guard on this
scale; only the long historical panels come near. Plainly: under the pooled scale the guard
would stop carbon-xc and tax-wedge-xc at step 1 (about 1-9% power at the bar), and every
re-test guard passed so far on the per-row scale would need a re-read. The choice of scale is the
lead's; this lane recommends the pooled one because it is the one the anchors are written in.

**2. Does the DK t on about 22 clusters need a small-sample correction in the guard? Yes.**
Under no effect, the house DK t (2 Bartlett lags) on 22-24 annual periods has SD 1.21-1.30 and
reaches 3.209 in 0.61-1.02% of draws (9-15 x the nominal 0.067%; carbon-xc-1 step 1b found SD
1.27 and 1.1% on its real rows). Student-t(T - 1) critical values (3.65-3.70) only halve that
(0.29-0.50%). The design's own simulated null critical value at the bar is 4.46-4.68 (from
20,000 null draws, about 13 beyond it: a noisy estimate). On 109 periods the gap is small (null
SD 1.05-1.17, critical value 3.29-3.77). Recommended: a guard states power against the design's
own simulated null critical value (`design_power(..., null_draws=...)`), and on short panels
says so beside the normal-z number. **That value is a floor** (review correction): it comes from
synthetic noise, and the real gates' nulls were wider (shared-phase null SD W127 1.47, W128 1.54
against 1.2-1.3 and 1.05-1.17 here). A pass at the bar must also be checked against the gate's
real null with at least 15,000 surrogates at the bar. The gates' kill-only rule at t >= 2 already carries the #284
condition at the 95% level; the oversize matters at the bar, where a pass would be read.

## Proposal for the DECISIONS line (lead's call; superseded by the CoS ruling below)

By the card's fixed rule (the formula did not overstate in the majority of `base` cells):

> **Power guards and the 0.70 bar keep citing the analytic number, with the simulated power of
> the card's own dose beside it** (`powercalib1.design_power(dose, ...)`: dose only, synthetic
> noise, never an outcome). **A guard compares like with like:** the new design and the best
> earlier gate on the same method AND the same IR yardstick (per-market IR as the formula uses it;
> gate-power rows, which are on tally-4's pooled yardstick, are converted with the design's own
> ratio or re-simulated with the helper, never set beside an analytic number as they stand).
> Every card states which IR it means.

Post hoc, after the lead's questions (this lane's recommendation, beyond the card's fixed rule):
the IR a guard cites is the **pooled per-year portfolio IR** (tally-4's yardstick), and the power
is taken against the design's **own simulated null critical value** at the bar; the per-row
analytic formula is then replaced by P = Phi(IR x sqrt(years) - c) or the helper's simulation.

**Adopted (CoS ruling R1, 2026-12-09, on the lead's call after this lane and its adversarial
review):** the pooled-scale version, with the simulated null critical value as a floor; text in
`docs/DECISIONS.md` (entry of 2026-12-09, "CoS ruling on the lead's call after power-calib-1").

Also post hoc, beside the proposal: the analytic number is conservative for one-period outcomes, so
cards that passed the 0.70 bar on it were not overstated; but it is not a measure of how much a
design can see, and it ranks designs wrongly when the cap binds (S126: F1 30% against F2 100%
against simulated 100%). A follow-up could switch the guard to the simulated number with a
persistent-noise setting fixed per outcome type.

## Limits

- Balanced panels; real gates are unbalanced (W125 / W128 span 125 / 109 years with 7-13 markets
  a year). The helper takes a real NaN mask.
- Synthetic noise is Gaussian or t(4), with at most a slow AR(1) part; the real outcomes' wider
  null SDs say the truth sits nearer the slow / heavy cells. No overlapping outcomes, no
  near-unit-root doses, no controls (the gates' controls only reduce noise if they explain the
  outcome; they are not modelled).
- The #284 condition uses fresh IR-0 worlds, not phase surrogates of one fixed dose.
- "IR per market on the entering dose and residual noise" is one reading of the cards' IR; read on
  the raw dose and the raw return SD the same plant is a somewhat different number (the common
  dose share and the common noise share both leave with period effects); not computed here.

## Follow-ups

- DEEPER: overlapping-outcome and near-unit-root cells (where the cap has a basis), and an
  unbalanced mask per gate (helper ready; the real dose of a gate is open data for some gates and
  may be read dose-only under the hook).
- DEEPER: re-read the re-test guards of W125 and W126 and the trilemma-shock-xc-1 stop on one
  yardstick (read only; any change to a counting call is the lead's).
- WIDER: a guard number from `design_power` with a fixed slow-noise setting per outcome type,
  if the lead wants the simulated number to bind.
