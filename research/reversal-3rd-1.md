# reversal-3rd-1: R64, the skip-year country reversal fails on a third sample (eight emerging markets 1997-2024, t -0.96, permutation percentile 47)

Lane `reversal-3rd-1` (WIDER, replication), 2026-12-07 UTC, desktop run. Branch `reversal-3rd-1`
(from `main` ed0ad23), PR #350. Lane queue 16(a) / 14(h). Research only: fake money, cached and
keyless data, no change to the gym, the daily runner or the live strategies.

Card [`cards/reversal-3rd-1.md`](cards/reversal-3rd-1.md) pushed before any number (c3b6039,
10:11 UTC); code `research/lib/reversal3rd1.py`, 9 offline tests `tests/test_reversal3rd1.py`, the
dry run's counts and synthetic power added to the card before the real run (4234e18, 10:14; dry run about 10:13).
One real run at 10:14, no code change after it. Output:
[`results/reversal-3rd-1.md`](results/reversal-3rd-1.md).

## What was tested

wide-37 (#282) killed W64 `country-reversal` on JST 1880-1977, but its carded, shown skip-year
cell (dose = relative log return over s-5..s-2) gave t -2.80 and a tercile book Sharpe +0.19
(z +1.67); its own permutation null and the lead reading were post hoc. R64 runs that one form,
with wide-37's rule unchanged (DK t, 1,000 calendar-year permutations with seed 3764, tercile
book with a block-4 circular bootstrap, all three conditions), on markets in neither earlier
sample. Kill-only: a fail closes the lead; a pass could not revive W64 or change the book.

**Which samples are used up.** JST 1880-1977 (16 markets) and the modern French panel P21 (20
French markets without Malaysia, plus the US, 1975-2025). JST after 1977 does **not** count as
fresh: wide-37 stopped at 1977 because P21 starts in 1978, and every JST market except Portugal is
a P21 market. Fresh = a market outside both panels, as wide-37's follow-up named.

**The third sample.** The eight cached emerging-market indices (insure-2's Yahoo cache, daily
closes, no new download): Brazil, India, Indonesia, Israel, Korea, Malaysia, Mexico, Taiwan.
Malaysia appears in French's country file but was in no panel or test. USD price returns (BIS
end-of-December FX), December-to-December CPI ratio > 1.5 dropped (jstgates1's rule: Indonesia
1998). Return years 1997-2024; **175 rows, 22 outcome years 2003-2024**, 7-8 markets a year; the
book holds 2 markets per leg. The sample is fresh in markets, not in calendar years (it overlaps
P21's years and shares global shocks).

Changes from wide-37 (both on the card before the run): (1) USD price returns instead of local
excess over the bill (no keyless bill or CPI for every market; the US bill cancels in relative
returns; no dividends, which if anything understates the loser leg); (2) the return matrix (and
so the permutation null) starts at the first year with at least 6 markets (1997), and wide-37's
war / closure / interpolation drop list does not apply (only the hyperinflation rule is kept).

Notes on the card (frozen, corrected here): insure-2's Yahoo cache has **24** files, the 8
emerging markets plus 16 others, all P21 markets (the card said 17 others). The card's family bar
"0.10 / 128 = 0.00078" was stale (main's SUMMARY lagged); this record uses main's gate-null count,
130 mechanisms, 0.00077.

## Result: fails all three conditions

**b -0.039, DK t -0.96; the real t at the 46.6th percentile of 1,000 permutation t's (null
5th percentile -2.86); tercile book mean -0.53% a year, Sharpe -0.03, z -0.25. R64 fails; the
skip-year lead is closed.**

| Cell | rows | markets | b | t | perm. pct of t | book mean (log pts/yr) | book Sharpe | z |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Gate: USD, s-5..s-2** | **175** | **8** | **-0.039** | **-0.96** | **46.6%** | **-0.0053** | **-0.03** | **-0.25** |
| Local real (CPI), s-5..s-2 | 153 | 7 | -0.049 | -1.30 | - | -0.0115 | -0.15 | -0.75 |
| Local nominal, s-5..s-2 | 175 | 8 | +0.026 | +0.63 | - | -0.0619 | -0.59 | -2.51 |
| W64's gate dose s-4..s-1 (USD) | 183 | 8 | -0.023 | -0.49 | 65.0% | +0.0013 | +0.01 | +0.05 |
| No market dummies | 175 | 8 | -0.016 | -0.40 | 48.4% | (same book) | | |
| Without Malaysia | 153 | 7 | -0.027 | -0.54 | - | -0.0133 | -0.08 | -0.52 |
| Outcome years 2003-2012 | 79 | 8 | -0.156 | -3.41 | 8.3% | -0.0097 | -0.05 | -0.26 |
| Outcome years 2013-2024 | 96 | 8 | -0.117 | -1.92 | 27.4% | -0.0016 | -0.01 | -0.07 |

Fama-MacBeth: mean yearly slope -0.007, NW 2 t -0.16. Book: positive in 45% of years, worst
year 2024 (-0.32), turnover 0.42, SD 0.157. Dose SD 0.284 log points; within-year outcome SD
0.147. Null: mean b -0.035, mean t -0.89 (SD 1.17), 16.3% of null t's at or below -2 (the
naive rule is a 16% test here, as on JST), real b at percentile 46.3, book mean at 39.1; median
169 of 175 rows kept per draw.

**Reading (no rule).** The slope is no more negative than the permutation null's own centre
(-0.035, the market-dummy bias of a four-year own-return block over about 22 years per market),
and the book is flat. The sub-period slopes (-0.156, -0.117) look large only because the bias
grows as the span shrinks: at 10-12 years per market their t's sit at the 8th and 27th
percentiles of their own nulls. The local-nominal cell's negative book (z -2.51) is inflation, not
reversal: high-inflation markets (Brazil, Indonesia, Mexico early on) keep high nominal returns,
which shows up as continuation; the real and USD cells remove it. Nothing here points toward the
lead: W64's no-skip dose fails as on JST (t -0.49), and dropping Malaysia weakens the slope.

**Power (from the card, before the run).** Synthetic draws on this exact panel shape gave a 20%
chance of passing all three conditions if the JST slope (-0.065) were true and 9% at half of it.
(The relative-return SD does not matter for that power: the dose is a sum of the same relative
returns, so the t scales with b alone.) So this fail is weak evidence against a reversal of JST's
size; under the card's kill-only rule it closes the lead all the same, and the real slope (-0.039)
sits at the null's centre, not between the null and JST.

## Count

R64 counts as **one more gate under W64's mechanism** (as R32, R36, R45, R53, R73 and R76 were
counted under theirs), a post-fail confirmation like R76: **130 mechanisms (unchanged), 29 tested
by a strategy, none passed; 82 gates (main's 81 after W82 and W83, plus R64; more once the
open gate PRs merge: wide-50's W81, #341, and wide-52's W84 and W85, #349; those may also add
mechanisms and lower the bar), five kill-only passes (W32, W36, W45, W53, W73), each killed by its
replication; family bar p < 0.10 / 130 = 0.00077** (unchanged). Rows in `tries.md`: one `note`
(power), one `screen` (R64), one `robustness` (shown cells).

Do not redo: the skip-year (s-5..s-2) or no-skip country reversal on these eight emerging
markets 1997-2024, in USD, local real or local nominal returns; the skip-year lead from wide-37
is closed (not replicated).

## Data and disclosures

- Equity: 0 bytes new (insure-2's cache). BIS: 2.2 MB new (CPI, FX, policy rates; policy rates
  fetched but not used, too short), by `research/lib/reversal3rd1_fetch.py`, write-once with
  manifest lines. Runtime: dry run 13 s (most of it the power simulation), real run under 1 s.
- **Yahoo robots.txt:** query1.finance.yahoo.com's robots.txt disallows all agents (read
  2026-12-07). This lane made 17 monthly-chart probe requests (16 other indices plus India's
  ^BSESN as a check; start and end dates only, files deleted, nothing used) before reading it,
  then no more. **Lead's call (review of #350): no new Yahoo requests by lanes**; the daily
  runner's use is flagged to the owner. The insure-2 cache
  this test reads (and other lanes' Yahoo caches) was fetched from the same host; whether
  further Yahoo fetches are allowed is a decision for the lead (see `next-steps.md`).
- The FRED graph CSV (for publisher A share prices with longer EM history) reset or timed out from this
  machine, and publisher A API answers scripts with a Cloudflare challenge (as data-wide-2 found), so
  no longer or wider EM sample was available keylessly here.

## Follow-ups (not run)

- None for this lead: closed. If the lead wants a still wider sample anyway, the only route seen
  is publisher A share price set (47 countries from the 1950s) through a manual, dated download
  from publisher A's data explorer, registered into the cache by hand; that would be a new card, not
  a redo, and would face the same market-dummy bias with more years per market.
- DEEPER (method, from wide-37): the calendar-year permutation null was again the deciding
  condition (naive t <= -2 a 16% test); worth standardising for own-past-return panel gates.
