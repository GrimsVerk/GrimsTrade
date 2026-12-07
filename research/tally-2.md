# tally-2: simulated jointly, the eight failed panel gates rule out a common partial R^2 of about 0.8-0.9% at 95% (card rule 0.81%; post hoc marginal-calibrated ~0.9%), about 1.1-1.3% with nothing assumed about W38/W39/W57

DEEPER / meta lane `tally-2`, 2026-12-07 (UTC; descriptive; desktop cache). Branch `tally-2`
(from `main` 94f8c35), PR #372. tally-1's (#362) DEEPER follow-up 1. Research only: no strategy,
no new gate, **nothing re-scored, no verdict or count change, no mechanism resurrected, nothing
adopted**. No download (0 bytes); new per-draw summaries 6.3 MB in the local cache (`tally-2/`).

- Card [`cards/tally-2.md`](cards/tally-2.md), pushed before any number (88f3406), with an
  addendum (c0f5c8c) written after check 3 failed and before any rate was read.
- Code `research/lib/tally2.py`, offline tests `tests/test_tally2.py` (8), pushed before the first
  run (af091c6); it imports `panelpower1` (the PS fitter `batch_stats`, the planted slope and the
  rule pieces unchanged) and adds the joint dose draw, the post hoc fill and the readings.
- Checks before any rate: [`results/tally-2-check.md`](results/tally-2-check.md) (J) and
  [`results/tally-2-check-J2.md`](results/tally-2-check-J2.md) (J2).
- Tables: [`results/tally-2.md`](results/tally-2.md), every number in `results/tally-2.json`.
  1,000 joint draws per variant, nothing cut; 10 processes of 3 BLAS threads, about 7 minutes,
  under 0.25 GB each (about 0.74 GB in all). That is more than the addendum's up to 6 processes
  of 2 threads: the lane stopped its own first 6 runs by their PIDs and restarted them as 10.
  Batches are seeded and checkpointed (finished batches kept), so the restart changes no draw.

## Lead's calls (desktop lead, 2026-12-07)

- **Headline, citing both:** the eight failed panel gates rule out a common partial R^2 of
  **about 0.8-0.9% at 95% (card rule 0.81%; post hoc marginal-calibrated ~0.9%), about 1.1-1.3%
  with nothing assumed about W38/W39/W57**. This supersedes tally-1's range 0.69-1.77% as the
  headline. Both numbers carry a failed pre-stated check (J fails check 3; J and J2 fail
  check 5); the calibrated one is post hoc (after the rates) and has no bootstrap.
- **Error model:** the PS model (real outcome fixed, doses drawn) is accepted. The "real doses
  fixed, outcomes simulated" variant is dropped, not a follow-up: it needs an outcome-noise
  model this repo has not validated.
- **Counts unchanged:** nothing re-scored; main stays at 132 mechanisms, 91 gates, bar 0.00076
  (after #367).

## Question

tally-1 left a range: the run of eight failed panel gates rules out a common partial R^2 r of
0.69% or more at 95% if the gates are independent, 1.77% under the cluster bound. Most of the
gap is the five quarterly-dose gates on the 21-market relative USD outcome (W53, W54, W55, W56,
W59), whose doses correlate up to +0.67. Simulate their dependence instead of bounding it: one
joint draw plants the same r in all five, each gate's full rule (d) runs on it, P(all five fail)
is counted, and the result is combined with W38, W39 and W57.

## Method (the card's, with its addendum)

- **Error model:** panel-power-1's PS cell per gate, unchanged: the real outcome as noise, a
  shared-phase surrogate of the gate's dose as the planted dose, y' = y + beta D at lag 0 with
  partial R^2 r, then DK t, 40 shifted calendars, 40 IAAFT surrogates and the nested S kill
  (1,000). Rule (d): b < 0, t <= -2, shifted rank <= 2 of 41, IAAFT rank <= 2 of 41, abs t above
  the nested S 95% line.
- **Joint draw:** the five dose grids stacked on their common quarterly calendar (280 quarters,
  99 market columns) with **one random Fourier phase per frequency for all columns**, then each
  gate's part rank-remapped and demeaned as `paneldksize1.shared_phase` (to which it reduces for
  one gate: tested). The real outcome is common to all five gates, the drawn doses keep their
  cross-correlation, so both sources of cross-gate dependence are in each draw.
- **J (card) and J2 (post hoc, addendum):** J zero-fills each gate's undefined cells before the
  phase draw. **Check 3 failed for J:** it dilutes the cross-gate dose correlation where the
  gates' spans differ (W55-W56 +0.44 drawn against +0.67 real; W53-W56 +0.31 against +0.41, about
  the square root of the overlap share). J2 fills those cells, for the phase draw only, with the
  best linear prediction from the other gates' doses (real 5 x 5 correlation); **J2 passes check
  3 on all ten pairs** (W55-W56 +0.664 against +0.666). Same phase, IAAFT and nested-S streams
  (paired). r grid 0 / 0.25 / 0.5 / 0.75 / 1 / 1.25 / 1.5 / 2 / 3 / 4%.
- **Main F(r)** = F5(r) (counted share of joint draws where all five fail, linear in sqrt(r)) x
  (1 - p) of W38, W39 (panel-power-1 / tally-1 cached PS draws) and W57 (tally-1), these three
  taken as independent. S1 bounds W57 with the five (Frechet), S2 also bounds W38 with W39.

## Result

**Checks.** 2 (real t of the five reproduce the records): pass. 3: J fails (two pairs), J2
passes. **4, size at r = 0: pass** (rule (d) 1.4-4.5% per gate; P(at least one of five passes | r
0) 11.1% for J2 against 14.1% if independent). **5, marginals equal tally-1's: fail for both
variants** in two cells each: the joint draws give W56 and W59 more power than their own PS runs
(J2 at r = 2%: W56 62.2 against 51.4%, W59 86.4 against 81.3%; J: W56 at 1% and 2%). Cause
candidate, as the card named it: the longer common FFT calendar (280 quarters against W56's own
161 and W59's 196) changes the surrogates' spectrum for the late-starting gates. Higher marginal
power lowers F, so the uncalibrated readings lean slightly toward ruling out too much.

**Dependence (J2, correlation across draws):** the five t's co-move strongly: W53-W54 +0.82,
W55-W56 +0.77, W53-W56 / W54-W56 +0.51 / +0.52, W54-W55 +0.46, W55-W59 +0.42, W56-W59 +0.41,
W53-W55 +0.37; W59 with W53 / W54 -0.17 / -0.13. Pass indicators at r = 1%: up to +0.47.

**The five alone, P(all five fail):**

| | r 0 | 0.5% | 1% | 1.5% | 2% |
|---|---:|---:|---:|---:|---:|
| J2 joint (counted) | 0.889 | 0.316 | **0.152** | 0.055 | 0.021 |
| J2 marginals, independent | 0.859 | 0.205 | 0.051 | 0.011 | 0.002 |
| J joint (counted) | 0.882 | 0.323 | 0.137 | 0.054 | 0.020 |

The joint run of five fails is 1.5 times as likely as independence says at r = 0.5%, 3 times at
1%, 10 times at 2%.

**All eight, F(r) and the common r ruled out:**

| Reading | F at r 0.5% | **1%** | 2% | r90 | **r95** |
|---|---:|---:|---:|---:|---:|
| **J, main (headline by the addendum's rule)** | 0.140 | **0.026** | 0.0005 | **0.61%** | **0.81%** |
| J2, main | 0.137 | 0.029 | 0.0005 | 0.61% | 0.83% |
| J2, S1 (W57 bounded) | 0.181 | 0.053 | 0.002 | 0.75% | 1.02% |
| J2, S2 (W57 and W38 / W39 bounded) | 0.214 | 0.069 | 0.003 | 0.85% | 1.13% |
| J2, main, five marginals calibrated to tally-1's (post hoc) | 0.172 | 0.041 | 0.001 | 0.67% | 0.91% |
| J, main, calibrated (post hoc) | 0.166 | 0.038 | 0.001 | 0.65% | 0.89% |
| J2, S2, calibrated (post hoc) | 0.267 | 0.096 | 0.006 | 0.97% | 1.26% |
| reference: all eight independent, J2 marginals | 0.089 | 0.010 | 0.000 | 0.48% | 0.65% |
| tally-1 reading 1 / reading 2 (for comparison) | 0.111 / 0.466 | 0.013 / 0.210 | | 0.53 / 1.45% | 0.69 / 1.77% |

**S4, Monte Carlo error** (2,000 bootstrap resamples, whole joint draws): main r95 5-95%
0.79-0.87% (J2), 0.77-0.85% (J); r90 0.58-0.64%. Width 0.08 points, inside the card's 0.20 target:
no extension.

## Reading (by the card's rules)

1. **One number:** with the dependence among the five quarterly gates simulated, the run of
   eight fails rules out a common partial R^2 of **r >= 0.81% at 95% and r >= 0.61% at 90%**
   (the addendum's rule: J2 failed check 5, so J's main reading is the headline; J2 gives 0.83 /
   0.61%, the same within MC error; the lead's headline cites it with the calibrated ~0.9%, see
   Lead's calls). This replaces tally-1's range 0.69-1.77%: it sits near the
   independent end, because a cluster bound throws away four of five tests while the simulated
   dependence costs only a factor 1.5-3 in P(all fail) at r 0.5-1%.
2. **How firm it is:** the remaining assumption is the independence of W38, W39 and W57 from the
   five and each other; bounding them (S2) gives 1.10-1.13%. The two failed checks both lean the
   headline low: J keeps only part of the dose dependence (check 3), and both variants give W56 /
   W59 more power than their own PS runs (check 5). Correcting the five marginals to tally-1's,
   post hoc, gives **0.89-0.91% (r90 0.65-0.67%)**; this is the better single estimate, but it is
   post hoc and has no bootstrap. A fair summary: **a common r of about 0.9% or more is ruled out
   at 95%; about 1.1-1.3% if nothing is assumed about the three gates outside the panel.**
3. **What it says:** at r = 1% (an information ratio of about 0.10 per market-year) on all eight,
   the observed run of fails has probability about 0.03-0.04, not 0.013 (independent) nor 0.21
   (cluster bound). **What it does not say:** nothing about any one mechanism (tally-1's reading
   5 still holds: several single gates could carry r = 1% alone), nothing about effects that
   differ across gates, other lags, or the gates outside tally-1's set. No past verdict changes,
   no mechanism is resurrected, no count or rule changes.

## Guess against result

t correlation at r 0: W55-W56 about +0.5 (**wrong, higher**: +0.77), other pairs +0.1 to +0.3
(**wrong, higher**: up to +0.82 for W53-W54; W59 with W53 / W54 negative). F5(1%) 0.10-0.13
(**wrong, higher**: 0.152 / 0.137), F5_ind about 0.07 (**wrong, lower**: 0.051); F5(0.5%) about
0.30 (**right**: 0.316). Main F(1%) about 0.02 (**about right**: 0.026-0.029). Main r95 0.8-0.9%
(**right**: 0.81 / 0.83%), r90 about 0.65% (**about right**: 0.61%). S1 about 1.0% (**right**:
1.02%), S2 about 1.2% (**close**: 1.13%). Bootstrap width about 0.1 points (**right**: 0.08).
Not guessed: check 3 failing for J, check 5 failing for both.

## Limits

- **Two failed pre-stated checks**, stated above; J2 is post hoc (after check 3, before any
  rate), the calibrated reading is post hoc (after check 5, after the rates).
- **PS error model:** the real outcome is fixed and the doses are drawn (panel-power-1's cell);
  the lead's "real doses fixed, outcomes simulated" variant needs a validated outcome-noise model
  and was not run (dropped by the lead's call). Each gate has its own planted term (y + beta_i D_i), not one world with all
  five effects in one outcome.
- **Outside the joint draw:** W38, W39 (JST annual panel) and W57 (annual July-June dose on the
  same markets) enter as independent in the main reading; S1 / S2 bound them.
- Inherits tally-1's and panel-power-1's limits: lag-0 linear plant, real controls not moved,
  common effect only, eight of about 25 panel gates.

## Do not redo

The joint simulation of the five quarterly-dose gates (W53, W54, W55, W56, W59) under rule (d),
PS cell, 1,000 joint draws on the r grid 0-4% (zero-filled J and filled J2, paired), and its
combination with W38, W39, W57 under the main, S1, S2 and calibrated readings.

## Follow-ups (not run)

- **DEEPER:** a joint draw that matches both the cross-gate correlation and each gate's own
  marginal power (e.g. per-gate FFT on its own span with phases drawn jointly by frequency
  interpolation), so that checks 3 and 5 pass together and the calibration is not needed.
- **DEEPER:** joint simulation of the JST pair W38 / W39 (a common annual calendar), which would
  remove the last within-cluster independence assumption (S2 shows it is worth up to 0.3 points).
- **WIDER (tally-1's):** extend the set with W41, W41n, W50, W63 and the bond panels; each added
  fail tightens the tally.

## Rows in `tries.md`

Two `note` rows (the joint runs and checks; the combined tally), none counted as a try of a
strategy or gate.
