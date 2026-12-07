# Card yale-bonds-1: does trend's crash insurance show timing on London-quoted sovereign bonds 1869-1926?

Lane `yale-bonds-1`, written 2026-12-07 21:15-21:35 UTC, **before any number of this test was
computed** (no country index, return, fall count, autocorrelation, rule position or episode on
the pool). Branch `yale-bonds-1`. Research only: fake money, data already in the local cache,
no download, no change to the gym, the daily runner or the live strategies. Train data only
(everything is before 1927).

**Data and its terms.** Yale School of Management, International Center for Finance (Yale ICF),
London Investor's Monthly Manual (IMM) clean file `Totaldata.csv` (cached by data-wide-2 on
2026-11-25, pinned as `snaps.YALE_IMM_PIN`). Yale ICF supplies the data for academic research
only; commercial use or redistribution is prohibited without the authors' and Yale ICF's
authorization. The owner's ruling of 2026-12-07: non-commercial research use for rule tests is
allowed, raw files are never committed or redistributed, Yale ICF is cited. So the raw file stays
in the cache; only code, this card, the record and derived summary statistics (counts, shares,
p-values, per-fall dates and depths of country indices) are committed. Cite: Yale ICF, London
Stock Exchange data (Investor's Monthly Manual), som.yale.edu, International Center for Finance
at the Yale School of Management.

## Question

The bond line of the SUMMARY: "On bonds and floating currencies no timing is shown: where the
insurance holds, it is what holding less gives" (Norway and consols #219, floating FX #222, JST
annual bonds in 14 countries #225). Those rest on few falls (11, 10 and 12 effective). The IMM
pool is the largest unspent bond sample (data-wide-2 rank 1): every government loan quoted in
London 1869-1929, about 77 borrowers, with a default-and-war calendar (1875-76 Turkey and
Egypt, Peru, Argentina 1890-91, Greece 1893-97, 1914, 1920-21) that differs from the post-1927
bond samples. **On this pool, does monthly `tsmom12` lose less than holding in the pool's own
falls, and does it avoid more of each fall than the same exposure would under null worlds that
keep each country's autocorrelation (so: not exposure only)?**

## What had been seen when this was written

- data-wide-2 (#206): its record text and source table, including its counts of 25% falls in
  IMM bond indices (82 falls; 32 with 3+ quoted bonds a month; price only, chained medians, all
  years 1869-1929), its list of named defaults, and "62 monthly moves above 40%" in the thin
  indices. Not seen: any return, autocorrelation, threshold count below 25%, or anything with a
  coupon in it.
- insure-bonds-1 (#219), insure-jstbonds-1 (#225) and their cards and results; the SUMMARY bond
  bullet; #222's one-line result. Their design is reused here (below).
- The raw file's structure only (lane `yale-bonds-1`, this session, no prices aggregated):
  Totaldata has 216,458 government-bond rows; 207,492 are quoted in sterling (GBP), the rest in
  USD, INR, ATS, DEM, ARS and others; 99.4% of the names carry a coupon as "x.xx%" ("Venezuela
  1.50% Bond"); `CapitalPar` is 100 or blank for 99% of the sterling rows (median late price
  101.5 and 88: quoted per 100 nominal), a few odd par values (16, 10, 102.5, ...) look quoted
  per bond; `YieldInvt` is filled in 75% of the rows; columns `PriceMonthLate`, `Redeemable`,
  `AmntLoanUnredeemed` exist.
- General knowledge an agent cannot unlearn: many of these borrowers defaulted, some more than
  once; defaulted loans traded far below par and often paid nothing for years; sterling was on
  gold until 1914 and floated 1919-1925; the London exchange closed August-December 1914.
  **Expectation, stated so it can be wrong:** the insurance count holds (bond falls of this
  pool are mostly slow default-and-war slides), but the timing does not beat AR-preserving
  nulls: "Holds only as lower exposure" is the most likely verdict, then "In between".

## Rules tested (the book's rules, unchanged)

- **`tsmom12`, monthly form**, exactly as insure-1709-1, insure-bonds-1 and the gym's bond
  convention: at the end of month k the country index is held in month k+1 if its 12 monthly
  log total returns dated k-11..k sum to more than 0, else cash at 0 (`trend_where_long.signals`
  via `insure1709.build_seg`, code unchanged); 2 bps a side per flip.
- Nothing else is tested. **Rule X (`kfair1.expanding_k_x`) does not apply**: it is the k rule
  for own-vol books (protocol, 2026-12-02), and no own-vol book is scored here. `own_vol_70` on
  this pool is a follow-up, not this card (#159 already killed own-vol on bonds and currencies).

## Data and total-return formula (fixed now)

- **Securities:** rows with `Type` = "Government Bond", `Currency` = "GBP" (a London holder's
  sterling return; no currency conversion is made because no non-sterling quote is used),
  `CapitalPar` 100 or blank (quoted per 100 nominal; the 1% with other par values are dropped),
  a coupon parsed from the name (the first "x%" in `Name`; the 0.6% without one are dropped),
  `ISO` not blank and not GBR (UK government stocks: consols were scored 1867-1926 by #219).
  Colonial, state and provincial government loans count under their ISO code, as data-wide-2
  counted them.
- **Months:** 1869-01 to 1926-12 (first return 1869-02). 1927-1929 is left out (the post-1927
  bond and stock calendars); nothing after 1926-12 is parsed by the scoring code.
- **Per-security monthly total return (primary):** for two consecutive calendar months with a
  positive `PriceMonthLate`, r = (P_t + c/12) / P_(t-1) - 1, c the coupon in % of the 100
  nominal: the price change plus one month of the nominal coupon. Prices may be quoted with or
  without accrued interest; over a year both give the price change plus the coupon (if dirty,
  the accrual is in the price and drops at the ex-coupon month; then a month here can carry a
  small spurious dip, damped by the median). **Known bias, stated now:** a loan in default pays
  no coupon, and this formula still credits it. Check 2 (price only) is the lower bound; check
  3 credits the coupon only in months where the IMM prints a yield (`YieldInvt` filled), a rough
  default flag that is not documented as such.
- **Country index:** for each ISO and month, the median of the log total returns of that
  country's securities with a pair in that month, chained (data-wide-2's construction, with the
  coupon added). **A month counts only with at least 3 such securities** (data-wide-2's "3+
  quoted bonds" rule, against stale and thin quotes); a month with fewer breaks the series.
- **Segments:** maximal runs of consecutive counted months; 12 warm-up months, at least 60
  scored months (`insure1709.MIN_SCORED`), else dropped. One country can have several segments.

## The pool's own crash calendar (fixed now, from the pool's drawdowns only)

- **Falls:** on each segment's holding total-return index, confirmed falls by
  `insure1.zigzag` with fall d and rise d (only confirmed troughs count).
- **Effective falls = linked clusters:** `insure1.link` over all falls of the pool (single
  linkage on overlapping [peak, trough] windows, across countries). This is the pool's crash
  calendar: no US-equity or other external anchor is used.
- **Threshold d (the only data-dependent choice, a rule on holding levels alone):** ladder 25%,
  20%, 15%, 10%, 7.5%, 5%; d = the **largest rung with at least 10 linked clusters**; the last
  rung if none. These counts (falls, linked clusters, countries with a fall, per rung) are
  computed, committed and pushed **before any rule position exists**. Check 6 uses the next
  larger and next smaller rung.

## Statistics (insure-1 / insure-1709-1 / insure-jstbonds-1, code reused)

- Per fall: insurance I (rule minus holding, log points, peak to trough), rebound B (12 months
  after the trough, cut at the next peak), net N = I + B, calm C; S = I / |holding's log change|.
  |I| < 1e-9 is set to 0 (insure-bonds-1's tie rule). Premium P = -(sum B + C) / sum I.
- **Insurance (decisive):** on the linked clusters (each cluster's mean I) and on the single
  falls: `insure1.sign_test` (ties dropped, one-sided) and `insure1.boot` (10,000 draws, seed 0).
  Passes only if **both** p < 0.05 on clusters **and** on falls. Headline: clusters with I > 0
  out of all clusters, ties against.
- **Timing gap (decisive):** G = mean per-fall S of the rule minus the mean over 1,000 common
  rotations of the positions (offset uniform on [12, L_max - 12], seed 0) of the mean per-fall S.
  Before 1966 a pooled timing test needs a null that keeps the autocorrelation (#204), so the
  decision is on **AR-preserving worlds**: 1,000 worlds each, every world run through the same
  rule, zigzag at d, scoring and 200 rotations; p = share of worlds with G at least the observed.
  - **AR1:** Gaussian AR(1) monthly log returns, each country segment's own mean, sd and lag-1
    acf (`insure1709.ar1_path`, one "period" per segment), seed 0.
  - **BB:** stationary block bootstrap of each segment's own monthly log returns, mean block 3
    months (`insure1709.bb_path`), seed 1.
  - **p_null = the larger of the two.** Reference (description): iid Gaussian, seed 2.
- **Description, never deciding:** fixed exposure S_fix (each segment's mean position, no
  costs); rotation p_rot; cluster-mean S of rule, fixed and random dates; calm drag; per-country
  and per-fall tables; lag-1 acf per segment before scoring.

## Verdict (primary)

| Outcome | When |
|---|---|
| **Holds, timing beyond autocorrelation ("not exposure only")** | insurance passes, p_null < 0.05, **and** S_rule > S_fix (per fall) |
| **In between** | insurance passes, 0.05 <= p_null < 0.10, and S_rule > S_fix |
| **Holds only as lower exposure** | insurance passes, otherwise |
| **Does not hold** | insurance fails, with at least 8 linked clusters with I != 0 |
| **Too few falls** | fewer than 8 linked clusters with I != 0 |

Qualifiers, always reported: "at the claimed strength" if the cluster headline share is at least
0.80, else "weaker than claimed"; "kept" if N passes both tests on clusters, else "handed back
in the rebound"; "cheaper than holding less" if P < P_fix.

**What would count as "not exposure only":** the first row of the table. A "timing" verdict that
turns into "lower exposure" under check 2 (price only), check 3 (default flag) or check 7 (signal
one month older) is reported as **fragile** in the record, beside the verdict (it does not change
the card's verdict). **Kill reading for the SUMMARY claim:** "Holds only as lower exposure" or
worse means the bond line stays "exposure only", now on the largest bond pool scored.

## Checks (description, each a `tries.md` row; nulls at 200 worlds each)

1. Cash at the Bank of England discount rate when out (BoE millennium spliced discount rate on
   prime short-term paper, jst-autocorr-2's cached long CSV, `rate/1200` a month).
2. Price only (no coupon) for every security.
3. Coupon credited only in months with a printed `YieldInvt` (default flag).
4. Thin months kept: at least 1 security a month instead of 3.
5. New countries only: the primary without the 16 JST R6 countries and the US (their 1871-1926
   bond calendar overlaps #225's annual local-market returns and the US register).
6. Thresholds: the next larger and the next smaller rung of the ladder.
7. Stale check: signal one month older (`build_seg` lag 1).
8. Eras: falls in segments cut at 1869-1899 and 1899-1926 (1899 warms the second era up).
9. The pool as one book (description): an equal-slot book over the countries scored each month
   (monthly rebalanced), `tsmom12` per country against holding every country; falls of the
   book's holding index by the same ladder rule (largest rung with at least 5 falls); I per fall,
   sign test only.

## Bar, rows and counts

Not a pick: no rule is selected, nothing is tuned, one configuration decides. The project-wide
bar (`register/BAR.md`) is quoted for scale only. `tries.md` (kind `insure-check`, idea
`yale-bonds-1`): a before-scoring `note` row with the threshold counts, one row for the primary
(`tsmom12m@yale-bonds-pool`: Sharpe, total return, worst drawdown and flips a country-year of the
equal-slot book of check 9, cash at 0), one row per check. Rotations, null worlds and the fixed
control are re-scorings and get no rows. Counting proposal (the lead decides): no new mechanism
and no gate (`tsmom12` is the bar strategy, already counted); the mechanism, gate and bar counts
are unchanged.
