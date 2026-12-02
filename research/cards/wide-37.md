# wide-37 card: W64 `country-reversal`, long-horizon relative reversal of country equity markets, out of sample on JST 1880-1977

Lane `wide-37` (WIDER), written 2026-12-02 (UTC) **before any return of the tested sample was
read in this lane** (card pushed first; the commit time is in git). From panel-cycle-1's
"Follow-up" (#277): the classic country reversal (Richards 1997; Balvers, Wu and Gilliland 2000;
Poterba and Summers 1988, all `[memory]`): markets whose relative return over the past 3-5
years was worst do better over the next year than the best ones.

Gate id **W64**. `main`'s `gate-null.md` ends at W62. The run lead warned that a parallel lane
(`infl-memory-xc-1`, not on origin at 2026-12-02 ~18:50 UTC) may take W63; to avoid a clash this
card takes **W64** and leaves W63 to that lane. If W63 ends up unused, the merging lead may
renumber; the card keeps this id.

## What was seen before this card (disclosed)

- **The modern panel is seen and is NOT the test.** panel-cycle-1 (#277) regressed the
  21-market French relative return (d 1984Q4-2024Q3) on its own past blocks: years 3-5 back
  (its L4) b -0.115, t -4.48 against a year-permutation null centre of b -0.047 (b at the 7th
  percentile, t at the 1st); years 5-7 and 7-10 not beyond the null. Post hoc and from an
  oversized statistic. That is why the test here is a different sample.
- **JST R6** (`JSTdatasetR6.xlsx`, cached by data-long-4; CC BY-NC-SA 4.0; Jorda, Schularick
  and Taylor 2017; Jorda, Knoll, Kuvshinov, Schularick and Taylor 2019). JST equity and bill
  returns were read before by insure-1870-1, jst-autocorr-1/2, jst-gates-1, w41-neg-1 (W41n,
  next-year relative return on a cabinet dummy), hh-credit-1's R53 and house-price-1 (relative
  returns as the outcome, with the 1-year and 3-year past relative returns as **controls**
  whose coefficients were never printed; checked in `results/hh-credit-r53.md`).
  **jst-autocorr-2 printed one relevant number:** the lag-1 autocorrelation of each country's
  return minus the cross-country mean is +0.066 (1872-1965), i.e. a small *continuation* at
  one year (part of it stale or smoothed early indices). No run printed a multi-year relative
  reversal statistic on JST.
- For this card: **presence counts only** (no value) of `eq_tr` and `bill_rate` after
  jst-gates-1's drop list, 1880-1977: 9-13 markets in 1880-1899, 16 in 1900-1913, 0 in
  1914-1918 and 1939-1945 (the drop list removes the world wars for all), 12-16 in 1919-1938,
  10-16 in 1946-1977. 16 markets: AUS, BEL, CHE, DEU, DNK, ESP, FIN, FRA, GBR, ITA, JPN, NLD, NOR,
  PRT, SWE, USA. `xrusd` runs 1870-2020 for all of them.

## Prior work, and how this differs

Searched `ideas.md`, `tries.md`, `SUMMARY.md`, `gate-null.md`, `next-steps.md` on 2026-12-02 for
reversal, value, CAPE, momentum, cross-country, relative return:

| Record | What it measured | Status | Difference |
|---|---|---|---|
| `cape-tilt`, `ecy-tilt`, `ecy-trend`, `cape-infl-trend` (invest-1, ecy-parts-1) | US valuation (CAPE / excess CAPE yield) timing of one market's weight | dead / parked | time series of one market, a valuation ratio; this is a **cross-section** of markets on **past returns**, market-neutral |
| `xs-century-1` (power-map-1 C2), `fx-value-real-1` | long-short style premia: US stock HML/UMD, value/momentum/carry in 10 bond and 9 currency markets; FX value from 5-year real-rate changes (AMP 2013) | dead (informational) | no **country equity** sleeve; FX value is a 5-year reversal of currencies, not of equity markets |
| `ls-trend`, `ls-rev_1` (short-1), `xmom` (invest-1), `ensemble-tsmom` / `pooled-1` | cross-sectional 12-1 momentum and daily reversal in coins; dual momentum; time-series trend on 41 stock markets | dead | 12-month continuation or daily reversal; this is a **3-5-year** reversal across equity markets |
| `ts-value` (ideas.md) | dividend-yield timing | new, never tested | time series, not cross-section |
| W41n, W50, W53-W57, W59 (panel gates) | relative country returns on **external** doses (cabinets, patents, credit, house prices, current account, income) | dead | the outcome's **own past** is the dose here; those gates controlled for 1-3 years of it |
| panel-cycle-1 (#277) | own-lag profile of the modern 21-market panel, a methods study | descriptive | seen and in-sample; this lane tests one pre-set rule out of sample, earlier years, different data |

So no gate or strategy has tested country-equity long-horizon reversal. New mechanism (counts:
126 mechanisms if it is the 126th).

## Score (ideas.md convention: wide-10 columns, wide-11 F-filters; before any number)

| F1 | F2 | Cause | Dose | Post-sample | Power | Unseen | Not killed | Score | Prior |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|---:|---:|
| pass (b) | **fails** (the dose is the markets' own past prices) | 0 | 2 | 0 | 1 | 1 | 1 | **5** | 15% |

- **F1** pass (b): read as a time-varying premium (a market that fell has a higher expected
  return) or as slow correction of overreaction; either is earned over the holding year, not
  front-run by an announcement.
- **F2 fails outright**: the dose is a transform of the assets' own prices. By the wide-11
  filter a WIDER contest would not pick it. It is tested because the run lead assigned it as
  an out-of-sample check of a published anomaly that the seen modern panel hinted at. The usual
  guard for F2 (earlier-dose placebos) makes no sense when the dose *is* the outcome's past, so
  the deciding null is a calendar-year permutation, which keeps each year's cross-section and
  the small-sample (Stambaugh / Nickell) bias of market dummies and removes only the
  dependence across years.
- **Cause 0**: no law or contract forces the flow (behaviour or a risk premium).
  **Dose 2**: continuous, known at the decision. **Post-sample 0**: the test years are
  *before* the source papers' samples (Richards 1970-1995, Balvers et al. 1969-1996), not after;
  Poterba and Summers used some of the same early US and post-war years. **Power 1**: about
  1,000 non-overlapping market-year outcomes (cross-sectionally correlated). **Unseen 1**: no
  run here computed a multi-year relative reversal on JST. **Not killed 1**: see the table.
- **Prior 15%** for passing all three conditions below: the effect is published and
  reported in long samples, but early JST indices carry positive lag-1 autocorrelation
  (jst-autocorr-1/2), the drop list removes the war-rebound years where reversal would be
  largest, and the permutation null takes out the bias that inflates naive t's.

## Hypothesis and sign (fixed before any number)

Markets with a low relative return over the past four years earn a higher relative return in
the next year. **Predicted sign: b < 0** in (a); **book mean > 0** in (b).

## Data and definitions (frozen)

- JST R6, cached, no new download, no new host: `eq_tr`, `bill_rate`, `cpi` (for the
  hyperinflation drop), `xrusd` (USD cell only).
- **Excess return** e(i, y) = ln(1 + eq_tr) - ln(1 + bill_rate), local currency (approximately a
  currency-hedged return). Country-years in `jstgates1.dropped` (world wars, closures,
  hyperinflation, interpolated years) are removed, as in jst-gates-1 and R53.
- **Years used: returns of 1880-1977 only.** Nothing after 1977 is read (the modern panel
  starts 1978).
- **Relative return** r(i, y) = e(i, y) minus the equal-weight mean of e over the markets with a
  value in year y; defined only if at least 6 markets have a value in y.
- **Dose (as known)** for outcome year s: D(i, s) = r(i, s-4) + r(i, s-3) + r(i, s-2) +
  r(i, s-1), the four-year relative log return up to the end of year s-1 (year-end index
  levels, known on the last trading day of s-1). Defined only if all four r exist; any
  dropped or missing year in the window leaves D missing (so outcome years 1919-1922 and
  1946-1949 have no dose).
- **Rows:** outcome years s = 1884 .. 1977 with e(i, s) and D(i, s) both defined; a year enters
  only if at least 6 markets have a row. Expected: about 1884-1913, 1923-1938, 1950-1977.

## Test (a): panel predictive regression

- OLS of e(i, s) on D(i, s), year dummies (one per outcome year) and market dummies (one
  dropped). With year dummies, this is the relative return on the relative dose.
- t of b: Driscoll-Kraay by outcome year, 2 lags (`gatepower.dk_fit`).
- **Null (deciding): calendar-year permutation.** 1,000 draws (seed 3764). Each draw permutes
  the 98 calendar years 1880-1977 of the whole excess-return matrix (every market's e of old
  year perm(Y) goes to new year Y, missing values move with their year); then r, D, rows and the
  same regression are rebuilt. This keeps every year's cross-section and each market's mean
  and variance, so the market-dummy bias (about -k/T per k-year block) and DK over-rejection
  are in the null; it removes all dependence across years. Percentile of the real t = share of
  null t's <= the real t.

## Test (b): tercile book

- Each outcome year s with rows: n markets; k = floor(n / 3); long the k markets with the
  lowest D(i, s), short the k with the highest (ties by market code); equal weights; book
  return B(s) = mean e(long) - mean e(short) (local excess returns, so currency-hedged in
  approximation and self-financing). Held one year, rebuilt each year-end.
- Sharpe = mean(B) / SD(B) (ddof 1) over the book years (annual, no annualising).
- **Block bootstrap:** circular block bootstrap of the book-year series in time order (war
  gaps closed), block 4 years, 10,000 draws (seed 3765); z = mean(B) / SD of the bootstrap
  means.

## Gate (pass only if all hold, outcome years 1884-1977)

1. b < 0 and t <= -2;
2. the real t at or below the 5th percentile of the 1,000 permutation t's;
3. book Sharpe > 0 and bootstrap z >= 1.645.

Otherwise W64 fails and the mechanism is dead on JST. **If it passes**, it is still not a book
change: the modern panel is seen, so a third sample (new years, or markets outside both panels)
with this rule fixed is required first, and the family bar (p < 0.10 / 126 = 0.0008) is far below
what 1,000 permutations can show (smallest p 0.001); the replication is the guard. This
lane fixes no third sample and runs none.

## Shown, not gating (each one statistic, no new rank unless named)

1. **Sub-periods** of (a) and (b): outcome years 1884-1913, 1923-1938, **1950-1977** (the
   brief's named sub-period); for (a) also the permutation percentile within each sub-period
   (same draws, rows with outcome years in the span).
2. Without market dummies (year dummies only).
3. Dose windows: three years (s-3 .. s-1); five years (s-5 .. s-1); skip the last year
   (s-5 .. s-2); years 3-5 back (s-5 .. s-3, the analogue of #277's L4).
4. USD returns: e_usd(i, y) = ln(1 + eq_tr) - [ln xrusd(i, y) - ln xrusd(i, y-1)] - ln(1 +
   bill_rate of the USA), same drops; dose and outcome rebuilt.
5. Fama-MacBeth: yearly cross-sectional slope of r(i, s) on D(i, s) (demeaned), mean and
   Newey-West 2 t.
6. The permutation null's centre (mean b, mean t), its 5th percentile, and its share of t <= -2
   (the size of the naive rule).
7. The book: mean, SD, worst year, share of positive years, turnover (share of long or short
   names that change each year); the permutation percentile of the book's mean; a quintile
   book (bottom vs top fifth) and the tercile book on USD returns.
8. Without 1884-1899 (the thin years with 9-13 markets).

## Power and my guess (written before any number)

With about 1,000 rows and year dummies, a true slope like Balvers et al.'s (half-life of
relative deviations about 3 years, i.e. roughly -0.2 per year on a deviation; on a 4-year sum
of relative returns, perhaps -0.05) and a dose SD of about 0.35 log points, the relative
outcome SD about 0.2: R^2 about (0.05 x 0.35 / 0.2)^2 = 0.8%, t about 2.8 naive, less after the
bias correction. The null's centre for a 4-year block with T about 70 rows per market is about
-4/70 = -0.06 in b terms, comparable to the effect itself. **Guess: b negative, t between -1.5
and -3, permutation percentile 10-30%, book Sharpe 0.1-0.3 with z near 1: fail, about 15%
pass.**

## Tries

One `screen` row for W64 in `tries.md`, `robustness` rows for the shown cells that change the
reading, a `note` row for the score.
