# Card w38-sweden-1: is Sweden's weight in W38's true slope in the dose or in the outcome?

Lane `w38-sweden-1` (2026-12-02, UTC; DEEPER methods lane, **descriptive only**; follow-up 1 of
lomo-null-1, PR #298, after panel-tdrop-1, #293). No strategy, no backtest, no gate, no new
verdict, no count change, no adoption decision. W38 stays failed (jst-gates-1: t -1.88, rank 3
of 21). **Card written and pushed before any number of this lane is computed.** (The records
quoted below were read to write it; the only data looked at so far are the year spans of the
14 countries' doses and returns, to fix the surrogate spans.)

## Question

W38 `consumption-cycle` (jst-gates-1): next year's log equity return over bills on the
Hamilton-filter cycle of log real consumption (JST R6 `rconsbarro`, verified in
`jstgates1.cons_dose`: z-scored per country over 1880-1946), country dummies, controls (own
trailing 1- and 3-year log excess return, `eq_dp`), Driscoll-Kraay t (2 lags), 355 rows,
14 countries, outcomes 1904-1913, 1920-1938, 1947. Its true t rests on Sweden: Sweden holds 51%
of b (FWL split), is in all 8 halving pairs (panel-tdrop-1), and the pair-halving share is at the
91st percentile of its matched null (lomo-null-1, "more concentrated", just past the 90 line).
**Does Sweden's weight come from its dose (its consumption path), its outcome (its returns), or
only from the two together?** And is it a data quirk or a few years?

## Data and code

Cached JST R6 (no download). W38 rebuilt with its own loader and fit (`jstgates1.load_jst`,
`gates`, `cons_dose`, `base_rows`, `stat`; imported, not edited). FWL split with
`paneltdrop1.fwl_split` and `paneltdrop1.capture_design` (merged, imported). IAAFT with
`gatenull6.iaaft_batch` (Schreiber-Schmitz, 100 rounds). Smoothing screen with
`smoothscreen1.screen` / `classify`. New code: `research/lib/w38sweden1.py`, tests
`tests/test_w38sweden1.py` (offline). Results: `research/results/w38-sweden-1.md`.

**Reproduced** when the full-sample t is within 0.006 of -1.88, rows exactly 355 and Sweden's FWL
share within 1 point of 51%. If not, no cell is run and the record says so.

## Cells (fixed now)

Let b_true, t_true be W38's true fit, c_SWE Sweden's FWL contribution to b (the sum over its rows
of the residualised dose times the residualised outcome over the total residual dose variance;
the 14 contributions sum to b), and s_true = c_SWE / b_true (about 0.51).

- **(a) Sweden's dose by its own surrogates.** 200 IAAFT surrogates of Sweden's z-scored dose on
  its whole span 1880-1946 (67 years, no gap), seed 3801. Each replaces Sweden's dose; every
  other country's dose, all outcomes, all controls and the rows stay. Per draw: t, b, c_SWE.
- **(b) Sweden's outcome by its own surrogates.** 200 IAAFT surrogates of Sweden's annual log
  excess return (equity total return over bills) on 1871-1947 (77 years, no gap), seed 3802.
  Each replaces Sweden's whole return series, so the outcome and Sweden's own trailing-return
  controls (lags of the same series) move together; every other country and Sweden's dose stay.
  Shown beside it, not read: (b') the same draws as the outcome only (`stat(..., out_y=...)`),
  with Sweden's real trailing returns as controls.
- Reported per family: the distribution of t (5/50/95%, extremes, share with t <= t_true, share
  with t <= t_true / 2, i.e. not halved), Sweden's share **against the true b**, c_SWE / b_true
  (5/50/95%; the deciding measure, stable when a draw's b is near 0), and against the draw's own
  b, c_SWE / b_draw (shown; unstable near b = 0), and the rows (must stay 355).
- **(c1) Data look at `rconsbarro`, 14 W38 countries.** Per country on 1880-1946 (the dose's
  z-score span): `smoothscreen1` class and flags on the annual log level (annual mode); jumps:
  years with |change of log consumption| > 4 x the country's own robust SD (1.4826 x MAD of the
  changes 1881-1946), listed by year, and the same count on 1903-1946 (the dose years W38 uses);
  repeated values (zero changes); Sweden's dose extremes (the five largest |z| years, with their
  log changes).
- **(c2) Sweden's contribution by year.** c_SWE split by outcome year; the share of c_SWE carried
  by its top 1 / 3 / 5 years (largest contributions in b's direction, as a share of c_SWE);
  benchmark: the same top-3 share for every other country whose contribution has b's sign; shown:
  t after removing Sweden's top-3 rows only (rows removed, as panel-tdrop-1's rule).
- **(d) Anatomy (exact).** With D the total residual dose variance and, for country g, Sx_g its
  sum of squared residual doses, Sy_g its sum of squared residual outcomes and r_g =
  sum x~y~ / sqrt(Sx_g Sy_g): c_g = r_g sqrt(Sx_g Sy_g) / D. Against the mean country
  (c_typ = b / 14, Sx_typ and Sy_typ the means over the 14, r_typ defined by the same identity),
  ln(c_SWE / c_typ) = ln(r_SWE / r_typ) + 0.5 ln(Sx_SWE / Sx_typ) + 0.5 ln(Sy_SWE / Sy_typ):
  the co-movement, dose-leverage and outcome-leverage terms (rows per country enter Sx and Sy;
  Sweden's row count is reported). Defined only when r_SWE and r_typ have b's sign.

## Reading rule (fixed now)

Let p_a and p_b be the shares of (a) and (b) draws with c_SWE / b_true < s_true / 2 (Sweden's
contribution below half its true value, against the true b; a sign cross counts).

| p_a | p_b | line |
|---|---|---|
| >= 0.75 | < 0.75 | **dose-driven**: Sweden's weight needs its actual consumption path; random returns of Sweden's own spectrum still often give it half its weight |
| < 0.75 | >= 0.75 | **outcome-driven**: the mirror case |
| >= 0.75 | >= 0.75 | **joint (alignment)**: Sweden's weight needs its actual dose and its actual returns together; neither series alone carries it (the expected case if it is co-movement) |
| < 0.75 | < 0.75 | **leverage**: Sweden's own series make a large contribution likely whatever their timing |

(d) names the **main source** as the largest of its three log terms (co-movement, dose leverage,
outcome leverage), and "mixed" if the largest is less than half of their sum of positive terms.
(c1) reads **"data quirk"** only if Sweden is flagged `smoothed` or `stale` while at most 3 of the
other 13 are, or Sweden has a jump (as defined) in 1903-1946 that falls in one of its top-3 (c2)
years' dose years; otherwise "no quirk found by these checks". (c2) reads **"a few years"** if
Sweden's top 3 years carry >= 50% of c_SWE, else "spread".

None of these lines changes a verdict: W38 stays failed; counts unchanged.

## Guess (before any number)

- (a) and (b): both p >= 0.75, line "joint (alignment)" (65%); "dose-driven" 15%, "leverage"
  15%, "outcome-driven" 5%.
- Median t under (a) and under (b) between -1.2 and -0.6 (60%): Sweden's removal by surrogate
  takes the t to about its drop-Sweden value (-0.97).
- (d) main source: co-movement (55%), dose leverage (25%), outcome leverage (20%).
- (c2) "a few years" (60%), probably years around 1920-1922 or 1930-1932.
- (c1) "no quirk found" (65%).

## Limits (known now)

- IAAFT keeps Sweden's own distribution and spectrum but breaks its alignment with the other
  countries (common shocks) as well as with its own other series; that is the point here, but it
  also removes Sweden's share of the cross-country common component.
- (b) changes the trailing-return controls with the outcome; (b') shows the outcome-only variant.
- 200 draws per family: shares are within about +-3 points (binomial SE at 0.75).
- One fit (W38's); no null for (c2)'s top-3 share beyond the other countries' benchmark.
