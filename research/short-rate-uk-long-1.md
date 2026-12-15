# short-rate-uk-long-1 (step 1; STOPPED): the re-test guard fails on the full span (40.4% at pooled IR 0.30, slow-noise cell, direct-Sharpe reading; 80.5% on independent noise) and on the untouched leg alone (14.3%); no outcome read, no gate, W131 released

Lane `short-rate-uk-long-1`, 2026-12-09 (UTC). Branch `short-rate-uk-long-1`, PR #586. Card
[`cards/short-rate-uk-long-1.md`](cards/short-rate-uk-long-1.md), pushed before any number
(b827eb81, 23:19 UTC; wording e1953e83; amendment A with the results). Step 1 only: **no share
return, no excess return and no statistic involving the outcome was read or computed**; the share
index file was not opened. No gate ran; **W131 is released** (lead's decision after card amendment
B; see "Amendment B result" below). Counts unchanged. Code
`research/lib/shortrateuklong1.py` (tests `tests/test_shortrateuklong1.py`, 6, offline); numbers
[`results/short-rate-uk-long-1-step1.md`](results/short-rate-uk-long-1-step1.md) / `.json`. One
process; a re-run (review of #586, 2026-12-15) took about 4 minutes of CPU (the first run's
"about 25 minutes" may have included other work). Source: ideas-hunt-9 rank 2 (#579).

## In plain words

- The idea: when the UK short rate stands above its own average of the past year (money has been
  tightening), UK shares earn less over bills two months later. A re-test of `fed-hiking`.
- The data reach back far enough on paper (1781-2005), but the dose that can be built **as it
  was known at the time** is thinner: before 1825 the rate series is quarterly (East India bonds)
  and then one April value a year (the sheet interpolates between Aprils, which would leak the
  next April), and before 1833 the 5% usury ceiling censors it. The as-known and usury rules fixed
  on the card leave **2,426 gate rows, 202 years** (211 rows dropped by the usury rule, 47 by the
  splice dummies).
- **Power at a paper-sized effect (pooled IR 0.30, per year):** 80.5-84.4% when the outcome's
  noise is independent from month to month (Gaussian or fat-tailed), **but 40.4% when a fifth of
  the noise variance is slow** and the IR is read as the direct Sharpe of the implied position.
  The card fixed the guard figure as the lowest over its three noise cells and both readings, so
  **the guard fails: 40.4% < 70%**. Step 2 should not run on this card unless the lead rules
  otherwise; any change of the guard cell would be post hoc.
- Why the two readings part: with a persistent dose (acf1 0.83) and autocorrelated noise, the
  monthly returns of the implied position are autocorrelated, so their Sharpe annualised with
  sqrt(12) overstates the annual Sharpe the t-statistic can see. A post hoc short-memory "stale
  index" cell (lag-1 noise autocorrelation 0.30, near the UK index's measured 0.23-0.50) gives the
  same picture: 77.8% on the mean-t reading, **48.0%** on the direct-Sharpe reading. The real
  index is stale, so the independent-noise cells are the optimistic ones.
- `fed-hiking`'s best earlier test on the same yardstick and method: **18.1%** (the hike flag on
  the BIS US rate over 1966-2025, the `hike-and@N225` span; deep-1's 1962-2025 16.9%; W126 5.5%).
  Twice that is 36.1%, so the "2x" half of the guard would pass; the 0.70 floor is what fails.
- The years nobody has used (1781-1875 and 1914-1951, after the lead's note on Stuart 2022):
  **40.2%** (Gaussian, lower reading), 111.5 years after the drops (the analytic 0.60 assumed 133).

## Terms (lead's request, 2026-12-09 23:20 UTC; quoted in full on the card)

- The workbook has a disclaimer ("intended for general informational purposes only"; "the Terms
  and Conditions found on the Bank of England's website") and **no licence line**.
- `www.bankofengland.co.uk/legal` (fetched once, saved with sha256 under the lane's cache folder;
  robots.txt on disk allows it, no AI agent named): "You may ... download, display or print the
  Resources for personal use or internal use within an individual organisation for
  non-commercial purposes." "The Bank typically grants permission for non-commercial re-use of
  the Resources, particularly in an academic or education context." The Open Government Licence
  is stated **for the Bank of England Database only**: "Reproduction of data in the Database is
  subject to the terms of the UK Open Government Licence". The research-datasets page that links
  the workbook states no licence.
- Earlier records (data-wide-2, insure-1709-1, insure-bonds-1, p1-bonds-1, fx-peg-1,
  jst-autocorr-2) label the workbook "Open Government Licence v3"; the pages read here do not
  support that label for this dataset. Our use (local, non-commercial, only our statistics
  published) fits the website terms quoted; nothing was re-published.
- **Settled by the CoS (ruling labelled 23:40 UTC, card amendment B):** the workbook is **not**
  under the Open Government Licence. It is free to download; the publisher's website terms allow
  personal or internal non-commercial use; reuse or republication needs permission; third-party
  series inside it (the share index from 1962-05) remain their owners'. Open in our sense; only
  our own statistics go public. The older records' label is taken up by #587
  (boe-workbook-sweep-1).

## The dose (as-known short rate; the card's rules)

| Segment (M9 source, matched by equality) | First | Last | Months |
|---|---|---|---:|
| East India bonds, end quarter (320 observations; the rest filled) | 1718-03 | 1797-12 | 958 |
| East India bonds, April observations, interpolated (28 observations) | 1798-01 | 1825-04 | 328 |
| prime bills 3 months, month average of weekly quotes | 1825-05 | 1854-12 | 356 |
| prime bills 3 months, month average (second source) | 1855-01 | 1869-12 | 180 |
| prime bank bills 3 months, end month | 1870-01 | 1975-01 | 1,261 |
| eligible bills, end month | 1975-02 | 2005-07 | 366 |
| euro-commercial paper 3 months (after the gate) | 2005-08 | 2013-04 | 93 |

- Splice months: 1798-01, 1825-05, 1855-01, 1870-01, 1975-02, 2005-08. The as-known rule changes
  417 monthly values in the window (quarter-end and April carrying).
- Gate rows: **2,426**, dose months 1781-01 .. 2005-07 (the last three card months fall in the
  2005-08 splice window). Usury rule: 211 rows, 1783-06 .. 1827-04. Splice dummies: 47 rows.
- D: SD 0.98 points, acf1 0.83, acf12 -0.10; end gap +0.16 SD, so the surrogate family is phase,
  **gating** (acf1 >= 0.8). Correlation with the level control ln(1 + R/100): +0.28.
- By era: 1781-1824 316 rows, SD 0.23 (the yearly April dose is nearly flat); 1825-1913 1,022 rows,
  SD 1.01; 1914-1951 456 rows, SD 0.75, 16% exact zeros (cheap-money years); 1952-2005 632 rows,
  SD 1.25.
- Bank Rate variant (end month, 1845-01 .. 2016-10): 2,062 rows, SD 0.99, acf1 0.84; 59% exact
  zeros in 1914-1951.
- Amendment A (card): the months the sheet fills between East India quarter ends were unmatched;
  an unmatched run between two months of one source now belongs to that source (never an
  observation). Recorded on the card before this record.

## Power (synthetic outcomes; `powercalib1.design_power` on the true dose grid)

Pooled IR per year; reading (i) mean t / sqrt(years), reading (ii) direct annualised Sharpe of the
implied position D~ x y; power at the design's own null critical value (100,000 null draws for the
gate design and the earlier US tests, 20,000 for the shown cells and W126). The dose is
residualised on the level control and a constant; c1 and c12 (outcome history) are not modelled.

| Design | Cell | Years | Own crit | IR 0.30 (i) | IR 0.30 (ii) | IR 0.15 (i) / (ii) |
|---|---|---:|---:|---:|---:|---|
| **gate, 1781-2005** | Gaussian | 202.2 | 3.299 | 80.7 | 84.4 | 12.6 / 14.1 |
| gate | t(4) | 202.2 | 3.317 | 80.5 | 84.2 | 12.3 / 14.4 |
| gate | **slow20** | 202.2 | 3.501 | 74.5 | **40.4** | 9.7 / 3.8 |
| gate | stale (POST HOC) | 202.2 | 3.381 | 77.8 | 48.0 | 11.6 / 4.8 |
| unseen part (1781-1875, 1914-1951) | Gaussian | 111.5 | 3.368 | 40.2 | 50.7 | 5.0 / 6.9 |
| from 1825-01 | Gaussian | 175.8 | 3.303 | 71.7 | 76.0 | 10.2 / 11.2 |
| from 1833-08 | Gaussian | 169.2 | 3.313 | 68.5 | 73.2 | 9.3 / 10.2 |
| Bank Rate variant 1845-2016 | Gaussian | 171.8 | 3.322 | 70.9 | 76.6 | 9.4 / 11.1 |

`fed-hiking`'s earlier tests (Gaussian cell; US: the hike flag on the BIS US monthly rate over
each test's span, as W126's card proxied H.15; W126: its dose-side grid, 57 markets, two-way, DK 12
lags): train 1994-2025 4.5 / 6.3; GSPC 1962-1993 4.5 / 5.2; deep-1 1962-2025 16.9 / 18.1; N225
1966-2025 18.1 / 18.6; FTSE 1985-2025 5.2 / 7.4; GDAXI 1988-2025 5.1 / 6.7; **W126 5.5 / 8.4**
(pooled / per-market IR 7.4 by reading (i), 6.5 by (ii)). Best earlier, lower reading: 18.1%.
The earlier side was simulated in the Gaussian cell only; in the slow cell it would be lower,
which cannot change the verdict (the 0.70 floor binds).

**Guard (card's rule): lowest new figure 40.4% (slow20, reading (ii)); needs >= 70% and >= 2 x
18.1% = 36.1%. FAILS.** On the Gaussian and t(4) cells alone it would pass (80.5%).

## What the lead decided (questions as first written, then the answers)

1. Whether step 2 runs. By the card, no: the guard fails. Running it anyway would rest on a post
   hoc choice of noise cell; the slow and stale cells say a stale monthly index costs about half
   the power on the direct-Sharpe reading. **Answer: no step 2.** The CoS added that a gate on
   long data needs the guard met on the untouched leg alone (card amendment B); it is 14.3% there,
   so the lane stops at step 1, no replication run, W131 released.
2. The yardstick: the direct-Sharpe reading with sqrt(12) annualisation punishes every design
   with a persistent dose and an autocorrelated outcome (here by a factor of about 0.76-0.77 in
   mean t per unit of IR). If the CoS meant the annual Sharpe of the position (autocorrelation
   included), reading (i) is the closer one. A ruling would apply to later cards. **Answer: R1
   stands (the lower of the two readings counts); the annualisation question stays a follow-up
   (below). It changes no verdict here: on the untouched leg every cell is below 70% on both
   readings.**
3. The licence label of the Bank of England workbook. **Answer: the CoS ruling under Terms
   above (not OGL; open in our sense).**

## Limits

- Controls c1 and c12 are not modelled (they involve the outcome); a dose correlated with past
  returns would enter with less variance than shown.
- The earlier US tests are proxied by the BIS US monthly rate (W126's card did the same); the
  real tests used the daily H.15 rate, which is P8-origin and not read.
- The 2x comparison sets regression power beside strategy backtests that were not regressions,
  as W126's card did.
- Literature signs `[memory]` / `[search snippet]`; Stuart (2022) as the lead reported it, not read.

## Follow-ups

- DEEPER (lead's call): a ruling on the annualisation in reading (ii) when the implied position's
  returns are autocorrelated; it decides whether long monthly designs on stale indices can pass
  any 0.70 guard.
- WIDER: the same check for ideas-hunt-9 rank 1 (`xtsmom-uk-long-1`, #585), which uses the
  same stale share index as its outcome. (Since done there: its slow-noise cell gives 0.29, and it
  too stopped at step 1 on the untouched-leg rule.)

## Amendment B result (CoS ruling labelled 23:40 UTC; card amendment B pushed f2dda6c9 before this run)

Untouched leg alone (dose months 1781-1875 and 1914-1951, 1,338 rows, 111.5 years), lowest power at
pooled IR 0.30 over the three cells and both readings, own null critical value (100,000 draws):
**14.3%** (slow20, direct-Sharpe; Gaussian 35.4 / 46.0, t(4) 41.2 / 48.1). Needs 70%: **not met;
the lane stops at step 1; no replication run; W131 is released.** (The 40.2% in the power table above is the same
leg's Gaussian cell against a critical value from 20,000 null draws, 3.368; with 100,000 draws,
3.490, that cell gives 35.4%. 14.3% is the lowest over the card's three cells.) Shown: outcome months before 1962-05, 66.4 / 71.0 (Gaussian). Numbers
in `results/short-rate-uk-long-1-step1.md`, section "Card amendment B". Wording on the Bank of
England workbook now follows the CoS ruling (card amendment B): not OGL; free to download,
personal or internal non-commercial use, reuse needs permission, share index from 1962-05 third party.
