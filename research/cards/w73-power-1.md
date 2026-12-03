# Card w73-power-1: power of W73's full rule vs "t + IAAFT" and "t + IAAFT + S" on W73's design

Lane `w73-power-1` (2026-12-03, UTC; DEEPER methods lane, simulation, descriptive). From the
follow-up of common-dose-size-1 (#317). Methodology study: no strategy, no backtest, no new gate,
**no verdict or count change, nothing adopted**. **Card written and pushed before any number of
this lane is computed** (W73's and #317's numbers are known).

## Question

common-dose-size-1 showed that W73's full rule (b > 0, DK t >= 2, shifted rank <= 2 of 41 over
k = 13..52, IAAFT rank <= 2 of 41 when acf1 >= 0.8, t above the nested S null's 95% |t|) keeps
its size on W73's own rows (1.6-2.1%), and that "t + IAAFT" alone is also sized (3.0-4.7%). What
does each part cost in power when the common dose truly moves the outcome? In particular: how
much power does the #284 S kill cost, and how much the shifted family on top of
"t + IAAFT + S"?

## Planted-link design

**Outcome and rows:** W73's, fixed (21 markets' USD log excess over m+1..m+12, own 12/36-month
controls, market dummies, DK t by month with 18 lags, 9,691 rows at k = 0), the real outcome
plus a planted common term. Code reuses `research/lib/commondosesize1.py` (its batched
Frisch-Waugh + DK fitter, outer doses, nested S and IAAFT per draw, seeds); new code in
`research/lib/w73power1.py`, offline tests `tests/test_w73power1.py`.

**Planted link:** every row (market i, month m) of every fit (k = 0, the 40 shifted calendars,
the IAAFT and S surrogate fits) gets y'(i, m) = y(i, m) + beta x D(m), with D the planted dose on
W73's filled 486-month grid at the row's own month m (the true link is at lag 0; the shifted
calendars see D(m) through D's own autocorrelation, as a real link would). The rule is then run
with D as the dose, exactly as in #317.

**Slope scale:** beta_tau = tau x se_B, se_B = W73's real DK SE of b = 21.061851 / 3.419069 =
6.160 (percentage points of 12-month excess per unit of B). Adding beta x D to y adds exactly
beta to b at k = 0 and leaves the k = 0 residuals and SE unchanged, so the k = 0 t of a draw
rises by beta / se_draw: tau is the "population t" on the real dose's SE. S and IAAFT
surrogates of B keep B's values (rank-remapped), so the same beta gives a comparable shift.
tau in {0, 1, 2, 3, 4}; tau = 0 is #317's size cell (same seeds), so it must reproduce #317's
rates exactly (reproduction check, stop if not).

**Cells:**

- **PS (main):** D = shared-phase surrogate of B (#317's cell S outer doses: seed 7600, 1,000
  draws), the placebo dose matched to B's spectrum. Draw-by-draw nested S (N_IN = 1,000 or 500,
  see below) and 40 IAAFT surrogates of D, #317's inner seeds.
- **PI (main):** D = IAAFT surrogate of B (#317's cell I: seed 7601, 1,000 draws), same per-draw
  procedure.
- **PB (anchor, one world):** D = the real B. To start from no link, W73's own observed fit is
  removed first: y0(i, m) = y(i, m) - b_hat x B(m) (b_hat = +21.061851, B on the filled grid),
  then y' = y0 + beta_tau x B(m) for tau = 0, 0.25, ..., 6 (and tau = 3.419069, which must
  reproduce W73's own numbers: t +3.42, shifted rank 1, IAAFT rank 1, S 95% 2.93 with W73's
  seeds 7373 / 7374). One realisation: each rule passes or fails at each tau, no rate; reported
  as the smallest tau at which each rule passes and stays passing on the grid.

**Counts and MC SE:** 1,000 outer draws per cell and tau (PS, PI: 2 cells x 4 non-zero tau).
MC SE of a rate at 1,000 draws: 0.69 points at 5%, 1.58 at 50% (at most); paired differences
between rules on the same draws get their own SE (SD of the per-draw difference / sqrt(n)),
printed beside each cost. N_IN = 1,000 inner S draws if a timing check (5 draws, no rates)
projects the whole run under 35 minutes with 2 processes; otherwise N_IN = 500 (the record says
so; #317's tau = 0 then reruns at N_IN = 500 too and is compared with #317's rates within MC SE
rather than exactly). If the deadline (PR by 08:40 UTC) cuts a cell, the record shows the draws
done and says so.

## What is reported (fixed now)

Per cell and tau, rates (% with MC SE) of: (a) t >= 2 alone; (b) t + IAAFT; (c) t + IAAFT + S
(nested); (d) t + both ranks (kill-only without S); (e) **full rule** (nested S); (f) t +
shifted; (g) S kill alone; and the mean k = 0 t across draws. Costs (points, paired SE):
**S cost** = (b) - (c) and (d) - (e); **shifted cost** = (c) - (e); **IAAFT cost** = (a) - (b).
Median S 95% |t| per tau (does the S null widen as the link grows?). Leak-free rates (|r0| <=
0.10, as #317) beside the full rule and (c). PB: per tau, t, shifted rank, IAAFT rank, S 95%,
and which rules pass.

## Labels and reading rule (descriptive, fixed now; no rule is adopted)

At tau = 3 (main reading; tau = 2 and 4 shown), in PS and PI:

- A part's cost (S cost by (d) - (e), shifted cost, IAAFT cost) is **cheap** if <= 5 points,
  **moderate** if > 5 and <= 10 points, **expensive** if > 10 points. If PS and PI disagree, the
  record says so and reads the larger.
- The full rule is **weak on this design** if its power at tau = 3 is below 50%, **adequate**
  if 50-80%, **strong** above 80%.
- "t + IAAFT + S" vs full rule: if the shifted cost is cheap, the shifted family adds size
  protection (#317: t + IAAFT + S size not measured there; here at tau = 0) at little power
  cost; if expensive, the record proposes (not adopts) dropping it for common doses, provided
  "t + IAAFT + S" keeps size at tau = 0 (<= 7.3% in PS and PI).
- PB: the smallest tau at which the full rule passes on the real B, beside the other rules.
- No verdict changes: W73 stays killed by R73; counts unchanged.

## Guess (before any number)

Full rule power at tau = 3 about 30-50% (weak to adequate): the S kill needs t above about 3.05
for B-like doses and the S null widens as the link grows, so S cost moderate to expensive
(8-15 points at tau = 3); shifted cost moderate (5-10 points: a lag-0 link leaks into the
earlier calendars through B's acf, acf12 +0.34); IAAFT cost cheap (< 5). On PB the full rule
passes from tau about 3.0-3.5 (W73 itself passed at 3.42).
