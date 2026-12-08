# tp-rt-gate-1 card: the real-time ACM term premium as a predictor of relative bond excess returns, gate W78 `tp-realtime-return`

Lane `tp-rt-gate-1` (WIDER), written 2026-12-03 (about 08:10 UTC), **before any number of this
lane was computed** (no dose-outcome fit, no dry run). Follow-up of affine-tp-1 (#309) and
tp-realtime-1 (#315): "the real-time model term premium as a predictor of the four countries'
relative bond excess returns, W66's return design, S null". Gate id **W78** (main has 75 gates
through R76; W77 is wide-48's, PR #324, open; no other open PR uses W78). #284's panel convention
applies (S-null kill, `panelnull.diagnostic_block`). tp-realtime-1's R4 (open decision 9, not
adopted) is followed as this card's own choice: the real-time series gates, the full-span one is
shown beside.

## Earlier work (searched in `ideas.md`, `tries.md`, `gate-null.md`, `next-steps.md`, open PRs)

- **W74** (affine-tp-1): inflation uncertainty against the ACM TP10 **level** on CA/CH/GB/US,
  t +0.54, dead. The TP was the outcome there, never a predictor. Its cell 7 (real-time TP as
  outcome) had t -2.53.
- **tp-realtime-1**: real-time (expanding, >= 120 months) TP10 is a different series from the
  full-span one in all four countries (whole-span level corr 0.15-0.61), the gap is VAR drift; the
  earliest real-time months are the worst (CA 1995-12 and 1996-03, GB 1998-06 and 1998-09 have
  abs TP > 5 pp).
- **W76** (wide-47, `curve-carry`): the 5y-10y curve trade's own carry on the same four zero
  curves predicting its relative return, t +2.67, fails on the S kill alone (95% |t| 2.99);
  **R76** (par four) t +1.25. Carry is the nearest relative of this dose: a term spread is a TP
  plus expected short-rate changes, so the two are correlated (shown below).
- **W66** (wide-39): the design copied here (relative 10-year excess over bills, months
  m+3..m+14, c12 + c36, country dummies, DK 18), with another dose on seven other countries.
- `ts-carry` (time-series term spread on TLT, dead). Nobody here has used a **model term premium
  as a predictor** of returns.

## Hypothesis (F1, F2)

A term premium is by definition the expected excess return of the long bond over rolling bills.
If the ACM model's estimate carries information, the country with the higher term premium
(relative to the others, against its own average) should earn a higher relative 10-year excess
return over the next year. **Predicted b > 0.** F1: passes (a risk premium, time-varying bond
risk premia; Adrian, Crump and Moench 2013 report in-sample US return predictability of their
factors). F2: passes: the dose at month m uses only zero curves up to month-end m (parameters
re-estimated on months up to m), and the outcome starts two months later.

**Mechanism (the card's call).** The claim is "a time-varying bond risk premium, measured from
the yield curve, predicts bond excess returns": the claim behind `ts-carry` (the term spread as
the premium's proxy) and W76 (curve carry, counted under `ts-carry`'s mechanism). It is **not**
W74's mechanism: W74 counted under W24's (the inflation-uncertainty premium), and no inflation
measure enters here. **W78 counts under `ts-carry`'s mechanism; mechanisms stay 127.**

## Score (ideas.md convention, before any number)

| F1 | F2 | Cause | Dose | Post-sample | Power | Unseen | Not killed | Score | Prior |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|---:|---:|
| pass | pass | 1 | 1 | 0 | 0 | 1 | 0 | **3** | 3% |

Cause 1: the TP is the expected excess return by construction. Dose 1: a model estimate, noisy in
real time (tp-realtime-1). Power 0: four countries, about 30 years of overlapping 12-month
outcomes. Unseen 1: no return was ever fitted on a model TP here (W76's carry was).

## Data (cached, keyless, no download)

- **Dose**: per country (CA, CH, GB, US), `affinetp1.realtime_tp10` on the country's longest run
  of months (`affinetp1.country_data`, `longest_run`; months 1985-01 .. 2025-09, CH to 2025-07):
  at month m the ACM model (K = 5, the frozen #309 model) is fitted on the run's months up to m
  (at least 120), and TP10(m) is read from that fit. First values: the run's 120th month.
  **D(i, m) = RT TP10(i, m) minus the mean of RT TP10(j, m) over the panel countries defined at m,
  only at months where at least three of the four are defined** (pp; a level dose: country
  dummies absorb each country's mean).
- **Outcome**: W66's, `inflmemxc1.load()` (publisher A 10-year yields via P8 vintage rebuilt as a par bond,
  monthly excess over the 3-month rate; BIS CPI is loaded but not used), on CA, CH, GB, US.
  r(i, t) = `inflmemxc1.relative(ex, PANEL)` (own minus the mean of the others, at least two).
  y(i, m) = sum of r over **m+3 .. m+14** (W66's GAP 3: publisher A yields are monthly averages, so the
  month m+1 return starts inside month m; m+2 is the first clean month, m+3 is W66's).
- Controls c12 = sum of r over m-10 .. m+1, c36 over m-34 .. m+1 (W66's gate spec).
- Train only: no curve or return after 2025-09.

## Gate W78

- **Rows**: m = 1991-01 .. 2024-07 (W66's span) with D(i, m), y, c12, c36 defined
  (`inflmemxc1.rows_for`); in practice from the month three real-time series exist (about
  1995-12).
- **Statistic**: pooled OLS y ~ D(i, m) + c12 + c36 + country dummies; Driscoll-Kraay t by month,
  18 lags (`inflmemxc1.fit`, W66's FitSpec). Ranks on t (most positive = 1).
- **Placebos**:
  - **Shifted** (gating): D(i, m - k), k = 25, 27, ..., 103 (40; W66's `inflmemxc1.SHIFTS`).
    The real outcome of D(m - k) ends at m - k + 14 <= m - 11, before the gate outcome begins.
    Each shifted fit uses the rows where D(m - k) exists (fewer early rows, as in W66 and W74).
  - **IAAFT** (`hhcredit1.surrogates`, 40 per country, seed **7878**): gating if the pooled
    within-country lag-1 acf of D on the gate rows is >= 0.8 (`inflmemxc1.pooled_acf`).
  - **Shared-phase S null** (`wide39.to_grid` / `wide39.shared_phase`, W66's implementation,
    1,000 draws, seed **7879**): percentile of the true t, P(|t| >= 2), 95% |t|. **#284 kill**:
    the true t must exceed the S null's 95% |t| on the predicted (positive) side.
- **Pass only if all hold**: b > 0; DK t >= 2; rank <= 2 of 41 shifted; rank <= 2 of 41 IAAFT
  (when gating); t > S-null 95% |t|. **Kill-only** (smallest rank p 1/41 = 0.024, above the family
  bar 0.10 / 127 = 0.00079).
- **No replication sample**: the real-time dose needs 120 months of curves, so it starts in the
  mid-1990s; there are no earlier rows and no other countries with zero curves in the cache. A pass
  stays unreplicated and licenses only a hold-out read on months after 2025-09 (W73's form).

## Shown, not gating (descriptive; no cell can change the verdict)

1. **Full-span TP10** dose (the #309 fit on the whole run), same design and rows where defined,
   with its own S-null percentile and 95% |t| (seed 7880). Beside, not gating (look-ahead in its
   level: tp-realtime-1).
2. No controls.
3. Outcome m+2 .. m+13 (first clean month).
4. Horizon 6 months (m+3 .. m+8, DK 9).
5. **Zero-curve outcome**: the relative 10-year zero's monthly excess over the model's one-month
   rate (`affinetp1.excess_returns`, n = 120, from the same curves as the dose), m+3 .. m+14, with
   c12 / c36 on that outcome.
6. + relative term spread (publisher A 10y - 3m at m+1, demeaned across the four) as a control: does the
   TP add anything beyond the spread? Shown also: pooled correlation of D with that spread on the
   gate rows.
7. Months with abs RT TP10 > 5 pp dropped from the dose (tp-realtime-1's trim).
8. Rows 1991-01 .. 2007-12 and 2008-01 .. 2024-07; without rows 2020-01 .. 2023-12.
9. Leave one country out (four cells).
10. Fama-MacBeth (monthly cross-sectional slopes, all four countries a month, NW 12).
11. Per country: local excess on own RT TP10 (not demeaned), c12 + c36 on local excess, constant,
    NW 18 (uncalibrated).
12. `panelnull.diagnostic_block` (drop Japan 1990-98 removes no row here: no JP; the warning line
    is expected) and the rho_k table.

## Dry run (before the real run)

Counts only: per country first and last RT month, months with abs RT TP > 5 pp, gate rows per
country and span, pooled acf of D (IAAFT gating or not), SD of D, shifted (row, k) pairs with no
dose, correlation of RT and FS doses on the gate rows. Anything that breaks the design (fewer than
600 gate rows, a country with no rows) is written up and the gate is not run.

## My guess (before any number)

The real-time TP is noisy and its early months are poor; the four countries' relative returns
moved mostly with policy surprises (W66, W76). **Guess: t between -1.5 and +2.0; IAAFT gating
(acf of a TP level near 0.95); S-null 95% |t| 2.4-3.2; pass 3%.** The full-span cell more
positive than the real-time one (60%: its level knows the later sample).

## Count

W78 counts as one more gate under `ts-carry`'s mechanism: 127 mechanisms (unchanged); gates on
`main` plus one (76 if W77 has not merged by then, 77 if it has).
