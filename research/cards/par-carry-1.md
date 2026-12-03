# par-carry-1 card: R76, curve carry on the par-priced countries (JP, SE, DE, NO), with #284's S-null condition

Lane `par-carry-1` (DEEPER), written 2026-12-03 (about 07:30 UTC; pushed in the lane's first commit), **before any number of this
test was computed**: no par carry, no par trade return of these four countries as a relative
outcome, and no dose-outcome statistic has been computed by this lane; the card is pushed first.
Next-steps queue 16(h2a), from wide-47 (#316): W76's design on a cross-section whose curves are
all priced the same way (par), with #284's S-null kill condition. Research only: fake money,
keyless cached data, no change to the gym, the daily runner or the live strategies. Train only:
no curve or return after 2025-09.

## What this is: R76, a replication-type test, written knowing W76's result

- **Label: R76** (not a new W number). The mechanism (carry, `ts-carry`'s), the dose (the
  trade's own carry), the outcome (the trade's relative return, m+2 .. m+13), the controls, the fit
  and the null families are W76's; only the sample (four other countries) and the pricing (par
  for all four, one convention inside the sample) change. The W76 card fixed exactly this as "R76"
  (par countries, par trade, carry = coupon accrual minus cash, no roll-down), and wide-47's
  record calls the par sample "kept for the replication R76". `research/protocol.md` has no
  separate rule for replications; past ones (R32, R36, R45, R53, R73) carry the gate's number
  with an R and are counted as gates of their gate's mechanism. R76 is counted the same way:
  **one more gate, no new mechanism**.
- **Difference from the earlier R's:** those ran after a kill-only pass, to kill it. W76 **failed**
  (on the S-null condition alone: t +2.67 against an S 95% |t| of 2.99; ranks 1/41 and 1/41), and
  its card said R76 is not run after a fail. This card runs it anyway, knowing W76's numbers, as
  a **confirmation test on markets W76 did not use**: the question is whether the carry slope
  that W76 showed (on the predicted side, but inside its S null) appears on four other
  countries under the full rule. **No verdict flips**: W76 stays FAIL whatever R76 shows
  (`gate-null.md`: dead ideas stay dead). An R76 pass would be the first sample where cross-
  country curve carry clears the whole rule, a lead for a further carded test (hold-out months
  after 2025-09 on both panels, or a fresh panel), never a trade by itself; because the rule
  is the same as W76's, R76 has W76's full gate, S kill included, not the lighter replication
  rule of R32-R73 (sign, t, ranks).
- What was seen before this card: W76's record (all its cells, zero countries only) and W70's
  reviewer table, which has **one** number on this pricing group: "par countries only (DE, JP, NO,
  SE), relative among them", W66's inflation-uncertainty dose on this outcome (m+3 .. m+14),
  b +1.86, t +0.71. That is another dose; nothing on par carry has been seen. W70's dry run listed
  the trade's row counts for DE (267) and NO (191), limited there by the inflation dose's spans,
  not by the curves.

## Hypothesis (as W76)

Carry is the return of a position if prices do not change (Koijen, Moskowitz, Pedersen and Vrugt
2018; Brooks and Moskowitz 2017, from memory). Under the expectations hypothesis the curve moves
to cancel carry on average (b = 0); the carry papers find it is only partly cancelled.
**Prediction (b > 0):** a country whose duration-neutral 10y-vs-5y par trade has higher carry than
the other three countries' same trade (relative to its own average: country dummies) earns more
on that trade, relative to the other three, over the next twelve months after a one-month skip.

## Sample and data (zc-curve-1's cache; `research/lib/zccurve1.py`; no new download)

- **JP** (Ministry of Finance JGB par yields), **SE** (Riksbank SWEA benchmark par yields
  SEGVB5YC / SEGVB10YC), **DE** (Riksbank SWEA foreign benchmarks DEGVB5Y / DEGVB10Y), **NO**
  (Norges Bank synthetic par yields to 2018-12, generic yields from 2019-01, spliced as
  zc-curve-1's loader does; gaps 1986-11/12): the four countries `zccurve1.curve` returns as
  `"par"`. 5-year and 10-year month-end yields; returns to **2025-09**.
- **Short rate**: W66's cached 3-month rate per country (`inflmemxc1.load()`'s sr), the rate of the
  month before, as W70 and W76.
- Known faults (inherited, carded here so they are not post hoc excuses): Riksbank benchmark
  switches (a switch moves the quoted yield and shows up as a one-month jump in the par rebuild,
  in SE and DE); DE's 1987-1990 yields rounded to 0.1 pp (early controls); DE's SWEA series are
  third-party (Refinitiv) data whose reuse terms were not checked (zc-curve-1). A fail is read as
  "not confirmed on the par sample", not explained away by these faults; a pass gets a data-fault
  check (below) before it is read as a lead.

## Rule (frozen; W76's rule with the par sample)

- **Monthly trade return** T(i, t) = `zccurve1.trade(curve, "par", 10, 5, sr)`: long one 10-year
  constant-maturity par bond, short h 5-year par bonds (h = ratio of par modified durations at the
  start month), cash at the 3-month rate of t-1 / 12; each bond repriced at the next month's yield
  (`long_x.bond_step`, no roll-down); in %.
- **Carry** C(i, m) = `wide47.carry(curve, "par", 10, 5, sr)`: the same par trade with the month-m
  yields at both ends (coupon accrual over one month, no roll-down), rf = 3-month rate of m / 12;
  times 12, in % a year.
- **Dose** D(i, m) = C(i, m) minus the mean of C over the four countries defined at m
  (`inflmemxc1.demean`). No own-detrending.
- **Relative trade** r(i, t) = T(i, t) minus the mean over the other countries with T defined (at
  least two others; `inflmemxc1.relative`).
- **Outcome** y(i, m) = r(i, m+2) + ... + r(i, m+13) (one-month skip). **Controls** c12, c36 (the
  12 and 36 months of r before the outcome window), country dummies.
- **Rows** m = 1991-01 .. 2024-08 with D, controls and y defined (all months of each window
  present; `wide47.rows_gap`).
- **Statistic**: pooled OLS y ~ D + c12 + c36 + country dummies, **Driscoll-Kraay t by month, 18
  lags** (`inflmemxc1.fit`); b in % over twelve months per pp a year of carry. Predicted b > 0;
  ranks on t (most positive = 1).

## Nulls

- **Shifted earlier-dose calendars** (gating): D(i, m - k), k = 25, 27, ..., 103 (40), clean
  offsets (`wide47.clean_shift`, as W76).
- **IAAFT** (`hhcredit1.surrogates`, 40 per country, seed **7678**, the seed W76's card fixed for
  R76): **gating if the dry run's pooled within-country lag-1 acf of D on the gate rows is >= 0.8**,
  else shown.
- **Shared-phase S null** (`paneldksize1.shared_phase` of this dose, 1,000 draws, seed **7679**):
  percentile of the true t, P(|t| >= 2), 95% |t|. **#284's kill condition applies**: t must exceed
  the S null's 95% |t|.

## Gate (pass only if all hold; W76's five conditions)

1. b > 0. 2. DK t >= 2. 3. Rank of t <= 2 of 41 shifted calendars. 4. Rank <= 2 of 41 IAAFT
surrogates (when gating). 5. t > the S null's 95% |t|. **Kill-only**: smallest rank p 1/41 = 0.024,
above the family bar 0.10 / 127 = 0.00079.

## Shown, not gating (descriptive)

1. No controls. 2. No country dummies (constant). 3. No skip (outcome m+1 .. m+12). 4. Rows
1991-01 .. 2007-12 / 2008-01 .. 2024-08. 5. Without rows 2020-01 .. 2023-12. 6. Value dose:
relative 5y-10y par slope y(10) - y(5) at m. 7. Carry own-detrended (60 months), demeaned.
8. Leave one country out (four cells, relative within the other three). 9. Fama-MacBeth (monthly
cross-sectional slopes, all four present, NW 12). 10. Per country (local trade on own carry, c12 +
c36 on the local trade, constant, NW 18). 11. **Data-fault check**: the gate refitted with each
country's monthly trade returns winsorised at its own 1st/99th percentile before the relative
return is built (benchmark-switch jumps). 12. **Pooled 8 countries**: W76's four zero countries
(zero pricing) and these four (par pricing) in one panel, relative within each group of four,
dose demeaned within each group, group-by-month structure kept by DK by month (a reading of the
combined evidence; not a gate, mixed pricing is never mixed inside a relative return).
13. Panel `diagnostic_block` (`panelnull.diagnostic_block`, `docs/DECISIONS.md` 2026-12-02): t_k
beside within-market rho_k, and the episode drops **"Japan 1990-98"** (`panelnull.JAPAN_1990_98`,
JP is in this panel) and **2008-01 .. 2009-12** (all four). 14. Dry-run data checks: per-country
spans and rows, acf, dose SD, outcome SD, corr(carry, 5y-10y par slope), and the count of
monthly trade returns beyond 5 SD per country (switch jumps).

No 2y-10y cell (W76's cell 11): DE has no 2-year rate and NO's starts in 2015.

## Reading rule (fixed now)

- **PASS** (all five): "carry is confirmed on a second, pricing-consistent cross-section under the
  full rule"; W76 stays FAIL; R76 becomes a lead for one more carded test (hold-out months after
  2025-09 on both four-country panels, the 8-country pooled form as its gate), not a trade.
  Cell 11 must keep t >= 2 for the pass to be read as more than benchmark-switch noise (a pass with
  cell 11 below 2 is recorded as a pass "fragile to the data faults").
- **FAIL on the S condition alone** (1-4 hold): as W76: "same sign, inside the S null"; the two
  four-country samples together are then read as "carry slope on the predicted side twice, never
  outside its S null"; no further carry gate on four-country panels before 16(h2b) (the DK size
  with four countries) is done.
- **FAIL with t < 2 and b > 0**: "not confirmed"; W76's slope is then read as a zero-curve-sample
  result (or a W76-sample chance), and curve carry as a dose is closed on these keyless panels.
- **FAIL with b <= 0**: "contradicted on the par sample"; closed.
- Every cell beyond the gate is descriptive; a larger t in a shown cell is not a pass (forking
  paths).

## Power and my guess (before any number)

Rows: JP and SE about 404 each, DE about 400 (from 1991, its curves start 1987-02), NO about 400
(gaps only in 1986): about 1,550-1,600 if the 3-month rates cover 1987-2025 for all four (W70's
smaller DE/NO counts came from the inflation dose). Same thin four-country cross-section as W76,
so the S 95% |t| is likely 2.5-3.2 again. Par carry has no roll-down term, so it is closer to the
slope y10 - y5 adjusted for the cash leg; JP's near-zero rates 1999-2024 make its carry small and
its trade quiet. **Guess: t between -1.0 and +2.5; shifted rank middle-to-upper; S 95% |t|
2.5-3.2; pass 4%.**

## Count (fixed now)

R76 counts as **one more gate under `ts-carry`'s mechanism** (as R32/R36/R45/R53/R73 were counted
under their gates' mechanisms): mechanisms unchanged (127), gates +1 on `main`'s count at merge,
one line in `research/tries.md`, one row in `ledger/tries.jsonl` (`register_try`), one row in the
`gate-null.md` gate table.
