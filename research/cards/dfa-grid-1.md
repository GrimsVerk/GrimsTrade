# Card dfa-grid-1: did the DFA box-grid jitter cost W60 and W63 power?

Lane `dfa-grid-1` (2026-12-02, UTC; DEEPER methods lane, **descriptive only**). No strategy, no
gate, no new verdict, no count change, no adoption decision. **W60 and W63 stay closed: no fit of
the real bond outcome on any new dose is run** (part b uses rotated outcomes only, and the
rotations that would put the real alignment back are excluded). Question from infl-memory-xc-1
(#281, follow-up 2) and wide-35 (W60). **Card written and pushed before any number of this lane
is computed.**

## What was seen before this card (disclosed)

- W60's record (`research/wide-35.md`, `results/inflation-memory.md`): US dose lag-1 acf 0.883,
  |end - start| / SD 0.28 (phase surrogates, gating), gate t -0.62, shifted null SD 1.13.
- W63's record (`research/infl-memory-xc-1.md`, `results/inflation-memory-xc.md`): pooled
  within-country lag-1 acf of the demeaned dose 0.694 on the gate rows (surrogates shown only),
  gate t -0.70, shifted null SD 0.75; 2,461 rows.
- The cause named there (not measured): `wide35.dfa_alpha` builds non-overlapping boxes from the
  window's first month, so the whole box grid moves one month each month.

## Question

(a) How much of the month-to-month movement of the rolling DFA-1 exponent is box-grid noise?
(b) Did that noise cost W60's and W63's gate designs power to find a real, small term-premium link?

## Estimators (frozen)

All on W60/W63's p* (trailing-seasonally-adjusted monthly CPI inflation), window 120 months,
scales {6, 8, 10, 12, 15, 20, 24, 30}, slope of ln F on ln s, as `wide35.dfa_alpha`.

- **Current** a_cur(m): boxes at window positions 0, s, 2s, ... (offset o = 0), F^2(s) = mean
  squared linear-detrend residual over those boxes (exactly `wide35.dfa_alpha`; a test checks
  equality).
- **Grid-averaged** a_grid(m): F^2(s) = (1/s) * sum over o = 0..s-1 of F^2_o(s), where F^2_o(s)
  is the current definition with boxes at o, o+s, ... fully inside the window. The current
  estimator is the o = 0 member of this average.
- **Calendar-anchored** a_cal(m) (shown in part a only): boxes start at absolute months with
  index = 0 mod s (y * 12 + month - 1), fully inside the window; most boxes then stay the same
  from one month to the next.

Doses built from each a exactly as in the gates: W60 (US, P8 vintage BLS CUUR0000SA0, `wide35`): D =
a - mean over m-60 .. m-1. W63 (7 countries, BIS CPI, `inflmemxc1`): stale rule, own detrend,
demeaned across JP, GB, CH, CA, DE, SE, NO by month.

## Part (a): descriptive noise comparison

For the US (W60 series) and each of the 7 countries, on the gate rows' months (US 1991-01 ..
2024-09; panel 1991-01 .. 2024-07, each country's defined months): SD and lag-1 acf of a and of
the own-detrended dose; SD of the month-to-month change; corr(a_cur, a_grid); jitter share =
var(a_cur - a_grid) / var(a_cur). Panel: pooled within-country lag-1 acf of the demeaned dose
(W63's 0.694 for the current). Plus W60's surrogate-rule inputs (acf, end gap) per dose.

**Premise check, fixed now:** grid noise is "the cause" of the jitter if the grid-averaged dose's
SD of month-to-month change is at least 20% below the current one's in the US and in at least 5 of
the 7 countries. Otherwise the record says the premise is wrong (part b still runs, as a check).

## Part (b): planted-link power simulation (a planted-signal control)

Designs, unchanged from the cards: **W60** (US, 405 rows 1991-01 .. 2024-09, outcome 10-year par
bond excess over French RF m+2 .. m+13, controls c12, c1, rv, NW 12, `wide28.fit`; gate: b > 0,
t >= 2, rank of t <= 2 of 41 among the 40 shifts k = 25..103 (odd), and <= 2 of 41 among 40
surrogates of the dose when that dose's acf1 >= 0.8, family iaaft if |end - start| / SD > 1 else
phase, seed 2760). **W63** (7-country panel, the 2,461 gate rows (country, month), outcome the
relative excess m+3 .. m+14, controls c12, c36, country dummies, DK by month 18 lags,
`inflmemxc1.fit`; gate: b > 0, t >= 2, shifted rank <= 2 of 41, and IAAFT surrogate rank
(`hhcredit1.surrogates`, seed 6363) <= 2 of 41 when that dose's pooled acf1 >= 0.8). Each dose
gets the gate's own rule from its own dry-run statistics (so a smoother dose may face gating
surrogates that the current one did not); the shifted-family-only pass is shown beside it.

- **Noise (the real outcome's structure, no link):** circular rotation of the real monthly
  series by o months inside a fixed span; the outcome and every control are rebuilt from the
  rotated series. W60: the monthly bond excess and the month's sum of squared daily 10-year
  yield changes (rv), span 1990-03 .. 2025-10. W63: the 7-country monthly relative excess panel
  rotated jointly (one o for all countries, keeping the cross-section), span = months where all
  7 are defined, through 2025-08. Draws: o = 24, 26, 28, ..., L - 24 (L = span length): no
  draw within two years of the real alignment, deterministic, no random numbers.
- **Plant:** y_syn(row) = y_noise(row) + beta * D_true(row), beta > 0 set in each draw so that
  beta^2 var(D_true) / (beta^2 var(D_true) + var(y_noise)) = R^2 over the gate rows (panel: y
  variance within country). R^2 levels 0, 0.5%, **1% (headline)**, 2%.
- **Truth A (primary):** D_true = the grid-averaged dose. Reason: the part of the current dose
  that depends on which month the box grid starts in has no economic meaning, so a real link
  would run through the grid-free part. This favours the grid-averaged dose (it is measured
  without error here). **Truth B (shown):** D_true = the current dose (the reverse bias). The
  truth is between the two.
- Each draw fits both doses (current, grid-averaged) on the same y_syn; placebos (shifted and
  surrogate) are refit on the same y_syn.

**Outputs:** per design x truth x dose x R^2: pass share (power), shifted-only pass share, share
t >= 2, median t; at R^2 = 0 the false-pass share (size); at 1% the paired discordant counts
(draws where only one dose passes).

**Reading, fixed now:** at R^2 = 1% under truth A, **jitter cost the design power** if the
grid-averaged dose's pass share exceeds the current one's by at least 5 percentage points;
otherwise "no material cost". If both pass shares are below 20%, the record also says the design
could not find a 1% link with either dose (jitter or not). Truth B is reported beside it, not
read as the verdict. The draws are overlapping rotations, so their effective number is well
below the count; the record says so and reports the paired difference, not a p-value.

## What this does not do

No re-gate: no fit of the real outcome on the grid-averaged dose, no new W id, no count change.
A grid-averaged DFA dose for a future gate would need its own card and unseen data.

## Tries rows

One `note` row for part (a); one `control` row (idea `dfa-grid-control`, protocol's planted-signal
rule) for part (b). Record `research/dfa-grid-1.md`; a short `gate-null.md` section.
