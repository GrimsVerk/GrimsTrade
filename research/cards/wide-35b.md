# wide-35 card B: `claims-slowing`, does the US market earn more when labour-market shocks recover slowly?

Lane wide-35, written 2026-12-02 (about 18:10 UTC; header and download times corrected to the commit clock, no rule text changed), **before any dose was computed and before
any return was read for this rule** (card pushed first; the commit time is in git). Field:
ecology (early-warning signals of critical transitions, "critical slowing down") applied to a
labour-market state variable. Candidate K2 of `research/wide-35.md` (score 5, the tie-break
winner of K2-K4). Gate **W61**, replication **R61** fixed below. Card A
(`cards/wide-35.md`) is W60, which failed (t -0.62) before this card was written.

## What was seen before this card (disclosed)

- P8's robots.txt (2026-12-02): all robots allowed except a few graph and
  search paths, crawl delay 1 s.
- P8 `ETA 539 initial claims SA` (initial claims, seasonally adjusted, weekly, week ending Saturday) and `ETA 539 initial claims NSA`
  (not seasonally adjusted), downloaded 2026-12-02 about 18:09 UTC with P8's graph CSV
  (keyless), cached under `wide-35/<P8>/2026-12-02/`: ETA 539 initial claims SA 56,292 bytes, sha256
  `0de31121f29da6baa5378877086cdc450447fdbd2d6186059f586bf79543f25b`; ETA 539 initial claims NSA 56,294 bytes,
  sha256 `bff2a2410b2d1a764fd4cd91f1fb41e5ad71574ab3c3c0b13c06738b1c417b64`. Seen: headers, the
  first and last week (1967-01-07, 2026-11-21) and the line count (3,126). No value was printed.
- Ken French monthly and daily factors (cached 2026-11-12): read by many lanes, never against
  claims.
- From memory (general history): claims jump in recessions, and in 2020-03/04 they rose about
  twenty-fold in a few weeks.
- W60 (`inflation-memory`) result, seen: a persistence dose of a macro series, as a premium,
  failed on the sign for bonds. wide-6's `critical-slowing` (dead): AC1 trends of the six assets'
  own returns did not warn of drawdowns.

## Hypothesis

Near a critical transition a system recovers from small shocks more slowly ("critical slowing
down"), so the lag-1 autocorrelation of its fluctuations rises (Scheffer et al. 2009, Nature;
Dakos et al. 2012, PLoS ONE, methods). Applied to the labour market: when weekly layoffs
(initial claims) fluctuate with high autocorrelation around their local trend, shocks to
employment last longer. Two signed readings exist (survey, cause 0): the ecology reading is a
crash warning from public data (b < 0), which fails F1; the reading this card gates is the
**premium** one: longer-lasting labour-market shocks are more consumption risk per shock, so
investors ask a higher equity premium (persistence raises the premium in long-run-risk models,
Bansal and Yaron 2004 `[memory]`). **When the autocorrelation of detrended weekly claims is
high relative to its own past five years, the US market's excess return over the next twelve
months is higher: b > 0.** The b < 0 side is not tested (a wrong-sign result is reported, not
re-gated).

Filters (wide-11): F1 passes as a premium (b). F2 passes only with controls (claims and stock
prices both follow the cycle): the gate carries the market's past 12-month and 1-month
returns and its realised variance; placebo calendars use earlier doses only.

## Data (keyless, cached)

- `ETA 539 initial claims SA`, weekly, week ending Saturday S, 1967-01-07 on; weeks after **2025-10-31** cut. Latest
  vintage: the seasonal factors are revised each spring for about five years back; first
  releases are not used (stated limitation; `ETA 539 initial claims NSA` is not revised but is seasonal). **Dating**:
  the week ending S is released on Thursday S+5 (the advance figure; the latest-vintage value
  stands in for it).
- Returns: French `Mkt-RF` monthly and daily, up to **2025-10**.
- **Smoothing screen** (`smoothscreen1`) on weekly log ETA 539 initial claims SA levels in four periods (1967-1989,
  1990-2007, 2008-2019, 2020-2025), reported in the result. If a period is `smoothed`, the
  phase/IAAFT surrogates (which keep the dose's spectrum) still gate, and the cell without
  2019-2021 rows is the check.

## Rule (frozen)

- x(w) = ln ETA 539 initial claims SA(w). For row month m, the window is the last 52 weeks whose release day S+5
  falls on or before the last day of month m+1.
- **Indicator** S(m): OLS of x on a linear time trend inside the window; S = lag-1 sample
  autocorrelation of the 52 residuals (sum of e(i) e(i-1) over the sum of e(i)^2).
- **Dose** D(m) = S(m) - mean of S over months m-60 .. m-1 (`wide30.detrend`).
- **Entry** at the end of m+1. **Outcome** y(m) = Mkt-RF(m+2) + ... + Mkt-RF(m+13), %.
- **Controls** (as wide-28): c12 = Mkt-RF over m-10 .. m+1; c1 = Mkt-RF(m+1); rv = ln of the
  sum of squared daily Mkt-RF over m-1 .. m+1. Constant.
- **Rows**: m = **1991-01 .. 2024-09** with D, controls and y defined (405 months if all are).
- **Statistic**: OLS of y on D and the controls; t of b with Newey-West 12 lags
  (`wide28.build` / `wide28.fit`, `gatepower.dk_fit`); b in % over twelve months per unit of D.
- **Predicted sign: b > 0.** Ranks on t.

## Placebo nulls

- **Shifted**: D_k(m) = D(m - k), k = 25, 27, ..., 103 (40).
- **Surrogates**: 40 of the full D series, `gatenull2.surrogate_doses`, seed 2761: phase, or
  IAAFT if |end - start| of D exceeds one SD (dry run). Gating if the dry run's lag-1 acf of D
  is 0.8 or more; otherwise shown only. The other family's rank is shown.

## Gate (pass only if all hold)

1. b > 0. 2. t >= 2. 3. t among the 2 highest of 41 in the shifted family and (when gating)
among the 2 highest of 41 surrogates. **Kill-only** (family bar 0.10 / 124 = 0.00081).

**Replication R61, fixed now, run only if the gate passes**: the same rule on rows m =
**1973-01 .. 1989-09** (outcomes end 1990-10), against the same 40 surrogates. Pass: b > 0,
t >= 2, t among the 2 highest of 41.

## Shown, not gating

- Horizons 3 months (NW 3) and 6 months (NW 6); no controls; without rv.
- The other early-warning indicator: ln of the SD of the same window's residuals, detrended
  the same way (variance reading).
- Level S(m), not detrended.
- Indicator on `ETA 539 initial claims NSA` after removing seasonality by a 52-week log difference: not built
  (the difference changes the autocorrelation it measures); noted only.
- Halves 1991-01 .. 2007-12 and 2008-01 .. 2024-09; without rows 2019-01 .. 2021-12 (the
  pandemic jump dominates any 52-week window that holds it).
- The null's width in both families; the dose's lag-1 acf.

## Power and my guess (written before any number)

52-week windows make S noisy (SE of an AC1 near 0.14), and the 60-month detrend keeps only its
swings; the dose acf should be near 0.9 from the overlap. Recessions (1991, 2001, 2008, 2020)
should lift S (a steady rise of claims leaves trending residuals), and returns after the start
of a recession were mixed: high after 2009 and 2020, low after 2001 and 2008. **Guess: t
between -1.5 and +1.5, middle ranks; pass 3%.**
