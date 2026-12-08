# Card yale-stocks-1: does trend's crash insurance show timing on London-quoted equities 1869-1926?

Lane `yale-stocks-1`, written 2026-12-08 about 01:00-01:05 UTC, **after the data step and before any
return of this test was computed** (no index level, return, fall count, autocorrelation, rule
position or episode on the pool; the data step reported counts and shares only,
`research/results/yale-stocks-1-data.md`). Branch `yale-stocks-1`, built on `yale-bonds-1`
(PR #399, merged into the branch to reuse its code unchanged). Research only: fake money, data
already in the local cache, no download, no change to the gym, the daily runner or the live
strategies. Train data only (everything is before 1930).

**Data and its terms.** Yale School of Management, International Center for Finance (Yale ICF),
London Investor's Monthly Manual (IMM) section files `Railways_new.csv`, `Banks_new.csv` and
`Misc_new.csv` (browser download of 2026-12-07, pinned as `snaps.MANUAL_YALE_PIN`), plus the
cleaned `Totaldata.csv` (data-wide-2, `snaps.DATA_WIDE2_YALE_PIN`) for its security `Type`. The
owner's ruling of 2026-12-07: non-commercial research use for rule tests, raw files never
committed or redistributed, Yale ICF cited. The zips are streamed; a compact parsed copy is
written into the cache only; only code, this card, the records and derived statistics are
committed. Cite: Yale ICF, London Stock Exchange data (Investor's Monthly Manual), International
Center for Finance at the Yale School of Management.

**The fourth file is not equity.** `Stocks_new.csv` (the brief's "IMM stocks") is the IMM's
government-stocks section (industry code 1; page headings "Foreign Government Stocks", "Colonial
Government Stocks", "British and Indian Government Stocks"; 220,072 rows, 1,330 ids, complete,
not cut). In the IMM's language "stocks" are funds and loans. It is the bond pool of yale-bonds-1
and is not used here. The equities are the ordinary shares and stocks in the other three sections.

## Question

The stock line of the SUMMARY: "On stocks the insurance is real, and since 1927 the evidence is
timing; on older stock data the timing is not shown" (annual JST 1870-1965 #186/#192, monthly UK
1709-1866 #212, US 1885-1925 #220; all with the autocorrelation caveat of #204). The IMM equity
pool is the largest unspent pre-1927 stock sample (data-wide-2 rank 1): every ordinary share
quoted in London 1869-1929, about 5,100 equity securities (IMM ids, amendment A1), with a crash calendar of its own (1873,
1890 Baring, the 1895-96 mining boom and bust, 1900-01, 1907, 1914, 1920-21) that overlaps
neither the post-1927 calendars nor #231's four markets in construction. **On this pool, does
monthly `tsmom12` lose less than holding in the pool's own falls, and does it avoid more of each
fall than the same exposure would under null worlds that keep each group's autocorrelation, at
the level of single falls and at the level of crash clusters?**

## What had been seen when this was written

- The data step (all of it, `results/yale-stocks-1-data.md`): rows, securities, equity shares,
  pairs by decade and section, yield and share-count coverage by decade, months with 5+
  securities per group, the filter's agreement with Yale's `Type`. No return of any kind.
- yale-bonds-1 (PR #399): its card, code and record (bond pool, verdict "Holds, timing beyond
  autocorrelation" on credit and war slides). Its design is reused here.
- The SUMMARY stock and bond lines; #231's record line (own-vol on independent pre-1927 stocks,
  not shown); data-wide-2's source table.
- General knowledge an agent cannot unlearn: London had sharp falls in 1873-74, 1890, 1896 (the
  "Kaffir" mining bust), 1907, 1914 (the exchange closed from 31 July 1914 to 4 January 1915) and
  1920-21; mining shares were far more volatile than banks or breweries. **Expectation, stated so
  it can be wrong:** the insurance count holds, but monthly group indices built from monthly
  late prices carry positive autocorrelation (stale and thin quotes), which the AR-preserving
  nulls absorb: "Holds only as lower exposure" or "In between" is the most likely verdict.

## Rules tested (the book's rules, unchanged)

- **`tsmom12`, monthly form**, exactly as yale-bonds-1: at the end of month k the group index is
  held in month k+1 if its 12 monthly log total returns dated k-11..k sum to more than 0, else
  cash at 0 (`trend_where_long.signals` via `insure1709.build_seg`, code unchanged); 2 bps a side
  per flip.
- Nothing else is tested. **Rule X (`kfair1.expanding_k_x`) and `own_vol_70` are not in this
  card.** This IMM pool is the last unspent own-vol stock sample (#231), so own-vol on it gets its
  own card and lane (follow-up), with #231's paired-Sharpe design; it is not bundled here.

## Data, equity filter and total-return formula (fixed now)

- **Sections:** Railways (IMM industry 3), Banks (2, banks and insurance) and Misc (4). Misc rows
  under municipal-loan headings (corporations, counties, city loans, public boards) are left out.
- **Equity class:** Yale's cleaned `Type` = "Common Stock" where a `Totaldata.csv` row matches the
  row on IMM id, month and late price (after A2: Railways 87.0%, Banks 88.7% of priced rows; Misc 3.6%,
  because `Totaldata.csv` is cut at Excel's row limit); else the keyword filter in
  `yalestocks1.is_equity` (no preference, debenture, bond, loan, mortgage, guaranteed, annuity,
  rent charge, percent rate, right or option in the description). Where Yale classes, the filter
  calls 74% of Yale's common-stock rows equity and 1.6% of the other rows. Check 5 uses the filter
  alone.
- **Security:** one IMM id plus one description (an id can carry several lines).
- **Pairs:** two consecutive calendar months with a positive `pricemonthlate`; the same paid-up
  amount in both (a call on partly paid shares is not a return); price relative inside [1/3, 3]
  (outside is a unit change or a typo); a security quoted twice in a month is left out that month.
- **Monthly total return:** r = P_t / P_(t-1) - 1 + y_(t-1) / 12, with y the printed yield on
  investment at the late price (pounds, shillings and pence per 100, as a fraction a year; above
  25% treated as missing), carried forward at most 12 months when the next print is missing; no
  income where none was printed. **Known bias, stated now:** yields are printed in 0-4% of the
  1869-1879 pairs and 78-86% after, so the 1870s are close to price only, which lowers holding
  returns there by about the dividend yield and makes the trend signal leave more often in that
  decade. Check 2 (price only throughout) and check 3 (1880-1926 only) bound it.
- **Weighting: equal weights.** Share counts exist for 26% of the pairs overall (after A1) and 0% in the
  1920s, so cap weights cannot be built over the span. Each group month: the equal-weighted mean of
  the securities' simple total returns (monthly rebalanced), chained. **A month counts only with
  at least 5 securities**; a month with fewer breaks the series. Check 4 uses the median
  (yale-bonds-1's construction).
- **Groups (the series of the pool):** section x IMM page heading, by the fixed map in
  `yalestocks1.group_of`: Banks: banks, insurance; Railways: mixed list (to 1894), British,
  American, Indian, colonial, foreign, other; Misc: mines, breweries, trusts, land and finance,
  iron coal and steel, tramways, telegraphs, electric, gas and water, shipping and docks,
  plantations and oil, other. 21 groups, 20 with 5+ securities in some month.
- **Months:** 1869-01 to 1926-12 (first return 1869-02), as yale-bonds-1 and #231 (before the
  post-1927 calendars). 1927-1929 is check 10 only.
- **Segments:** maximal runs of counted months of a group; 12 warm-up months, at least 60 scored
  months (`insure1709.MIN_SCORED`), else dropped. The 1914 closure breaks every group.
- **Sections and pool (description):** the same construction over each whole section and over all
  equity (the pooled index), used in check 9 and in the `tries.md` primary row.

## The pool's own crash calendar (fixed now, from holding levels only)

As yale-bonds-1, unchanged: on each group segment's holding total-return index, confirmed falls by
`insure1.zigzag` with fall d and rise d; effective falls = linked clusters (`insure1.link`, single
linkage on overlapping [peak, trough] windows across groups). **Threshold d:** ladder 25%, 20%,
15%, 10%, 7.5%, 5%; d = the largest rung with at least 10 linked clusters; the last rung if none.
These counts (falls, linked clusters, groups with a fall, per rung) and each segment's lag-1 acf
are computed, committed and pushed **before any rule position exists**. No external anchor.

## Statistics (yale-bonds-1's code, plus a cluster-level timing test)

- Per fall: I, B, N, C, S, the tie rule and the premium P as yale-bonds-1.
- **Insurance (decisive):** sign test and bootstrap (10,000 draws, seed 0) on linked clusters
  (each cluster's mean I) **and** on single falls; passes only if all four p < 0.05.
- **Timing gap, single falls (decisive):** G = mean per-fall S of the rule minus the mean over
  1,000 common rotations of the mean per-fall S; AR1 and BB worlds (1,000 each, seeds 0 and 1,
  each segment's own mean, sd and lag-1 acf / own returns in blocks of mean 3 months, 200 rotations
  a world); p_null = the larger of the two p.
- **Timing gap, clusters (decisive, new):** per linked cluster c, g_c = the mean over its falls of
  (S of the rule minus the mean S over the rotations); G_cl = mean of g_c (each cluster weight 1).
  (a) Against the same AR1 and BB worlds, each world's G_cl on its own linked clusters:
  p_null_cl = the larger of the two p. (b) Cluster resampling: `insure1.boot` on the g_c (10,000
  draws of whole clusters with replacement, seed 0): p_boot_cl = share of resampled means <= 0.
- **Description, never deciding:** fixed exposure S_fix, rotation p_rot, cluster-mean S of rule,
  fixed and random dates, calm drag, per-group and per-fall tables, iid reference null.

## Verdict (primary)

| Outcome | When |
|---|---|
| **Holds, timing beyond autocorrelation ("not exposure only")** | insurance passes, S_rule > S_fix, p_null < 0.05, p_null_cl < 0.05 **and** p_boot_cl < 0.05 |
| **In between** | insurance passes, S_rule > S_fix, not the first row, and p_null < 0.10 and p_null_cl < 0.10 |
| **Holds only as lower exposure** | insurance passes, otherwise |
| **Does not hold** | insurance fails, with at least 8 linked clusters with I != 0 |
| **Too few falls** | fewer than 8 linked clusters with I != 0 |

Qualifiers, always reported (as yale-bonds-1): "at the claimed strength" if at least 0.80 of the
clusters have I > 0; "kept" if N passes both tests on clusters, else "handed back in the
rebound"; "cheaper than holding less" if P < P_fix. A timing verdict that turns into "lower
exposure" under check 2, check 3 or check 7 is reported as **fragile** beside the verdict.
**Kill reading for the SUMMARY claim:** "Holds only as lower exposure" or worse keeps "on older
stock data the timing is not shown", now on the largest pre-1927 stock pool scored.

## Checks (description, each a `tries.md` row; nulls at 200 worlds each)

1. Cash at the Bank of England discount rate when out (yale-bonds-1's check 1 source).
2. Price only (no dividend income) for every security.
3. Income-complete era: months 1880-01 to 1926-12 only.
4. Median instead of the equal-weighted mean in every group month.
5. Keyword filter alone (no Yale `Type`).
6. Thresholds: the next larger and the next smaller rung.
7. Stale check: signal one month older (`build_seg` lag 1).
8. Eras: segments cut at 1869-1899 and 1899-1926.
9. Sections and pool as single series: `tsmom12` against holding on the pooled index and on each
   section index; falls of each by the ladder rule (largest rung with at least 5 falls); I per
   fall, sign test (yale-bonds-1's check 9 rule).
10. Span to 1929-12 (the London side of 1929), same rules.

## Bar, rows and counts

Not a pick: no rule is selected, nothing is tuned, one configuration decides. `tries.md` (kind
`insure-check`, idea `yale-stocks-1`): a before-scoring `note` row with the threshold counts, one
row for the primary (`tsmom12m@yale-stocks-pool`: Sharpe, total return, worst drawdown and flips
a year of `tsmom12` on the pooled equal-weighted index, cash at 0), one row per check. Rotations,
null worlds and the fixed control get no rows. Counting proposal (the lead decides): no new
mechanism and no gate (`tsmom12` is the bar strategy, already counted); counts unchanged.

## Amendment A (2026-12-08 01:05-01:10 UTC, before any rule position; pushed before the run)

The first before-scoring pass (holding levels only: segment list, lag-1 acf, fall and cluster
counts on the ladder; no rule position, episode score or test) showed every group broken at
1888-01, 1894-11 and 1907-12 to 1916-03. Two loader faults, found by counts only:

- **A1, security key.** The IMM `id` is unique within a month in every section file (0 duplicate
  id-months), but the card keyed a security by id plus description, and the transcribed
  descriptions change spelling over time (hundreds of ids in some months, e.g. 1883-01), which
  broke pairs. A security is now the section plus the IMM id alone. The equity class stays per
  row (a pair needs both rows equity).
- **A2, price column.** From 1908-01 to 1914-07 the files carry the month's late price in
  `pricemonthlastday` and leave `pricemonthlate` empty (Banks: 0.00 filled against 0.97-1.00).
  The price is now `pricemonthlate`, else `pricemonthlastday`.

A second before-scoring pass with A1 and A2 (holding levels only, never committed; its note row
was written locally and removed before any commit) still broke most groups at 1888-02 and the
Misc groups at 1894-12 to 1895-01; counts only showed why:

- **A3, paid-up rule.** In 1888-02 the paid-up amount is printed in one of the two months only
  for most securities (1,081 securities priced in both 1888-01 and 1888-02, 94 valid pairs). A
  call is now a change between two printed paid-up values; a value printed in one month only is
  not a change.
- **A4, two-month gaps.** In 1894-12 the Misc file carries about half its usual rows (633
  against 1,617). A run of exactly two uncounted group months between counted months is now
  filled from two-month pairs (a security priced in the month before the run and in its last
  month, same rules, at least 5 securities): their equal-weighted mean two-month total return,
  split into two equal geometric halves. Any other uncounted month still breaks the series (the
  1914 closure breaks every group: no prices 1914-08 to 1914-12).

Pass 2 counts (A1 and A2): 25/20/15/10/7.5/5% gave 27:10, 34:10, 65:14, 106:20, 156:25, 257:29
on 53 segments; rung 25%. The counts committed with this amendment (A1-A4) are the deciding ones.

Nothing else changes: equity filter, groups, income, weights, threshold rule, statistics,
verdict table and checks stay as written. The before-scoring counts are recomputed with A1 and A2
and pushed before any rule position. The first pass's counts were never committed; disclosed
here: falls:linked clusters at 25/20/15/10/7.5/5% were 22:8, 29:10 (rung chosen 20%), 53:13,
97:19, 134:22, 220:22 on 50 segments in 20 groups (lag-1 acf median +0.23, 35 of 50 above the
noise line). The data step file is
regenerated with A1 and A2.
