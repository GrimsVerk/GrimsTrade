# hh-credit-1 card: `hh-credit`, does a country's market lag its peers after its households borrowed faster than theirs?

Lane hh-credit-1, written 2026-12-02 (about 13:20 UTC), **before any credit value or return was
read for this rule** (card pushed first; the commit time is in git). Field: household finance /
credit cycles. Gate **W53** (reserved for this lane by the run lead; W52 stays unused),
replication **R53** fixed below.

This is **W51's mechanism** (wide-32, `card-credit`: household borrowing marks a low premium)
on a wider design: many countries instead of one slow US series. Like W41n, it adds a gate,
not a mechanism: the count moves from 118 / 29 / 49 (if #249 has merged; else re-based at
merge) to **118 / 29 / 50**. Close to survey-8's parked `credit-boom-leverage` (bank loans /
GDP, Davis-Taylor, Baron-Xiong) and wide-21's S11 (filtered F1); the dose here is **household**
credit, Mian, Sufi and Verner's (2017, QJE) own variable `[memory]`, gated nowhere in the
record.

## What was seen before this card (disclosed)

- P8's robots.txt (crawl delay 1 s; P8's graph CSV and `/series/` allowed) and
  P8's robots.txt (crawl delay 2 s; P8's vintage CSV and `/series` allowed),
  read 2026-12-02 13:13 UTC.
- P8 series pages BIS household credit to GDP, BIS key Q.<cc>.H.A.M.770.A (P8 copy) ("Total Credit to Households and NPISHs, Adjusted for Breaks,
  for United States", BIS, % of GDP, quarterly, end of quarter, not seasonally adjusted) and
  publisher B US household debt to GDP (P8 copy) (publisher B Financial Soundness Indicators, household debt to GDP; **not used**:
  short and not BIS).
- P8 graph CSVs of BIS household credit to GDP, BIS key Q.<cc>.H.A.M.770.A for 22 markets, curl's default UA, 1.5 s apart: **only
  first and last observation dates and the row count were printed, no value.** First quarter:
  US 1947Q4, IT 1960Q4, JP 1964Q4, GB 1966Q4, CA 1969Q1, FI and DE 1970Q4, NO 1975Q1, AU and FR
  1977Q4, BE, ES and SE 1980Q4, HK, NL and NZ 1990Q4, SG 1991Q1, DK 1994Q4, AT 1995Q4, CH
  1999Q4, IE 2002Q1, MY 2006Q1; last 2026Q1 for all (vintage of 2026-11).
- P8 vintage series pages for the same 22 ids: **vintages run 2016-06-06 .. 2026-09-14 for every
  country**; nothing before.
- JST R6 (cached by data-long-4): the header has `thh`, `gdp`, `eq_tr`, `bill_rate` (names only).
- Ken French international country returns (cached 2026-11-24) and US factors (cached
  2026-11-12): read by many lanes (W41, W50, W51), never against this dose.

## Hypothesis

When a country's households take on debt faster than other countries' households (a rise in
household credit to GDP over three years), its investors are stretched and its risk appetite is
high: the country's equity risk premium is low, and its market does worse than its peers over
the next twelve months. **b < 0.** Mian, Sufi and Verner (2017) report that a three-year rise
in household debt to GDP predicts lower GDP growth and, in some specifications, lower equity
excess returns across about 30 countries, 1960-2012 `[memory]`. Rows here overlap that sample
up to 2012; 2013-2024 (about 12 years) are after it.

Filters (wide-11): F1 (b), a time-varying premium earned on public data (quarterly BIS
releases). F2 passes only with controls: borrowing follows house prices and income, which follow
the market. The gate carries the country's own past 12- and 36-month relative returns and
country dummies; the shifted placebo calendars use earlier doses only.

## Data (keyless) and dating

- **Credit**: BIS total credit to households and NPISHs, adjusted for breaks, % of GDP, via
  P8 BIS household credit to GDP, BIS key Q.<cc>.H.A.M.770.A. HH(i, q) = the value for quarter q.
- **Decision dates**: the last day of each calendar quarter d.
- **As-known from 2016Q2**: for d from 2016Q2 to 2025Q3 the dose uses the P8 vintage known
  on the last day of d (P8's vintage CSV, at most 12 vintage dates per request, 2.5 s apart);
  L(i, d) = its last quarter with a value (BIS publishes with a delay of about two quarters).
- **Before 2016Q2 there are no vintages**: the dose uses the **first vintage (2016-06-06) with
  a conservative lag L(i, d) = d - 3 quarters** (one quarter more than BIS's usual delay of
  about two). Those values carry the revisions up to 2016 (GDP, break adjustments): **rows
  before 2016Q2 are not as-known**; the "as-known rows only" cell shows the gate without them.
- **Returns**: Ken French international country returns, block 1 ("Value-Weight Dollar
  Returns"), column `Mkt`, for the 21 French markets (`wide25.parse_block`; -99.99 missing);
  the **US** from French's US factors, Mkt-RF + RF (commercial-database value-weight, USD). Months up to
  **2025-10** only (train cut).
- Markets: the 22 above. Malaysia's French returns end 2001-10 and its credit starts 2006: no
  rows, and it is left out of the demeaning too (it never has a row).

## Rule (frozen)

- **Dose.** x(i, d) = HH(i, L) - HH(i, L - 12) in percentage points of GDP (three-year change),
  both values from the same vintage (the one used at d). **D(i, d) = x(i, d) minus the mean of
  x(j, d) over the markets with x defined at d** (cross-sectionally demeaned by quarter).
- **Excess return.** e(i, m) = ln(1 + r(i, m)) minus the mean over the other markets with a
  value in month m of ln(1 + r(j, m)) (`wide25.excess`, USD).
- **Outcome.** y(i, d) = e(i, m) summed over the twelve months after d (m = d's last month + 1
  .. + 12).
- **Controls.** c12 = sum of e(i, m) over the 12 months up to d's last month; c36 = over the
  36 months. Country dummies.
- **Rows.** Every (i, d) with d = **1978Q1 .. 2024Q3** (outcomes up to 2025-09), D(i, d)
  defined and every e(i, m) of outcome and controls present.
- **Statistic.** OLS of 100 y on D, c12, c36 and country dummies; t of b with Driscoll-Kraay
  standard errors (scores summed by decision quarter, Bartlett weights, **6 lags**;
  `gatepower.dk_fit`). b in % over twelve months per percentage point of D.
- **Predicted sign: b < 0.** Ranks are taken on -t (the most negative t ranks 1).

## Placebo nulls (both families gating, fixed here)

As patent-gate-1 adapted gate-null.md to a panel, but quarterly data leave enough history for
the default 40 shifts:

- **Shifted family (earlier only, 40 calendars).** D_k(i, d) = D(i, d - k), k = **13 .. 52
  quarters** (3.25 to 13 years; k >= 13 so the placebo's three-year window ends before the true
  one starts). Same rows, controls and statistic; rows whose D(i, d - k) is undefined are
  dropped for that placebo (the dry run prints rows per k). Pass needs -t **among the 2 highest
  of 41**.
- **Surrogate family (40, seed 5353).** Each market's D over its own defined quarters (in time
  order) is replaced by an **IAAFT** surrogate (`gatenull2.iaaft_surrogates`: same values, new
  order, same amplitude spectrum; one generator, markets in sorted order; not re-demeaned). The
  true rows and controls are kept. Pass needs -t **among the 2 highest of 41**. Per-market
  surrogates break the cross-market co-movement of the doses; the shifted family keeps it (all
  markets move by the same k), which is why both gate.
- The dry run prints the pooled lag-1 acf of D (expected near 0.95) and its rows per market.

## Gate (pass only if all hold)

1. b < 0.
2. t <= -2.
3. -t ranks among the 2 highest of 41 in the shifted family **and** among the 2 highest of 41
   in the surrogate family.

**Kill-only** (gate-null step 7): the smallest p a rank shows is 1/41 = 0.024, far above the
family bar (0.10 / 118 = 0.00085). About 21 markets over 47 years with credit cycles of 8-15
years give perhaps 60-100 market-episodes, but they share global cycles (the 2000s boom, 2008).
A fail kills the idea; a pass only says "not dead yet".

**Replication R53, fixed now, run only if the gate passes** (earlier, non-overlapping years,
other data): JST R6, annual. HH(i, s) = 100 thh / gdp; x(i, s) = HH(i, s) - HH(i, s - 3);
D(i, s) = x minus the year's cross-country mean; outcome = the JST local equity excess
(`jstgates1.excess(eq_tr, bill_rate)`) of year **s + 2** (a year of lag for annual stocks)
minus the mean over the other JST countries with a value; controls the same relative excess of
year s + 1 and of years s - 1 .. s + 1; country dummies; DK by year, 2 lags. Outcome years
1880 .. 1977 (before the gate's first outcome month 1978-04), dropping jstgates1's disrupted
years (`dropped`: war, closure, hyperinflation). 40 IAAFT surrogates per country (seed 5354).
Pass: b < 0, t <= -2, -t among the 2 highest of 41.

## Shown, not gating

- **Without 2008-2010**: rows whose twelve-month outcome window overlaps 2008-01 .. 2010-12
  (d = 2007Q1 .. 2010Q3) dropped.
- As-known rows only (d = 2016Q2 .. 2024Q3).
- Latest-vintage dose (P8 vintage as of 2025-11-30) with L = d - 2 for every d: what the
  revisions and the lag do.
- Local-currency returns (block 2, "Value-Weight Local Returns"; the US the same as USD).
- USD excess over the US one-month bill (French RF), not relative to the other markets: y =
  sum over the twelve months of ln(1 + r) - ln(1 + RF); controls the same transform.
- No controls; no country dummies.
- Halves: d = 1978Q1 .. 2000Q4 and 2001Q1 .. 2024Q3.
- Fama-MacBeth: the quarterly cross-sectional slope of 100 y on D (constant), mean and t with
  Newey-West 4 lags over quarters (overlapping outcomes).
- The null's width in both families (SD, share past 2, 5/50/95%, extremes).

gate-null-4's one-sided bias concerns a US dose's alignment with the post-2009 rally; in a
cross-sectionally demeaned panel with relative outcomes it should matter less. This lane does
**not** measure that; the record will say so.

## Power and my guess (written before any number)

A country's twelve-month return over its peers has an SD of about 15-20%. The demeaned
three-year change has an SD of perhaps 4-6 pp of GDP. Mian, Sufi and Verner's equity effect, by
memory a few % over three years per SD, would be about -1% a year per SD here, near one SE.
Booms that ended badly (Spain, Ireland, Denmark, the Netherlands before 2008; Norway, Sweden,
Finland around 1990; Japan in the late 1980s) lean toward the predicted sign; the 2008-2010 cell
checks how much the GFC carries. **Guess: b negative, t between -2.5 and +0.5, middle-to-high
ranks; pass 8%.**

## On the outcome

Pass: drop each market and each year (shown), then run R53. Fail: dead, one `screen` row in
`research/tries.md` and `robustness` rows for the shown cells; R53 is not run.
