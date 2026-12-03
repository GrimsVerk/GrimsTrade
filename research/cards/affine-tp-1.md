# affine-tp-1 card: an ACM-style term-premium level on four zero curves, and gate W74 `inflation-uncertainty-tp-level`

Lane `affine-tp-1` (DEEPER), written 2026-12-03 (about 02:50 UTC), **before any number was
computed** (no model fit, no term premium, no dose-outcome number; the only data step so far is
the download of the New York Fed's published ACM file, headers read, no value compared). Next-steps
16(h1), from zc-curve-1 (#303). Gate id **W74** (assigned by the run lead; W72/W73 are other
lanes'). Counted under **W24's mechanism** (`inflation-disagreement`: the inflation-uncertainty
premium), as W66 and W70. #284's panel convention applies (card committed after its merge).

## Earlier work (searched in `ideas.md`, `tries.md`, `gate-null.md`, `next-steps.md`)

- **W24** (US survey dispersion vs TLT/IEF, t -0.75), **W66** (wide-39: this dose on relative
  10-year excess returns over bills, 7 countries, t -1.59, dead), **W70** (zc-curve-1: the same
  dose on a duration-neutral 5y-10y curve trade, t -2.49, wrong sign, largely a zero/par pricing
  mix artefact), **wide-40** (no gate: the raw relative 10y-3m spread level on the dose, t -0.57
  own-detrended and -1.34 level; "does not test Wright's model-based premium; an affine TP
  estimate needs a full curve").
- Nobody here has fitted an affine term-structure model or computed a model term premium
  (`grep -i affine|ACM` in the records: only author citations).

**What is new:** the outcome, the model-based 10-year term premium **level**, which is the
quantity Wright (2011) actually regressed on inflation uncertainty (affine-model TPs of ten
countries, country fixed effects). The dose is W66's (seen, dead against returns, spread and the
curve trade).

## Hypothesis and what the gate tests (F1, F2)

Wright's claim in panel form: TP10(i, t) = a_i + g_t + beta * u(i, t) + e, beta > 0, where u is
inflation uncertainty. W66's dose D is u own-detrended (minus its own mean of the previous 60
months) and demeaned across countries by month. Applying the same 60-month own-detrending to the
term premium and the same cross-country demeaning gives TP*(i, t) relative = beta * D(i, t) +
noise: the **gate regresses the relative own-detrended TP10 level on D**, the exact match of the
dose's construction. **Predicted b > 0** (pp of term premium per unit of D, ln units).

F1: passes (a risk premium in levels). **F2: this is an association test, not a tradable
signal**: the outcome is a model price built with parameters fitted on the whole span (as Wright
did), so a pass would show Wright's level relation on this panel and license a tradable follow-up
(e.g. a TP-sorted curve trade on post-2025-09 data), not a strategy. A real-time version
(parameters from data up to each month only) is shown. The dose is built from CPI prints and
dated so that the outcome month (m+2) comes after the print of month m (W66's alignment).

## Score (ideas.md convention, before any number)

| F1 | F2 | Cause | Dose | Post-sample | Power | Unseen | Not killed | Score | Prior |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|---:|---:|
| pass | pass as association (not tradable) | 1 | 2 | 0 | 0 | 1 | 0 | **4** | 3% |

Cause 1: Wright's published panel finding is the mechanism tested directly. Power 0: four
countries, slow dose and slow outcome. Unseen 1: no model TP was ever computed here.

## Data (cached, keyless)

- **Zero curves** (zc-curve-1's cache, `research/lib/zccurve1.py` parsers, month-end): US (Fed
  GSW Svensson parameters), CH (SNB Svensson parameters), GB (BoE GLC nominal spot curve, 0.5-year
  grid, short end where published), CA (BoC zero curve, 0.25-year grid). All continuously
  compounded (BoC's convention not confirmed, inherited caveat). **Zero curves only; no par
  yields anywhere.** Months from the later of the curve's first month and 1985-01 to the earlier
  of its last month and **2025-09** (train only; CH ends 2025-07).
- **Dose**: W66's (`wide39.country_unc`, `wide30.detrend`, `inflmemxc1.demean`), BIS CPI to
  2025-09 (`inflmemxc1.load()`), demeaned across the four panel countries CA, CH, GB, US. The US
  enters the panel here (W63/W66 left it out as seen in W60; with four zero curves it is needed).
- **Check only**: the New York Fed's published ACM term premium (`ACMTermPremium.xls`, sheet "ACM
  Monthly", column ACMTP10), downloaded 2026-12-03 to `<cache root>/affine-tp-1/2026-12-03/`
  (10.2 MB; robots.txt allows `/medialibrary`). Used only for honesty check H2 and the descriptive
  US reproduction; never in the gate.

## Model (frozen; Adrian, Crump and Moench 2013, per country on its own data)

- Yields y_t(n), n in months, % continuously compounded: US and CH from their Svensson parameters
  at n exactly; GB and CA by linear interpolation on the published grid (no extrapolation; every
  n >= 12 lies inside the grid in every month).
- **Short rate** r_t (one-month log yield): US, CH: the Svensson curve at 1 month (the source's
  own curve, extrapolated below its shortest bond as ACM do with GSW). **CA, GB** (the published
  curve does not reach 1 month in most months): a Nelson-Siegel curve with Diebold-Li's fixed
  lambda (0.0609 per month), fitted by OLS each month to that month's published yields at 0.5,
  1.0, ..., 10 years (GB: from 1.0 when 0.5 is missing), evaluated at 1 month. The same rule in
  every month of a country (no splice).
- **State** X_t: the first **K = 5** principal components of y_t(12), y_t(18), ..., y_t(120) (19
  maturities, demeaned over the country's span).
- **VAR(1)** by OLS: X_{t+1} = mu + Phi X_t + v_{t+1}; Sigma = v'v / T.
- **Excess returns** rx_{t+1}(n-1) = n y_t(n)/1200 - (n-1) y_{t+1}(n-1)/1200 - r_t/1200 for
  n = 18, 24, 36, 48, 60, 72, 84, 96, 108, 120 (10 maturities; n-1 month yields read as above).
- ACM's three-step regression: rx = a + beta' v + c X_t + e; sigma^2 = tr(E E') / (N T);
  lambda_0 = (beta beta')^-1 beta (a + 0.5 (B* vec Sigma + sigma^2)), lambda_1 =
  (beta beta')^-1 beta c; delta from OLS of r_t on X_t; bond-price recursions A_n, B_n with and
  without (lambda_0, lambda_1). **TP10(t) = model 10y yield - risk-neutral 10y yield (%)**; the
  5-10y forward TP = 2 TP10 - TP5.

## Honesty checks (fixed here; if any fails for any country, **no gate is run**: descriptive only)

- **H1** model fit: RMSE of the model-implied minus observed yield at 2, 5 and 10 years at most
  0.20 pp, each country and maturity.
- **H2** US reproduction: correlation of the US TP10 with the published ACMTP10 over common months
  (1985-01 .. 2025-09) at least 0.80.
- **H3** short-rate rule: on GB months where the BoE publishes a 1-month yield, RMSE of the NS-rule
  1-month rate against it at most 0.50 pp (shown too: the NS rule against the US Svensson 1-month
  rate, and the NS rule at 3 months against CA's published 3-month yield).
- **H4** each country's VAR is stable (largest |eigenvalue of Phi| < 1).

## Gate W74 (only if H1-H4 hold)

- **Outcome**: TP*(i, t) = TP10(i, t) minus its mean over t-60 .. t-1 (`wide30.detrend`, all 60
  months present). y(i, m) = TP*(i, m+2) minus the mean of TP*(j, m+2) over the other panel
  countries defined at m+2 (`inflmemxc1.relative`, at least two others).
- **Rows**: m = 1991-01 .. 2025-07 with D(i, m) and y(i, m) defined.
- **Statistic**: pooled OLS y ~ D(i, m) + country dummies, no other control; Driscoll-Kraay t by
  month, 18 lags (`inflmemxc1.fit`, controls off). Ranks on t (most positive = 1).
- **Placebos** (none can re-create the real alignment):
  - **Shifted** (gating): D(i, m - k), k = **61, 63, ..., 139** (40). Clean offsets: the real
    alignment of D(m - k) is TP*(m - k + 2), built from TP10 over m-k-58 .. m-k+2, which ends
    before the gate outcome's own window (m-58 .. m+2) begins for every k >= 61; a linear shift
    never wraps. (A unit test checks the disjointness for every k.) W66's shifts 25..103 are
    shown, not gating (their windows overlap the outcome's detrending base).
  - **IAAFT** (`hhcredit1.surrogates`, 40 per country, seed **7474**): gating if the pooled
    within-country lag-1 acf of D on the gate rows is >= 0.8 (the acf rule), else shown. Each
    surrogate scrambles one country's own series; no wrap, no shared timing.
  - **Shared-phase S null** (`paneldksize1.shared_phase`, 1,000 draws, seed **7475**): percentile
    of the true t, P(|t| >= 2), 95% |t|; **#284's kill**: the true t must exceed the S null's 95%
    |t| on the predicted (positive) side.
- **Pass only if all hold**: b > 0; DK t >= 2; rank <= 2 of 41 shifted; rank <= 2 of 41 IAAFT
  (when gating); t > S-null 95% |t|. **Kill-only** (smallest rank p 1/41 = 0.024, above the
  family bar 0.10 / 127 = 0.00079).
- **No replication sample exists**: before 1991 only GB, US and CA have curves (CA from 1986, CH
  from 1988), the outcome needs 60 months of TP history, and the model's parameters use the whole
  span; a pass stays unreplicated and licenses only a hold-out read on post-2025-09 data.

## Shown, not gating (descriptive)

1. Wright's literal form: relative raw TP10 level at m+2 on the level dose L (u demeaned across
   the four), country dummies, with its own S-null percentile (L's draws).
2. Relative raw TP10 level at m+2 on D.
3. Change: relative TP10(m+14) - TP10(m+2) on D.
4. 5-10y forward TP, own-detrended and relative, on D (Wright's second outcome).
5. K = 3 factors.
6. NS short-rate rule for all four countries (US and CH too).
7. Real-time ACM: parameters re-estimated at each month from data up to it (at least 120
   months), TP10 of that month; outcome and rows as the gate where defined.
8. Rows 1991-01 .. 2007-12 and 2008-01 .. 2025-07; without rows 2020-01 .. 2023-12.
9. + 12-month CPI inflation (demeaned across the four).
10. Leave one country out (four cells).
11. Fama-MacBeth (monthly slopes, at least 4 rows a month, NW 12).
12. Per country: own TP* on own-detrended u (not demeaned), constant, NW 18 (uncalibrated).
13. Within-country rho_k beside t_k for the gating shifts (`panelnull.rho_table`).
14. Data: H1-H4 values; TP10 mean and SD per country; US TP10 vs ACMTP10 in levels and 12-month
   changes (corr, mean difference); short-rate R^2 on X per country.

## My guess (before any number)

H1-H4 pass (75%; the GB short-rate rule is the weak point). Wright found b > 0 in levels, but on
this panel every related cell was negative (W66, W70, wide-40's spreads), and after 2008 the
uncertainty dose rose in GB and CH while term premia fell everywhere. **Guess: t between -2.0 and
+1.5; S-null 95% |t| 2.3-3.5 (level outcomes are slower than returns); pass 3%.**
