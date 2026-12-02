# Wide 37: W64 `country-reversal` (long-horizon reversal of country equity markets) fails on JST 1880-1977, t -0.54

Research run wide-37, 2026-12-02 (WIDER lane, from about 19:50 UTC). Branch `wide-37` (from
`main` fd06794), PR #282 into `main`. Research only: fake money, cached keyless data, no change
to the gym, the daily runner or the live strategies.

Task (run lead): panel-cycle-1's follow-up (#277, `panel-cycle-1.md`): the classic country
reversal (Richards 1997; Balvers, Wu and Gilliland 2000; Poterba and Summers 1988): overweight
the markets whose relative return over the past 3-5 years was worst, underweight the best. #277
had seen the modern 21-market panel (years 3-5 back looked strongest there, b -0.115, post hoc
and from an oversized test), so the test is out of sample on JST annual returns 1880-1977.

## Step 1. Prior work and score

No gate or strategy in `ideas.md`, `tries.md`, `gate-null.md` or `SUMMARY.md` tested a
cross-section of **country equity** markets on their own multi-year past. The near records:
`cape-tilt` / `ecy-tilt` / `ecy-trend` / `cape-infl-trend` (US valuation timing, one market,
dead or parked), `xs-century-1` and `fx-value-real-1` (value in US stocks, bonds and currencies,
not country equity; FX value is a five-year currency reversal), `ls-trend` / `xmom` /
`pooled-1` (12-month momentum, coins and time-series trend) and the panel gates W41n, W50,
W53-W57, W59 (external doses, with 1-3 years of the outcome's past as controls). Table on the
card.

Score **5** (cause 0, dose 2, post-sample 0, power 1, unseen 1, not killed 1), **F2 fails**
(the dose is the markets' own past prices). A WIDER contest would not pick it; it was gated on
the lead's assignment. Prior 15%.

## Step 2. Card, code, data

Card [`cards/wide-37.md`](cards/wide-37.md) pushed before any return was read (b3bb7b6, 20:05
UTC); code `research/lib/wide37.py` and 10 offline tests `tests/test_wide37.py` pushed before
the first run (6e7fafd, 20:08). One real run (20:08); the dry run printed counts only.

- **Data:** JST R6 (cached by data-long-4; no new download, no new host): `eq_tr`,
  `bill_rate`, `cpi`, `xrusd`. Returns of 1880-1977 only. New downloads: 0 bytes.
- **Gate W64 (fixed on the card).** e(i, y) = ln(1 + eq_tr) - ln(1 + bill_rate), jst-gates-1's
  drop list removed (world wars, closures, hyperinflation, interpolation). Relative return r = e
  minus the year's equal-weight mean (>= 6 markets). Dose D(i, s) = r(s-4) + ... + r(s-1), all
  four needed. (a) e(i, s) on D with year and market dummies, DK by year, 2 lags; (b) tercile
  book: long the lowest third of D, short the highest third, equal weights, held one year.
  Pass only if (1) b < 0 and t <= -2, (2) t at or below the 5th percentile of 1,000
  calendar-year permutations of the whole 1880-1977 matrix (the null keeps each year's
  cross-section and the market-dummy bias), and (3) book Sharpe > 0 with circular block-bootstrap
  (block 4) z >= 1.645.
- **Rows:** 1,056 market-years, 16 markets (AUS, BEL, CHE, DEU, DNK, ESP, FIN, FRA, GBR, ITA,
  JPN, NLD, NOR, PRT, SWE, USA), 74 outcome years: 1884-1913 (9-16 markets), 1923-1938 (12-16),
  1950-1977 (9-16). Dose SD 0.267 log points.

## Step 3. Result: fails all three conditions

**b -0.014 per unit of four-year relative log return, DK t -0.54; the true t sits at the 59th
percentile of 1,000 permutation t's; tercile book -0.98% a year, Sharpe -0.10, z -0.95. Dead.**

| Cell | rows | b | t | perm. pct of t | book mean (log pts/yr) | book Sharpe | z |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Gate (1884-1977)** | **1,056** | **-0.014** | **-0.54** | **59.3%** | **-0.0098** | **-0.10** | **-0.95** |
| Outcome years 1884-1913 | 392 | -0.043 | -0.78 | 70.3% | -0.0127 | -0.17 | -1.01 |
| Outcome years 1923-1938 | 236 | -0.050 | -1.44 | 64.2% | +0.0009 | +0.01 | +0.04 |
| **Outcome years 1950-1977** | 428 | -0.025 | -0.55 | 78.2% | -0.0130 | -0.11 | -0.68 |
| Without 1884-1899 | 876 | -0.009 | -0.33 | - | -0.0152 | -0.15 | -1.21 |
| No market dummies | 1,056 | +0.004 | +0.15 | 45.7% | (same book) | | |
| 3-year dose (s-3..s-1) | 1,095 | -0.030 | -1.01 | - | -0.0047 | -0.04 | -0.45 |
| 5-year dose (s-5..s-1) | 1,008 | -0.037 | -1.51 | - | +0.0018 | +0.02 | +0.16 |
| Skip the last year (s-5..s-2) | 1,008 | -0.065 | -2.80 | (post hoc: 2.7%) | +0.0191 | +0.19 | +1.67 |
| Years 3-5 back (s-5..s-3, #277's L4 analogue) | 1,008 | -0.022 | -0.75 | - | +0.0025 | +0.03 | +0.21 |
| USD returns | 1,068 | -0.017 | -0.70 | - | -0.0061 | -0.05 | -0.48 |
| Quintile book (bottom vs top fifth) | 1,056 | | | | +0.0061 | +0.04 | +0.42 |

Fama-MacBeth: mean yearly slope +0.016, t +0.67. Book: worst year 1973 (-0.41 log points),
positive in 39% of years, turnover 0.32 of names a year (no costs charged; JST-era costs would
only lower it). Full output: [`results/country-reversal.md`](results/country-reversal.md).

**The null.** Under the calendar-year permutation the regression's t has mean -0.84, SD 1.16
and 5th percentile -2.84; 15.2% of null draws reach t <= -2, and the null's mean b is -0.022
(the market-dummy small-sample bias of a four-year own-return block, as #277 found on the modern
panel). So a naive "t <= -2" would have been a 15% test, not 2.5%. The permuted panels keep a
median 531 of the 1,056 rows (the empty war years scatter and break more four-year windows),
which makes the null's bias a little larger than the real panel's: a conservative tilt, far too
small to matter here (the real t is above the null's centre).

**Post hoc (not carded; run 20:10 UTC after the gate's result).** The skip-the-last-year
cell is the one form near a pass, so it was run against its own permutation null (same seed):
b -0.065 (null mean -0.017, percentile 5.8), t -2.80 (null 5th percentile -2.54, the real t at
percentile 2.7), book Sharpe +0.19 with z +1.67 (permutation percentile of the mean 92.5, i.e.
not beyond 95). By span t -2.25 / -1.38 / -3.13 and book Sharpe +0.15 / +0.09 / +0.31 for
1884-1913 / 1923-1938 / 1950-1977. Taken at face value it would just clear the card's three
conditions, but it was picked after five dose forms were seen, so it is a lead, not a pass.
A plausible reading: a one-year relative *continuation* (jst-autocorr-2 printed +0.066 for the
lag-1 autocorrelation of relative returns, part of it stale early indices) cancels the reversal
when the most recent year sits in the dose; Asness, Moskowitz and Pedersen (2013) `[memory]`
skip the last year in their long-term-reversal value proxy for this reason. The card followed
the brief's wording ("4-year relative return") and did not skip it.

**Reading (no rule).** The pre-set rule finds nothing on JST 1880-1977: the slope is smaller than
the permutation null's bias-driven centre (b -0.022), the sub-periods all sit at the 64th-78th percentile,
and the book loses a little. The shown dose forms all lean negative (t -0.75 to -1.51 without
the skip) but none beyond what the bias alone gives. #277's "years 3-5 back" pattern does not
carry over (t -0.75 here against -4.48 there). The only form near the bar is the post-hoc
skip-a-year dose, which needs a sample that neither panel has touched.

**If the skip-year form is ever carded:** the modern French panel's own-lag profile is seen
(#277), and JST 1978-2020 overlaps it in years, so there is no clean third sample in the cache.
A keyless source of other markets (emerging or small markets not in either panel), or years
after 2025 once they exist, would be needed. Even a pass there would face the family bar
(p < 0.10 / 126 = 0.0008), below what 1,000 permutations can show.

**Count after this run** (W64 is a new mechanism): **126 mechanisms, 29 tested by a strategy,
none passed; 61 gates (W63 is infl-memory-xc-1's, open at the time: 62 gates if it merges first), four kill-only passes (W32, W36, W45,
W53), each killed by its replication; family bar p < 0.10 / 126 = 0.0008.**

Do not redo: country-equity long-horizon reversal on JST 1880-1977 with other windows (3, 4,
5 years, years 3-5 back), USD returns, terciles or quintiles; the skip-year form only on a new
sample with its card first.

## Size and data

No download (0 bytes). Runtime about 2 seconds for the gate and 1,000 permutations, one process.

## Follow-ups (not run)

- WIDER: the skip-year (s-5..s-2) country reversal on a third sample: markets outside both
  panels (a keyless long annual index set for smaller or emerging markets, if one exists), card
  first, with the permutation null and the book bar of this card.
- DEEPER (method): the calendar-year permutation as a standard null for panel gates whose dose
  is a slow function of the outcome's own past: here it showed a naive t <= -2 to be a 15% test
  and a bias of -0.022 for a four-year block; a short study of its size on panels with war gaps
  (rows lost per draw) against a block-permutation that keeps runs of years together.
