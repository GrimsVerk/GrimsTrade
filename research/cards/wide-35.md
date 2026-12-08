# wide-35 card: `inflation-memory`, do long Treasuries earn more when US inflation has long memory?

Lane wide-35, written 2026-12-02 (about 18:05 UTC; header time corrected to the commit clock, no rule text changed), **before any dose was computed and before
any return was read for this rule** (card pushed first; the commit time is in git). Field:
hydrology / statistical physics (Hurst's long-memory exponent, estimated by detrended
fluctuation analysis) applied to inflation. Candidate K1 of `research/wide-35.md`. Gate **W60**
(unused by wide-34, PR #274), replication **R60** fixed below.

## What was seen before this card (disclosed)

- `BLS CUUR0000SA0` (BLS CPI-U, all items, not seasonally adjusted, 1982-84 = 100), P8 vintage
  2025-11-10, cached by data-long-4 under `data-long-4/<P8V>/2025-11-10/BLS CUUR0000SA0.csv`: the
  header and the 1913-01 .. 1915-08 rows (9.7 .. 10.2) were printed. No inflation rate,
  exponent or dose was computed.
- `H.15 RIFLGFCY10_N.B` (daily 10-year constant-maturity Treasury yield), P8 vintage 2025-11-10, cached by
  data-long-3: the header and the first two rows (1962-01-02 4.06, 1962-01-03 4.03). Used by
  other lanes for bond returns, never against an inflation-persistence dose.
- Ken French monthly and daily factors (cached 2026-11-12): RF used by many lanes.
- From memory (general history, not computed here): US inflation was persistent in the late
  1960s-1970s, anchored and weakly persistent from the mid-1990s, and rose and stayed high in
  2021-2023 while long Treasuries had their worst losses on record in 2022.
- No lane in the record used inflation persistence, long memory, a Hurst or DFA exponent of any
  macro series, or the term premium as an outcome of an inflation statistic (searched 2026-12-02
  for persisten, Hurst, DFA, long memory, term premium, inflation; nearest: W32
  `drought-inflation`, a drought shock to the inflation level, dead; `cpi_yoy` screened flat in
  slow-1).

## Hypothesis

How long an inflation shock lasts decides how much inflation risk a long nominal bond carries:
with persistent inflation a shock moves expected inflation over the bond's whole life, so the
bond's real value is riskier and holders ask a higher term premium. Inflation persistence
drifts over time (Cogley and Sargent 2002, 2005) and inflation uncertainty explains term premia
across countries and years (Wright 2011, AER, sample to 2009) `[memory]`. The hydrologist's tool
for persistence is Hurst's exponent (Hurst 1951, Nile floods), estimated robustly to trends by
detrended fluctuation analysis (DFA; Peng et al. 1994). **When the DFA exponent of US monthly
inflation is high relative to its own past five years, the 10-year Treasury's excess return over
bills over the next twelve months is higher: b > 0.**

Filters (wide-11): F1 passes as a premium (b): the dose is public, the claim is compensation for
a risk that knowing the dose does not remove. F2 passes: CPI prices are not bond prices and do
not follow them; the gate still carries the bond's own past returns and its yield variance, and
the shifted placebo calendars use earlier doses only.

## Data (keyless, cached; no new download)

- **CPI**: `BLS CUUR0000SA0`, monthly, 1913-01 on, vintage 2025-11-10, months after **2025-09** cut. The
  NSA CPI-U is not revised after release (except rare corrections), so the latest vintage is the
  as-known value. **Dating**: CPI for month m is released in the middle of m+1, so a dose built
  from CPI through m is known at the end of m+1.
- **Bond**: end-of-month `H.15 RIFLGFCY10_N.B` (last daily observation of each month), 1962-01 on; monthly
  return of a 10-year par bond, `long_x.bond_returns(month_end(H.15 RIFLGFCY10_N.B), 10.0, monthly=True)`
  (Swinkels 2019 method, data-long-3), in %. Bills: French `RF`, monthly, %. Excess
  e(t) = bond(t) - RF(t). Daily `H.15 RIFLGFCY10_N.B` first differences for the variance control.
- Returns up to **2025-10**.
- **Smoothing screen** (`research/lib/smoothscreen1.py`) on the new series before the rule:
  monthly log CPI levels, 1962-2025, in four periods (1962-1979, 1980-1999, 2000-2019,
  2020-2025), reported in the result. Inflation is persistent by nature and CPI shelter prices
  are sampled every six months (BLS rent panel), so a `smoothed` flag is expected and is part of
  what the dose measures; treatment fixed now: IAAFT surrogates (AR-preserving) gate as always,
  and the shown cell "without shelter" cannot be built from this file (not run; noted).

## Rule (frozen)

- **Inflation**: p(t) = ln CPI(t) - ln CPI(t-1). **Trailing seasonal adjustment** (past only):
  p*(t) = p(t) - [mean of p(t-12j), j = 1..8] + [mean of p over t-96 .. t-1].
- **DFA exponent** a(m): DFA-1 on p* over the 120 months m-119 .. m: profile
  Y(i) = cumulative sum of (p* - its window mean); for each box size s in {6, 8, 10, 12, 15,
  20, 24, 30}, split Y into floor(120 / s) non-overlapping boxes from the window's start, fit a
  straight line in each box by OLS, F(s) = root mean square of the residuals over all boxes;
  a(m) = OLS slope of ln F(s) on ln s.
- **Dose**: D(m) = a(m) - mean of a over months m-60 .. m-1 (`wide30.detrend`, 60 months).
  Defined where all inputs are present.
- **Entry** at the end of m+1. **Outcome** y(m) = e(m+2) + ... + e(m+13), % (twelve months).
- **Controls**: c12(m) = e(m-10) + ... + e(m+1) (the twelve months to entry); c1(m) = e(m+1);
  rv(m) = ln of the sum of squared daily `H.15 RIFLGFCY10_N.B` changes over months m-1 .. m+1. Constant.
- **Rows**: m = **1991-01 .. 2024-09** with D, controls and y defined (405 months if all are).
- **Statistic**: OLS of y on D, c12, c1, rv, constant; t of b with Newey-West (Bartlett) 12
  lags (`gatepower.dk_fit`, as `wide28.fit`); b in % over twelve months per unit of D.
- **Predicted sign: b > 0.** Ranks are taken on t (the most positive t ranks 1).

## Placebo nulls (as wide-28 .. wide-31)

- **Shifted family**: D_k(m) = D(m - k), k = 25, 27, ..., 103 (40, odd); same rows and controls.
- **Surrogate family**: 40 surrogates of the full D series, `gatenull2.surrogate_doses`, seed
  2760: phase, or IAAFT if |end - start| of D exceeds one SD of D (dry run). The family gates if
  the dry run's lag-1 acf of D is 0.8 or more; otherwise shown only.

## Gate (pass only if all hold)

1. b > 0.
2. t >= 2.
3. t ranks among the 2 highest of 41 in the shifted family **and** (when gating) among the 2
   highest of 41 in the surrogate family.

**Kill-only** (gate-null step 7): the smallest p a rank shows is 1/41 = 0.024, above the family
bar (0.10 / 123 = 0.00081 with this mechanism). The replication is the guard.

**Replication R60, fixed now, run only if the gate passes** (earlier, non-overlapping years,
the Great Inflation and its end): the same rule on rows m = **1964-01 .. 1989-09** (outcomes end
1990-10, before the gate's first outcome month 1991-03), against the same 40 surrogates. Pass:
b > 0, t >= 2, t among the 2 highest of 41.

## Shown, not gating

- Horizons 3 months (NW 3) and 6 months (NW 6); no controls; without rv.
- Level dose a(m) (not detrended).
- Persistence by another estimator: the sum of the AR(4) coefficients of p* over the same
  120-month window (Pivetta and Reis 2007 style), minus its past 60-month mean.
- Yield-level check (the `ts-value` risk named in the survey): the gate plus the 60-month change
  of the end-of-month 10-year yield at m+1 as a control.
- Inflation-level check: the gate plus the 12-month CPI inflation to m as a control.
- Halves: rows 1991-01 .. 2007-12 and 2008-01 .. 2024-09; without rows 2020-01 .. 2023-12 (the
  pandemic inflation).
- The null's width in both families; the dose's lag-1 acf and corr with the 12-month inflation.

## Power and my guess (written before any number)

The dose is very slow (a 120-month window, then a 60-month detrend): acf near 0.97, so the
1991-2024 rows hold only a few independent swings, and the largest is 2021-2023, when
persistence rose while long bonds fell hard: realised returns move against the premium in the
months the dose rises, and the outcome starts only at m+2. A premium has to show in the next
twelve months for b > 0. **Guess: t between -2.5 and +1.0, middle or low ranks; pass 2%.**
