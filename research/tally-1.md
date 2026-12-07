# tally-1: the eight failed panel gates jointly rule out a common partial R^2 somewhere from 0.69% to 1.77% or more (95%): 0.69% if independent, 1.77% under any dependence within their shared outcome panels; up to 5-6 of the 8 could each carry r = 1% alone

WIDER / meta lane `tally-1`, 2026-12-07 (UTC; descriptive; desktop cache). Branch `tally-1`
(from `main` 71b2d48), PR #362. panel-power-1's (#348) WIDER follow-up. Research only: no
strategy, no new gate, **nothing re-scored, no verdict or count change, no mechanism
resurrected, nothing adopted**. No download (0 bytes); new per-draw summaries 1.9 MB in the local
cache (`tally-1/`).

- Card [`cards/tally-1.md`](cards/tally-1.md), pushed before any number (de653a8).
- Code `research/lib/tally1.py` and offline tests `tests/test_tally1.py` (7), pushed before the
  first run (92a3f00); it imports `panelpower1` (fits, draws and planted link unchanged) and adds
  loaders for W38, W54, W57, W59, the per-design shifted rank need and the tally.
- Reproduction before any draw: [`results/tally-1-check.md`](results/tally-1-check.md) (W38's
  real t -1.875289; r = 0 t of the first 1,000 PS draws equal the stored S t of panel-snull-2 /
  panel-dk-size-1 to 3e-14 or better on all four new designs).
- Tables: [`results/tally-1.md`](results/tally-1.md), every number in `results/tally-1.json`.
  One run, nothing cut. Run time 3-11 minutes per new design (3 processes).

## Question

Many panel gates have failed. Under a **common-effect alternative**, where every gate's dose truly
moves its one-year outcome with the same partial R^2 r on its predicted side, how likely is the
observed run of fails, and which common r does it jointly rule out?

## Set and method (the card's, as run)

- **G, eight designs:** the panel gates with a one-year return outcome whose design loads into
  panel-power-1's vectorised fitter: W38, W39 (JST annual, cluster J) and W53, W54, W55, W56, W57,
  W59 (the 21 / 18-market relative USD outcome, cluster P). All eight fail the full adopted panel
  rule (d) by their stored numbers (W53 by the S kill, 2.71 < 3.47; W56 by the shifted rank and the
  S kill; the others on t or sign).
- **Not in G:** panel gates without a loader for the vectorised fitter (W41, W41n, W50, W63, W64,
  R64, W66, W70, W74, W76, R76, W78, R53, and the common-dose W73 / R73) and panel gates on days or
  weeks (W18, W22, W23, W25, W28, W40). All left-out panel gates failed except W73 (a kill-only pass
  under its full rule, killed by R73): leaving out fails only weakens the tally; W73 is S2.
- **Power p_i(r):** pass rate of rule (d) (b < 0, DK t <= -2, shifted rank <= the gate's own need,
  IAAFT rank <= 2 of 41, abs t above the nested S 95% abs t) in panel-power-1's PS cell (planted
  lag-0 slope of partial R^2 r on shared-phase surrogates of the gate's own dose, the real outcome
  as noise, 1,000 draws, nested S 1,000). Cached draws for W39 / W53 / W55 / W56; new runs for W38,
  W54, W57, W59. Linear in sqrt(r) between grid points.
- **F(r)** = P(every gate in G fails given common r): (1) independent product; (2) cluster bound,
  min of 1 - p within each cluster (valid under any dependence there), independent across P and J;
  (3) no assumption, min over all eight. r90 / r95 = smallest r with F < 0.10 / 0.05.

## Result

**Power of rule (d) per design (PS, % of 1,000 draws):**

| Design | r 0 | 0.5% | **1%** | 2% | 4% |
|---|---:|---:|---:|---:|---:|
| W38 (new) | 3.2 | 15.3 | **23.7** | 38.6 | 66.4 |
| W39 | 2.7 | 32.4 | **54.5** | 85.8 | 98.9 |
| W53 | 3.6 | 22.7 | **35.8** | 58.3 | 87.1 |
| W54 (new) | 1.5 | 23.0 | **39.1** | 63.7 | 89.6 |
| W55 | 1.6 | 23.8 | **43.2** | 69.9 | 91.3 |
| W56 | 3.1 | 18.1 | **31.5** | 51.4 | 83.0 |
| W57 (new) | 1.7 | 24.1 | **44.7** | 71.2 | 90.4 |
| W59 (new) | 2.7 | 31.1 | **53.8** | 81.3 | 98.5 |

Every new design keeps its size (1.5-3.2% at r = 0). W38 is the weakest design in the set (355
rows); W59 is as strong as W39.

**Probability of the observed run (all eight fail):**

| Reading | r 0 | r 0.5% | **r 1%** | r 2% | r90 | **r95** |
|---|---:|---:|---:|---:|---:|---:|
| 1 independent (main) | 0.816 | 0.111 | **0.013** | 0.0001 | 0.53% | **0.69%** |
| 2 cluster bound (P, J) | 0.933 | 0.466 | **0.210** | 0.027 | 1.45% | **1.77%** |
| 3 no assumption | 0.964 | 0.676 | **0.455** | 0.142 | 2.57% | **3.34%** |
| S1 own rules, at most 1 pass (W53 passed "both") | 0.929 | 0.161 | 0.019 | 0.0001 | 0.62% | 0.79% |
| S2 rule (d), W73 counted as a pass | 0.984 | 0.395 | 0.093 | 0.002 | 0.98% | 1.20% |
| S4 leak-free draws, independent | 0.856 | 0.130 | 0.015 | 0.0001 | 0.56% | 0.72% |

Likelihood ratio against no effect (reading 1): 0.136 at r = 0.5%, 0.017 at 1%, below 0.001 at
2% (cluster bound 0.50 / 0.22 / 0.03). **S3, Monte Carlo error:** 5-95% of 2,000 resamples of the
draws: r95 0.67-0.71% (main), 1.73-1.82% (cluster), 0.77-0.81% (S1); r90 0.51-0.55 / 1.40-1.49 /
0.60-0.64%. The simulation error is small against the gap between the readings.

**Reading 4 (where the truth sits between 1 and 2):** the real quarterly doses in P are
correlated on their common cells: W55-W56 +0.67 (house prices: growth and valuation), W53-W54 and
W53-W56 +0.41, the rest -0.02 to +0.16; effective number of independent doses 3.72 of 5 (W57 is
annual and left out of this matrix). The gates also share one outcome panel. So the independent
reading overstates the evidence; the cluster bound (one effective test per cluster) understates
it. Neither number is "the" answer: a joint simulation would be needed (follow-up).

**Reading 5 (heterogeneous effects, independent):** if only some gates carry the effect and the
rest are null, the run of fails stays at least 10% likely with up to **5** of the 8 (the weakest:
W38, W56, W53, W54, W55) carrying r = 1% (6 of 8 at the 5% line), and with up to 3 of 8 carrying
r = 2%.

## Reading (by the card's rules)

1. **Headline: a common effect on all eight designs is jointly ruled out at 95% from somewhere
   between r = 0.69% and 1.77% upward (the range, not either end, is the finding).** r >= 0.69%
   (0.53% at 90%) if the gates were independent. They are not; under the cluster bound, which
   allows any dependence within the two shared outcome panels, only **r >= 1.77% (1.45% at 90%)**
   is ruled out; without any assumption, r >= 3.34%. At r = 1% the observed run has probability 0.013
   (independent) to 0.21 (cluster bound).
2. **Sensitivities move little:** each gate's own (pre-#284) rule with W53's pass gives r95 0.79%;
   counting the left-out W73 pass as a pass with zero power (the most conservative) 1.20%;
   leak-free draws 0.72% (cluster 1.78%).
3. **What it says:** the panel fails together carry more evidence than any single fail: a common
   effect at an information ratio of about 0.10 per market-year (r = 1%) on all eight is unlikely
   if they are roughly independent, and an effect at about 0.13-0.14 (r about 1.8-2%) is unlikely
   under any dependence within the panels. **What it does not say:** nothing about any one
   mechanism (reading 5: most single gates could still carry r = 1%), nothing about effects at or
   below about 0.5% (information ratio 0.07, where every design is weak), nothing about
   longer-lag links (panel-power-1's lag-0 plant), nothing about the gates left out. No past
   verdict changes, no mechanism is resurrected, no count or rule changes.

## Guess against result

New designs at r = 1%: W54 35 (**right**, 39.1), W59 35 (**wrong, higher**: 53.8), W57 30
(**wrong, higher**: 44.7), W38 25 (**right**, 23.7). F(1%) 0.02-0.05 (**wrong, lower**: 0.013);
r95 main 0.8-1.2% (**wrong, lower**: 0.69%); r90 0.7-1.0% (**wrong, lower**: 0.53%); F(0.5%)
0.2-0.3 (**wrong, lower**: 0.11); F(2%) < 0.001 (**right**). Cluster bound r95 2.5-4% (**wrong,
lower**: 1.77%); no-assumption "> 4% or near 4%" (**partly**: 3.34%). Within-P dose correlations
|rho| < 0.4 (**wrong**: W55-W56 +0.67, two at +0.41); effective number 4-6 (**slightly lower**:
3.72). Reading 5 at 1%: 3-4 of 8 (**wrong, higher**: 5-6). S1 similar (**right**, 0.79%); S2 +0.2
to +0.4 points (**about right, a little more**: +0.51 at 95%).

## Limits

- **Dependence is bounded, not modelled.** Reading 1 assumes independent gates; the doses share
  one outcome panel and correlate up to +0.67. The honest summary is the range 0.69-1.77% (r95).
  The cluster bound still treats the two outcome panels (P and J) as independent of each other,
  though they overlap in markets and years; only the no-assumption reading (3.34%) drops that.
- **Common effect only.** A single r on every predicted side is a strong alternative; reading 5 is
  the only heterogeneous reading.
- **Eight of the 29 panel gates the card lists** (15 without a loader, 6 on days to weeks). Left-out fails would tighten the tally; the one left-out pass
  (W73) is S2. The set was chosen by loader availability, not outcome.
- Power inherits panel-power-1's limits: lag-0 linear link, real controls not moved by the planted
  term (slightly overstates power), PS surrogates partly aligned with the real dose (leak-free
  rows show it moves nothing here), and W38 / W39's extra own conditions left out (rule (d) is a
  uniform yardstick; S1 uses their own rules as upper bounds).
- p_i between grid points is interpolated in sqrt(r); the 0.25-1% stretch carries r90 / r95 of
  reading 1.

## Do not redo

Rule (d) power, PS, 1,000 draws, nested S 1,000, at r 0 / 0.25 / 0.5 / 1 / 2 / 4% on W38, W54,
W57, W59 (panel-power-1's grid; W39 / W53 / W55 / W56 are panel-power-1's), and the common-effect
tally across these eight under the independent, cluster-bound and no-assumption readings with the
card's sensitivities.

## Follow-ups (not run here)

- **DEEPER (launched as lane `tally-2`):** a joint simulation of the P cluster (one planted r in all five quarterly doses at
  once, real outcome, the doses' joint shared-phase surrogates) to replace the 0.69-1.77% range
  with one number.
- **WIDER:** extend G with W41, W41n, W50, W63 (panel-snull-2 loaders; need a `g5.Panel` adapter
  with their own DK lags) and the bond panels W66 / W70 / W76 / R76 / W78; each added fail tightens
  the tally.
- **DEEPER, to be carded on its own:** a pooled reading of the t's themselves (not pass / fail),
  which would use more of the evidence; it is a pooled test, so its card must say it re-scores
  nothing.

## Rows in `tries.md`

Two `note` rows (the new PS power runs; the tally), none counted as a try of a strategy or gate.
