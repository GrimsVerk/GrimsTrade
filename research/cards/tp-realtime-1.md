# Card tp-realtime-1: full-span against real-time ACM term premia on four zero curves

Lane `tp-realtime-1` (2026-12-03, UTC; DEEPER methods lane, **descriptive only**). Follow-up 1 of
affine-tp-1 (#309, `research/affine-tp-1.md`): there, the gate cell's slope flipped sign when the
model's parameters were re-estimated month by month (cell 7: t +0.54 full-span, -2.53 real-time).
This lane measures how different the two term-premium series are. No strategy, no backtest, no
gate, no dose, no outcome returns, no verdict change, no count change, no adoption decision.
**W74 stays failed.** **Card written and pushed before any number of this lane is computed.**

## Earlier work (searched in `tries.md`, `ideas.md`, `gate-null.md`, `next-steps.md`)

Only affine-tp-1 fitted term-premium models. It compared the US full-span TP10 with the
published ACM series (corr 0.972 in levels, 0.942 in 12-month changes, ours +0.72 pp higher) and
used real-time TP10 once, as a gate cell. Nobody has compared the full-span and real-time series
themselves. kfair-1 (#267) compared in-sample and expanding constants for a sizing rule, which is
another question. New here: the level gap, the correlations, the decade cells, the start window
and a split of the gap into its sources.

## Questions

1. **Q1.** Per country (CA, CH, GB, US), how far does the real-time (expanding-window) 10-year
   term premium sit from the full-span one? Mean gap, correlation in levels and in 12-month
   changes, whole span and by decade.
2. **Q2.** How much does the minimum estimation window (60 / 120 / 180 months) matter? A rolling
   120-month window is shown alongside.
3. **Q3.** How much of the gap comes from drift in the VAR and the prices of risk, how much from
   the short-rate equation, and how much from re-estimating the principal components themselves?
4. **Q4.** US check: how do the full-span and real-time series each compare with the New York
   Fed's published ACM 10-year term premium, by decade?

## Data and code (cached; no download)

- Zero curves: zc-curve-1's cache (`zc-curve-1/2026-12-02/`), read through
  `affinetp1.country_data`: month-end, continuously compounded, the same short-rate rules as #309
  (Svensson one-month rate for US and CH, the Nelson-Siegel rule for CA and GB). Each country's
  months come from `affinetp1.longest_run`: CA 1986-01, CH 1988-01, GB and US 1985-01, to 2025-09
  (CH 2025-07). Train only: nothing after 2025-09.
- Published ACM: `affine-tp-1/2026-12-03/ACMTermPremium.xls` (cached by #309), read through
  `affinetp1.acm_published`. The repo publishes only correlations and mean differences, no values
  (the New York Fed's terms, as in #309).
- New code: `research/lib/tprealtime1.py` **imports** `research/lib/affinetp1.py` (`run_acm`,
  `fit_acm`, `loadings`, `term_premium`, `pcs`, `excess_returns`, `country_data`,
  `longest_run`, `acm_published`, `corr_on`, the constants). It does not copy that module. The one
  new estimator is the fixed-basis fit for Q3 (steps 2-3 of ACM on given factors), and it has to
  reproduce `fit_acm` exactly when given `fit_acm`'s own factors (offline test and a check in the
  run). Offline tests: `tests/test_tprealtime1.py`. Output: `research/results/tp-realtime-1.md`.
  Record: `research/tp-realtime-1.md`.

## Series (fixed now)

- **FS** (full span): `affinetp1.run_acm` on the country's whole run: #309's TP10. **Reproduced**
  when the whole-span TP10 means and SDs match #309's table (CA +1.69 / 1.28, CH +1.11 / 1.06,
  GB +1.24 / 1.24, US +2.02 / 1.55, to 0.01) and US FS against the published ACMTP10 gives
  corr 0.972 and +0.72 pp. If not, no comparison is run and the record says so.
- **RT_n** (real-time, expanding): TP10 at month t from `run_acm` on the country's months up to
  and including t (the PCs, VAR, prices of risk and short-rate loadings all re-estimated), for t
  from the n-th month of the run on. n = **120 (main; the same series as #309's cell 7)**, 60 and
  180 (Q2). The window always starts at the first month of the run, so RT_60, RT_120 and RT_180
  are equal on the months they share. n only sets where each series starts, and so which early,
  short-sample months enter the statistics.
- **ROLL120** (shown): TP10 at t from a fit on the 120 months ending at t.

## Statistics (per country, each series against FS on the months both have)

- Gap g(t) = RT(t) - FS(t), in pp. Reported: mean gap, mean absolute gap, SD of the gap; Pearson
  correlation of levels; correlation of 12-month changes, where RT's change is RT(t) - RT(t-12):
  the series as a reader would have recorded it, both months real-time; n months.
- Cells: the series' whole span, and decades **1990-1999, 2000-2009, 2010-2019, 2020-2025**
  (calendar months of t). A level cell needs at least 24 months and a change cell at least 24
  changes. Otherwise it is shown with its n but **not read**.
- Model health per series: the share of real-time fits with the largest absolute eigenvalue of
  Phi >= 1, the largest such eigenvalue, and the share of months with |RT| > 5 pp.

## Q3: splitting the gap (fixed now)

- **Fixed basis.** Keep FS's principal-component weights and means for every month, so that the
  factors X_fs(t) are the same in both models (look-ahead only in the basis). For each month t
  (same months as RT_120), fit on the months up to t in that basis: the P-VAR (mu, Phi, Sigma) and
  the pricing-error variance s2 (**group V**), the prices of risk lambda_0, lambda_1 (**group L**),
  and the short-rate loadings delta_0, delta_1 (**group S**). Call the result RTfb(t).
- **Identity check.** The fixed-basis fit on the whole run must reproduce FS's TP10 to 1e-8 pp.
  If it does not, Q3 is not run.
- **Split.** g(t) = B(t) + V(t) + L(t) + S(t), exactly, month by month:
  - B(t) = RT_120(t) - RTfb(t): the effect of re-estimating the PCs themselves (basis);
  - V, L, S: the three-group Shapley values of RTfb(t) - FS(t). Each of the eight hybrids takes
    each group's parameters from the month-t fixed-basis fit or from FS and is evaluated at
    X_fs(t). Each group's value is its marginal effect averaged over the six orders.
- Reported per country, whole span and by decade: the mean of each component (sums to the mean
  gap), and each component's **share of the gap's mean square**, E[c g] / E[g^2]. The shares sum
  to 1 and can be negative.

## Q4: US against the published ACM (shown)

FS, RT_120 and ROLL120 against ACMTP10: level correlation, 12-month change correlation, mean
difference; whole span of each series and by decade. The published series is itself fitted on
its whole sample (from 1961, maturities from 3 months), so it is a full-span benchmark, not a
real-time one.

## Reading rules (fixed now)

- **R1** (per country, RT_120 against FS, read decade cells only):
  - **"different series"** if any read decade cell has level correlation < 0.80 or |mean gap|
    > 0.50 pp;
  - **"close"** if every read decade cell has level correlation >= 0.90 and |mean gap|
    <= 0.25 pp, and the whole-span 12-month change correlation is >= 0.90;
  - otherwise **"similar, with drift"**.
  - Panel: **"real-time TP is a different series"** if any country is "different series".
- **R2** (per country, whole-span mean-square shares): **"VAR / price-of-risk drift"** if V + L
  >= 0.60; **"short-rate fit"** if S >= 0.60; **"PC basis"** if B >= 0.60; otherwise **"mixed"**,
  naming the two largest shares. Shown: V and L separately.
- **R3** (start window): **"start-sensitive"** if RT_60 or RT_180 differs from RT_120 over its
  own whole span by more than 0.25 pp in mean gap or 0.10 in level correlation. Otherwise
  **"start-robust"**. ROLL120 is shown, not read.
- **R4** (implication, a recommendation only, not adopted): if R1 says "different series" for any
  country, any future gate or trade on a model TP from this code should take **real-time
  parameters as its gate cell** and show full-span beside it. If every country is "close",
  full-span parameters may be the gate cell with real-time shown. If neither, real-time is the
  gate cell. Adoption is the lead's call.

## Not changed

W74 stays failed. Counts unchanged (127 mechanisms, 29 tested, none passed). No gate, no
placebo family, no outcome. Tries rows: kind `note` (descriptive, not a strategy try), append
only.

## Run discipline

One dry run (the reproduction check, the identity check and month counts only, no gap statistic
shown), then one real run. A bug fix between them is listed in the record with its diff summary.

## My guess (before any number)

- R1: at least one country is "different series": 70% (cell 7 flipped the sign of a slow
  cross-country slope). Most likely in the 1990s and 2000s cells, where the samples are shortest.
  The US is "similar, with drift" or better: 50%.
- R2: "VAR / price-of-risk drift" in at least three of four: 60%. The short-rate equation has
  R^2 0.99 on the factors in every country, so its loadings should barely drift. The PC basis
  should matter little, because the first five PCs span nearly the same space in every window.
- R3: "start-sensitive" in at least one country: 60%, through the 60-month fits' 1990s months.
- Q4: RT_120's correlation with the published ACM is below FS's (0.972) by more than 0.05: 65%.
