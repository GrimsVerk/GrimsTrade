# wide-47 card: gate W76 `curve-carry`, the carry of a duration-neutral 5y-10y zero-curve trade across four countries

Lane `wide-47` (WIDER), written 2026-12-03 (about 03:36 UTC; pushed c38180b), **before any number of the gate was
computed** (no carry, no trade return and no dose-outcome statistic has been computed by this
lane; the card is pushed first). Next-steps 16(h2), from zc-curve-1 (#303): the 5y-10y trade
(`zccurve1.trade`, **one pricing convention for every country**) as the outcome of a dose that is
**not inflation-based**. Gate id **W76** (W72 wide-44, W73 wide-45, W74 affine-tp-1 merged, W75
wide-46).

## Earlier work (searched `ideas.md`, `tries.md`, `gate-null.md`, open PRs)

- **W70** (zc-curve-1, #303): this outcome (relative 5y-10y trade, m+3..m+14) on W66's inflation
  uncertainty dose, t -2.49 (wrong sign); the reviewer's post hoc check showed the negative came
  largely from **mixing zero-curve legs (with roll-down) and par legs (without)**: all priced as
  par t -0.24, zero countries only +0.38. Lesson carded here: one convention for all countries.
- **W74** (affine-tp-1, #309): an ACM term-premium level on the same four zero curves, W66's dose,
  t +0.54. Inflation uncertainty is closed as a bond, curve or TP dose (W24, W66, W70, W74).
- **`ts-carry`** (strategy test, dead): TLT/SPY/QQQ trend slots gated by the sign of their own
  carry (10-year yield minus bills for TLT); its record says "the documented survivor is
  cross-country carry, which this book cannot hold". **`xs-century-1`** (#170): a long-short
  style book with a carry sleeve on ten 10-year government bonds (level carry, not curve carry).
- Nobody here has computed the **carry of a duration-neutral curve position** or used it as a
  dose, on any panel. `yield-curve` (inversions as a stock timing signal), `term-tilt`
  (invest-1) and `dealer-treasury-position` (overlap with `ts-carry`) use the 10y-3m spread on
  stocks or on an unhedged bond.

**What is new:** the dose-outcome pair. The outcome is W70's trade, now priced on zero curves
only; the dose is that same trade's carry (its return if the curve does not move), measured from
the curve the month before the outcome window starts.

## Dose choice against the family list (`gate-null.md` count; mechanisms)

Candidates weighed (the brief named three kinds):

| Candidate | Existing mechanism | Data | Why (not) chosen |
|---|---|---|---|
| **Curve carry** (this card) | **`ts-carry`** (Koijen, Moskowitz, Pedersen, Vrugt, JFE 2018: carry predicts returns in every asset class, government bonds and curve positions included; Brooks and Moskowitz, "Yield curve premia", 2017 working paper: carry and value predict level and slope returns across countries; both from memory, not re-read for this card) | none new: the curves are cached, and carry is a function of the same curve the outcome is priced on | the one dose with a direct, signed prediction **for this outcome** (a curve position's expected excess return), documented across countries; no new data source to get wrong |
| Curve value (slope against its own past) | `ts-carry`'s family (value is the sibling signal in the same papers) | none new | kept as a shown cell; carry is the papers' main signal and is in return units |
| Supply / maturity of government debt (Greenwood and Vayanos 2014) | W69 `debt-breadth` (preferred-habitat supply) | monthly or quarterly debt maturity by country: no keyless cross-country source found in the cache; BIS debt securities would be quarterly, not as-known | data not at hand; parked |
| Business cycle (unemployment gap, CLI) | W38 `consumption-cycle` / W71 | publisher A series via FRED (cached for some countries) | the sign for a 5y-10y **curve** position is not clear in the literature (counter-cyclical premia raise level returns; the split between 5y and 10y is not predicted) |

**Mechanism assignment: counted under `ts-carry`'s mechanism (carry; no new mechanism).** The
dose is carry in its published form, on a new instrument (a curve position) and a new panel; it
adds one gate, not a mechanism.

## Hypothesis (F1)

Carry is the expected return of a position if prices do not change; for a bond position, if the
yield curve stays put (Koijen et al. 2018). Under the expectations hypothesis the curve moves,
on average, so as to cancel carry, and carry predicts nothing (b = 0). The carry papers find
that it is only partly cancelled, so a position with higher carry earns more (a premium for
bearing slope risk, or slow-moving capital).

**Prediction (b > 0):** a country whose duration-neutral 10y-vs-5y trade has higher carry than
the other countries' same trade (relative to its own average: country dummies) earns more on
that trade, relative to the other countries, over the next twelve months (after a one-month
skip).

F1: passes as a premium (b; risk or limits to arbitrage). F2: passes: the dose is a function of
the month-end curve at m only; the outcome uses curves from m+1 on (no curve is shared, by the
skip); controls are the trade's own past relative returns; placebos are earlier doses.

## Score (ideas.md convention, before any number)

| F1 | F2 | Cause | Dose | Post-sample | Power | Unseen | Not killed | Score | Prior |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|---:|---:|
| pass (b) | pass | 1 | 2 | 1 | 0 | 0 | 1 | **5** | 6% |

Cause 1: a stated price-of-risk channel. Post-sample 1: a replication on other countries is fixed
below. Power 0: four countries. Unseen 0: the carry papers' samples cover most of 1991-2016 for
these countries. Not killed 1: `ts-carry` died as a TLT timing rule (one country, level carry);
cross-country curve carry was never tested here.

## Data (zc-curve-1's cache; `research/lib/zccurve1.py`; no new download for the gate)

- **Zero curves only** (month-end, continuously compounded): **CA** (BoC zero curve, 0.25-year
  grid), **CH** (SNB Svensson parameters), **GB** (BoE GLC spot curve, 0.5-year grid), **US**
  (Fed GSW Svensson parameters). Maturities 5, 5 - 1/12, 10, 10 - 1/12 years (and 2, 2 - 1/12
  for a shown cell), read by `zccurve1.curve` (grid points interpolated linearly, as in W70).
  Returns to **2025-09** (train only; CH's curve ends 2025-07).
- **No other keyless zero curve with history** was found: the RBA's F17 zero curve (Australia;
  robots.txt allows `/statistics/tables/`) was downloaded (2.3 MB, cache
  `wide-47/2026-12-03/au/`) but holds 2017-01 on only (the file's notes: earlier data "removed
  for commercial reasons"), too short for 12-month outcomes with 36-month controls; the
  Bundesbank's curve sits behind a bot challenge (zc-curve-1); JP, SE, DE and NO are par only
  (the replication sample below). The panel is the four zero curves, as in affine-tp-1.
- **Short rate**: W66's cached 3-month rate per country (`inflmemxc1.load()`'s sr; the US from
  `long_x_build.us_short`), the rate of the month before, for every country (as W70).

## Rule (frozen)

- **Monthly trade return** T(i, t) = `zccurve1.trade(curve, "zero", 10, 5, sr)`:
  (R10 - rf) - 2 (R5 - rf), R_n = exp(n y_{t-1}(n) - (n - 1/12) y_t(n - 1/12)) - 1, rf = 3-month
  rate of t-1 / 12, in %. Every country priced the same way (zero bonds with roll-down).
- **Carry** C(i, m): the same formula with the month-m curve used at both ends (the curve does
  not move): (exp(n y_m(n) - (n - 1/12) y_m(n - 1/12)) - 1 - rf) for n = 10, minus 2 x the same
  for n = 5, rf = 3-month rate of m / 12; times 12, in % a year.
- **Dose** D(i, m) = C(i, m) minus the mean of C(j, m) over the panel countries defined at m
  (`inflmemxc1.demean`). No own-detrending (carry is the signal; the country dummies remove each
  country's mean).
- **Relative trade** r(i, t) = T(i, t) minus the mean over the other panel countries with T
  defined (`inflmemxc1.relative`, at least two others).
- **Outcome** y(i, m) = r(i, m+2) + ... + r(i, m+13): a **one-month skip**, so that the outcome
  shares no curve observation with the dose (the month-m+1 return is priced off the month-m
  curve, whose fitting noise is in the dose).
- **Controls** c12 = r(i, m-10) + ... + r(i, m+1), c36 = r(i, m-34) + ... + r(i, m+1) (W66's
  form; known at the end of m+1, before the outcome starts), **country dummies**.
- **Panel** CA, CH, GB, US; **rows** m = 1991-01 .. 2024-08 with D, controls and y defined (the
  last outcome month is 2025-09; CH's rows end earlier with its curve).
- **Statistic**: pooled OLS y ~ D + c12 + c36 + country dummies, **Driscoll-Kraay t by month, 18
  lags** (`inflmemxc1.fit`); b in % over twelve months per unit of D (pp a year of carry).
  **Predicted sign: b > 0.** Ranks on t (most positive = 1).

## Placebo nulls

- **Shifted earlier-dose calendars** (gating): D(i, m - k), k = 25, 27, ..., 103 (40;
  `inflmemxc1.SHIFTS`). **Clean offsets**: the dose is a point value (the month-m - k curve and
  rate only); the real alignment of D(m - k) is the outcome over m - k + 2 .. m - k + 13, which
  ends at m - 12 at the latest, before the gate outcome's window m+2 .. m+13 begins, for every
  k >= 12; a linear shift never wraps (a unit test checks the disjointness for every k). Rows
  whose shifted dose is undefined drop out of that placebo's fit (as in W66/W70).
- **IAAFT** (`hhcredit1.surrogates`, 40 per country, seed **7676**): **gating if the dry run's
  pooled within-country lag-1 acf of D on the gate rows is >= 0.8** (the acf rule), else shown.
- **Shared-phase S null** (`paneldksize1.shared_phase`, 1,000 draws, seed **7677**): percentile
  of the true t, P(|t| >= 2), 95% |t|. **#284's kill condition applies** (card committed after
  #284 was merged, `docs/DECISIONS.md` top entry): the true t must exceed the S null's 95% |t|.

## Gate (pass only if all hold)

1. b > 0. 2. DK t >= 2. 3. Rank of t <= 2 of 41 shifted calendars. 4. Rank <= 2 of 41 IAAFT
surrogates (when gating). 5. t > the S null's 95% |t|.

**Kill-only**: the smallest rank p is 1/41 = 0.024, above the family bar 0.10 / 127 = 0.00079.

## Replication (fixed now; run only if W76 passes)

**R76** on the **par countries JP, SE, DE, NO**, every one priced as **par** (one convention
inside the sample): T = `zccurve1.trade(curve, "par", 10, 5, sr)` (constant-maturity par bonds
repriced at the next month's yield, h = ratio of par durations), carry = the same par trade with
the month-m yields at both ends (coupon accrual, no roll-down), relative within the four, the
same rule, rows, controls, fit and shifted calendars (k 25..103); DE's 5y/10y benchmarks and
NO's spliced par series as zc-curve-1 built them. Pass: b > 0, DK t >= 2, rank <= 2 of 41
shifted (and of 41 IAAFT, seed 7678, if its acf >= 0.8). A W76 pass with an R76 fail is dead.
R76 has its own data faults (benchmark switches in the P11 series, DE rounding to 1990):
the par sample is a different instrument, so a fail is read as "not replicated", not as a
pricing artefact. If W76 fails, R76 is not run (sample kept for a future carry card).

## Shown, not gating (all descriptive)

1. No controls. 2. No country dummies (constant; the between-country carry spread enters, as in
the carry papers' cross-sectional sorts). 3. No skip: outcome m+1 .. m+12 (shares the month-m
curve; noise-prone, shown only). 4. Rows 1991-01 .. 2007-12 / 2008-01 .. 2024-08. 5. Without rows
2020-01 .. 2023-12. 6. Value dose: relative 5y-10y zero slope y(10) - y(5) at m (demeaned).
7. Carry own-detrended (minus its own previous-60-month mean, `wide30.detrend`), demeaned.
8. Leave one country out (four cells, relative within the other three). 9. Fama-MacBeth (monthly
cross-sectional slopes with all four countries present, NW 12). 10. Per country (local trade on
own carry, c12 + c36 on the local trade, constant, NW 18; time-series carry). 11. **2y-10y**
trade (h = 5) with its own carry, all four countries. 12. `panelnull.diagnostic_block` (t_k beside
rho_k; episode drop: all four countries' 2008-01 .. 2009-12 outcome months; Japan is not in the
panel). 13. Data checks: dose SD, outcome SD, correlation of carry with the 5y-10y slope.

## Power and my guess (written before any number)

About 1,550-1,600 rows (CA, GB, US about 404 each, CH about 380). Four countries is a thin cross-
section: DK t with 18 lags on about 400 months and a relative outcome. Carry is slow (acf likely
above 0.9, so IAAFT gates) and near shifts will carry part of any real effect (an off-centre
shifted null makes rank 2 hard). The carry papers' slope premium is real but small after
costs; with dummies only the within-country part counts. **Guess: t between -1.0 and +2.0,
middle-to-upper ranks; S-null 95% |t| 2.2-3.0; pass 6%.**
