# aqr-century-bar-1: do AQR's century style premia clear the bar against trend after publication? (card)

Lane `aqr-century-bar-1`, written 2026-12-08 about 01:20 UTC **before any return statistic of
any AQR series was computed** (no mean, SD, Sharpe, correlation or drawdown). Branch
`aqr-century-bar-1` from `origin/main` (97935fd1, after #401). Research only: files already in
the data cache, read-only; no network, no Yahoo, no FRED.

What was seen before this card: `register/BAR.md` (rows through 2026-12-08 00:30),
`protocol.md`, `data-value-1.md` (power method; plausible top 0.5 x published),
`data-wide-3.md` (#401), the `bsv-bar-1` card and module on its branch (#416, the template for
the statistic and the cost model; its record's headline was read: no BSV premium beats trend on
its own instruments, "trend plus all styles" z +3.80 near), `xs-century-1.md` (#170; its stock
costs), OSAP's `SignalDoc.csv` publication years for BM, Mom12m and BetaFP (metadata). Of the two
AQR workbooks: sheet names, notes text, header labels, and per column the first and last month
with a number and the count of months (below). No value was printed or read by an agent.

## Data and licence

- **AQR, "Century of Factor Premia", monthly** (data-wide-3 pin `DW3_AQR_PIN`,
  `Century-of-Factor-Premia-Monthly.xlsx`, sheet `Century of Factor Premia`): "monthly
  self-financing excess returns of long/short" factors, "an updated and extended version of the
  portfolios used in Ilmanen, Israel, Lee, Moskowitz and Thapar (2021), How Do Factor Premia
  Vary Over Time? A Century of Evidence" (Journal of Investment Management 19(4)); gross of
  costs; "AQR reconstructs the full history each time the portfolios are updated". 44 columns,
  1926-07..2026-02: value, momentum, (carry,) defensive and multi-style in US stock selection
  (1926/1927/1930-), international stock selection (1984-1987-), equity indices, fixed income
  (1926-), currencies (1974-), commodities (1926-), and aggregates (all stock selection, all
  macro, all asset classes); 4 market columns.
- **AQR, "Time Series Momentum: Factors, Monthly"** (survey-5's cache,
  `downloads/survey-5/aqr/tsmom.xlsx`, sheet `TSMOM Factors`): the 12-month, 1-month-holding
  TSMOM factor of Moskowitz, Ooi and Pedersen (2012, JFE 104(2)), updated by AQR: `TSMOM` (all
  assets) and `TSMOM^CM`, `^EQ`, `^FI`, `^FX`, 1985-01..2026-05.
- Licence (AQR terms, data-wide-3's review): download and local use for our own research only;
  no redistribution. Code reads the files; records show statistics only; raw rows are never
  printed, logged or committed. Cite AQR and the papers above.

## Question

On the years **after each style was published** (and, separately, on 2017-2025, the years BSV
do not cover), does any AQR century style premium, per asset class or aggregated, or a
combination of them fixed now, beat **AQR's own time-series momentum on the same asset class**
by enough to clear the project's bar for a new pick, net of costs per asset class?

## Window (all tests)

Every series is cut at **2025-10** (the last full month before the protocol's held-out year
starts 2025-11-11; nothing after 2025-10 enters any statistic). The yardstick starts 1985-01,
so no comparison starts before 1985-01.

## Candidates (all, by a rule fixed now: every non-market column of the Century sheet)

40 single series, in five families (the market columns are not styles and are not scored):

| Family | Series (n) |
|---|---|
| Value | US stocks, Intl stocks, Equity indices, Fixed income, Currencies, Commodities, All stock selection, All macro, All asset classes (9) |
| Momentum | the same nine (9) |
| Carry | Equity indices, Fixed income, Currencies, Commodities, All macro, All asset classes (6) |
| Defensive | US stocks, Intl stocks, Equity indices, Fixed income, All stock selection, All macro, All asset classes (7) |
| Multi-style | the nine of Value (9) |

Plus **3 combinations**, built here (inverse-volatility weights = 1 / SD of a series' last 36
monthly returns ending t-1, at least 24, normalised to sum to 1; correlations ignored; no
optimisation):

- `C1 styles-iv`: the 20 class-level single-style series (US and Intl stocks V/M/D; equity
  indices, fixed income V/M/C/D; currencies, commodities V/M/C). A series **enters in its first
  post-publication month** (table below) and needs 24 months of history before t (pre-entry
  months count as history for the SD only). C1 exists in a month with at least 4 entered series.
  Against `TSMOM` (all).
- `C2 aggregates-iv`: the 4 "All asset classes" single styles (Value, Momentum, Carry,
  Defensive), entering post-publication as above; exists with at least 2 entered. Against
  `TSMOM`.
- `C3 trend-plus-styles`: half the risk in `TSMOM`, half in C1: weights 1 / SD of each
  sleeve's last 36 months (at least 24 months of C1 needed), normalised. Against `TSMOM`: does
  adding the post-publication style book to trend beat trend alone?

43 candidates. Comparators (kind `baseline`): the 5 TSMOM series.

## Yardstick (the comparator per candidate, fixed now)

AQR's TSMOM of the same asset class: equity indices, US, Intl and All stock selection against
`TSMOM^EQ` (no TSMOM exists on single stocks; equity-index trend is the closest equity trend
book); fixed income `^FI`; currencies `^FX`; commodities `^CM`; All macro, All asset classes and
C1-C3 against `TSMOM` (all). This is the `tsmom12` analogue on AQR's instruments (long-short,
12 months, vol-scaled per instrument, monthly), not the repo's long-or-cash `tsmom12` on six ETFs
(Limits). The repo's `tsmom12` is not used.

## Publication dates (fixed now; the post-publication window starts January of the next year)

Rule: the first journal publication documenting the style in that asset class (as listed; for
multi-style series and aggregates, the **latest** of their components' years: a combination was
not known to work before all its parts were). Clipped to 1985-01 by the yardstick.

| Style | US stocks | Intl stocks | Equity indices | Fixed income | Currencies | Commodities |
|---|---|---|---|---|---|---|
| Value | Stattman 1980 | Capaul, Rowley and Sharpe 1993 | Asness, Liew and Stevens 1997 | Asness, Moskowitz and Pedersen 2013 | AMP 2013 | AMP 2013 |
| Momentum | Jegadeesh and Titman 1993 | Rouwenhorst 1998 | Asness, Liew and Stevens 1997 | AMP 2013 | Okunev and White 2003 | Erb and Harvey 2006 |
| Carry | - | - | Koijen, Moskowitz, Pedersen and Vrugt 2018 | KMPV 2018 | Fama 1984 | Erb and Harvey 2006 |
| Defensive | Black, Jensen and Scholes 1972 | Frazzini and Pedersen 2014 | FP 2014 | FP 2014 | - | - |

Resulting first post-publication months (after the 1985-01 clip): US value 1985-01, US
momentum 1994-01, US defensive 1985-01, Intl value 1994-01, Intl momentum 1999-01, Intl defensive
2015-01; equity indices V/M 1998-01, C 2019-01, D 2015-01; fixed income V/M 2014-01, C 2019-01,
D 2015-01; currencies V 2014-01, M 2004-01, C 1985-01; commodities V 2014-01, M/C 2007-01.
Multi-style: US 1994-01, Intl 2015-01, equity indices 2019-01, fixed income 2019-01, currencies
2014-01, commodities 2014-01. Aggregates: All stock selection V 1994-01, M 1999-01, D 2015-01,
multi 2015-01; All macro V 2014-01, M 2014-01, C 2019-01, D 2015-01, multi 2019-01; All asset
classes the same as All macro except multi 2019-01 (V 2014-01, M 2014-01, C 2019-01, D 2015-01).
Dates come from the literature as known to this lane (OSAP's SignalDoc confirms 1980, 1993 and
2014 for BM, Mom12m and BetaFP); not re-checked online (no network).

## Costs (fixed now; the premia are gross)

AQR publish no turnover, so costs are a constant Sharpe drag per series, subtracted as a monthly
return drag = drag x SD(series, its full span to 2025-10) / sqrt(12) (a scale only).

- **Macro classes** (bsv-bar-1's model and table, its 1981-2016 row, since every window here
  starts 1985 or later): drag = T x c / s, one-way cost c per unit notional, one-way turnover T a
  year, annual volatility s of a gross-1 book.

  | Class | c | s |
  |---|---:|---:|
  | Equity indices | 5 bps | 10% |
  | Fixed income | 3 bps | 4% |
  | Commodities | 10 bps | 12% |
  | Currencies | 3 bps | 6% |

  T: trend (TSMOM) 3, momentum 4, value 1, carry 2, defensive 2 (bsv-bar-1: priors, not
  measurements; its BAB T for defensive). Sources as in bsv-bar-1: modern futures and forward
  costs of 2-3 bps one-way for bonds and FX (pooled-2, xs-century-1), equity-index and commodity
  futures dearer (stated).
- **Stock selection** (US and Intl), Sharpe drags stated directly: value **0.05**, momentum
  **0.50**, defensive **0.20**. Value and momentum follow xs-century-1's card (Novy-Marx and
  Velikov 2016: HML 0.05% a month, UMD 0.65% a month, divided by those factors' approximate
  annual volatility of 11% and 16%); defensive is this card's prior (monthly rebalanced
  low-beta book, turnover between value's and momentum's). International costs are probably
  higher; the same drags are used (Limits).
- **Composites** (multi-style, aggregates, `TSMOM` all): return drag = mean of the class
  components' return drags x SD(composite) / SD(equal-weight mean of the components), on their
  common months (bsv-bar-1's MA rule). Components: a class multi-style = that class's single
  styles; All stock selection X = US and Intl X; All macro X = the four macro classes' X where it
  exists; All asset classes X = US, Intl and the four macro classes' X where it exists; the
  multi-style aggregates = every class-level single style in their scope; `TSMOM` = `^CM`,
  `^EQ`, `^FI`, `^FX`.
- **Combinations**: return drag = the same weights applied to the components' return drags.
- **Primary: 1x.** Robustness: gross (0x) and 2x.

## Statistic and bar (the bar's difference form, `register/BAR.md`)

Monthly returns; annual Sharpe = mean / SD x sqrt(12) (self-financing, so excess returns). On
the months both series have a return inside the window:

- **d = SR(candidate, net) - SR(comparator, net)**.
- **SE(d)**: the larger of (i) a paired stationary bootstrap (Politis-Romano, mean block 12
  months, 2,000 draws, seed 20261208) and (ii) the Jobson-Korkie / Memmel formula. **z = d / SE.**
- **Pick bar: z >= 4.72** (BAR.md: N 1,189, N_eff 539, DSR 0.95), not lowered for the data or
  comparator. The ONC end (z 3.27) is shown beside it.
- **Mechanism (family) bar: z >= 3.18** (one-sided p < 0.10 / 137; main's `gate-null.md`:
  137 mechanisms, 29 tested by a strategy, 103 gates), reported, informational.
- Reported, not deciding: the alpha form (OLS candidate on comparator, IR and Newey-West t,
  `xs_century.alpha`); the correlation; each side's Sharpe; gross and 2x z.

### Windows

- **P, post-publication (decides)**: from the series' first post-publication month (table) to
  2025-10; combinations from their first month.
- **R1, post-2016 (reported; the years BSV do not cover)**: 2017-01..2025-10 for every series.
- **R2, post-paper (reported)**: 2019-01..2025-10, after Ilmanen et al. first circulated
  (2019); for combinations and aggregates this is almost all of P.
- **R3, full overlap (reported, in-sample, flagged)**: 1985-01..2025-10.

## Verdict rules (fixed now)

- **Pass** (a candidate): z >= 4.72 at 1x on P **and** d > 0 on R1. Even then not a pick: these
  are long-short paper portfolios (owner decision B7: no shorts in the paper book); it would be
  a case for the lead and a test on tradable series.
- **Near**: 3.18 <= z < 4.72 on P at 1x.
- **Fail**: z < 3.18.
- **Cleaner negative** (on fail): the one-sided 95% upper bound d + 1.645 SE on P is below
  +0.31 (the bar's close-rule edge over `tsmom12`); **strong cleaner negative**: below 0.
  Otherwise **undecided** (the window is too short to say).
- Gross, 2x, R1-R3 describe; they never turn a fail into a pass or back, except R1's sign in a
  pass.

## Power (planning only; 0.5 x published, data-value-1)

SE of a Sharpe difference over Y years is about sqrt(2 (1 - rho) / Y). The post-publication
windows are short: 7 years (carry, multi-style aggregates, 2019-) to 41 years (US value,
defensive, FX carry, 1985-). At rho 0 the pick bar needs d of about 4.72 x 0.53 = 2.5 over 7
years, 1.6 over 11 years (2015-), 1.1 over 32 years (1994-), 1.0 over 41 years. Published
single-style Sharpe ratios are of order 0.2-0.8 gross (Ilmanen et al. 2021; AMP 2013), and the
yardstick's own Sharpe is of order 0.5-1 (MOP 2012); at 0.5 x published a single style is
expected to trail trend. **Expected chance of any single-series pass: about 0.** The
combinations are the only candidates with a structural reason for d > 0 (diversification:
bsv-bar-1's trend-plus-styles reached z 3.80 over 217 years); over C3's roughly 30 years the
same per-year gain gives z about 3.80 x sqrt(30 / 217) = 1.4: **no pass expected; near
unlikely**. Most short-window series will be **undecided** (upper bound above +0.31 by width
alone: d + 1.645 x 0.53 > 0.31 unless d < -0.56 over 7 years). The test buys: (a) a
post-publication, post-2016 look at AQR's own published premia with no construction choices of
ours; (b) cleaner negatives where the windows are long (US value and defensive, FX carry, US and
Intl momentum, equity-index V/M, the combinations).

## Tries and counting (proposal; the lead decides)

- One `search` row per family (Value 9, Momentum 9, Carry 6, Defensive 7, Multi-style 9) giving
  N, counts at z 1.645 / 3.18 / 4.72 (1x, gross, 2x), the best z, the cleaner-negative counts
  and R1 signs; "counts as N tries" (as osap-bar-1 logged its search). 40 tries.
- 3 `variant` rows (C1-C3, 1x, window P, with Sharpe) and their gross and 2x `robustness` rows;
  5 `baseline` rows (TSMOM series, 1x, 1985-01..2025-10).
- N for the lane: 43. Mechanisms: value, momentum, carry and defensive (low beta) are already
  counted mechanisms or are claimed by bsv-bar-1 (BAB +1 proposed there); **no new mechanism**
  here; no gate.

## Limits known now

- **AQR constructs and revises these series**: AQR "reconstructs the full history" at each
  update; the cached file is one vintage (2026-12-08). Post-publication months were computed
  later with today's methods and data, not as published at the time.
- **Backfill**: the Century series before the paper's own sample are partly reconstructed from
  historical sources (paper); post-1985 data are mostly modern.
- **Survivorship**: the instruments are those with data today (futures, countries, currencies
  that survived); failed markets are absent.
- Comparator: AQR's long-short TSMOM (vol-scaled per instrument, 12 months including the last),
  not the repo's long-or-cash `tsmom12`; stock-selection premia have no same-instrument trend.
- Costs are priors (no turnover published); stock momentum's drag dominates its verdict.
- Publication dates rest on this lane's reading of the literature, offline.
- AQR's other cached sets (Value and Momentum Everywhere, HML Devil, BAB daily, momentum
  indices) overlap the Century series (same authors and constructions) and are not scored here.
