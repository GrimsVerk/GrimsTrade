# Card p1-railway-issuer-1: does trend's timing on credit slides show issuer by issuer, on London-listed railway debentures 1869-1926?

Lane `p1-railway-issuer-1`, written 2026-12-09 23:00-23:20 UTC, **before any price-based number
of this test was computed** (no price level, return, index, fall count, autocorrelation, rule
position or episode on this pool; only the field names of the files and counts of rows, security
ids and keyword hits, listed below). Draft PR #577. Research only: fake money, data already in
the local cache, no download, no change to the gym, the daily runner or the live strategies.
Train data only (everything is before 1927). DEEPER follow-up of p1-credit-bonds-1 (#565, not
merged when this was written; its record, card and code read from its branch; nothing stacked on
it: this lane's code copies the few functions it needs).

**Data and its terms.** Private dataset P1 (plain words: "London-listed railway securities
1869-1929, equity-section file (P1)"): the Railways file of P1's three equity-section files
(p1-stocks-1, #415), located through the private registry (`datasets.toml`, `[P1]
equity_sections`, through `private_dir` of the gitignored `local.toml`). Non-commercial research
use under the owner's ruling of 2026-12-07; the raw file is never committed or redistributed;
agents see statistics only (LICENSED DATA RULE): no row, company name or security description is
printed or committed. Only code, this card, the record and derived statistics (counts, shares,
p-values, per-fall dates and depths of issuer indices, labelled by region group and an opaque
issuer number) are committed. Check 1's short rate: Bank of England, "A millennium of
macroeconomic data" v3.1 (not OGL; free to download; the Bank's website terms allow personal or internal non-commercial use; no series republished), as in p1-bonds-1.

## Question

p1-bonds-1 (#399) found that monthly `tsmom12` lost less than holding in 12 of 13 clustered falls
of London-quoted sovereign bonds 1870-1926 and avoided more of each fall than the same exposure
would in AR(1) and block-bootstrap worlds (G +0.286, p 0.000), also with countries drawn jointly
(#456). #565 asked the same of corporate and railway bonds and got "Too few falls": its index per
country is a median of many lines (USA 54 securities, CAN 132, GBR 517), so a single company's
default is diluted, and Russia's repudiated lines gave 7 of its 11 clusters. **Built issuer by
issuer (one index per railway company, from its debentures and bonds), does the pool give enough
falls, and does trend's timing on those falls beat the per-segment and joint nulls?**

## What had been seen when this was written

- p1-bonds-1's card, record and code; p1-joint-null-1's (#456); p1-stocks-1's record and its A2
  and A4 notes; #565's card, record, results and code (so the country-median corporate calendar
  and its verdicts are known; this pool's are not).
- **The Railways equity-section file (this lane, field names and counts only):** 595,675 rows,
  3,302 security ids (`id`). Fields used: `year`, `month`, `id`, `region` (the source's page
  heading), `compsecdes` (company), `secdes` (security description), `percentfrmsecdes` (the
  coupon or dividend rate the source parsed from the description), `capitalpar`,
  `pricemonthlate`, `pricemonthlastday`, and the printed yield at the late price
  (`yieldinvtlateprice{pound,shilling,pence}`). No cleaned security type, no currency, no
  country code.
  - Word-start keyword hits in `secdes` (rows / ids): deb 68,831 / 439; mort 23,383 / 199; bond
    27,217 / 235; loan 152 / 3; lien 4,555 / 38; pref 109,008 / 632; guar 26,079 / 174; ord
    42,740 / 232; stock 92,028 / 542; share 22,171 / 213; perp 30,128 / 252; gold 11,172 / 80.
  - Rows matching deb|mort|bond|loan|lien: 111,059 in 791 ids; with a coupon
    (`percentfrmsecdes` > 0) 104,913; of these 283 rows also match pref, 2,184 guar. Without pref:
    783 ids. By decade: 1,048 (1860s), 14,442, 16,067, 19,151, 19,390, 21,899, 19,062 (1920s).
  - Late price present in these rows: 1860s 73%, 1870s 77%, 1880s 90%, 1890s 98%, 1900s 78%,
    1910s 51%, 1920s 99.6%. Rows without a late price but with the last-day price (p1-stocks-1's
    A2): about 2,070-2,200 a year 1908-1913 and 1,334 in 1914; so **1908-1914 is priced** here.
  - `capitalpar` in these rows: NULL 81,533, 100 24,992, 102.5 3,064, 103 541, then small classes
    (20, 200, 50, ...).
  - Page-heading groups (`p1stocks1.group_of`): mixed list (British, Colonial and Foreign)
    41,510 rows; foreign 24,371; American 18,465; British 11,308; colonial 10,059; Indian 5,161;
    other 185.
  - Company names vary within a security id over time (spelling, abbreviations): with the
    normalisation below, the first three significant words of the name agree with the id's modal
    value in 80% of rows; the modal three-word names give 375 issuers for the 783 ids (202 issuers
    with one id, 83 with two, 90 with three or more). With two words: 292 issuers (merges
    distinct lines of one city or region); the full name: 447 (splits on noise).
- General knowledge an agent cannot unlearn: US railroads defaulted in waves after 1873 and
  1893 (receiverships, reorganisation bonds); Argentine and Uruguayan lines fell in the Baring
  crisis 1890-91; Mexican lines defaulted in the revolution (1913-1920s); Canadian Northern and
  Grand Trunk Pacific failed 1917-1920 and were nationalised; Russian lines were repudiated
  1918; British home-railway and guaranteed Indian debentures traded like high-grade bonds.
  **Expectation, stated so it can be wrong:** the issuer pool gives many more deep falls than
  #565 (at 25%: US 1873-78 and 1893-96, Baring, Mexico 1913-1920, Canada 1914-1920, Russia
  1917-18, war 1914-1920), so the stop rule does not bite; the insurance holds; the per-fall gap
  is positive, but single-linkage clusters chain across the war years, so the cluster count is
  modest (10-20) and the joint null is the binding test. Most likely "Holds, timing beyond
  autocorrelation" on G with wording outcome (B) or (C); "In between" next.

## Rule tested (the book's rule, unchanged)

Monthly `tsmom12`, exactly as p1-bonds-1 and #565: at the end of month k the issuer index is held
in month k+1 if its 12 monthly log total returns dated k-11..k sum to more than 0, else cash at 0
(`insure1709.build_seg`, code unchanged); 2 bps a side per flip. Nothing else is tested.

## The bond classifier (fixed now, from field names and counts only)

A row of the Railways file is a **bond row** when, with `secdes` lower-cased:

1. `secdes` has a word starting with `deb`, `mort`, `bond`, `loan` or `lien` (debenture stock,
   mortgage bond, first-mortgage gold bond, loan, lien bond);
2. and no word starting with `pref` (preference stock with a debenture word in its text);
3. and the source's parsed rate `percentfrmsecdes` is above 0 and at most 10 (the coupon, in %
   of 100 nominal; above 10 is not a bond coupon).

Guaranteed, income, prior-lien, perpetual and gold debentures are kept (they are bonds of the
company). Rows of the Banks and Misc files are not used (not railway issuers). No cleaned type
exists for these rows; the classifier is checked, as a count only, against P1's cleaned type
table where a row matches it by (`id`, month, late price) as p1-stocks-1 did: the share of
matched bond rows typed "Corporate Bond" (and "Government Bond", for guaranteed lines) is
reported, and changes nothing.

## Pool, issuers and total returns (fixed now)

- **Price:** `pricemonthlate`, else `pricemonthlastday` (p1-stocks-1's A2: 1908-01..1914-07 carry
  the late price only there).
- **Quoted per 100 nominal (#565's A1, unchanged, per security id):** kept when the median over
  its rows with a printed yield of (c / P x 100) / printed yield lies in [0.5, 1.5]; a security
  that never prints a yield is kept when its median price is at least 40. Counts reported.
- **Data breaks (fixed now):** a security quoted twice in one month is left out that month; a
  one-month price relative outside [1/3, 3] is a data break, not a return (p1-stocks-1's
  MAX_REL); **spike rule S1:** a price that is more than 20% (log 0.182) away from both the
  previous and the next month's price of the same security, in opposite directions, while those
  two are within 5% (log 0.049) of each other, is treated as unpriced. S1 uses the next month's
  price to clean a row (look-ahead in cleaning only; it can only remove a one-month fall that
  fully reverts, which no monthly rule could time). Rows removed are reported; check 4 turns S1
  off.
- **Issuer key:** a security's company name (`compsecdes`) upper-cased, non-letters to spaces,
  the words THE, OF, AND, CO, COMPANY, COMPY, LIMITED, LTD, RAILWAY, RAILWAYS, RY, RLY, RAILROAD,
  RR dropped, the first three remaining words kept; the security's issuer is the modal key over
  its bond rows (ties: the first in sort order). Its **region group** is the modal page-heading
  group of its rows other than the mixed list and "other" (mixed when it has none).
- **Months:** 1869-01 to 1926-12 (first return 1869-02).
- **Per-security monthly total return:** for two consecutive calendar months with a price,
  log((P_t + c/12) / P_(t-1)) (p1-bonds-1's formula; a bond in default is still credited its
  coupon: checks 2 and 3 bound it).
- **Issuer index:** for each issuer and month, the median of those log returns over its bond
  securities with a pair, chained; **a month counts with at least 1 security** (an issuer has
  few debentures).
- **Two-month gaps (#565's rule, at 1 security):** a run of exactly two uncounted months m, m+1
  between counted months m-1 and m+2 is filled from the two-month pairs (priced in m-1 and m+1):
  month m gets 0, month m+1 the whole median two-month log return. Filled runs reported.
- **Segments:** maximal runs of counted months; 12 warm-up months, at least 60 scored months
  (`insure1709.MIN_SCORED`), else dropped.

## The pool's own crash calendar (fixed now, from holding levels only)

As p1-bonds-1 and #565: confirmed falls of each segment's holding index by `insure1.zigzag`
(fall d, rise d); **cluster rule:** linked clusters by single linkage of overlapping [peak,
trough] windows across all issuers (`p1bonds1.link_months`, unchanged); **d = the largest rung of
25%, 20%, 15%, 10%, 7.5%, 5% with at least 10 linked clusters**, else the last rung. The counts
per rung (falls, linked clusters, issuers with a fall, one-month falls), the segment table, the
classifier and screen counts and the filled runs are computed, committed and pushed **before any
rule position exists** (`before` step). **Stop rule:** if the chosen rung has fewer than 5 linked
clusters, the lane stops there ("Too few falls") and scores nothing.

## Statistics, nulls and verdict (p1-bonds-1's and #456's code, unchanged)

- Per fall I, B, N, C, S; premium P; insurance on clusters and on falls (`insure1.sign_test`,
  `insure1.boot` 10,000 draws, seed 0; passes only if all four p < 0.05); gap G = mean per-fall S
  of the rule minus the mean over 1,000 rotations; **per-segment null worlds** AR1 (seed 0) and
  BB (mean block 3, seed 1), 1,000 each; p_null = the larger; iid reference (seed 2).
- **Card verdict:** p1-bonds-1's table unchanged: "Holds, timing beyond autocorrelation" / "In
  between" / "Holds only as lower exposure" / "Does not hold", each needing at least 8 linked
  clusters with I != 0, else **"Too few falls"**; qualifiers and fragility flags (checks 2, 3,
  7) as p1-bonds-1.
- **Joint calendar-month nulls (#456), deciding, kill-only:** JAR1 (seed 20) and JBB (seed 21),
  1,000 worlds each, `p1jointnull1.draw` unchanged, on the primary (and, as description, checks
  2 and 7); p_J G = the larger. Joint verdict by #456's bond rule (< 0.05 timing, < 0.10 in
  between, else lower exposure). **Final verdict = the weaker of the card verdict and the joint
  verdict.** Also G_cl with p_J G_cl, the cluster bootstrap p_boot_cl, and #456's wording outcome
  (A / B / C).
- **What the answer means:**
  - **"Holds"** (timing holds issuer by issuer): final verdict "Holds, timing beyond
    autocorrelation", stated with the wording outcome and fragility flags.
  - **"Between"**: final verdict "In between".
  - **"Does not hold"** (exposure only): final verdict "Holds only as lower exposure"; or the
    card's "Does not hold" (the insurance itself fails).
  - **"Too few falls"**: fewer than 8 linked clusters with I != 0 at the chosen rung (or the stop
    rule).
- **Description, no verdict:** falls and clusters by region group; the share of this pool's
  linked clusters whose window overlaps a cluster window of p1-bonds-1's sovereign calendar
  (primary, d 20%); falls per issuer (how many issuers carry the calendar).

## Checks (description, each a `tries.md` row; per-segment nulls at 200 worlds each)

1. Cash at the Bank of England discount rate when out.
2. Price only (no coupon).
3. Coupon credited only in months with a printed yield.
4. Spike rule S1 off.
5. Foreign, American and colonial issuers only (without the British and Indian region groups,
   the high-grade lines).
6. Thresholds: the next larger and the next smaller rung.
7. Stale check: signal one month older.
8. Eras: segments cut at 1869-1899 and 1899-1926 (1899 warms the second era up).
9. The pool as one equal-slot book over the issuers scored each month (largest rung with at
   least 5 falls of the book's holding index; I per fall, sign test only).

Checks 2-4 apply the card's threshold rule to their own indices.

## Bar, rows and counts

Not a pick: one configuration decides, nothing is tuned. No gate id (insurance checks, as
p1-bonds-1 and #565). `tries.md` (kind `insure-check`, idea `p1-railway-issuer-1`): a
before-scoring `note` row with the threshold counts, one row for the primary
(`tsmom12m@p1-rail-issuer`: check 9's equal-slot book statistics, cash at 0), one row per check,
and one `note` row for the joint-null reading. Rotations, null worlds and controls are
re-scorings: no rows. Counting proposal: no new mechanism, no gate; counts unchanged.
Workers: 3 processes at most.

## Limitations stated now

- Railways equity-section file only: no currency field. US lines' sterling or dollar quotes are
  not told apart beyond the per-100 screen (a dollar bond quoted per 100 in percent of par is a
  percent return either way; a gold-exchange move is not removed).
- Issuer keys from a noisy name field: some companies split into two indices (name variants),
  a few different companies with the same first three words merge. Cluster-level statistics
  are robust to a split (its falls link into one cluster); per-fall counts are not.
- Coupons credited in default (checks 2 and 3 bound it). Reorganisation exchanges (old bonds
  swapped for new) end a security's series; a fall that ends in an exchange is cut at the last
  quote.
- A London holder's return on foreign companies' paper, not the local market.
