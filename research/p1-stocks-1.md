# p1-stocks-1: does trend's crash insurance show timing on London-quoted equities 1869-1926?

Lane `p1-stocks-1`, 2026-12-08 (UTC), PR #415 (built on `p1-bonds-1`,
PR #399, merged into the branch to reuse its code unchanged). Research only: fake money, data
already in the local cache (no download, no Yahoo), no change to the gym, the daily runner or the
live strategies. Card: [`cards/p1-stocks-1.md`](cards/p1-stocks-1.md) (commit cfc2442b,
after a counts-only data step and before any return), amendment A and the deciding
before-scoring counts on holding levels only: commit 446da8b4 (pushed before any rule position).
Tables: [`results/p1-stocks-1.md`](results/p1-stocks-1.md); data step:
[`results/p1-stocks-1-data.md`](results/p1-stocks-1-data.md). Code: `lib/p1stocks1.py`
(reuses `insure1709`, `insure1`, `insurebonds1` and `p1bonds1` unchanged), tests
`tests/test_p1stocks1.py`.

**Data: private dataset P1** (owner rule of 2026-12-08: data that is not fully free and open is
not named, cited or linked in this public repo; file locations come from the private data
registry via `private_dir`). P1's three equity-section files (Railways, Banks, Misc) and its
cleaned security-type table. Non-commercial research use; raw files never committed or
redistributed; the files are streamed, a compact parsed copy lives in the cache only; agents saw
statistics only, never raw rows. Check 1's short rate: Bank of England, "A millennium of
macroeconomic data" (not OGL; free to download; the Bank's website terms allow personal or internal non-commercial use; no series republished), as p1-bonds-1.

## The answer on one screen

**By the card: "Holds only as lower exposure"; at the claimed strength, kept, cheaper than
holding less.** On 39 segments of equal-weighted ordinary-share group indices in 20 groups
(9,514 group-months, 1870-1926), the pool's own calendar at d = 25% (fixed from holding counts
before any rule position) has 27 falls in 10 linked clusters. Monthly `tsmom12` lost less than
holding in **10 of 10 clusters and 27 of 27 falls** (sign p 0.001 and 7e-9, no ties), and kept
most of it after the rebound (N > 0 in 9 of 10 clusters, p 0.011). Per fall it avoided **0.59**
of the loss against **0.32** for the same exposure held fixed and 0.28 at random dates. The
single-fall gap G = +0.280 beats the AR-preserving worlds (AR1 median +0.141, p 0.010; BB +0.135,
p 0.018), **but the card's cluster-level test does not**: G_cl = +0.224 over the 10 clusters
against AR1 / BB medians of +0.133 / +0.127, **p_null_cl 0.093 / 0.108** (1,000 worlds each).
The card needs p_null_cl < 0.05 for "timing" and < 0.10 on both nulls for "In between"; BB's
0.108 misses even that. Cluster resampling against zero (p_boot_cl 0.002) passes, so the clusters
do avoid more than random dates; what is not shown is that they avoid more than autocorrelated
worlds with the same exposure do. **The old-stock line stands: insurance yes, timing beyond
autocorrelation not shown, now on the largest pre-1927 stock pool scored.**

| Run | d | Falls / clusters | Clusters I > 0 | Falls I > 0 / ties | S rule / fixed / random | G (p AR1 / BB) | G_cl (p AR1 / BB) | Verdict |
|---|---:|---|---|---|---|---|---|---|
| **Primary** | 25% | 27 / 10 | **10 of 10** | 27 / 0 | **0.59 / 0.32 / 0.28** | +0.280 (0.010 / 0.018) | **+0.224 (0.093 / 0.108)** | **Holds only as lower exposure** |
| 2: price only | 10% | 149 / 10 | 8 of 10 | 125 / 22 | 0.54 / 0.43 / 0.42 | +0.121 (0.000 / 0.000) | -0.011 (0.460 / 0.450) | same |
| 3: 1880-1926 only | 25% | 23 / 9 | 9 of 9 | 23 / 0 | 0.58 / 0.32 / 0.26 | +0.276 (0.050 / 0.025) | +0.213 (0.185 / 0.160) | same |
| 4: median per group month | 10% | 37 / 15 | 13 of 15 | 33 / 4 | 0.45 / 0.36 / 0.33 | +0.105 (0.010 / 0.045) | -0.048 (0.530 / 0.600) | same |
| 5: keyword filter alone | 15% | 61 / 14 | 12 of 14 | 55 / 5 | 0.54 / 0.32 / 0.29 | +0.231 (0.000 / 0.000) | +0.124 (0.105 / 0.135) | same |
| 6a: d = 20% | 20% | 34 / 9 | 9 of 9 | 34 / 0 | 0.59 / 0.32 / 0.29 | +0.278 (0.000 / 0.000) | +0.225 (0.010 / 0.035) | Holds, timing beyond autocorrelation |
| 7: signal one month older | 25% | 27 / 10 | 10 of 10 | 27 / 0 | 0.54 / 0.32 / 0.28 | +0.235 (0.005 / 0.000) | +0.174 (0.075 / 0.075) | In between |
| 8a: 1869-1899 | 25% | 10 / 5 | 5 of 5 | 10 / 0 | 0.66 / 0.39 / 0.38 | +0.286 (0.055 / 0.070) | +0.221 (0.220 / 0.185) | Too few falls |
| 8b: 1899-1926 | 25% | 17 / 5 | 5 of 5 | 17 / 0 | 0.55 / 0.31 / 0.23 | +0.276 (0.070 / 0.040) | +0.234 (0.175 / 0.110) | Too few falls |
| 10: span to 1929-12 | 25% | 27 / 10 | 10 of 10 | 27 / 0 | 0.59 / 0.32 / 0.30 | +0.274 (0.010 / 0.025) | +0.218 (0.100 / 0.150) | same |

Checks 1-10 at 200 worlds each. Check 1 (cash at the BoE discount rate when out): 27 of 27
falls lost less, mean S 0.73. Check 6 has one row: d = 25% is the top of the ladder, so there is
no larger rung; the next smaller rung is 20% (6a).

## Reading

- **The insurance count is as strong as any sample scored** (10 of 10 clusters, 27 of 27
  falls, every check at least 8 of 10 clusters). The falls are mostly sector slides in the
  volatile Misc groups (mines in 1872-79, 1880-85, 1888-89, 1895-97, 1897-1904, 1904-10; iron,
  coal and steel; plantations and oil), plus the broad 1920-22 post-war slump (9 falls in 9
  groups) and American railways in 1916-18. Banks and insurance fell 25% only in 1920-22.
- **Timing: the single-fall test and the cluster test disagree, and the card trusts the
  clusters.** 27 falls are not 27 independent events: 9 of them are one cluster (1920-22), and
  a fall-weighted gap leans on it. Weighting each cluster once, the gap (+0.224) stays well above
  the AR worlds' median but inside their spread (95th percentiles +0.246 AR1 and +0.253 BB). This is the reason the brief asked for a cluster-level test from the start; with
  it, the result reads like the other pre-1966 stock samples (#192, #212, #220): the rule leaves
  falls early, but autocorrelated worlds with the same exposure leave them nearly as early.
- **Fragility, both ways.** The verdict moves up at d = 20% (one rung smaller: 9 clusters,
  p_null_cl 0.035, "timing") and with a one-month-older signal ("In between", p_null_cl 0.075),
  and down to clearly "exposure only" on price only (G_cl -0.011) and on medians (G_cl -0.048).
  A verdict that changes with the threshold rung and the index construction is not a finding of
  timing. Post hoc, description only: the price-only and median indices choose a lower rung (10%)
  and many more falls, so those two checks score a different fall set, not only different
  returns.
- **The equal-weighted P1 pool is smooth.** Holding the pooled index 1870-1926 has a monthly
  Sharpe of 1.49 (cash at 0, dividends in) and a worst drawdown of 28%; #231's GB index has
  `tsmom12` Sharpe 0.39 over 50.8 years (#231's own convention). An average of hundreds of monthly late prices, many
  stale or thin, damps month-to-month noise and lifts autocorrelation (segment lag-1 acf median
  +0.23, 30 of 39 above the noise line). That is exactly what the AR-preserving nulls absorb, and
  why only the null-relative timing numbers mean anything here. As single series (check 9) the
  pooled index has only 6 falls even at 5% (3 of 6 lost less, 1 tie); Railways 7 of 8 and Misc
  6 of 11 (5 ties); description only.
- **Against #231 (independent pre-1927 stocks: US, GB, DE, FR).** #231 tested own-vol, not crash
  insurance, so the comparison is of data, not verdicts: its GB series is one index; the P1
  pool rebuilds the London market from about 5,100 securities and gives the pre-1927 stock line
  its first constituent-level crash calendar. The two agree that pre-1927 London stocks do not
  carry a trend effect beyond what autocorrelation gives. The P1 pool stays unspent for own-vol
  (follow-up below).

## Data step and amendment A (what changed before any rule position)

- P1's government-stocks section is not equity (220,072 rows, complete): it is
  the bond pool of p1-bonds-1. The equities are the ordinary shares of Railways, Banks and Misc.
- P1's cleaned type table has exactly 1,048,575 data rows (Excel's row limit): it is cut. The cut falls on
  the corporate and equity rows: its `Type` matches 87-89% of priced Railways and Banks rows
  but 3.6% of Misc rows. Government bonds are nearly complete in it (215,511 of the government section's
  220,072 id-months; 1,281 of 1,330 ids), so p1-bonds-1's input is not materially affected
  (4,561 id-months, 49 ids missing; not rescored here).
- Amendment A (card, before any rule position): the source id is the security (A1); 1908-01 to
  1914-07 carry the late price in `pricemonthlastday` (A2); a paid-up value printed in one month
  only is not a call (A3); a two-month gap is filled from two-month pairs (A4). Two earlier
  before-scoring passes are disclosed in the card. Coverage after A: 802,182 one-month equity
  pairs, mean 625-1,288 securities a month by decade; dividend yields printed in 0-4% of the
  1869-1879 pairs and 78-86% after (check 3 covers it); share counts too sparse for cap weights
  (26%; 0% in the 1920s), so the indices are equal-weighted, as carded.
- The 1914 closure (no prices 1914-08 to 1914-12) breaks every group: the 1914 fall is not
  scored, and every group restarts with a 12-month warm-up in 1915-1916.
- A smoke run with 4 / 2 worlds (same configuration, nothing changed afterwards) was run once
  before the logged run to test the code path.

## Rows and counts

- `research/tries.md`: 1 before-scoring `note` row and 13 `insure-check` rows (idea
  `p1-stocks-1`): `tsmom12m@p1-stocks-pool` (the pooled equal-weighted index, the card's
  primary row: Sharpe 1.54, worst drawdown 14.7%, 0.58 flips a year), the equal-slot group book
  of the primary and of each check (`*-groupbook`), cash at the BoE rate, and the pool to 1929.
- **Counting proposal (the lead decides):** no new mechanism and no gate (`tsmom12` is the bar
  strategy, already counted); mechanism, gate and bar counts unchanged.
- **Proposed SUMMARY wording** (for the summary lane): add to the stock line "London equities
  1869-1926 (private dataset P1, 27 falls in 10 clusters of 20 sector indices): 10 of 10 clusters; the
  timing gap beats AR-preserving worlds per fall but not per cluster (p 0.11): timing not shown
  (#415)".

## Follow-ups

- DEEPER: `own_vol_70` (and rule X) on the P1 equity pool with #231's paired-Sharpe design: the
  last unspent pre-1927 own-vol stock sample (its own card; the pooled index's smoothness needs a
  stale-price check first).
- DEEPER: a stale-price-robust index (only securities with a month high different from the low,
  or with `lastbusiness` dated in the month) to see whether the timing gap or the autocorrelation
  moves; card the filter before any return.
- DEEPER: the same card on P1's preference shares and debentures (corporate credit 1869-1929),
  the pairing of p1-bonds-1's credit slides with company debt.
- Data: if a complete copy of P1's type table (not cut at Excel's limit) is obtainable by the CoS
  browser agent, the keyword filter for Misc could be replaced by the cleaned `Type`.

## Desktop lead 2026-12-07 (review of PR #415)

- **SUMMARY wording for the next summary lane:** "London equities 1869-1926 (private dataset
  P1): trend lost less in 10/10 clusters; timing beats autocorrelated worlds per fall but not per
  cluster (p 0.11): timing not shown." This replaces the proposed wording above.
- **Follow-ups queued, in this order:** (1) the stale-price check of the P1 equity index (the
  stale-price-robust index above, carded before any return); (2) own-vol (`own_vol_70`, rule X)
  on the P1 equity pool with #231's design. The same card on P1's preference shares and
  debentures is noted only, not queued.
- Review note (description, no rescoring): amendment A4 splits a two-month return into two equal
  halves, so the first filled month carries part of the next month's price move into the signal
  read at its end (a one-month look-ahead in filled months only). On this pool A4 fills 6 group
  runs, all in 1894-12 to 1895-01 (Misc); with the first filled month set to 0 and the second
  carrying the whole two-month return, no rule position changes and the primary's insurance counts, S, G and G_cl are identical
  (the null worlds were not rerun on that variant). Immaterial here; a later card should fill
  the first month of such a run without the next month's price.

Verdict date: 2026-12-08.
