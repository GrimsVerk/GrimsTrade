# affine-tp-1: an ACM term premium on four zero curves; Wright's level claim fails there too (W74, t +0.54)

Lane `affine-tp-1` (DEEPER), 2026-12-03 (UTC, from about 02:45). Next-steps 16(h1), from
zc-curve-1 (#303): fit an affine term-premium model (Adrian, Crump and Moench 2013, "ACM") on the
cached keyless zero curves of CA, CH, GB and the US, and test Wright's (2011) actual claim, that
inflation uncertainty raises the **level** of the term premium, with W66's dose. Branch
`affine-tp-1` (from `main` b4fc9fc), PR #309 into `main`. Research only: fake money, keyless
data, no change to the gym, the daily runner or the live strategies. Train only: no curve, return
or CPI after 2025-09.

- Card [`cards/affine-tp-1.md`](cards/affine-tp-1.md), pushed before any number (473f509,
  02:49:25 UTC). It fixed the model, four honesty checks (any failure: no gate, descriptive only),
  the gate, the placebos and 14 shown cells.
- Code `research/lib/affinetp1.py` and offline tests `tests/test_affinetp1.py` (8: the ACM
  estimator recovers an exact synthetic affine model's yields and risk-neutral dynamics, and its
  term premium to within 35% of the mean; no prices of risk give no premium; the Nelson-Siegel
  rule; clean offsets of every gating shift; outcome rows; the ACM file parser) pushed before
  the dry run (14593ad, 02:54:51 UTC). One dry run (honesty checks, counts, acf), then the one real
  run, no code change in between or after.
- Output [`results/inflation-uncertainty-tp-level.md`](results/inflation-uncertainty-tp-level.md)
  (dry run: [`results/inflation-uncertainty-tp-level-dry.md`](results/inflation-uncertainty-tp-level-dry.md)).

## Data

Zero curves from zc-curve-1's cache (`zccurve1.py` parsers, month-end, continuously compounded):
US (Fed GSW Svensson parameters), CH (SNB Svensson parameters), GB (BoE GLC spot curve), CA (BoC
zero curve). **Zero curves only; no par yields.** New download, for check H2 only: the New York
Fed's published ACM term premium (`ACMTermPremium.xls`, robots.txt allows `/medialibrary`),
cached at `<cache root>/affine-tp-1/2026-12-03/` (**10.2 MB**, the lane's only download; SHA-256
prefix in the cache's `SOURCES.txt`). Terms of use (New York Fed website, read at review): the
data may be used for personal or business purposes with attribution when distributed; the repo
publishes only a correlation and a mean difference against it, no values. Dose: W66's (BIS CPI via `inflmemxc1.load()`), demeaned
across the four countries.

## Model (the card's, frozen)

Per country on its own months (1985-01 or later to 2025-09; CH to 2025-07): five principal
components of zero yields at 12, 18, ..., 120 months; VAR(1); monthly log excess returns of
18-120-month zeros over the one-month rate regressed on the VAR innovations and lagged factors;
prices of risk lambda_0, lambda_1; short-rate loadings by OLS; bond-price recursions with and
without the prices of risk. TP10 = model 10-year yield minus risk-neutral 10-year yield. Short
rate: Svensson curve at one month (US, CH); a Diebold-Li Nelson-Siegel curve fitted each month
to the published 0.5-10-year points, read at one month (CA, GB: their curves do not reach one
month in most months).

## Honesty checks (all hold, so the gate ran)

| Country | months fitted | RMSE 2y / 5y / 10y (pp) | max abs eig Phi | short-rate R^2 | TP10 mean / SD (pp) |
|---|---|---|---:|---:|---|
| CA | 1986-01 .. 2025-09 (477) | 0.045 / 0.033 / 0.046 | 0.9915 | 0.998 | +1.69 / 1.28 |
| CH | 1988-01 .. 2025-07 (451) | 0.056 / 0.015 / 0.005 | 0.9937 | 0.988 | +1.11 / 1.06 |
| GB | 1985-01 .. 2025-09 (489) | 0.066 / 0.034 / 0.011 | 0.9908 | 0.999 | +1.24 / 1.24 |
| US | 1985-01 .. 2025-09 (489) | 0.015 / 0.008 / 0.007 | 0.9838 | 0.992 | +2.02 / 1.55 |

- **H1** (fit RMSE <= 0.20 pp): largest 0.066 pp (GB 2y). **H4** (stable VAR): largest
  eigenvalue 0.994 (CH).
- **H2, descriptive reproduction** (US TP10 against the published ACMTP10, 1985-01 .. 2025-09,
  489 months): **correlation 0.972 in levels, 0.942 in 12-month changes**; ours is higher on
  average by **+0.72 pp** (ACM fit from 1961 with maturities from 3 months; ours from 1985 with
  12-120 months and a different short end). Bar 0.80: holds. The model is a reasonable ACM; the
  level offset matters for absolute TP readings, not for the gate (country dummies, own-detrending).
- **H3** (short-rate rule): the Nelson-Siegel one-month rate against the BoE's published one-month
  yield (190 GB months, 1997-2012) RMSE **0.30 pp**, mean -0.02 (bar 0.50: holds). Shown: against
  the Svensson one-month rate, US 0.34 and CH 0.51 pp; the rule at 3 months against CA's
  published 3-month yield 0.22 pp. The short end is the model's weakest input (the CH figure would
  have failed the bar had it been carded for CH; CH uses its own Svensson curve).

## Gate W74 `inflation-uncertainty-tp-level`: fails

Outcome: TP10 own-detrended (minus its mean of the previous 60 months, the dose's construction),
relative to the other panel countries, read at month m+2; dose D(m); country dummies, no other
control; DK t by month, 18 lags; 1,636 rows 1991-01 .. 2025-07 (CA, GB, US 415 each, CH 391 from
1992-11). Pooled acf of D 0.980: IAAFT gates (`inflmemxc1.pooled_acf` uses every dose month in
the row span 1991-01 .. 2025-07, so CH's dose months before its first row, 1992-11, enter too;
negligible).

**W74: b +0.352 pp of 10-year term premium per unit of D (+0.030 pp per SD of 0.086), DK t +0.54;
rank of t 21 of 41 clean shifted calendars (k = 61..139) and 18 of 41 IAAFT surrogates (gating);
shared-phase S null: percentile 64.1, P(|t| >= 2) 22.2%, 95% |t| 3.20 (#284 kill: t must exceed
3.20). FAIL on t, both ranks and the S-null condition.** Kill-only and unreplicated in any case
(no replication sample: card).

Nulls: clean shifted SD 2.14, median +0.60, 52% past |2| (rho_k runs +0.12 at k 61 to -0.37 at
k 117; t_k swings from -2.6 to +3.5 along the shifts: a slow outcome against a slow dose); IAAFT
SD 1.51, median +0.09, 12% past |2|; W66's shifts 25..103 (shown, windows overlap the outcome's
detrending base) rank 3 of 41, median -1.68. **The DK t is badly oversized on this level outcome**:
22% of S draws past |2|, 95% |t| 3.20 (W66's return outcome: 6.2%, 2.11).

| Cell (pp of TP per unit of dose) | b | t | rows |
|---|---:|---:|---:|
| **Gate** (TP10*, relative, D) | +0.352 | **+0.54** | 1636 |
| 1. Wright's literal form: raw TP10 level, relative, on the level dose L | -0.783 | -1.77 | 1658 |
| 2. Raw TP10 level, relative, on D | +1.399 | +2.26 | 1658 |
| 3. Change TP10(m+14) - TP10(m+2), relative, on D | +0.380 | +0.83 | 1610 |
| 4. 5-10y forward TP*, relative, on D | +0.515 | +0.62 | 1636 |
| 5. K = 3 factors | +0.332 | +0.58 | 1636 |
| 6. NS short-rate rule in all four | +0.389 | +0.59 | 1636 |
| 7. Real-time ACM (expanding, >= 120 months) | -1.346 | -2.53 | 1166 |
| 8a. Rows 1991-01 .. 2007-12 | -0.337 | -0.28 | 794 |
| 8b. Rows 2008-01 .. 2025-07 | +0.674 | +0.76 | 842 |
| 8c. Without rows 2020-01 .. 2023-12 | +0.066 | +0.09 | 1444 |
| 9. + 12-month CPI inflation, demeaned | +0.150 | +0.23 | 1636 |
| 10. Without CA / CH / GB / US | +0.39 / +0.08 / +2.36 / -0.66 | +0.43 / +0.12 / +1.77 / -0.49 | 1173-1245 |
| 11. Fama-MacBeth (NW 12; 391 months) | -1.397 | -1.34 | - |

Cell 1's own S null (L's draws): percentile 21.8, P(|t| >= 2) 30.4%, 95% |t| 4.05. Per country
(own TP10* on own-detrended u, NW 18, uncalibrated): CA +1.36, CH -0.14, GB +0.31, US +1.51.

**Reading.** On four countries with honest model term premia, the premium's level does not rise
with relative inflation uncertainty: the gate's t is +0.54 at the 64th percentile of a null whose
95% |t| is 3.20. Wright's literal level-on-level form (cell 1) leans the other way (t -1.77,
percentile 22 of a null with 95% |t| 4.05). The cells disagree in sign (cell 2 +2.26, cell 7
-2.53, Fama-MacBeth -1.34) with |t| inside the S null's 95% band (3.20 for D; cells 2 and 7 have
no own S null), which is what a slow level outcome against a slow dose produces by chance.
**Wright's claim, in levels, model-based, is not seen on this panel.** The fit is not the problem
(H1-H4 hold; the US TP tracks the published ACM at 0.97), but the TP level depends on the
estimation window (cell 7). The four countries are all inflation targeters for most of the
sample, and four is a small cross-section: power is low (card: Power 0).

## Guess against result

The card guessed H1-H4 pass (75%; **right**), t between -2.0 and +1.5 (**right**, +0.54), S-null
95% |t| 2.3-3.5 (**right**, 3.20), pass 3% (no pass, **right**).

## Caveats

- **Full-sample parameters** (as Wright): TP10 at month t uses data to 2025-09; an association
  test, not a tradable signal (card F2). The real-time version (cell 7) has the opposite sign
  (t -2.53) on fewer rows (1,166, from about 2003 for CH): the model TP's level depends on the
  estimation window enough to flip a slow cross-country slope.
- Short rate: CA and GB use a Nelson-Siegel extrapolation (0.30 pp RMSE against the BoE's own
  one-month yield where it exists); US and CH use their Svensson curves below the shortest bond.
- The US TP10 runs +0.72 pp above the published ACM on average (sample start and maturities
  differ); absolute levels are not comparable across implementations.
- BoC's compounding convention is not confirmed (inherited); GB grid points at n-1 months are
  linearly interpolated on the 0.5-year grid.
- The US enters the panel (W63/W66 left it out as seen in W60); everything else inherits W66's
  dose caveats (BIS CPI vintage, index rounding, stale rule; no CA/CH/GB/US rows were cut by it
  here).
- The DK t on the level outcome is oversized (S null 22% past |2|); any future gate on a model TP
  level needs the S null or a stronger family, as here.

## Count

W74 counts under **W24's mechanism** (a fourth dose-outcome pairing of the inflation-uncertainty
premium, after W24, W66 and W70): **127 mechanisms (unchanged), 29 tested by a strategy, none
passed; 69 gates** (68 on `main` after W71 and W70, plus W74; W72/W73 belong to other lanes and
add when they land), four kill-only passes (W32, W36, W45, W53), each killed by its replication;
family bar p < 0.10 / 127 = 0.00079.

Do not redo: inflation uncertainty (W66's dose, own-detrended or level) against an ACM-style
10-year or 5-10-year forward term premium (level, own-detrended level, or 12-month change) on the
CA/CH/GB/US zero-curve panel, full-sample or real-time parameters.

## Follow-up ideas (not run)

- **DEEPER (methods)**: how much does an affine TP level move between full-sample and real-time
  (expanding) estimation? Cell 7 flipped the slope's sign; a descriptive comparison of the two TP
  series per country (level gap, correlation, by decade) would tell any future TP-based gate
  whether full-sample TPs are usable, card first.
- **WIDER**: the model TP as a predictor of the same four countries' relative bond excess returns
  (real-time ACM only, so the parameters never see the outcome): the tradable consequence of a
  term-premium model, with W66's return outcome design and the S null.
- **WIDER (data)**: more keyless zero curves (e.g. an ECB euro-area AAA curve from 2004, Norges
  Bank zero curves from 2015, bootstrapped JGB zeros) to widen the cross-section beyond four.
