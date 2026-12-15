# p1-bonds-1: does trend's crash insurance show timing on London-quoted sovereign bonds 1869-1926?

Lane `p1-bonds-1`, 2026-12-07 (UTC), PR #399. Research only: fake money,
data already in the local cache (no download), no change to the gym, the daily runner or the
live strategies. Card: [`cards/p1-bonds-1.md`](cards/p1-bonds-1.md) (commit 1f0f7fb, before
any number). Before-scoring threshold counts on holding levels only: commit 7010a58 (pushed
before any rule position was computed). Tables: [`results/p1-bonds-1.md`](results/p1-bonds-1.md).
Code: `lib/p1bonds1.py` (reuses `insure1709`, `insure1` and `insurebonds1` unchanged), tests
`tests/test_p1bonds1.py`.

**Data: private dataset P1** (its sovereign bond file of monthly London quotes, cached locally on
2026-11-25; the code reads its location from the private registry, `datasets.toml` under
`private_dir` of the gitignored `local.toml`). Redacted 2026-12-08 under the owner's data rule
(CoS 05:36 UTC): P1 is never named on GitHub, and the lane id is now `p1-bonds-1`. Used under the
owner's ruling of 2026-12-07: non-commercial research use; the raw file is never committed or redistributed; only code, the
card, this record and derived statistics (counts, shares, p-values, fall dates and depths of
country indices) are committed. Check 1's short rate: Bank of England, "A millennium of
macroeconomic data" v3.1 (not OGL; free to download; the Bank's website terms allow personal or internal non-commercial use; no series republished), read from jst-autocorr-2's cache.

## The answer on one screen

**By the card: "Holds, timing beyond autocorrelation (not exposure only)"; at the claimed
strength, handed back in the rebound, cheaper than holding less.** This is the first bond sample
where trend's insurance is more than lower exposure. On 54 segments of sterling government-bond
indices in 31 borrowing countries (10,795 country-months, 1870-1926), the pool's own calendar at
d = 20% (fixed from holding counts before any rule position) has 41 falls in 13 linked
clusters. Monthly `tsmom12` lost less than holding in **12 of 13 clusters** (the 13th is a
one-month tie: sign p 0.0002, bootstrap p 0.000) and in 34 of 41 falls (5 ties). Per fall it avoided
**0.56** of the loss against **0.30** for the same exposure held fixed and 0.27 at random dates.
The gap G = +0.286 is far beyond every null: AR(1) worlds median +0.049 (95th percentile about
+0.12), block-bootstrap worlds +0.061 (about +0.16), p 0.000 in 1,000 worlds each. **Every
card check keeps the verdict** except the 1899-1926 era (4 clusters: "Too few falls"). That
includes price only, coupon only with a printed yield, new countries only, a one-month-older
signal and both neighbouring thresholds. So none of the card's fragility flags is raised.

| Run | d | Falls / clusters | Clusters I > 0 | Falls I > 0 / ties | S rule / fixed / random | Gap G | p AR1 / BB (worlds) | Verdict |
|---|---:|---|---|---|---|---:|---|---|
| **Primary** | 20% | 41 / 13 | **12 of 13** | 34 / 5 of 41 | **0.56 / 0.30 / 0.27** | **+0.286** | **0.000 / 0.000 (1,000)** | **Holds, timing beyond autocorrelation** |
| 2: price only | 15% | 79 / 10 | 9 of 10 | 71 / 6 of 79 | 0.70 / 0.50 / 0.47 | +0.227 | 0.000 / 0.000 (200) | same |
| 3: coupon only with a printed yield | 15% | 70 / 11 | 10 of 11 | 63 / 4 of 70 | 0.64 / 0.37 / 0.33 | +0.293 | 0.000 / 0.000 | same |
| 4: thin months kept (1+ security) | 25% | 112 / 15 | 10 of 15 | 92 / 16 of 112 | 0.51 / 0.28 / 0.25 | +0.261 | 0.000 / 0.000 | same |
| 5: new countries only (no JST-16, no US) | 20% | 31 / 11 | 10 of 11 | 25 / 5 of 31 | 0.59 / 0.23 / 0.21 | +0.379 | 0.000 / 0.000 | same |
| 6: d = 25% | 25% | 29 / 9 | 9 of 9 | 27 / 1 of 29 | 0.62 / 0.30 / 0.27 | +0.347 | 0.000 / 0.005 | same |
| 6: d = 15% | 15% | 59 / 16 | 15 of 16 | 49 / 7 of 59 | 0.54 / 0.27 / 0.24 | +0.293 | 0.000 / 0.000 | same |
| 7: signal one month older | 20% | 41 / 13 | 12 of 13 | 34 / 4 of 41 | 0.58 / 0.30 / 0.28 | +0.297 | 0.000 / 0.000 | same |
| 8a: 1869-1899 | 20% | 24 / 9 | 8 of 9 | 19 / 4 of 24 | 0.59 / 0.23 / 0.20 | +0.384 | 0.000 / 0.000 | same |
| 8b: 1899-1926 | 20% | 17 / 4 | 4 of 4 | 15 / 1 of 17 | 0.53 / 0.44 / 0.39 | +0.148 | 0.150 / 0.135 | Too few falls |

(Rule: at each month-end, hold the country's sterling bond total-return index next month if its
12-month log change is above 0, else cash at 0; 2 bps a side. Country index = chained median of
the monthly total returns (price plus c/12) of that country's sterling government loans, months
with at least 3 priced loans. S = share of the fall's log loss avoided. Clusters = single
linkage of overlapping [peak, trough] windows across countries, the pool's own calendar. Gap G =
mean per-fall S of the rule minus the mean over 1,000 random rotations of its positions. AR1 /
BB = share of synthetic worlds (each segment's own mean, sd and lag-1 acf; or its own returns
in 3-month blocks), run through the same rule and fall rule, with G at least the observed one.
Checks 2-4 apply the card's threshold rule to their own indices. Full tables, every fall and the
before-scoring table: `results/p1-bonds-1.md`.)

- **What the falls are.** Defaults, wars and the post-war inflation, by borrower: Costa Rica
  1873-74, the 1875-77 cluster (Turkey, Egypt, Hungary, Russia, Argentina, Costa Rica; 9
  falls), Chile and Turkey 1878-79, Egypt 1881-82, the Baring years 1890-92 (Argentina, Brazil,
  Chile, Greece), Greece and Mexico 1892-94, Brazil, Chile and Greece 1895-98, and 1916-23
  (14 falls in 10 countries, from Russia's repudiation and Greece to the Nordic and Dutch loans
  during the post-war rise in yields), then France 1923-26 (three falls of the franc years).
  Mean depth 21-47%. These are credit and war slides, not the rate-driven falls of #219 and
  #225.
- **Where it works: slow slides.** 34 of the 41 falls took more than 3 months; the rule lost less
  in 32 of them (mean S 0.62). Of the 7 falls of 3 months or less it lost less in 2 (mean S
  0.29). One-month falls (Turkey 1870, Costa Rica 1876, Hungary 1877) are ties or a 2 bp loss,
  as everywhere else; Turkey 1877-03..04 was a one-month fall the rule was already out of (S
  1.00).
- **Not exposure only, and not autocorrelation.** The rule held bonds 86% of the time on
  average; the same exposure held fixed avoids 0.30 of a fall. The rule's 0.56 is above every
  rotation (p_rot 0.000). Lag-1 acf is small in most segments (median +0.03; pooled acf at
  lags 1-12 +0.05, -0.00, -0.00, -0.01, +0.03, +0.10, -0.02, -0.01, +0.08, +0.01, +0.05,
  +0.11), so the AR(1) worlds are nearly iid. Their median G (+0.05) is the fall rule's own
  mechanical gap (stale-checks-1, #225), and the observed +0.29 is about six times that.
- **Handed back.** As on stocks, most of the saving goes in the year after the trough: N > 0 in
  6 of 13 clusters (sign p 0.71). The premium (1.14) is about half that of holding less (2.14),
  so it is cheaper insurance than lower exposure. Calm drag -0.37 log points a year with cash
  at 0. Check 1 (cash at the Bank of England discount rate): 34 of 41 falls lost less, mean S
  0.64.
- **The pool as one book (check 9, description).** An equal-slot book of every scored country
  diversifies the defaults away: its holding index has only 2 falls of 10% (5 of 5%). The
  rule lost less in 4 of 5 at 5% and tied the fifth (Turkey 1870: sign p 0.063). Book Sharpe
  2.02 with the rule against 1.63 holding; worst drawdown 7.3% against 12.9% (cash at 0,
  coupons credited even in default: these book levels flatter both sides).

## Post hoc (written after the results; description, never deciding, no rows)

- **Clustered falls.** The nulls treat falls as independent across countries; they are not
  (two clusters hold 23 of the 41 falls). G weighted by cluster (mean of the 13 cluster means)
  is +0.245 and above 0 in 10 of 13 clusters. Without the two largest clusters it is +0.339
  over the remaining 18 falls. Neither weighting moves G toward the null medians.
- **AAFT surrogates** (insure-bonds-1's description null: each segment's whole autocorrelation
  function and its own return values kept; it also removes part of any real 12-month momentum,
  so it errs against the rule): median G +0.134 (5-95%: +0.044 to +0.219), observed +0.286,
  share of 200 worlds at least as large 0.000.
- **Coupon seasonality.** The pooled acf has small peaks at lags 6 and 12 (+0.10, +0.11). That
  is consistent with prices quoted with accrued interest falling at semiannual ex-coupon months,
  the card's stated dirty-price caveat. The 12-month signal sums every season once, and the
  price-only check (2) has the same verdict.

## How sure

- **Card before numbers, threshold from holding counts.** The card (1f0f7fb) and the counts at
  every rung (7010a58: 41 falls and 13 linked clusters at 20%, the largest rung with at least 10)
  were pushed before any rule position. One configuration decides. One plumbing run with 3
  worlds (2 per check) was seen before the logged run. It used the same configuration and gave
  the same observed rows; only the null p-values were noise at that size. Disclosed here; it
  changed nothing.
- **Effective sample.** 13 clusters, 12 with I != 0, from 31 countries. The decisive timing
  statistic pools 41 falls, and two clusters hold more than half of them. The nulls keep no
  cross-country co-movement, which errs toward "timing shown", as #225 stated. The cluster-weighted and
  leave-two-out readings (post hoc) and the AAFT reference are all far above the null medians. The
  reviewer's cluster-level test (below) resamples whole clusters: the verdict survives it
  against the card's AR1/BB nulls, but with margins of p 0.01-0.05, not 0.000. A p of 0.000 in 1,000 worlds is not a claim of
  that precision: it says the observed G is outside every world drawn.
- **Data.** London sterling quotes of sovereign, colonial and state loans: what a London holder
  earned, not the local market. Chained medians of 3+ loans damp but do not remove redemptions,
  conversions and stale quotes (4 months above 0.4 in log terms in the scored primary segments:
  Turkey 3, Costa Rica 1, both default countries;
  check 4 with thin months has implausible book totals, so read it for its fall counts only).
  **P1's file has no government-bond late prices for 1908-1914**: every segment ends in 1907
  and restarts in 1915 (scored from 1916-03). So 1914 is not in the sample. Defaulted loans are
  credited their nominal coupon in the primary. Price only and the printed-yield flag are the
  bounds, and both keep the verdict.
- **Independence from what was scored.** 1870-1926 overlaps the US bond register and #225's annual
  JST local-market bond returns for 15 of the 31 countries. Check 5 drops the 16 JST countries and
  the US and keeps the verdict (10 of 11 clusters, G +0.379). The falls themselves are London credit
  events, a calendar no record has scored.
- **What it is and is not.** The monthly `tsmom12` exit, unchanged. Its timing beats random
  dates and AR-preserving worlds on **sovereign credit and war slides**. It says nothing new
  about the rate-driven falls of safe government bonds, where #219 and #225 found exposure only.
  The two readings do not conflict: the bond line should read "exposure only on rate falls;
  timing on credit falls".
- Rule X does not apply: no own-vol book is scored (card). Not a pick; nothing changes for the
  live rule. The project bar (`register/BAR.md`) is quoted for scale only and no gate id was
  taken.

## Review: cluster-level test (independent reviewer, 2026-12-08; description, after the results)

The card's nulls draw each country independently, while two clusters hold 23 of the 41 falls.
The reviewer treated the 13 linked clusters as the units: per-fall gap g = S_rule minus the mean
S over the 1,000 rotations, averaged within each cluster; the null worlds re-run with 1,000
worlds each (AR1 seed 0, BB seed 1, AAFT seed 3, as in `null_gaps` and `posthoc`); a cluster
bootstrap (20,000 draws of 13 clusters with replacement, seed 11) of G fall-weighted (the card's
G) and cluster-weighted (mean of cluster means). Combined p = share of draws where (bootstrap G
minus observed G) plus a random null world's G reaches the observed G (cluster uncertainty on
the observed side, the null's spread on the other). Reviewer's script, not committed; every
input is in this module.

| Run | Clusters with g > 0 | g above BB median (sign p) | Cluster bootstrap 5% (fall-wt / cluster-wt) | Combined p vs AR1 / BB / AAFT, fall-weighted | Same, cluster-weighted |
|---|---|---|---|---|---|
| Primary (d 20%, 13 clusters) | 10 of 13 | 10 of 13 (0.046) | +0.19 / +0.09 | 0.003 / 0.008 / 0.048 | 0.024 / 0.044 / 0.154 |
| Check 7, signal one month older | 11 of 13 | 11 of 13 (0.011) | +0.20 / +0.17 | 0.000 / 0.001 / 0.021 | 0.001 / 0.002 / 0.027 |
| Check 2, price only (card rule: d 15%, 10 clusters) | 6 of 10 | 6 of 10 (0.38) | +0.11 / -0.11 | 0.000 / 0.000 / 0.001 | 0.21 / 0.28 / 0.48 |
| Price only at d 20% (7 clusters) | 5 of 7 | 5 of 7 (0.23) | +0.17 / -0.09 | 0.000 / 0.000 / 0.001 | 0.15 / 0.19 / 0.35 |

Null medians / 95th percentiles of G, primary: AR1 +0.049 / +0.124, BB +0.061 / +0.157, AAFT
+0.134 / +0.225. Leaving out any one cluster, primary G stays between +0.25 and +0.34.

- **Primary: holds at the cluster level against the card's deciding nulls (AR1, BB), thinly.**
  All three cluster-level readings are below 0.05; the equal-weight ones only just (0.046,
  0.044). Against AAFT (post hoc, whole acf kept) only the fall-weighted reading passes.
- **Price only is weaker at the cluster level.** Without coupons the falls merge into fewer,
  bigger clusters (7-10), and at equal cluster weights the timing is not significant (two or
  three clusters have g at or below -0.3). Fall-weighted it still passes. So the
  card's "price only keeps the verdict" holds for the card's test, not for an equal-weight
  cluster test.
- **Coupons on defaulted loans do not flatter the rule's timing.** The primary's 41 falls scored
  on price-only returns (same peak and trough months): S rule / fixed / rotations 0.83 / 0.53 /
  0.51, G +0.323 (primary +0.286). On price only's own calendar G shrinks to +0.227 (d 15%) or
  +0.266 (d 20%), mostly because the calendar changes.
- Reading: "timing beyond autocorrelation" stands on the card's test and survives cluster
  resampling, but 13 clusters carry it and the cluster-level p is 0.01-0.05. The
  cross-country joint-resampling null is the follow-up that decides how much is left.

## What it adds to the SUMMARY claim

Proposed wording (for the summary lane): "On London-quoted sovereign bonds 1870-1926 (private
dataset P1, 31 borrowers, falls of 20%+ that are defaults, wars and the post-war
inflation), `tsmom12` lost less than holding in 12 of 13 clustered falls. It avoided 0.56 of
each fall against 0.30 for the same exposure, far beyond AR(1), block-bootstrap and AAFT worlds
(G +0.29 against medians +0.05 to +0.13). The verdict survives price only, a default flag, new
countries only and a one-month-older signal. Bond insurance is exposure only on rate-driven
falls (#219, #225) but shows timing on credit slides, as on stocks; as on stocks, it is handed
back in the rebound (#399)."

**Lead's call after review (applied by the summary lane):** the SUMMARY bond line becomes "Bond
insurance: exposure only on rate-driven falls (#219, #225); on 1870-1926 sovereign credit slides
(private dataset P1, 13 clusters) trend shows timing beyond autocorrelation, handed back in the rebound
(#399)". One sample, a sterling holder, 13 clusters, cluster-level p 0.01-0.05 (review above).

## Counting proposal (the lead decides)

`tsmom12` is the bar strategy, already counted: **no new mechanism, no gate; the counts stay as
on main** (139 mechanisms, 30 tested by a strategy, 105 gates after #411, bar
0.10 / 139 = 0.00072, when main was merged into this branch). **Lead's call: counts unchanged**
(`tsmom12` is the bar strategy). The rows are `insure-check` rows: one before-scoring
note, the primary and 10 check rows (logged under the old lane id; a naming note row of 2026-12-08 points them to `p1-bonds-1`).

## Follow-ups

- DEEPER (methods), FIRST (lead's call): a cross-country joint-resampling null that keeps the
  co-movement of falls (resample calendar months jointly across countries). The pooled nulls
  treat falls as independent; the review's cluster-level p of 0.01-0.05 makes this the check
  that decides how much timing is left.
- DEEPER: the same card on P1's **corporate and railway bonds** (the file has 364k
  corporate-bond rows; P1's railway file is now cached too). Does the timing on credit
  slides hold for private credit, or only for sovereigns? Card first, and a calendar from that
  pool's own falls.
- DEEPER: split the sovereign pool by **default status**, with a hindsight-free default list
  dated as London knew it, for example notes printed in the source or the Council of Foreign Bondholders reports.
  Is the timing all in default slides, or also in war and inflation falls of non-defaulters?
- WIDER: `e4` and own-vol (rule X) on this pool, each with its own card. own-vol was killed on
  rate-driven bonds (#159); credit slides are a different test.

## Logged

`tries.md`: 12 rows logged 2026-12-07 under the old lane id, plus a naming note row of 2026-12-08 (idea `p1-bonds-1`) that points them to private dataset P1. One `note` (the before-scoring counts) and 11
`insure-check` rows: the primary (`tsmom12m@p1-bonds-pool`, statistics of check 9's
equal-slot book), checks 2-8 and the cash-at-discount book (check 1). Null worlds, rotations,
the fixed control and the post hoc descriptions are re-scorings: no rows. No download.
