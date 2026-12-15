# infl-memory-xc-1 card: `inflation-memory` across countries (gate W63)

Lane `infl-memory-xc-1`, written 2026-12-02 (about 20:04 UTC, header time corrected to the commit clock, no rule text changed),
**before any dose was computed and before any non-US bond return was read for this rule** (card
pushed first). Follow-up of wide-35 (#275): W60 `inflation-memory` failed on the US alone (NW t
-0.62, wrong sign). This card tests the same mechanism across countries, closer to Wright's
(2011) cross-country design. Gate **W63** (W62 is the latest id on `main`, `gate-null.md` after
#277), counted **under W60's mechanism** (a second dose, as W53 under W51 and W56 under W55):
mechanisms stay 125, gates become 61. Replication **R63** fixed below.

## What was seen before this card (disclosed)

- W60's whole record (`research/wide-35.md`, `results/inflation-memory.md`): the US dose, the US
  bond excess returns 1991-2024 and every shown cell. So **the US is not in the gate panel**; it
  appears only in a shown cell and in the replication years (1966-1989, never run for W60: R60
  ran only on a W60 pass).
- data-long-3 / data-long-4 records and results tables: spans, coverage and summary statistics
  (mean, SD, worst loss) of each `GOV10-<cc>` series and of BIS CPI; no inflation persistence,
  no DFA exponent and no relation between any CPI statistic and any bond return. The coverage
  table shows JP, SE and NO bond series start 1985-1989.
- panel-cycle-1 (#277): a DK t on a slow regressor in a panel with market dummies can be
  oversized; the ranks against shifted and surrogate nulls are the guard.
- From memory (general history, not computed here): inflation was persistent in most of these
  economies in the 1970s and early 1980s, anchored from the 1990s (inflation targeting: NZ 1990,
  CA 1991, GB 1992, SE 1993), near zero in Japan 1995-2012, and rose everywhere in 2021-2023
  while long bonds fell everywhere in 2022.

## Hypothesis

As W60: how long an inflation shock lasts sets how much inflation risk a long nominal bond
carries, so holders ask a higher term premium when inflation is persistent (Cogley and Sargent
2002, 2005; Wright 2011, AER: inflation uncertainty explains term premia across ten countries,
sample to 2009 `[memory]`). Across countries: **when a country's inflation shows more long
memory (DFA exponent relative to its own past five years) than the other countries' inflation
does at the same time, its 10-year government bond earns more over local bills, relative to the
other countries' bonds, over the next twelve months: b > 0.** Demeaning by month removes the
common world swing (e.g. 2021-2022) that dominated W60's single series.

Filters (wide-11): F1 passes as a premium (b). F2 passes: CPI prices are not bond prices; the
gate carries the bond's own past relative returns, and the shifted placebos use earlier doses.

## Data (keyless, cached; no new download)

- **CPI**: BIS long CPI, monthly, `long_macro_build.cpi(cc)` (data-long-4; index 2010 = 100,
  not seasonally adjusted), months to **2025-09**. Today's vintage: NSA CPI is not revised in
  substance (rebasing keeps the monthly changes up to rounding), the treatment W60 and
  data-long-4 used; no seasonally adjusted series is used. **AU and NZ are excluded**: their CPI
  is quarterly (BIS repeats the quarter), so a monthly DFA cannot be built.
- **Dating (as-known)**: every one of these countries publishes the CPI of month m within month
  m+1 (data-long-4 codes BIS monthly CPI as usable from the 1st of m+2, `lm.available`). So a dose
  built from CPI through m is used at the **end of m+1**, as in W60.
- **Bonds**: publisher A monthly-average 10-year government yield (P8 copy; P8 vintage
  vintage 2025-11-10, data-long-3), rebuilt as a 10-year par bond (`long_x.bond_returns`,
  monthly), minus the local 3-month rate of the month before (`long_x_build.short_rate(cc)`:
  publisher A 3-month interbank, then call money, publisher B T-bill, publisher B discount): exactly
  `long_x_build.panel()`'s `GOV10-<cc>`, a local-currency excess return (a hedged holder's).
  US for the shown cell and the replication: the same build from publisher A 10-year government bond yield (MEI IRLTLT01; P8 copy) (= `H.15 RIFLGFCY10_N.M`)
  minus `long_x_build.us_short()`. Returns to 2025-09 (CH 2025-08).
- **Averaging gap**: an averaged-yield return of month t covers roughly mid t-1 to mid t
  (data-long-3). Entry is at the end of m+1, so the first return fully after entry is e(m+3):
  **outcome months m+3 .. m+14** (one month later than W60's m+2 .. m+13, data-long-2's
  one-month gap).
- **Smoothing screen** (`research/lib/smoothscreen1.py`) on each new series before the rule:
  monthly log CPI levels of every panel country in 1962-1979, 1980-1999, 2000-2019, 2020-2025
  (as W60), reported in the result. A `smoothed` flag is expected (inflation persistence is the
  measured property; rents and some components are sampled less than monthly). Treatment fixed
  now: the IAAFT surrogates (AR-preserving) gate; a **stale rule** (below) removes windows that
  look like quarterly data repeated over months.

## Rule (frozen)

Per country i (month index m):

- **Inflation** p(t) = ln CPI(t) - ln CPI(t-1). **Trailing seasonal adjustment** (past only, as
  W60): p*(t) = p(t) - [mean of p(t-12j), j = 1..8] + [mean of p over t-96 .. t-1].
- **DFA exponent** a(i, m): DFA-1 on p* over the 120 months m-119 .. m, box sizes {6, 8, 10, 12,
  15, 20, 24, 30} (`wide35.dfa_alpha`, unchanged).
- **Stale rule**: a(i, m) is undefined when more than 25% of the raw p(t) in m-119 .. m are
  exactly zero (a quarterly series repeated over months gives about 67%; rounding in near-zero
  inflation gives fewer).
- **Own detrend**: x(i, m) = a(i, m) - mean of a(i, .) over m-60 .. m-1 (`wide30.detrend`, all
  60 needed).
- **Dose** D(i, m) = x(i, m) - mean of x(j, m) over the panel's countries with x defined at m
  (`hhcredit1.demean`).
- **Monthly relative excess** r(i, t) = e(i, t) - mean of e(j, t) over the panel's other
  countries with e defined at t (at least two others).
- **Outcome** y(i, m) = r(i, m+3) + ... + r(i, m+14), in % (twelve months).
- **Controls** (W53's): c12(i, m) = r(i, m-10) + ... + r(i, m+1) and c36(i, m) = r(i, m-34) +
  ... + r(i, m+1), own relative excess to entry; **country dummies** (no constant).
- **Gate panel**: JP, GB, CH, CA, DE, SE, NO (7 countries, the US left out because W60 saw it).
- **Rows**: m = **1991-01 .. 2024-07** with D, controls and y defined (CH to 2024-06).
- **Statistic**: pooled OLS of y on D, c12, c36, country dummies; **Driscoll-Kraay t by month,
  18 lags** (W53's 6 quarters; `gatepower.dk_fit`); b in % over twelve months per unit of D.
- **Predicted sign: b > 0.** Ranks are taken on t (the most positive t ranks 1).

## Placebo nulls (W53's families on W60's monthly shifts)

- **Shifted family**: D_k(i, m) = D(i, m - k), k = 25, 27, ..., 103 months (40, odd, as W60); same
  rows and controls; rows whose shifted dose is undefined drop out of that fit.
- **Surrogate family**: 40 surrogates of the demeaned dose, IAAFT per country over its own
  defined months (`hhcredit1.surrogates`, seed 6363, not re-demeaned). The family gates if the
  dry run's pooled within-country lag-1 acf of D is 0.8 or more; otherwise shown only.

## Gate (pass only if all hold)

1. b > 0.
2. DK t >= 2.
3. t ranks among the 2 highest of 41 in the shifted family **and** (when gating) among the 2
   highest of 41 in the surrogate family.

**Kill-only** (gate-null step 7): the smallest p a rank can show is 1/41 = 0.024, above the
family bar (0.10 / 125 = 0.0008; mechanisms unchanged by this second dose). A pass licenses
nothing but the replication; the replication is the guard. panel-cycle-1's note applies: the DK
t alone may be oversized with country dummies on a slow regressor; the ranks face the same bias.

**Replication R63, fixed now, run only if the gate passes** (earlier, non-overlapping years,
the Great Inflation and its end): the same rule on rows m = **1966-01 .. 1989-12** (outcomes end
1991-02, before the gate's first outcome month 1991-04), on every country with a defined dose,
bond excess and at least two others in those years (expected from the spans: US, GB, CA, DE,
CH; JP, SE, NO bonds start 1985-1989 and join when their rows are defined), dose and outcome
demeaned across that panel, against 40 IAAFT surrogates of that panel's dose (seed 6364). Pass:
b > 0, t >= 2, t among the 2 highest of 41.

## Shown, not gating

- **Descriptive panel diagnostic** (`panelnull.diagnostic_block`, DECISIONS 2026-12-02): t_k
  beside the within-country rho_k for every shift, and a "drop Japan 1990-98" cell (Japan is in
  the panel; outcome window m+3 .. m+14 on the y * 12 + m - 1 index). Its "rank" column counts
  from the lowest t; for b > 0 the gate's rank is from the highest.
- **Absolute version**: y and controls from the local excess e (not relative), dose x (not
  demeaned), country dummies, DK 18.
- **With the US** (8 countries, demeaned over 8): the US rows were seen in W60 (different bond
  series), so shown only.
- No controls; + local term spread (10-year yield minus the 3-month rate, month m+1); + local
  12-month CPI inflation to m (both demeaned across countries like D).
- Level dose a (own detrend skipped, demeaned across countries); persistence by another
  estimator: AR(4) sum of coefficients of p* over the window (W60's), own-detrended, demeaned.
- Horizon 6 months (m+3 .. m+8, DK 9).
- Halves: rows 1991-01 .. 2007-12 and 2008-01 .. 2024-07; without rows 2020-01 .. 2023-12.
- Fama-MacBeth (monthly cross-sectional slopes, NW 12).
- **Per country** (single series, local excess, controls c12 and c36 on local e, constant, NW
  18): b and t for each of the 7, each with `gatenull6.dry_run_line` (the single-series regime
  check, descriptive; the panel gate itself is out of its scope).
- The null widths in both families; the dose's pooled acf; countries and rows per year.

## Power and my guess (written before any number)

Seven countries, ~400 months each, ~2,800 rows; the dose is slow (120-month window, 60-month
detrend; acf near 0.97), so each country carries only a few independent swings over 34 years,
and the demeaning removes the common one. Cross-country differences in inflation persistence
after 1991 are mostly small (common targeting regimes), with Japan's near-zero inflation the
largest outlier; a relative term-premium effect of this kind would be small against
relative bond return noise of several % a year. W60's US slope was negative. **Guess: t between
-1.5 and +1.5, middle ranks; pass 3%.**
