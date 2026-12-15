# Card p1-credit-bonds-1: does trend's timing on credit slides hold for private credit (London-listed corporate and railway bonds 1869-1926)?

Lane `p1-credit-bonds-1`, written 2026-12-09 19:30-20:10 UTC, **before any number of this test was
computed** (no country index level, return, fall count, autocorrelation, rule position or episode
on this pool). Draft PR #565. Research only: fake money, data already in the local cache, no
download, no change to the gym, the daily runner or the live strategies. Train data only
(everything is before 1927). Follow-up 2 of `research/p1-bonds-1.md` (DEEPER).

**Data and its terms.** Private dataset P1 (plain words: "London-listed corporate and railway
bonds 1869-1929 (P1)"), the same all-securities file whose sovereign rows p1-bonds-1 (#399) scored;
its location is read from the private registry (`datasets.toml`, `[P1] bonds_zip` /
`bonds_member`, through `private_dir` of the gitignored `local.toml`). Non-commercial research use
under the owner's ruling of 2026-12-07; the raw file is never committed or redistributed; agents
see statistics only (LICENSED DATA RULE). Only code, this card, the record and derived statistics
(counts, shares, p-values, per-fall dates and depths of country indices) are committed. Check 1's
short rate: Bank of England, "A millennium of macroeconomic data" v3.1 (not OGL; free to download; the Bank's website terms allow personal or internal non-commercial use; no series republished),
jst-autocorr-2's cache, as in p1-bonds-1.

## Question

p1-bonds-1 found that monthly `tsmom12` lost less than holding in 12 of 13 clustered falls of
London-quoted sovereign bonds 1870-1926 and avoided 0.56 of each fall against 0.30 for the same
exposure, far beyond AR(1) and block-bootstrap worlds (G +0.286, p 0.000), also with countries
drawn jointly (#456, p_J 0.000), handed back in the rebound. Its reading: "timing on credit falls,
exposure only on rate falls". **Does the same timing show on private credit: the sterling corporate
bonds (mostly railway debentures and bonds) of the same file, grouped by the country the borrower
operates in, with a crash calendar from this pool's own falls?** Same rule, same statistics, same
nulls (per-segment AR(1) and block bootstrap; the joint nulls of #456), same checks 1-9.

## What had been seen when this was written

- p1-bonds-1's card, record and results (#399), p1-joint-null-1's card and record (#456),
  p1-stocks-1's record and its review note on amendment A4, and their code. So the sovereign
  pool's calendar, falls and verdicts are known; this pool's are not.
- **Structure of the file's corporate-bond rows (this lane, counts only; no price aggregated into
  a return or level, no rule position):**
  - Rows by the file's cleaned `Type`: Corporate Bond 364,115; Common Stock 316,477; Government
    Bond 216,458; Preferred Stock 150,700; Right 723; Warrant 102. Together 1,048,575 rows: the
    file is cut at a spreadsheet row limit. It is ordered in blocks by security id (5,342 ids, no
    id revisited) and its last rows are one equity security's 1895 rows, so the securities after
    the cut are missing whole. The cut is by id order, not by price; which corporate bonds it
    drops is not known (stated as a limitation, below).
  - Corporate bonds by currency: GBP 275,419; USD 85,307 (plus 152 with a lower-case code and 473
    coded "USA"); CAD 2,747; DEM 17. GBP rows by decade: 3,740 (1869), 38,662, 40,901, 48,868,
    48,099, 50,204, 44,945 (1920s).
  - GBP corporate bonds: 1,440 securities; the file's industry code puts 1,307 of them (256,319
    rows, 93%) in one class whose SIC codes are 40xx (railroad transportation), the rest in three
    small classes (finance, insurance, utilities, transit and industrial firms by their SIC codes). So "corporate and railway
    bonds" is, in this file, mostly railway bonds.
  - Coupon "x%" found in the name: 269,226 GBP rows (97.8%).
  - `CapitalPar`: blank 194,752 rows, 100 66,781, 20 7,223, 10 1,168, 50 924, smaller classes
    below. Median late price: blank 88.0, 100 107.0, 20 14.2, 10 11.1, 50 61.0. So blank and 100
    are quoted per 100 nominal; the others per bond (dropped, as in p1-bonds-1).
  - Late price present (GBP corporate rows): 1860s 75%, 1870s 78%, 1880s 92%, 1890s 97%, 1900s
    79%, 1910s 50%, 1920s 99%. The largest countries have at most 610 of the 695 months 1869-02 to
    1926-12 with 3 or more one-month priced pairs: the file has **no late prices 1908-1914** for
    these rows either (as for the sovereigns), so no segment spans 1914.
  - Countries (`ISO`, the country of the borrower's operations): 53 with priced GBP corporate
    bonds (par 100 or blank, coupon found); months with at least 3 one-month priced pairs, from
    most: USA, IND, GBR, CAN 610 each; IRL 606; BRA 562; RUS 557; CUB 549; ARG 535; MEX 436; AUS
    413; URY 381; TUR 379; CHL 375; ITA 373; VEN 306; CRI 304; PHL 300; AUT 284; ESP 281; SWE 227;
    NZL 214; FRA 212; ZWE 181; BOL 166; COL 151; EGY 143; PRY 87; ZAF 84; then GRC 25, BGR 23, BGD
    11 and 21 countries with none. 29 countries have at least 72 such months (the 12 + 60 a
    segment needs, if contiguous). GBR has 517 securities, CAN 132, IND 102, BRA 77, ARG 86.
  - P1's three equity-section files (Railways, Banks, Misc) also carry railway debentures, with
    the 1908-1914 late prices in another column (p1-stocks-1's A2). They are **not** used here:
    their bond rows have no cleaned type (a keyword classifier would be a new design) and they
    overlap this file's railway bonds. Follow-up, below.
- General knowledge an agent cannot unlearn: US railroad bonds defaulted in waves after 1873 and
  1893 (receiverships); Argentine and Uruguayan railway and mortgage paper fell in the Baring
  crisis 1890-91; Brazilian, Mexican and Cuban lines had revolutions and defaults; Russian and
  Turkish railway loans were repudiated or defaulted after 1917-18; British home-railway
  debentures and the government-guaranteed Indian lines traded like high-grade bonds (rate-driven
  falls). **Expectation, stated so it can be wrong:** the insurance holds; the timing gap is
  positive and beats the per-segment nulls, as on the sovereigns, because the foreign railway
  falls are the same slow default slides (Baring, US 1873-78 and 1893-96, 1917-21); but the
  calendar is mixed with rate-driven falls of high-grade lines (GBR, IND, CAN, 1916-20), which
  dilutes it. Most likely "Holds, timing beyond autocorrelation" on G, thinner at the cluster
  level; "In between" next.

## Rule tested (the book's rule, unchanged)

Monthly `tsmom12`, exactly as p1-bonds-1: at the end of month k the country index is held in
month k+1 if its 12 monthly log total returns dated k-11..k sum to more than 0, else cash at 0
(`insure1709.build_seg`, code unchanged); 2 bps a side per flip. Nothing else is tested. Rule X
does not apply (no own-vol book is scored).

## Pool, filters and total-return formula (fixed now, from the counts above)

- **Securities:** rows with `Type` = "Corporate Bond", `Currency` = "GBP" (a London holder's
  sterling return; no conversion, so no non-sterling quote is used), `CapitalPar` 100 or blank
  (quoted per 100 nominal), a coupon parsed from the name (the first "x%", `p1bonds1.coupon_of`;
  2.2% of rows without one are dropped), `ISO` not blank. **All industries** (railways 93% of the
  rows; utilities, finance and industrial bonds are kept: "corporate and railway bonds").
  **GBR is kept** (British companies' bonds; no record has scored them; the sovereign card dropped
  GBR only because consols were scored by #219). Securities are keyed by the file's security id.
- **Issuer groups = countries:** one index per `ISO`, the country of the borrower's operations,
  as the sovereign pool. No issuer-level filter beyond the 3-securities rule.
- **Months:** 1869-01 to 1926-12 (first return 1869-02), as p1-bonds-1.
- **Per-security monthly total return:** for two consecutive calendar months with a positive
  `PriceMonthLate`, log((P_t + c/12) / P_(t-1)), c the coupon in % of 100 nominal (p1-bonds-1's
  formula, with its stated bias: a bond in default is still credited its coupon; check 2 is the
  lower bound, check 3 the printed-yield flag).
- **Country index:** for each ISO and month, the median of those log returns over the securities
  with a pair, chained, a month counting only with at least 3 securities (p1-bonds-1).
- **Stale-price rule (two-month gaps; p1-stocks-1's A4 as its review note asks):** a run of
  exactly two uncounted months m, m+1 between counted months m-1 and m+2 is filled from two-month
  pairs (a security priced in m-1 and m+1, not in m) when at least 3 such securities exist: the
  median of their two-month log total returns log((P_(m+1) + 2c/12) / P_(m-1)) is put **all in
  month m+1**, and month m gets **0** (the index stays flat in m, as a stale quote would leave
  it). So the first filled month never uses the next month's price. Any other uncounted month
  breaks the series. The number of filled runs is reported.
- **Segments:** maximal runs of counted months; 12 warm-up months, at least 60 scored months
  (`insure1709.MIN_SCORED`), else dropped.

## The pool's own crash calendar (fixed now, from holding levels only)

As p1-bonds-1: confirmed falls of each segment's holding index by `insure1.zigzag` (fall d, rise
d); linked clusters by single linkage of overlapping [peak, trough] windows across countries; **d
= the largest rung of 25%, 20%, 15%, 10%, 7.5%, 5% with at least 10 linked clusters**, else the
last rung. The counts per rung (falls, linked clusters, countries with a fall, one-month falls),
the segment table and the number of A4-filled runs are computed, committed and pushed **before
any rule position exists**. **Stop rule (brief):** if the chosen rung has fewer than 5 linked
clusters, the lane stops there ("Too few falls") and scores nothing.

## Statistics and verdict (p1-bonds-1's card, code reused)

- Per fall I, B, N, C, S; premium P; insurance on clusters and on falls (`insure1.sign_test`,
  `insure1.boot` 10,000 draws, seed 0; passes only if all four p < 0.05); gap G = mean per-fall S
  of the rule minus the mean over 1,000 rotations; per-segment null worlds AR1 (seed 0) and BB
  (mean block 3, seed 1), 1,000 each; p_null = the larger; iid reference (seed 2). Fixed exposure,
  rotation p, calm drag, cluster table, every fall: description.
- **Card verdict:** p1-bonds-1's table unchanged (Holds, timing beyond autocorrelation / In
  between / Holds only as lower exposure / Does not hold with at least 8 linked clusters with I
  != 0 / Too few falls), with its qualifiers (claimed strength 0.80, kept or handed back, cheaper
  than holding less) and its fragility flags (checks 2, 3, 7).
- **Joint nulls (#456), deciding, kill-only:** JAR1 (seed 20) and JBB (seed 21), 1,000 worlds
  each, `p1jointnull1.draw` unchanged, on the primary; p_J G = the larger of the two. Joint
  verdict by #456's bond rule (< 0.05 timing, < 0.10 in between, else lower exposure). **Final
  verdict = the weaker of the card verdict and the joint verdict.** Also reported, as #456: G_cl
  (mean over linked clusters of the per-fall gap) with p_J G_cl, the cluster bootstrap p_boot_cl,
  falls a cluster in the worlds, and #456's wording outcome (A: p_J G, p_J G_cl and p_boot_cl all
  < 0.05; B: p_J G and p_J G_cl < 0.10; C otherwise). Checks 2 and 7 also get the joint nulls
  (description, as #456).
- **What the answer means:**
  - **"Timing holds for private credit"**: final verdict "Holds, timing beyond autocorrelation".
    Stated with the wording outcome (A, B or C) and the fragility flags.
  - **"Between"**: final verdict "In between".
  - **"Does not hold for private credit (exposure only)"**: final verdict "Holds only as lower
    exposure": the sovereign timing would then be a sovereign-credit finding only.
  - **"Insurance does not hold"** / **"Too few falls"**: the card's rows.
- **Description, no verdict:** overlap with the sovereign calendar: for each corporate fall,
  whether a sovereign fall of p1-bonds-1's primary (same country, d 20%) overlaps its [peak,
  trough] window, and the share of this pool's linked clusters that overlap any sovereign
  cluster. Says whether this is a second calendar or the same crises seen through other paper.

## Checks (description, each a `tries.md` row; per-segment nulls at 200 worlds each)

1. Cash at the Bank of England discount rate when out.
2. Price only (no coupon).
3. Coupon credited only in months with a printed `YieldInvt`.
4. Thin months kept: at least 1 security a month instead of 3 (A4 fill at 1 too).
5. New countries only: without the 16 JST R6 countries (GBR included) and the US.
6. Thresholds: the next larger and the next smaller rung.
7. Stale check: signal one month older.
8. Eras: segments cut at 1869-1899 and 1899-1926 (1899 warms the second era up).
9. The pool as one equal-slot book (largest rung with at least 5 falls of the book's holding
   index; I per fall, sign test only).

Checks 2-4 apply the card's threshold rule to their own indices (as p1-bonds-1).

## Bar, rows and counts

Not a pick: one configuration decides, nothing is tuned. No gate id (insurance checks, as
p1-bonds-1). `tries.md` (kind `insure-check`, idea `p1-credit-bonds-1`): a before-scoring `note`
row with the threshold counts, one row for the primary (`tsmom12m@p1-credit-pool`: Sharpe, total
return, worst drawdown and flips a country-year of check 9's equal-slot book, cash at 0), one row
per check, and one `note` row for the joint-null reading. Rotations, null worlds and controls are
re-scorings: no rows. Counting proposal: no new mechanism, no gate (`tsmom12` is the bar
strategy); counts unchanged.

## Limitations stated now

- The file is cut at a spreadsheet row limit; corporate bonds whose ids come after the cut are
  missing whole (selection by id order, not by price; size unknown).
- No 1908-1914 prices: 1914 is not in the sample; segments end in 1907 and restart in 1915.
- A London sterling holder's return on foreign companies' paper, not the local market.
- Coupons credited in default (checks 2 and 3 bound it).

## Follow-ups (not this card)

- The railway debentures of P1's equity-section files (1908-1914 prices; ids past the row-limit
  cut), with a carded bond classifier: a second, larger private-credit pool.
- USD-quoted corporate bonds (85k rows) with a gold-parity conversion before 1914.

## Amendment A1 (2026-12-09, before any rule position; holding levels only were seen)

The first before-scoring pass (holding levels only: segment table, ladder counts; no rule
position, episode score or test; its note row was written locally and removed before any commit)
showed segment means of the coupon index far above their price-only means in a few countries
(e.g. one 1916-1926 segment at +0.046 a month with a price-only mean of +0.003; others between
+0.015 and +0.085). Counts only showed why: some securities with a blank `CapitalPar` are quoted
per bond of a small nominal (median late price under 25 for about 95 of the 1,440 securities),
so c/12 on that price credits several times the real coupon. Over the 1,050 securities that print
a yield, the ratio (c / P x 100) / printed yield has a median of 0.99-1.00 in every price bin from
40 up, and above 2 for most securities with a median price under 25 (71 securities above 2, 2
below 0.5).

- **A1, quoted per 100 nominal (per security):** kept when the median over its rows with a
  printed yield of (c / P x 100) / printed yield lies in [0.5, 1.5]; a security that never prints
  a yield is kept when its median late price is at least 40. Applied to every run (price only
  included), so all runs score the same securities. The screen's counts are reported.

Disclosed: the first pass's ladder counts (falls:linked clusters at 25/20/15/10/7.5/5%) were
5:5, 10:7, 19:11, 32:17, 49:24, 78:30 on 50 segments in 28 countries (rung 15%), with 0
two-month gaps filled. The counts recomputed with A1 and pushed before any rule position are the
deciding ones. Nothing else changes.
