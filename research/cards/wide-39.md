# wide-39 card: inflation uncertainty across countries as a relative term-premium dose (gate W66)

Lane `wide-39` (WIDER), written 2026-12-02 (about 21:45 UTC, header time corrected to the commit clock, no rule text changed), **before any uncertainty dose was
computed and before any bond return was read for this rule** (card pushed first). Follow-up 1 of
infl-memory-xc-1 (#281, W63): Wright's (2011) own dose is inflation *uncertainty*, not
persistence. Same 7-country panel, same CPI, same bond outcome, same controls and nulls as W63;
only the dose changes. Gate **W66** (W64 is the latest id on `main`; W65 is taken by #286, not
yet merged). Replication **R66** fixed below.

## Earlier work on this question (searched in `ideas.md`, `tries.md`, `gate-null.md`)

- **W24 `inflation-disagreement`** (wide-12, 2026-11-19): the same economic claim (inflation
  uncertainty raises the term premium; Wright 2011) on the US alone: TLT/IEF next-quarter
  return on the z-score of the SPF 10-year CPI forecast interquartile range, 124 rows 2010-2025:
  t -0.75, rank 36/41, dead (pre-gate 1996-2009 t -1.25, also the wrong sign). No `tries.md`
  row, no `ideas.md` row.
- **W60 `inflation-memory`** (wide-35, US) and **W63** (infl-memory-xc-1, this panel): inflation
  *persistence* (DFA-1 exponent, AR(4) sum) as the dose: t -0.62 and -0.70, both dead.
- No gate, try or idea measured the *size* of unpredictable inflation shocks (a model-based
  uncertainty) on any country, and no gate read this panel's bond returns against any measure of
  inflation uncertainty.

**How this differs.** From W24: a model-based uncertainty instead of survey disagreement,
seven countries relative to each other (the common world swing removed) instead of one US
time series, a twelve-month instead of a three-month horizon, bond excess returns rebuilt from
yields since 1991 instead of two ETFs since 2010. From W60/W63: the dose is the *scale* of the
unpredictable part of inflation (the residual SD of an AR model), not its *memory* (how slowly
a shock decays: the DFA exponent and the AR-sum are scale-free; doubling every inflation shock
leaves them unchanged and doubles this dose). The two enter long-run inflation risk as separate
factors (long-run variance about sigma^2 / (1 - rho)^2); the shown cell with W63's DFA dose as
an extra control measures their overlap.

**Count.** Inflation uncertainty is distinct from W60's persistence, but it is **not** distinct
from W24's mechanism: W24 already counted "inflation uncertainty -> term premium" as a
mechanism (dose: survey disagreement). So W66 counts **under W24's mechanism** (a second dose,
as W63 under W60, W53 under W51): mechanisms stay **126**, gates become **63** (on `main` after
W64; if #286's W65 lands first, 64). The lead's brief allowed a new mechanism only if the dose is
distinct; it is distinct from W60 but repeats W24, so no new mechanism.

## What was seen before this card (disclosed)

- W63's whole record (`research/infl-memory-xc-1.md`, `results/inflation-memory-xc.md`): this
  panel's relative bond excess returns 1991-2024 against the DFA dose and every shown cell
  (term spread, 12-month inflation, halves, without 2020-2023: t +0.40, per country), the dry
  run's spans, stale counts and smoothing screen. The outcome is therefore not fresh; only its
  relation to an uncertainty dose is unseen.
- W24 (US survey disagreement against US bond ETFs, wrong sign) and W60 (US).
- panel-dk-size-1 (#284, in review): panel DK t's with slow doses are oversized (5 of 6 panel
  gates, P(|t| >= 2) 17-35% under shared-phase surrogates of the gate's own dose).
- From memory (general history, not computed here): inflation was volatile in the 1970s and
  early 1980s, calmer from the 1990s; large relative episodes: the 1990s disinflations (GB, SE,
  NO, CA moved to inflation targets), Japan's near-zero inflation, the VAT and energy-price
  steps, and 2021-2023 everywhere.

## Hypothesis

Holders of long nominal bonds ask a premium for inflation risk; where the unpredictable part of
inflation is larger, the premium is larger (Wright 2011, AER, ten countries, sample to about 2009
`[memory]`: term premia fell with inflation uncertainty; Ang, Bekaert and Wei 2008; Buraschi
and Jiltsov 2005). Across countries: **when a country's monthly inflation has been harder to
forecast (larger AR(4) residual SD over the last 120 months, relative to its own past five
years) than the other countries' inflation, its 10-year government bond earns more over local
bills, relative to the other countries' bonds, over the next twelve months: b > 0.**

Filters (wide-11): **F1** passes as a premium (b). **F2** passes: the dose is built from CPI
prints, not bond prices; the gate carries the bond's own past relative returns, and the shifted
placebos use earlier doses.

## Score (ideas.md convention: wide-10 columns, wide-11 F-filters; before any number)

| F1 | F2 | Cause | Dose | Post-sample | Power | Unseen | Not killed | Score | Prior |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|---:|---:|
| pass (b) | pass | 0 | 2 | 1 | 0 | 1 | 0 | **4** | 2% |

Cause 0 (a risk premium, no forced flow). Dose 2 (continuous, known at entry). Post-sample 1
(2010-2024 is 15 train years after Wright's sample end, though the gate rows also cover his
years). Power 0 (about 235 non-overlapping country-years, 7 countries, a slow dose). Unseen 1
(no run computed an inflation-uncertainty dose on this panel). Not killed 0 (W24 killed the
same claim in other words on the US).

## Data (keyless, cached; no new download): exactly W63's

- **CPI**: BIS long CPI, monthly, `long_macro_build.cpi(cc)` (data-long-4; not seasonally
  adjusted), months to **2025-09**, via `inflmemxc1.load()` unchanged. CPI of month m is used at
  the **end of m+1** (W63's dating).
- **Bonds**: `inflmemxc1.load()` unchanged: publisher A monthly-average 10-year yield (P8 vintage
  2025-11-10), par-bond rebuild, minus the local 3-month rate of the month before
  (`long_x_build.panel()`'s `GOV10-<cc>`). Returns to 2025-09.
- **Rebasing caveat (#281)**: today's vintage. Germany's rebasing to 2020 = 100 (2023) revised
  monthly rates back to 2020 and Japan's (2021) revised 2020-2021: every DE row from 2020-01 and
  every JP row from 2020-01 has revised months in its 120-month window (until the 2030s). A
  shown cell drops those rows. Other countries' rebasings unchecked.
- **Rounding**: national indices are published to 0.1, so monthly changes are quantized; this
  adds roughly fixed noise variance (larger at low index levels, i.e. early years) and inflates
  a residual SD most in low-inflation windows. W63's stale rule is kept (it removes the most
  quantized windows), and a shown cell uses a twelve-month forecast error, where the rounding is
  negligible against the error.

## Rule (frozen)

Per country i (month index m), everything as `inflmemxc1` except the statistic of the window:

- p(t) = ln CPI(t) - ln CPI(t-1); p*(t) = W60's trailing seasonal adjustment (`wide35`).
- **Uncertainty** u(i, m) = ln of the residual SD of an AR(4) with a constant, fitted by OLS on
  p* over the 120 months m-119 .. m (116 equations, residual SD with 5 parameters removed). Past
  only: every month used is at most m.
- **Stale rule** (W63's, unchanged): u(i, m) undefined when more than 25% of the raw p(t) in
  m-119 .. m are exactly zero.
- **Own detrend**: x(i, m) = u(i, m) - mean of u(i, .) over m-60 .. m-1 (all 60 needed).
- **Dose** D(i, m) = x(i, m) - mean of x(j, m) over the panel's countries with x defined at m.
- **Outcome** y(i, m) = relative excess r(i, m+3) + ... + r(i, m+14), in % (W63's, unchanged).
- **Controls** c12, c36 (own relative excess to entry), country dummies, no constant.
- **Gate panel** JP, GB, CH, CA, DE, SE, NO; **rows** m = 1991-01 .. 2024-07 with D, controls
  and y defined.
- **Statistic**: pooled OLS, Driscoll-Kraay t by month, 18 lags (`inflmemxc1.fit`); b in % over
  twelve months per unit of D (one unit = a factor e in the residual SD).
- **Predicted sign: b > 0.** Ranks on t (most positive ranks 1).

## Placebo nulls (W63's)

- **Shifted**: D_k(i, m) = D(i, m - k), k = 25, 27, ..., 103 (40).
- **Surrogates**: 40 IAAFT per country (`hhcredit1.surrogates`, seed **6666**); they gate if the
  dry run's pooled within-country lag-1 acf of D on the gate rows is at least 0.8, else shown.

## Gate (pass only if all hold)

1. b > 0. 2. DK t >= 2. 3. t ranks among the 2 highest of 41 shifted **and** (when gating)
among the 2 highest of 41 IAAFT.

**Kill-only**: the smallest rank p is 1/41 = 0.024, above the family bar 0.10 / 126 = 0.0008.
A pass licenses only R66.

**Replication R66, fixed now, run only if the gate passes**: the same rule on rows m =
**1966-01 .. 1989-12** (outcomes end 1991-02, before the gate's first outcome month), on every
country of JP, GB, CH, CA, DE, SE, NO, US with rows defined and at least two others, dose and
outcome demeaned across that panel, against 40 IAAFT surrogates (seed **6667**). Pass: b > 0,
t >= 2, rank <= 2 of 41.

## Shown, not gating (all descriptive)

- **Shared-phase null of the gate's own dose** (panel-dk-size-1's proposal 3; `paneldksize1` is
  not on `main`, so it is re-implemented here per that record: each country's D minus its mean,
  zero-filled on a common month grid, one random Fourier phase per frequency shared by all
  countries, read at the country's defined months, rank-remapped to its real values, demeaned by
  month; **1,000 draws, seed 6668**): the true t's percentile (share of draws with t <= true t),
  P(|t| >= 2) and the null's 95% |t|, **beside** the DK t. Never a pass or kill condition.
- `panelnull.diagnostic_block` (t_k beside rho_k, drop Japan 1990-98).
- No controls; + term spread (m+1), demeaned; + 12-month CPI inflation to m, demeaned (high
  inflation is volatile inflation: the most important control); + W63's DFA dose D_dfa (the
  overlap with persistence), and the pooled correlation of D with D_dfa on common rows.
- Level dose u (own detrend skipped, demeaned); no stale rule; **twelve-month forecast error**:
  e12(t) = pi12(t) - forecast made at t-12 by OLS of pi12(s+12) on [1, pi12(s), pi12(s-12)]
  over the 120 latest origins s <= t-24 (pi12 = 100 x twelve-month log change), u12(m) = ln of
  the root mean square of e12 over m-119 .. m, own-detrended and demeaned as D.
- Horizon 6 months (DK 9); halves 1991-2007 / 2008-2024; without rows 2020-01 .. 2023-12;
  without DE and JP rows from 2020-01 (rebasing); absolute (local excess, x not demeaned); with
  the US (8 countries); Fama-MacBeth (NW 12); per country (local excess, NW 18) with
  `gatenull6.dry_run_line`.
- Null widths, pooled acf of D, D's SD.

## Power and my guess (written before any number)

About 2,400-2,800 rows, a slow dose (120-month window, acf likely near 0.98, so the IAAFT family
should gate), a few independent relative swings per country over 34 years. Uncertainty is tied
to the inflation level, which the 12-month inflation cell checks. W24 and W63 both came out on
the wrong side; the panel-dk-size-1 study says a slow dose against this kind of outcome gives a
wide DK null (|t| past 2 in a fifth to a third of draws), so even a |t| of 2-3 is likely noise.
**Guess: t between -2 and +2, middle ranks; shared-phase P(|t| >= 2) 15-35%; pass 2%.**
