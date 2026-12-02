# wide-32 card: `card-credit`, does the US market earn less after fast revolving-credit growth?

Lane wide-32, written 2026-12-02 (about 12:40 UTC), **before any dose or return was computed for
this rule** (card pushed first; the commit time is in git). Field: household finance (consumer
credit). Reopens wide-30's parked Q2 `card-credit` (scored 4, parked because FRED was not
reached from that lane's script). Gate **W51** (W48-W49 are wide-31's, W50 patent-gate-1's),
replication **R51** fixed below.

## What was seen before this card (disclosed)

- `fred.stlouisfed.org/robots.txt` and `alfred.stlouisfed.org/robots.txt` (read 2026-12-02;
  `alfredgraph.csv` and `/series` are allowed; crawl delays 1 s and 2 s).
- ALFRED's series page for `REVOLSL` (revolving consumer credit owned and securitized, G.19,
  seasonally adjusted, monthly from 1968-01): **the real-time period starts 1996-12-06**; the
  units changed from millions to billions of dollars on 2025-02-06.
- One test request of `alfredgraph.csv` with three vintage dates in one call (1996-12-06,
  1997-01-31, 2010-06-30), to check the format: the first rows (1968-01, 1968-02) and the last
  rows of the 2010 vintage (2010-02 .. 2010-04) were printed. No growth, dose or statistic was
  computed; no return was read.
- Ken French monthly and daily factors (cached 2026-11-12): read by many lanes, never against
  this dose.

wide-30's scoring row gave no sign ("revolving credit growth as stretched households"); this
card fixes the sign before any number.

## Hypothesis

Fast growth of revolving (credit-card) borrowing, relative to its own past five years, marks
households that are stretched and willing to bear risk: the market's risk premium is low, and
the US market's excess return over the next twelve months is lower: **b < 0**. Close to Mian,
Sufi and Verner (2017, household debt to GDP across about 30 countries: a rise predicts lower
GDP growth, and they report lower equity excess returns) `[memory]` and Baron and Xiong (2017,
bank credit expansion predicts lower bank-equity returns) `[memory]`. Neither uses revolving
credit or a monthly US dose `[memory]`. Post-sample: about 12 years (2013-2024) after those
samples; the gate's 1991-2012 rows overlap them.

Filters (wide-11): F1 (b), a time-varying premium, earned on public information. F2 passes only
with controls: borrowing follows income and wealth, and so past returns; the gate carries the
market's past 12-month return, last month's return and its realised variance; the shifted
placebo family uses earlier doses only.

## Data (keyless) and dating

- **ALFRED `REVOLSL` vintages** (`alfred.stlouisfed.org/graph/alfredgraph.csv`, several vintage
  dates per request, at least 2 s apart). For each decision month e from **1996-12** to
  **2025-10**, the vintage v(e) is the series as known on the **last calendar day of e**.
  L(e) = the last observation month in v(e) (G.19 publishes month L about five weeks after it
  ends, so normally L = e - 2).
- **Before 1996-12 there are no vintages.** For e before 1996-12 the dose uses the **first
  vintage (1996-12-06) with a conservative lag: L(e) = e - 3** (one month more than G.19's
  usual delay). Those values carry the revisions made up to 1996-12 (benchmarks, seasonal
  factors), so rows before 1996-12 are not as-known; the card says so here and the "as-known
  rows only" cell below shows the gate without them.
- Returns: French factors, monthly `Mkt-RF` and daily `Mkt-RF`, up to **2025-10**.

## Rule (frozen)

- **Dose, all from one vintage.** In vintage v = v(e): g(j) = ln R(j) - ln R(j - 12) (12-month
  log growth). **H(e) = g(L) - mean of g(L - 60) .. g(L - 1)** (growth now minus its mean over
  the previous five years, past only, in the same vintage). Defined where all 61 growth months
  are present (so e from about 1974-04 on).
- **Outcome.** y(e) = Mkt-RF(e + 1) + ... + Mkt-RF(e + 12), % (twelve months after the end of e).
- **Controls**: c12(e) = sum of Mkt-RF over e - 11 .. e; c1(e) = Mkt-RF(e); rv(e) = ln of the
  sum of squared daily Mkt-RF over e - 2 .. e. Constant. (Code: wide-28's row builder with the
  dose re-indexed to m' = e - 1.)
- **Rows.** e = **1991-01 .. 2024-10** with H, controls and y defined (406 if all are; 71 of
  them before 1996-12 use the lagged first vintage).
- **Statistic.** OLS of y on H, c12, c1, rv, constant; t of b with Newey-West (Bartlett) 12
  lags (`gatepower.dk_fit`); b in % over twelve months per unit of H.
- **Predicted sign: b < 0.** Ranks are taken on -t (the most negative t ranks 1).

## Placebo nulls (as wide-28 .. wide-31)

- **Shifted family**: H_k(e) = H(e - k), k = 25, 27, ..., 103 (40, odd); same rows and controls.
- **Surrogate family**: 40 surrogates of the full H series (every e where H is defined),
  `gatenull2.surrogate_doses`, seed 2751: phase, or IAAFT if the dry run shows |end - start| of
  H above one SD of H. The family gates if the dry run's lag-1 acf of H is 0.8 or more;
  otherwise shown only.

## Gate (pass only if all hold)

1. b < 0.
2. t <= -2.
3. -t ranks among the 2 highest of 41 in the shifted family **and** (when gating) among the 2
   highest of 41 in the surrogate family.

**Kill-only** (gate-null step 7): the smallest p a rank shows is 1/41 = 0.024, above the family
bar (0.10 / 115 = 0.00087 on `main`'s count plus this card; lower once W48-W50 land) and the register's bar. The dose is slow, and
its large moves are a handful of episodes (early 1990s, late 1990s, 2008-10, 2020-22).

**Replication R51, fixed now, run only if the gate passes** (earlier, non-overlapping years):
the same rule on rows e = **1974-04 .. 1989-12** (lagged first vintage; outcomes end 1990-12,
before the gate's first outcome month 1991-02), against the same 40 surrogates. Pass: b < 0,
t <= -2, -t among the 2 highest of 41.

## Shown, not gating

- Horizons 3 months (NW 3) and 6 months (NW 6); no controls; without rv.
- **As-known rows only**: e = 1996-12 .. 2024-10.
- **Latest-vintage dose**: H built from today's series (vintage 2025-11-30) with L = e - 2 for
  every e: what the revisions do.
- Halves: rows 1991-01 .. 2007-12 and 2008-01 .. 2024-10; without rows 2008-07 .. 2010-12
  (revolving credit fell for two years while the market crashed and rallied); without rows
  2020-03 .. 2021-06 (the pandemic paydown, then the rally).
- The null's width in both families.

## Power and my guess (written before any number)

Twelve-month excess returns have an SD near 16%; H is slow (acf near 0.97 expected). Two
stretches lean toward the predicted sign by construction of the calendar, not by the
mechanism: credit fell in 2009-10 and 2020 while the market rallied. wide-31 saw that slow US
doses that fell after 2008 line up with the 2009-2020 rally (W49's off-centre shifted null).
So a pass carried by those stretches would be the W49 pattern, not a lead; the cells without
them are the check. **Guess: b negative, t between -2.5 and +0.5, middle-to-high ranks; pass
8%.**
