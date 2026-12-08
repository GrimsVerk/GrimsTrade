# spread-unseen-1 card: a country's own term spread predicting its own 10-year zero's excess return, on samples this repo has not fitted (US 1952-1990, JP 1986-2024), gate W79 `term-spread-unseen`

Lane `spread-unseen-1` (WIDER), written 2026-12-03 (about 08:30 UTC), **before any number of
this lane was computed** (no dose-outcome fit, no dry run; only the maturities in the cached
curve files were listed). Follow-up of tp-country-1 (#330, open): "WIDER: a carded time-series
term-spread gate on unseen data (JP zeros, US McCulloch-Kwon 1946-1991)". Gate id **W79** (main
has 77 gates through W78; no open PR uses W79). Single-series gates: #272's regime line applies
per country. Not a panel gate (reasons below), so #284's S kill does not apply.

## Earlier work (searched in `ideas.md`, `tries.md`, `gate-null.md`, `next-steps.md`, open PRs)

- **tp-country-1** (#330, post hoc, not carded): each country's own term spread predicts its own
  bond excess return, NW t +2.4 to +5.5, in CA, CH, GB, US 1995-2024 (publisher A par, uncalibrated
  single-series cells). **Those four samples are seen**; this card uses none of their months for
  CA, CH, GB, and no US month after 1990-01 (rows) / 1991-02 (outcome).
- **W78** (tp-rt-gate-1): real-time ACM TP10 on relative returns, t -0.35, dead; its cell 6
  (+ relative term spread) -0.79 (cross-section, not time series).
- **W76 / R76** (wide-47, par-carry-1): curve carry of a 5y-10y trade, relative across
  countries, failed (S kill; R76 t +1.25). Cross-sectional, a different trade.
- **`ts-carry`** (TLT trend slots gated by 10-year minus bills, dead, -0.08 Sharpe p 0.78) and
  **`yield-curve`** (inversion as a stock signal, dead): the spread as a timing rule on a book,
  not as a fitted predictor of bond excess returns.
- Literature: Fama and Bliss (1987), Campbell and Shiller (1991), Cochrane and Piazzesi (2005).
  **The US 1952-1990 sample is the literature's own sample** (Fama-Bliss's commercial data run from
  1964, Campbell-Shiller's McCulloch data from 1952): "unseen" means unseen by this repo, not by
  the field. A US pass is a replication of a published in-sample finding on an independent zero
  fit, not new evidence. JP 1986-2024 is less studied but not untouched (JGB return
  predictability papers exist; none was read for this card).

## Hypothesis (F1, F2)

A steep curve (long yield well above the short rate) means a high expected excess return of the
long bond over rolling bills: under the expectations hypothesis the long yield would rise enough
to cancel the carry, and empirically it does not (Fama-Bliss, Campbell-Shiller). **Predicted b >
0** in each country. F1: passes (time-varying bond risk premia). F2: passes: the dose at month m
uses month-end yields of m; the outcome starts at m+2 (one-month skip, W76's GAP).

**Mechanism.** `ts-carry`'s (the term spread as the bond risk premium's proxy), as W76 and W78.
**W79 counts under `ts-carry`'s mechanism; mechanisms stay 127.**

## Why two single-series gates joined into one, not a two-country panel

- The two samples barely overlap in time (rows US 1952-01 .. 1990-01, JP 1986-07 .. 2024-08:
  43 common months of 1,020). A month-clustered DK panel would be two separate series with a
  short shared stretch; the shared-phase S null (#284) on a 43-month overlap adds little and
  its draws would be defined on two nearly disjoint calendars.
- The hypothesis is about each country's own time series; a single pooled slope would let one
  country carry the other.
- **One gate, W79, with a conjunction:** it passes only if **both** country tests pass. This
  is stricter than either alone and keeps the family count at one gate for one claim.

## Score (ideas.md convention, before any number)

| F1 | F2 | Cause | Dose | Post-sample | Power | Unseen | Not killed | Score | Prior |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|---:|---:|
| pass | pass | 1 | 1 | 0 | 1 | 0 | 0 | **3** | 10% |

Cause 1: the premium story is standard. Dose 1: the spread is a direct, unmodelled proxy.
Power 1: 457 US and 458 JP rows, but 12-month overlapping outcomes on a persistent dose.
Unseen 0: the US sample is the literature's; tp-country-1 saw the effect on four other samples.
Prior 10% for the conjunction: the in-sample effect is likely there, but a persistent level dose
often fails the shifted calendars (they are a smooth wave in k, common-dose-size-1) and IAAFT
surrogates keep the dose's persistence. **Low prior on a tradable edge** in any case: the
spread-timed TLT book (`ts-carry`) is dead, and a pass would license only a hold-out read.

## Data (cached, keyless, no download)

- **US**: McCulloch-Kwon zeros (`zcwiden1.us_mk_raw()`: file 1 before 1985-08, file 2 from
  1985-08, the zc-widen-1 splice), continuous, month-end; 10y and 10y - 1/12 read with
  `zccurve1.on_grid`'s interpolation, 1y and 1/12 as printed (both are printed maturities).
- **JP**: MoF par yields bootstrapped to zeros (`zcwiden1.jp_zero()`), continuous, month-end;
  10y from 1986-07, 1y from 1974-09.
- **Dose** S(m) = y10(m) - y1(m), pp, zero yields at month-end m, own country.
- **Monthly excess** e(t) = `zccurve1.zero_return(y10(t-1), y(10 - 1/12)(t), 10)` minus cash:
  **US** the 1-month zero, exp(y_{1/12}(t-1) / 1200) - 1; **JP** the 1-year zero,
  exp(y1(t-1) / 1200) - 1 (MoF quotes nothing under 1 year; the 1-year cash leg carries its own
  small term premium, a caveat; shown cell 8 puts the US on the same cash).
- **Outcome** y(m) = 100 x sum of e over **m+2 .. m+13** (percent over twelve months).
- Train only: no curve after 2025-09.

## Gate W79

- **Rows**: US m = 1952-01 .. 1990-01 (outcome ends by 1991-02, the end of McCulloch-Kwon; 1952
  starts after the 1951 Treasury-Fed Accord). JP m = 1986-07 .. 2024-08 (outcome ends by
  2025-09). Rows need S(m) and all twelve outcome months.
- **Statistic** per country: OLS y ~ 1 + S(m); Newey-West t (Bartlett, 18 lags, W76's LAGS).
  Ranks on t (most positive = 1).
- **Placebos** per country:
  - **Shifted** (gating): S(m - k), k = 25, 27, ..., 103 (40, W76's offsets), same outcome,
    rows where S(m - k) exists. **Clean**: S is a point value, and the real outcome of S(m - k)
    ends at m - k + 13 <= m - 12, before the gate outcome begins at m + 2 (checked in code).
    For US the dose exists from 1946-12, so shifted fits drop up to 42 early rows; for JP from
    1986-07, so they drop up to 103.
  - **IAAFT** (`gatenull6.iaaft_batch`, 40 surrogates of S on the gate rows, seed **7979** US,
    **7980** JP): gating if S's lag-1 acf on the gate rows is >= 0.8 (expected: the spread is
    persistent).
- **Per-country pass**: b > 0; NW t >= 2; rank <= 2 of 41 shifted; rank <= 2 of 41 IAAFT (when
  gating). **W79 passes only if US and JP both pass.** Kill-only (smallest rank p 1/41 = 0.024,
  far above the family bar 0.10 / 127 = 0.00079).
- **#272 regime line** (`gatenull6.regime_flag` / `dry_run_line`, cut 2009-01-01) per country:
  US is n/a by construction (no row after 2008); JP is computed. Descriptive only.
- **No replication sample** beyond the conjunction itself (the two countries replicate each
  other). A pass licenses a hold-out read on JP months after 2025-09 only.

## Shown, not gating (descriptive; no cell can change the verdict)

1. Outcome m+1 .. m+12 (month-end curves make m+1 clean too).
2. Dose y5 - y1.
3. Halves: US rows 1952-01 .. 1970-12 / 1971-01 .. 1990-01; JP 1986-07 .. 2004-12 / 2005-01 ..
   2024-08.
4. + c12 (own past excess, 100 x sum of e over m-11 .. m) as a control.
5. One-month outcome (m+2 only, NW 3 lags).
6. JP without rows 1986-07 .. 1990-12 (the bubble years; the 10y zero's first months).
7. Two-country stack: pooled y on S with a country dummy, NW 18 by month on the stacked rows
   (Driscoll-Kraay-like: the per-month sums of scores), uncalibrated.
8. US with JP's cash convention (excess over the 1-year zero).
9. Per country: share of the 40 shifted t past +2, median and SD; within-country rho_k of S(m)
   with S(m - k) on the gate rows at k = 25, 49, 73, 97.

## Dry run (before the real run)

Prints: rows and spans per country; mean and SD of S and y; acf1 of S on the gate rows (IAAFT
gating or not); clean-shift check for every k; IAAFT rounds used; the #272 regime lines; the
fraction of each shifted fit's rows kept. No dose-outcome slope, t or rank is printed.

## Guess (before any number)

US t between +1.5 and +4.0; JP t between 0 and +3.0; IAAFT gating in both; the shifted family
leans positive (median > +1) in both, because S(m - k) for k near 25 still carries S(m); W79
pass 10%. Most likely failure: a shifted or IAAFT rank above 2 in at least one country.

## Count rule

W79 counts under `ts-carry`'s mechanism, whatever the verdict: 127 mechanisms (unchanged),
78 gates (main's 77 plus W79). One `tries.md` row per run (dry and real).
