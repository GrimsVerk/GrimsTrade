# tp-realtime-1: a real-time ACM term premium is a different series in all four countries; the gap is VAR / price-of-risk drift (R2)

Lane `tp-realtime-1` (DEEPER, methods, **descriptive only**), 2026-12-03 (UTC, from about 03:25).
Follow-up 1 of affine-tp-1 (#309): there, re-estimating the model month by month flipped the sign
of W74's gate cell (cell 7, t -2.53 against +0.54 full-span). This lane compares the two
term-premium series directly. Branch `tp-realtime-1` (from `main` ab66cba), PR #315 into `main`.
No gate, no dose, no outcome returns, no verdict or count change. Train only: no curve after
2025-09.

- Card [`cards/tp-realtime-1.md`](cards/tp-realtime-1.md), pushed before any number (e9e2bb3,
  03:32:26 UTC).
- Code `research/lib/tprealtime1.py`. It imports `research/lib/affinetp1.py` (`run_acm`,
  `country_data`, `longest_run`, `term_premium`, `excess_returns`, `acm_published`, ...) and does
  not copy it. The one new estimator, `fit_on_x` (ACM steps 2-3 on given factors), reproduces
  `fit_acm` exactly on its own factors (identity in the run: max abs difference 0.0 pp in all
  four). Offline tests `tests/test_tprealtime1.py` (5): estimator identity, an exact gap split,
  hybrids, Shapley values, statistics and the reading rules. Code and tests were pushed before
  the dry run (bde9e8e, 03:35:08).
- Output [`results/tp-realtime-1.md`](results/tp-realtime-1.md) (run 3, final). Dry run:
  [`results/tp-realtime-1-dry.md`](results/tp-realtime-1-dry.md). Run 1 is kept as
  [`results/tp-realtime-1-run1.md`](results/tp-realtime-1-run1.md); run 2 is in git history
  (ea95b68).
- Data: cached only (zc-curve-1's zero curves; #309's cached NY Fed ACM file). **No download (0
  MB).**

## Runs (deviations from the card, listed)

1. **Dry run** (d35eb3c): every check held. FS TP10 mean / SD matched #309 in all four countries,
   US FS against the published ACMTP10 gave 0.972 / +0.72 pp, and the fixed-basis identity was
   exact.
2. **Run 1** (d1100c5): Q1, Q2 and Q4 came out as in the final run. The card's three-group split
   of Q3 (V = P-VAR, L = lambda_0, lambda_1, S = delta) **blew up**. A hybrid that takes the P-VAR
   from one fit and the prices of risk from another has risk-neutral dynamics Phi - lambda_1 that
   belong to neither fit. These are often explosive, so the 120-month recursion ran to 1e30 pp.
   ROLL120 also blew up in CA and GB (CA: fits with Phi^Q roots >= 1.05; GB: explosive P-VAR,
   e.g. the 2022-08 rolling fit has eig Phi 1.13 with Phi^Q 0.99; see Q2).
3. **Fix** (8fa74db), made after seeing run 1, so post hoc in form: the split is done in the
   risk-neutral parameterization, groups **P** (mu, Phi, Sigma, s2), **Q** (mu - lambda_0,
   Phi - lambda_1) and **S** (delta_0, delta_1). Every hybrid's Q dynamics then come from a real
   fit. The card's R2 reads "V + L" against S. That two-group split, **VL** (P and Q together)
   against S, is the same hybrid in either parameterization, so it is what R2 now reads. P / Q / S
   is shown. Also added, shown only: eigenvalues of Phi^Q, and rows with months where abs TP > 5 pp
   are left out.
4. **Run 2** (ea95b68): the shown P / Q / S table had a key bug: its S column held the two-group
   S. Fixed in 553fcf2. **Run 3** (e05b467) is final. Q1, Q2, Q4 and the read VL / S split are
   identical in runs 2 and 3.

## Q1: real-time (expanding, first value at month 120) against full-span TP10

| Country | cell | months | mean gap RT - FS (pp) | corr levels | corr 12m changes |
|---|---|---:|---:|---:|---:|
| CA | whole | 358 | -0.33 | 0.152 | 0.591 |
| CA | 1990-1999 | 49 | **-3.23** | **-0.131** | 0.545 |
| CA | 2000-2009 | 120 | -0.45 | 0.836 | 0.970 |
| CA | 2010-2019 | 120 | **+0.65** | 0.956 | 0.886 |
| CA | 2020-2025 | 69 | +0.24 | **0.687** | 0.887 |
| CH | whole | 332 | -1.26 | 0.397 | 0.912 |
| CH | 1990-1999 | 25 | **-3.36** | **0.532** | 0.927 |
| CH | 2000-2009 | 120 | **-1.83** | 0.920 | 0.876 |
| CH | 2010-2019 | 120 | **-0.85** | **0.579** | 0.979 |
| CH | 2020-2025 | 67 | -0.17 | 0.976 | 0.979 |
| GB | whole | 370 | -0.32 | 0.389 | 0.812 |
| GB | 1990-1999 | 61 | **-3.02** | 0.918 | 0.942 |
| GB | 2000-2009 | 120 | **-0.62** | 0.919 | 0.892 |
| GB | 2010-2019 | 120 | **+0.91** | 0.961 | 0.830 |
| GB | 2020-2025 | 69 | +0.47 | **0.530** | 0.754 |
| US | whole | 370 | -0.25 | 0.611 | 0.898 |
| US | 1990-1999 | 61 | **-1.47** | 0.950 | 0.950 |
| US | 2000-2009 | 120 | **-0.78** | 0.816 | 0.865 |
| US | 2010-2019 | 120 | **+0.52** | 0.940 | 0.949 |
| US | 2020-2025 | 69 | +0.39 | **0.778** | 0.786 |

Bold: past the card's R1 bars (|mean gap| > 0.50 pp or level corr < 0.80). **R1: "different
series" in CA, CH, GB and the US. Panel: real-time TP is a different series.** This does not
rest on the short 1990s cells: without them, every country still has a decade past a bar (CA
2010s +0.65 and 2020s corr 0.69; CH 2000s -1.83; GB 2010s +0.91; US 2000s -0.78 and 2020s corr
0.78). The pattern is the same everywhere: real-time sits 1.5-3.4 pp **below** full-span in the
1990s, the gap shrinks through the 2000s, and real-time sits 0.5-0.9 pp **above** in the 2010s
(CH stays below). Whole-span level correlations are 0.15-0.61, because the gap trends. Twelve-month
changes agree better (0.59-0.91): month-to-month moves are similar, levels are not. Leaving out
the four months with abs RT > 5 pp (CA 2, GB 2) changes no label (CA whole corr 0.15 -> 0.24,
1990s gap -3.23 -> -2.92).

## Q2: start window and rolling window

RT_60, RT_120 and RT_180 are equal on the months they share (the window always starts at the
run's first month). n only adds or drops early months.

| Country | RT_60 mean gap / corr | RT_120 | RT_180 | ROLL120 (shown, abs TP <= 5) | fits with eig Phi^Q >= 1, RT_120 / ROLL120 |
|---|---|---|---|---|---|
| CA | -76.71 / -0.34 (14.8% months abs TP > 5) | -0.33 / 0.15 | +0.21 / 0.80 | -0.50 / 0.61 (14.8% left out) | 100% / 70% |
| CH | -1.51 / 0.33 | -1.26 / 0.40 | -0.97 / 0.61 | -0.34 / 0.57 (2.4%) | 67% / 49% |
| GB | -0.85 / 0.12 | -0.32 / 0.39 | +0.20 / 0.66 | -0.70 / 0.37 (9.2%) | 0% / 66% |
| US | -0.37 / 0.66 | -0.25 / 0.61 | -0.02 / 0.72 | -0.28 / 0.41 (2.2%) | 63% / 55% |

**R3: "start-sensitive" in all four** (the US only just: RT_180's level correlation differs from
RT_120's by 0.109 against the bar 0.10, and its mean gap by 0.23 against 0.25). Because the series
coincide where they overlap, this says the earliest real-time months, fitted on 5-10 years of data,
carry the largest gaps. 60-month fits are unusable in CA: 15% of months have abs TP > 5 pp. The
full-span fits themselves have the largest abs eigenvalue of Phi^Q at or just above 1 (CA 1.0135, CH
1.0012, GB 0.9947, US 0.9999), as ACM-type fits often do. Roots this close to 1 do not blow up over
120 months here. The causes of the large values differ by country (checked after review with the
lane's code). CA's two expanding months over 5 pp (1995-12, 1996-03) have Phi^Q roots of
1.054-1.055 with a stationary Phi (0.97): the model yield no longer fits (-1.6% against 7.2%
observed). All 53 of CA's rolling months over 5 pp have Phi^Q >= 1 (1.007-6.3; 8 also Phi >= 1).
GB's two expanding months over 5 pp (1998-06, 1998-09; -5.0 and -5.6 pp) have no explosive root (Phi
0.97-0.98, Phi^Q 0.995). The model yield fits, but the P-VAR's expectations (zero-risk-price) yield
is 10.4-10.7% against an observed 4.8-5.7%. Of GB's 34 rolling months over 5 pp, 23 have an
explosive P-VAR (13 P only, 10 both), 5 Phi^Q only and 6 neither; the 2022-08 rolling fit, for
example, has eig Phi 1.13 with Phi^Q 0.99. The rolling 120-month window is worse than expanding. CA
and GB give values in the millions of pp in some months. With those months left out, ROLL120's level
correlations are 0.37-0.61 and the US 2020s correlation is 0.22. A fixed-length window is not a
usable real-time variant of this model.

## Q3: where the gap comes from (RT_120 - FS = B + VL + S, read; P / Q / S shown)

| Country | mean gap | B (PC basis) | VL (VAR + prices of risk) | S (short rate) | share of mean square B / VL / S | shown: P / Q / S3 shares |
|---|---:|---:|---:|---:|---|---|
| CA | -0.33 | +0.45 | -1.01 | +0.24 | -1.17 / **+2.60** / -0.44 | +1.08 / +1.44 / -0.36 |
| CH | -1.26 | -0.00 | -1.24 | -0.01 | +0.00 / **+1.00** / -0.00 | +1.03 / -0.03 / -0.00 |
| GB | -0.32 | +0.00 | -0.32 | +0.00 | -0.00 / **+1.00** / +0.00 | +1.04 / -0.04 / +0.00 |
| US | -0.25 | +0.00 | -0.26 | +0.00 | +0.00 / **+1.00** / -0.00 | +1.02 / -0.02 / -0.00 |

Whole span; decade cells are in the results file (VL share 0.93-1.03 in every CH, GB and US
decade; CA 1.00-1.12 from 2000 on, 2.91 in the 1990s). Splits are exact (residual < 1e-14 pp).
**R2: "VAR / price-of-risk drift" in all four.** Shown (post hoc in form): in CH, GB and US
almost all of it is the **P dynamics** (share 1.02-1.04; Q and S within +-0.04). In CA, P
+1.08, Q +1.44, S3 -0.36 and B -1.17 offset each other, driven by its 1990s; from 2000 on, CA's P
share is 0.97-1.06 and Q -0.06 to +0.14. Where P dominates: the model yield is pinned by the
data in both fits, so TP = yield - expectations (zero-risk-price) yield moves with the
expectations yield. That is the expected path of the short rate under the
estimated VAR. As the sample grows, the VAR's long-run mean and persistence change, and so does
the expected path. The re-estimated PC basis matters only in CA's 1990s (B +3.20 pp against
VL -8.05: early CA windows give a different five-factor space, and the two partly cancel). A
plausible mechanism, not tested here: early windows inside a long fall in rates estimate a high
long-run mean, hence high expected short rates and a low TP. Later windows estimate a lower one.

## Q4: US against the published ACMTP10 (shown)

On RT_120's 370 months, FS correlates 0.959 with the published series and RT_120 0.707
(difference +0.25). By decade, RT_120's correlation is 0.92 / 0.90 / 0.86 / 0.86 (FS 0.98 / 0.94
/ 0.97 / 0.95), with mean differences -0.58 / -0.19 / +0.89 / +0.99 pp (FS +0.96 / +0.60 / +0.36
/ +0.60). ROLL120: 0.36 overall, 0.14 in the 2020s. The published series is itself a full-span
fit (from 1961), so it agrees with our full-span fit, not with a real-time one.

## Reading (card's rules)

**Real-time ACM term premia are a different series from full-span ones in all four countries
(R1).** Level gaps exceed 0.5 pp in at least one decade everywhere, even leaving out the 1990s,
and whole-span level correlations are 0.15-0.61. The gap is VAR / price-of-risk drift (R2).
The shown, post-hoc P / Q split puts it in the P dynamics, except CA, where Q and the basis
also matter. The earliest real-time months are the worst (R3), and a rolling 10-year
window is worse still. This is consistent with #309's cell 7 flipping sign: the full-span TP
level carries information from the later sample through the VAR's estimated long-run mean. **R4
(recommendation only, not adopted): any future gate or trade on a model term premium from this
code should take real-time (expanding, >= 120 months) parameters as its gate cell and show
full-span beside it.** A full-span TP is an association measure with look-ahead in its level,
not a series a reader had. W74 stays failed. Counts unchanged.

## Guess against result

R1 "different" in at least one country 70%: **right** (all four). US "similar, with drift" or
better 50%: **wrong** (US "different": 2000s -0.78 pp, 2020s corr 0.78). R2 "VAR / price-of-risk
drift" in at least three 60%: **right** (four). R3 "start-sensitive" in at least one 60%:
**right** (four). Q4 RT_120 below FS by more than 0.05: **right** (0.25).

## Caveats

- Run 1's Q3 failed by design (the lambda parameterization). R2 now reads the two-group split,
  which is the same in either parameterization. The P / Q / S split is post hoc in form.
- Real-time means re-estimated parameters on today's curve files. Market yields are not
  revised, so the inputs carry no look-ahead. The BoC compounding convention and the GB grid
  interpolation are inherited from #309.
- The decomposition is evaluated at the full-span state X_fs(t), with the full-span basis held
  fixed for V, L and S. B absorbs the rest.
- Shapley shares can exceed 1 when components offset (CA). The mean-square shares are additive,
  but they are not variance shares of independent parts.
- Four countries, one model (K = 5, 12-120-month PCs). A model with a short-rate anchor or survey
  information (e.g. Kim-Wright-style) could drift less. Not tested.

## Do not redo

Full-span against expanding-window (n 60 / 120 / 180) and rolling-120 ACM TP10 on the CA / CH /
GB / US zero-curve panel, with level and change correlations by decade, the basis / VL / S split
and the US check against the published ACM.

## Follow-up ideas (not run)

- **DEEPER (methods)**: a stabilised real-time TP. Fix the P-VAR's long-run mean to an
  expanding mean of the factors, or shrink Phi towards a unit root (Bauer, Rudebusch and Wu
  2012's bias correction). Then re-measure the RT-FS gap. If the gap shrinks below the R1 bars,
  a real-time gate on a model TP becomes a fairer test.
- **WIDER**: the model TP as a predictor of the four countries' relative bond excess returns,
  with **real-time parameters only** (this lane's R4), W66's return-outcome design and the S
  null (affine-tp-1's WIDER idea, now with its parameter rule fixed).
- **WIDER (methods)**: the same full-span against real-time check for other full-sample model
  inputs already used in gates (e.g. the NS short-rate rule's lambda, detrending bases, HP-filter
  doses), to list which past gate inputs had look-ahead in their levels.
