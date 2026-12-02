# Card gate-null-6: crisis-dominated weekly doses, and a regime-shift flag for every dry run

Lane `gate-null-6` (2026-12-02, UTC; DEEPER methods lane). Methodology study: no strategy, no
backtest, no new gate, no new verdict, no count change, **no adoption decision** (anything
below is proposed only). **Card written and pushed before any number of this lane is
computed.** Only dose-side facts already in the record were looked at before this card (W58's
dose: lag-1 acf 0.68, skewness +0.59, its biggest weeks in 2003-07/08, 2008-01..04,
2008-09..10, 2009 after-echo, 2011-09; the top 5% of dose weeks carry about 45% of its
variance). No t, no outcome number of this lane exists yet.

Source: next-steps Lane queue 15(c) and 13(a). Do not redo: gate-null-2 (#207, size of the
rank rule for persistent doses, the 0.8 "both" threshold), gate-null-4 (#248, a slow dose's
post-2009 break, monthly US 12-month outcome), gate-null-5 (#259, slow panel doses),
panel-episodes-1 (#262, panel episodes), wide-33 (#268, W58 itself).

## Part A: how often does a crisis-dominated weekly dose's shifted null lean like W58's?

**Question.** W58 `settlement-fails` (weekly, lag-1 acf 0.68, below the 0.8 line where the
surrogate family would also gate) had an earlier-dose ("shifted") null that leaned toward the
predicted sign b < 0: median -0.30 and **5 of the 40 shifted t at or below -2** (k 95, 97, 99,
103, 105). Its dose is dominated by a few episodes. Under no true effect, how often does such a
dose's shifted null lean like that, and what is the false-pass rate of the current rule
(shifted calendars only below acf 0.8) for such doses? gate-null-2/4/5 simulated Gaussian
AR(1)/AR(2) monthly or panel doses; none simulated a few-spike weekly dose, which is new here.

**Outcome (fixed, real; keeps the outcome's own regimes and crises at their dates).** W58's
gate rows exactly: the 1,021 gate weeks 2004-03-17 .. 2025-10-01, y = 100 x ln TLT close from
the first bar >= w + 37 days over the first bar >= w + 9 days, four TLT past-return controls
(28/91/182/364 days), constant, Newey-West 4 lags over the week index (`wide33b.fit`). Before
any simulation the vectorised statistic must reproduce W58's true t (+1.16) and its 40 shifted
t (to 1e-6); if not, stop and say so.

**Dose grid.** Synthetic values are placed on the real dose's own 1,348 dates (1998-07-29 ..
2026-11-18, with its five 27-week gaps at series breaks), so every shifted calendar k = 27..105
(odd, weeks, by date as in `wide33b`) drops exactly the rows the real W58 placebo dropped. Each
synthetic dose is built on a continuous weekly path from 52 weeks before the first date:

    L_t = u_t + A * sum_j exp(-(t - t_j) / tau) 1[t >= t_j]     (u: AR(1), phi_b, unit SD)
    x_t = L_t - mean(L_{t-52} .. L_{t-1})                        (W58's own transform)

and x is read off at the real dose dates. Episodes j = 1..M start at uniform random weeks over
the whole path (no link to the outcome), all positive (fails spike up), tau = 8 weeks.

**Cells (fixed now), 2,000 null simulations each:**

| Cell | Episodes M | Target mean lag-1 acf of x | Episode size A |
|---|---:|---|---|
| E2-55, E2-68, E2-78 | 2 | 0.55 / 0.68 / 0.78 | calibrated: top 5% of dose weeks carry 45% of the variance (W58: 45.4%), on average |
| E5-55, E5-68, E5-78 | 5 | 0.55 / 0.68 / 0.78 | as above |
| G-55, G-68, G-78 | 0 (Gaussian control) | 0.55 / 0.68 / 0.78 | none |
| R (calibrated) | the real W58 dose, IAAFT-resampled (`gatenull2.iaaft_surrogates`, fresh per simulation): same values, same spectrum, random timing | 0.68 (exact values) | real |
| P (crisis-aligned, **not a pure null**) | E2-68's generator with episode 1 pinned to start 2008-09-24 (the real dose's autumn-2008 spike), episode 2 random | 0.68 | as E2-68 |

Calibration (phi_b, A) uses dose features only (500 draws per grid point, no outcome, no t),
and is done and written into the record before the first t of Part A. If a target cannot be
reached within 0.03 of acf or 5 points of the variance share, the nearest reachable value is
used and stated.

**Per simulation**: the true t, the 40 shifted t, and 40 IAAFT surrogate t of that simulation's
dose (`gatenull2.iaaft_surrogates`, up to 100 rounds, as W58's card used; if run time forces
fewer rounds, the cap is stated), all by the vectorised `wide33b.fit` statistic.

**Measured per cell:**

1. Shifted family: median (mean over simulations, 5/95%), SD, share |t| >= 2.
2. **W58-like lean** toward b < 0: **at least 5 of 40 shifted t <= -2** (primary); also median
   <= -0.30, and both together. The mirror toward b > 0 is reported too (equal in expectation
   for a symmetric null; not here, since the doses are skewed and the outcome is fixed).
3. False passes of the **current rule for acf < 0.8** (shifted only: sign * t >= 2 and rank <= 2
   of 41 on the predicted side), for a b < 0 and a b > 0 prediction; the rank-only rate; and the
   **"both"** rule (also rank <= 2 among the 40 IAAFT surrogates) as the "drop the threshold"
   alternative.
4. P(pass | W58-like lean toward the predicted sign) against P(pass | no such lean), each sign.
5. The true t's own spread (SD, share |t| >= 2).

**Power (only for the threshold question)**: in R and E2-68, an effect planted in the outcome
(y + beta x, beta set so the dose explains 1% of y's variance, b < 0 and b > 0), 1,000
simulations each: pass rates of shifted-only and "both".

**Decision rules (fixed now):**

- **Lean ordinary** if the W58-like lean toward b < 0 (5 of 40 <= -2) occurs in >= 5% of nulls
  in R or in at least three of the six E cells; **rare** if < 1% in R and in every E cell;
  otherwise **uncommon**.
- **Current rule mis-sized for such doses (material)** if the shifted-only false-pass rate,
  mean of the two signs, is > 5.9% (gate-null-5's line) in R or in at least two of the six E
  cells, or one sign's rate is > 7.3% (gate-null-2's mis-size line) in R or in at least two E
  cells. Otherwise not material. The G cells are the reference for "spikes" against "acf
  alone"; P is reported but does not count (not a pure null).
- **Threshold proposal** (proposed only, never adopted here): "both" for crisis-dominated
  doses below acf 0.8 is proposed only if the current rule is material **and** "both" brings
  the two-sign mean to <= 4.9% in R and every E cell **and** costs <= 5 points of power (#207's
  line) in R and E2-68. Otherwise no proposal.
- **Lean as a warning**: informative if, for the favoured sign, P(pass | lean) and
  P(pass | no lean) differ by >= 3 points and by a factor >= 2 (in R, or pooled over the E
  cells); otherwise not informative.
- W58's verdict cannot change (wrong sign, t +1.16); nothing here re-scores it.

## Part B: the cheap regime-shift diagnostic (from #248), as a descriptive table

**Function** (`research/lib/gatenull6.py`, offline-tested): given a gate's row dates, the dose on
its rows (true calendar), the outcome on its rows and the predicted sign, with cut 2009-01-01
on the dose (card) date:

- Delta_x = (mean dose on rows >= cut minus mean on rows before) / SD of the dose on the rows;
- Delta_y = the same for the outcome on the rows (the outcome's own post-2009 shift);
- p = share of rows >= cut; r_break = p (1 - p) Delta_x Delta_y (the dose-outcome correlation
  the two regime means alone would create);
- favoured sign = sign(Delta_x * Delta_y); **FLAG** if the favoured sign equals the predicted
  sign and |Delta_x| >= 0.25 and |Delta_y| >= 0.10; "n/a" if fewer than 24 rows on either side.
- One printable line for a gate's dry run (`dry_run_line`), to be called by future gates
  (proposed; not adopted).

**Gates (fixed rule)**: every single-series gate in `gate-null.md`'s width table, W19 on, with a
continuous dose (not a sparse event list: W31, W37, W40, W18 and the event gates before W19 are
out) and at least 24 rows on each side of 2009-01, whose dose and outcome rows can be rebuilt
from the cache with the gate's own module; each rebuilt gate must reproduce its stored true t
to two decimals (otherwise listed "not rebuilt", with the reason). Panel gates (W38, W39, W41,
W50, W53-W57) are out (not single-series; panel-episodes-1 covers them). Multi-asset gates
(one dose, several outcomes per date) use all their rows. Gates that cannot be rebuilt in the
lane's time are listed with the reason, never guessed.

**Descriptive only**: no verdict flips, no count change. The table shows Delta_x, Delta_y,
r_break, favoured sign, predicted sign, FLAG, the stored true t and verdict. Read-off (not a
test): do the four kill-only passes' gates (W32, W36 among single-series) sit on the flagged
side more often than failed gates? With so few passes this is a count, not a p.

## Records

`research/gate-null-6.md` (record), `research/results/gate-null-6-*.md` (numbers),
`research/tries.md` rows (one per measured part), a `gate-null.md` section. Code
`research/lib/gatenull6.py`, tests `tests/test_gatenull6.py` (offline).

## Guess (before any number)

- The lean: ordinary for E2/R (a few spikes make every shifted calendar a copy of one or two
  episodes moved onto other outcome weeks; 5 of 40 past -2 in 8-15% of nulls), uncommon for G.
- The current rule's size: near nominal for G (4-5%), a little liberal for E2/R (5-7%): the
  true t of a spike dose is wide too, and the rank against equally wide placebos keeps size
  roughly; borderline material at most.
- "Both" with IAAFT: 3-4%, power cost 2-4 points. Lean not informative for a pass.
- Part B: a handful of flags (W44, W49, W36 were on the favoured side in #248's sense); W58's
  dose has a small post-2009 shift (|Delta_x| < 0.25): not flagged.
