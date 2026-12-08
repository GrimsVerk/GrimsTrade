# Card step-dose-1: are the single-series gate's placebo families sized for step doses?

Lane `step-dose-1` (2026-12-07, UTC; DEEPER methods lane, follow-up of wide-57, #370).
Methodology study: no strategy, no backtest, no new gate, no new verdict, no count change, **no
adoption decision** (anything below is proposed only; the lead decides). No change to gate code
or `docs/DECISIONS.md`. **Card written and pushed before any number of this lane is
computed.** Only dose-side facts already in the record were looked at before this card (W93's
dose from `research/wide-57.md` and `results/wide-57-dry.md`: 1,818 weeks 1991-01-04 ..
2025-10-31, no gap, lag-1 acf 0.972, end gap 0.44 SD so the phase family gates, 37% of weekly
changes exactly zero, `smoothscreen1` class `stale`; its 1,652 gate rows 1994-02-04 ..
2025-09-26; and its published t +1.21, shifted rank 1, phase rank 8, IAAFT rank 12). No t,
rank or rate of this lane exists yet.

Do not redo: gate-null-2 (#207, Gaussian persistent doses, the 0.8 "both" line), gate-null-6
(#272, spike doses at acf 0.55-0.78), acf-rule-1 (#292, jittery doses), dfa-grid-1 (#288),
annual-size-1 / #361 (12-month overlapping designs), wide-57 (#370, W93 itself).

## Question

Doses built from trailing order statistics (a Hill index, a quantile, a maximum over a trailing
window) move in steps: they change only when a value enters or leaves the top of the window.
W93 `fear-quake` (Hill index, k 25, of the positive daily US equity implied-volatility index (P10 a) log changes over 252 bars, read
weekly) had 37% zero weekly changes. The phase family keeps such a dose's spectrum but not its
steps (its surrogates are smooth); IAAFT keeps its values and spectrum but not its zero runs;
the shifted family keeps everything but the calendar and, for a 252-day window, overlaps the
true dose at short k. **Under no effect, what is the false-pass rate of each family and of the
full single-series rule for weekly step doses like W93's, and does it differ from a smooth dose
at the same acf?** This is #272's calibration redone for step doses.

## Outcome (fixed, real)

W93's gate rows exactly (`wide57.rows_from`, cached US equity implied-volatility index (P10 a) and the cached Yahoo SPY daily file
read as cached, **no new request to any Yahoo host**): y = SPY log return from the first bar >=
T+1 to the first bar >= T+29 (T = the week's last US equity implied-volatility index (P10 a) bar), controls rv4, rv52, c4, c52 and a
constant, Newey-West 4 lags over the week index (`wide28.fit` = `gatepower.dk_fit`). The
statistic is computed vectorised (`gatenull4.nw_t_cols`, as #272). **Before any simulation it
must reproduce W93's true t (+1.21), its 40 shifted t and its 40 phase and 40 IAAFT t (seed
5393, `gatenull2.surrogate_doses`) to 1e-6; if not, stop and say so.** Synthetic doses live on
W93's 1,818 dose weeks (week index as `wide53.wk`), so every shifted calendar k = 27..105 (odd)
uses the same rows as W93's.

## Dose generators (fixed now)

Daily paths of 5 bars a week, long enough for the 1,818 weeks plus a 252-bar window and a
500-bar burn-in; the weekly dose is the statistic at the week's 5th bar over the 252 bars ending
there (as W93: the window ends at T).

| Cell | Daily series r | Weekly statistic over 252 bars | Role |
|---|---|---|---|
| G | none: Gaussian AR(1) weekly, phi calibrated to mean lag-1 acf 0.972 | the AR(1) value | smooth reference at W93's acf |
| H0 | iid standardised Student t, 4 df | Hill index, k 25, of the positive r (`wide57.hill`) | step dose, no volatility clustering |
| HG | GARCH(1,1) with standardised t(nu) shocks, calibrated (below) | Hill index, k 25, of the positive r | **matched step dose** (W93's estimator on a fear-like path) |
| QG | the same GARCH as HG | the 26th largest positive r (the Hill threshold: a single order statistic, the quantile family) | matched step dose, quantile form |
| MG | the same GARCH as HG | the largest r in the window (trailing maximum) | extreme steps (zero share reported, not matched) |
| R | the real W93 dose rotated circularly by o weeks, each o in 210..1,608 once (1,399 draws) | as W93 | real steps, random timing |

R: the rotated dose at week m is the real dose at week m + o (mod 1,818). The real alignment
(rotation 0) and every rotation that equals one of W93's own shifted calendars (o = 27..105, or
1,818 - o in 27..105) are excluded by o in 210..1,608, so no draw fits the real pairing or a
published placebo; neighbouring offsets give correlated draws, so R's rates carry a wider error
than 1,399 independent draws would (reported as such). Phase and IAAFT surrogates of a rotated
series have the same distribution for every o (the amplitude spectrum and the values are
rotation invariant), so R asks whether the real dose's own t spread under rotation matches its
surrogates'.

**Calibration (dose features only: no outcome, no t; 500 draws per grid point; written into
the record before the first t):** G: phi on a grid of 0.005 to mean acf1 0.972 +- 0.005. HG:
GARCH alpha in {0.05, 0.10, 0.15}, persistence alpha + beta in {0.95, 0.98, 0.99}, nu in {4, 8}
(18 points); pick the point minimising |acf1 - 0.972| / 0.01 + |zero share - 0.37| / 0.03 (ties:
the lower persistence). If no point is within 0.01 of acf1 and 0.03 of zero share, the nearest
is used and stated. QG and MG reuse HG's parameters; H0 is not tuned. Reported per cell: mean
acf1, mean zero share of weekly changes, mean end gap, share of draws with end gap > 1 (IAAFT
then gates under the current rule).

## Per simulation, and the rule

2,000 null simulations per synthetic cell (G, H0, HG, QG, MG), 1,399 for R, seed 7393 (cells
seeded by name). Per simulation: the true t; the 40 shifted t (k 27..105 odd, by week index);
40 phase surrogates and 40 IAAFT surrogates of that simulation's dose (`gatenull2`'s algorithms;
IAAFT batched as `gatenull6.iaaft_batch`, up to 100 rounds; rounds used reported).

Rates, each for b < 0 and b > 0 and their mean (rank 1 = most extreme on the predicted side):

- t alone: t >= 2 on the predicted side (NW t against the normal).
- rank-only per family: rank <= 2 of 41 (nominal 2/41 = 4.88%), for shifted, phase, IAAFT.
- family with t: t >= 2 and rank <= 2 in that family (shifted only; phase only; IAAFT only).
- **full rule (current)**: t >= 2, shifted rank <= 2 and, when the draw's dose acf1 >= 0.8,
  rank <= 2 in the surrogate family chosen by the draw's end gap (phase if <= 1, else IAAFT).
- candidate fixes (computed always, read only under "Proposal" below): F1 = full rule with
  IAAFT gating in place of the end-gap choice; F2 = full rule with both phase and IAAFT gating.

Also reported: each family's SD and 95% quantile of t averaged over draws, the true t's SD, and
the share |t| >= 2.

**Planted effect (power; 1,000 simulations each, sign +, W93's predicted sign):** HG-pow and
R-pow (R's offsets thinned to 1,000 evenly spaced in 210..1,608): y = real y + beta * the dose
standardised on the gate rows, beta = sqrt(r2 / (1 - r2)) * SD(y), r2 = 1%. Power of the full
rule, F1, F2, and shifted only.

## Pre-set lines

With 2,000 draws the SE of a 5% rate is about 0.5 points.

- **Full rule mis-sized for step doses (material)** if its false-pass rate, mean of the two
  signs, is > 5.9% (#259/#272's line) in R or in at least two of H0, HG, QG; or one sign's rate
  is > 7.3% (#207's line) in R or in at least two of them. Otherwise **not material**. G and MG
  are references and do not count.
- **Per family (descriptive):** rank-only rate, mean of two signs, > 7.3% = liberal (the
  family is too narrow for the true t), < 2.5% = conservative (too wide), otherwise about
  right. **Steps matter for a family** if its rank-only mean in HG or QG differs from G's by
  more than 2 points (about 3 SE of a difference).
- **Proposal** (proposed only, never adopted here): a change for doses classed `stale` by
  `smoothscreen1` is proposed only if the full rule is material **and** F1 or F2 brings the
  two-sign mean to <= 4.9% in R and in H0, HG, QG **and** costs <= 5 points of power (#207's
  line) in HG-pow and R-pow against the full rule; the cheaper-in-power fix of the two that
  qualify. If the full rule is conservative (two-sign mean < 2.5% in R and in at least two of
  H0, HG, QG), that is reported with its power, and no change is proposed from this lane (a
  loosening would need its own card). Otherwise no proposal.
- W93's verdict cannot change (t +1.21 < 2); nothing here re-scores it or any older gate.

## Guess (before any number)

Phase surrogates keep the second-order structure the NW t mostly responds to, so steps should
matter little: phase and IAAFT rank-only near nominal (4-6%) in every cell, steps within 2 points
of G. The shifted family is narrow for a 252-bar window (W93's shifted SD 0.78, against phase
1.36) because short shifts overlap the true dose: shifted rank-only liberal (8-15%), as #248 and
#355 describe. The full rule 2-4% (not material), MG perhaps a little wider. Power of the full
rule at r2 1% about 40-50% on 1,652 weekly rows.

## Logging and outputs

Code `research/lib/stepdose1.py` (calib, real check, sim per cell, report), offline tests
`tests/test_stepdose1.py`. Results `research/results/step-dose-1-*.md`, record
`research/step-dose-1.md`, one `note` row per part in `research/tries.md` (methods study, not a
strategy try). No download: cached files only. CPU only, BLAS threads limited to 1, total RSS
< 3 GB. Anything run after the first results are seen is labelled post hoc.
