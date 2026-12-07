# Card tally-1: what common effect size does the run of failed panel gates rule out?

Lane `tally-1` (2026-12-07, UTC; WIDER / meta lane, descriptive; panel-power-1's (#348) WIDER
follow-up, "a carded pooled reading (not a re-scoring) would say which effect sizes the run of
fails excludes"). **Card written and pushed before any number of this lane is computed.** No
strategy, no new gate, **nothing re-scored, no verdict or count change, no mechanism
resurrected, nothing adopted.** Known before the card: panel-power-1's PS table (full rule at
r = 0 / 0.5 / 1 / 2%: W39 2.7 / 32.4 / 54.5 / 85.8, W55 1.6 / 23.8 / 43.2 / 69.9, W56 3.1 / 18.1 /
31.5 / 51.4, W53 3.6 / 22.7 / 35.8 / 58.3%), p2-size-1's, and each gate's recorded t, ranks and
S-null line. No power number exists yet for W38, W54, W57 or W59.

## Question

Under a **common-effect alternative**, in which the dose of every panel gate in the set truly
moves its one-year outcome with the same partial R^2 r on the gate's predicted side, how likely
is the observed run of fails, at r = 0.5%, 1% and 2%? Which common r does the run jointly rule
out at 90% and 95%? Descriptive: it says what the past fails, taken together, carry against a
common effect; it does not say any mechanism is real or dead, and it changes no record.

## The set (fixed now)

**Panel gates** here: gates fitted as a multi-market panel with market dummies and a
Driscoll-Kraay t by period (as `gate-null.md`'s panel sections and panel-tdrop-1 list them).
**In the tally (set G, eight designs):** the panel gates whose outcome is a one-year return (so
one r means one thing across them) and whose design loads into panel-power-1's vectorised fitter
with an existing loader (`paneldksize1.load_gate`, `dksmallt1.load_design`):

| Gate | Outcome panel (cluster) | Rows | Predicted | Recorded t | Shifted family (rank needed) | Result under rule (d) from stored numbers |
|---|---|---:|---|---:|---|---|
| W38 `consumption-cycle` | JST annual (J) | 355 | b < 0 | -1.88 | 20 calendars (2 of 21) | fail (t) |
| W39 `bank-capital-premium` | JST annual (J) | 1,285 | b < 0 | +0.17 | 40 (2 of 41) | fail (t) |
| W53 `hh-credit` | 21-market relative USD (P) | 3,114 | b < 0 | -2.71 | 40 (2 of 41) | fail (S kill: 2.71 < 3.47) |
| W54 `corp-credit` | P | 3,077 | b < 0 | -1.20 | 40 (2 of 41) | fail (t) |
| W55 `house-price` | P | 2,500 | b < 0 | -1.37 | 40 (2 of 41) | fail (t) |
| W56 `house-value` | P (18 markets) | 2,615 | b < 0 | -2.24 | 40 (2 of 41) | fail (shifted rank 11; S kill 2.24 < 3.62) |
| W57 `deficit-premium` | P (annual July-June) | 710 | b < 0 | +1.91 | 20 (1 of 21) | fail (sign) |
| W59 `income-growth` | P (18 markets) | 3,030 | b < 0 | -0.23 | 40 (2 of 41) | fail (t) |

All eight fail rule (d) (below) by their stored numbers; no number of these gates is recomputed
for a verdict. W53 passed its own pre-#284 rule ("both") and was killed by R53 (Sensitivity S1).

**Not in the tally (listed in the record, each with its reason):** panel gates without a loader
for the vectorised fitter (W41, W41n, W50, W63, W64, R64, W66, W70, W74, W76, R76, W78, R53;
W73 / R73, a common-dose design; leaving out a gate that failed can only weaken the tally, so the
main reading is conservative about them); panel gates whose outcome is not a one-year return
(W18, W22, W23, W25, W28, W40: days to weeks, where the same r means a far larger effect).
W73, a kill-only pass under its full rule, is the one left-out pass: Sensitivity S2.

## Power per design (fixed now)

p_i(r) = the pass rate of the **full adopted panel rule (d)** on design i in panel-power-1's PS
cell (shared-phase surrogates of the gate's own dose as the planted dose, the real outcome as
noise, planted lag-0 slope with partial R^2 r, 1,000 draws, nested S 1,000), r in {0, 0.25, 0.5,
1, 2, 4}%. Rule (d): b < 0, DK t <= -2, shifted rank <= the gate's own need (table), IAAFT rank
<= 2 of 41, abs t above the nested S 95% abs t (panel-power-1's code, with the shifted rank need
taken per design instead of the constant 2; for every design with 40 calendars this is the same).

- W39, W53, W55, W56: the cached panel-power-1 draws, reused as they are (no rerun).
- W38, W54, W57, W59: **new PS runs** with `panelpower1.batch_stats` unchanged (1,000 draws,
  N_IN 1,000, the same r grid), on the S seed streams of the earlier lanes (panel-snull-2 for W38,
  panel-dk-size-1 for W54 / W57 / W59) so that r = 0 reproduces their stored S t draw by draw
  (stop if not, to 1e-8); W38's real t must reproduce -1.875289 (dksmallt1). The shifted calendars
  are each gate's own (W57 `wide33.SHIFTS`, W38 its 20). CPU, at most 3 processes, a few
  minutes each.
- Between grid points p_i(r) is linear in sqrt(r) (panel-power-1's `interp_r` convention), on a
  fine grid of r by 0.01% from 0 to 4%. Nothing beyond 4% is extrapolated.

## Readings (fixed now)

F(r) is the probability that every gate in G fails if each dose has true partial R^2 r.

1. **Main, independent gates:** F(r) = prod_i (1 - p_i(r)). Reported at r = 0, 0.5, 1, 2%, with
   the likelihood ratio F(r) / F(0) (how much less likely the run is under r than under no
   effect anywhere). **r90 / r95:** the smallest r with F(r) < 0.10 / 0.05: a common effect of
   r90 or more is jointly ruled out at 90%, r95 or more at 95% ("> 4%" if never).
2. **Cluster bound** (the gates are not independent: six share the 21-market relative outcome,
   two the JST annual outcome): F_c(r) = prod over clusters of min_{i in c} (1 - p_i(r)), clusters
   P (W53, W54, W55, W56, W57, W59) and J (W38, W39). Valid under any dependence within a cluster
   (Frechet), independence across the two. Its r90 / r95 are the conservative figures.
3. **No assumption at all:** F_min(r) = min_i (1 - p_i(r)) (a common r is ruled out only if one
   gate alone has power > 90 / 95%).
4. **Where the truth sits between 1 and 2 (descriptive):** pairwise correlation of the real doses
   within cluster P on their common (market, period) cells, each market's dose demeaned over its
   own periods; and, within P, the effective number of independent gates sum(lambda)^2 /
   sum(lambda^2) of that correlation matrix.
5. **How many could be real:** at r = 1% and 2%, the largest m such that the m lowest-power gates
   of G carrying effect r and the other 8 - m null (their r = 0 rate) still give the all-fail run a
   probability >= 10% (and >= 5%), independent reading.

## Sensitivities (fixed now)

- **S1, each gate's own rule:** p_i from the gate's own recorded rule (pre-#284 for all eight):
  rule (c) for the six panel-dk-size-1 gates (t, shifted rank, IAAFT rank; no S kill), rule (b)
  for W38 and W39 (t and shifted rank; their halves, no-suspect and bootstrap conditions left out:
  an upper bound on power). Under these rules W53 passed: the reading is P(at most 1 pass) by the
  Poisson-binomial law (independent), and its r90 / r95.
- **S2, the left-out pass W73:** P(at most 1 pass in G) under rule (d), i.e. W73 counted as a pass
  with power 0 (the most conservative choice: it can only raise the probability).
- **S3, Monte Carlo error:** 2,000 bootstrap resamples of each design's 1,000 draws; the 5-95%
  range of r90 and r95 (main and cluster).
- **S4, leak-free draws:** p_i on the draws with abs corr(D, D_real) < 0.3 only (panel-power-1's
  line); main r90 / r95 again.

## What it would imply, and what not

If r95 (main) is near 1%: the run of fails jointly argues against a **common** effect of that
size or more on these designs, **if** the gates were independent; the cluster bound says how much
of that rests on independence. Neither reading says anything about any one mechanism, nor about
effects that differ across gates (reading 5 is the only heterogeneous reading), nor about
effects below about 0.5% (an information ratio of about 0.07 per market-year, where every design
is weak). **No past verdict changes, no mechanism is resurrected, no count changes, no rule
changes; nothing is adopted.** A pooled test of the t's themselves is not run here (a follow-up,
to be carded on its own).

## Guess (before any number)

New designs at r = 1% (rule (d)): W54 about 35%, W59 about 35%, W57 about 30%, W38 about 25%.
Main F(1%) about 0.02-0.05, so r95 (main) about 0.8-1.2% and r90 about 0.7-1.0%; F(0.5%) about
0.2-0.3; F(2%) below 0.001. Cluster bound r95 about 2.5-4% (two effective tests); no-assumption
reading "> 4%" or near 4%. Within-P dose correlations small to moderate (|rho| < 0.4), effective
number of P gates 4-6. Reading 5 at r = 1%: about 3-4 of 8 could carry the effect. S1 (own rules,
higher power, one pass) gives a similar r95; S2 raises r95 by about 0.2-0.4 points.

## Size and data

No download (0 bytes): cached gate inputs through their loaders; panel-power-1's stored draws.
New per-draw summaries (a few MB) in the local cache `tally-1/`. CPU only, at most 3 processes,
each under 1 GB. Code `research/lib/tally1.py`, offline tests `tests/test_tally1.py`, pushed
before the first run. Record `research/tally-1.md`; results `research/results/tally-1.md` and
`.json`. Tries: `note` rows only (no strategy or gate try).
