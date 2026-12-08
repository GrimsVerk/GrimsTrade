# Card rail-1: crash insurance and own-vol on US railroad stocks 1857-1870

Lane `rail-1`, written 2026-12-02 ~12:00 UTC, **before any number on the tested series was
computed** (no return, autocorrelation, fall count, rule position, Sharpe or episode). Seen so
far: the first five levels of the file (1857-01 to 1857-05: 21.0, 20.6, 20.0, 19.4, 18.7, a
glance at the raw format), its publisher D documentation header, and e4-indep-1's note that the cached
file has 168 monthly levels 1857-01 to 1870-12 with no gap. Research only: fake money, cached
keyless data (no fetch), no change to the gym, the daily runner, the scoreboard, the workflows,
the live strategies or the `own_vol_70` paper book. Train data only (everything before 1871).

## Questions

Lane queue items 3(c) and 8(b): the US railroad stocks 1857-1870 are the only unspent pre-1871
US stock months.

1. **Insurance (insure-1709-1 style).** On monthly US railroad stock prices 1857-1870, which no
   scored series covers, does monthly `tsmom12` lose less than holding in falls of 25%+, and
   does it avoid more of each fall than random dates, the same average exposure held fixed, and
   nulls that keep the series' own autocorrelation (#204's requirement for pre-1966 data)?
2. **Own-vol (ownvol-indep-1 style).** Is `own_vol_70`'s Sharpe higher than `tsmom12`'s on
   these months, and how does adding them change ownvol-indep-1's pooled pre-1927 result
   (P4: D -0.007, SE 0.021, upper +0.028, #231)?

## Data

- publisher D US railroad stock price index, smoothed (P15 b), "American railroad stock prices", F.R. Macaulay (1938), monthly
  1857-01 to 1929-12, cached by e4-indep-1 at `<cache_root>/e4-indep-1/<P15 folder>/US railroad stock price index, smoothed (P15 b).dat`
  (fetched by script on 2026-11-25, before the robots.txt rule for publisher D's data host was noticed;
  **no new fetch**: publisher D's data host disallows scripts). Used: levels 1857-01 to 1870-12 only (168
  levels, 167 monthly returns).
- **What the series is.** An index (not individual stocks): per-share value weighted by
  shares outstanding (publisher D doc), about 25 railroads early rising to about 50 later, all
  railroads with actively traded stocks, mostly Northeast and mid-Atlantic (Schwert 1990, NBER
  WP 2985, section 2.2, cached OCR by survey-9). **Prices only, no dividends** (Macaulay did not
  measure dividends; railroad dividends were large, so the price index understates holding's
  return and, here, the cost of being out). **Time-averaged**: Schwert finds a lag-1
  autocorrelation of .40 for Macaulay's whole series (.26 in 1857-1862 against .13 for the
  point-sampled Smith and Cole railroad index), and the Smith-Cole return of month t correlates
  .65 with Macaulay's of t+1; "it is not clear when during the month Macaulay measured prices".
- **Survivorship.** A chained list of actively traded roads: how a road that stopped trading
  or failed left the index is not documented. If failing roads drop out before their last
  fall, falls are understated (both for holding and the rule; it shrinks the number of 25%
  falls). Not testable here; stated.
- **Currency.** Nominal US dollars; from 1862 to 1878 the US was off gold (greenbacks; the gold
  premium peaked in 1864). Prices in 1862-1870 move with the paper dollar too. No gold price is
  cached; not adjusted, stated.
- **No overlap.** No scored series covers US stocks before 1871: Shiller/Cowles from 1871
  (e4-indep-1, ownvol-indep-1, stale-checks-1 from 1885), JST US from 1871 (insure-1870-1),
  `datawide2.SEEN[("stock", "USA")] = [(1871, 2025)]`. data-wide-2 counted falls (no rule) on
  the P1 NYSE series 1815-1870, which this lane does not read. Literature: Zakamulin and
  Giner (2022) ran TSMOM on a US monthly composite from 1857 (survey-9 row 12), so these years
  are not unseen by the trend literature, only by this project. Prior knowledge of the writer:
  the broad history (1857 panic, the 1861 outbreak of war, the 1864 gold peak, 1869 "Black
  Friday"), no number on this index.

## Test 1: insurance (insure-1709-1's code, unchanged)

- Rule: `insure1709.build_seg` (the project's monthly `tsmom12`, `trend_where_long.signals`):
  at each month-end hold the index next month if its 12-month log change is above 0, else cash
  at 0; 2 bps a side. Signal lag 0 (as insure-1709-1's primary). One segment (no gaps), first
  scored month after the 12-month warm-up (so a fall that peaks in 1857 before the first
  decision is scored only from the first decision month on, as insure-1709-1 does).
- Episodes: `insure1.zigzag` falls of 25% from a peak, ended by a 25% rise; I = rule minus
  holding over the fall (log points; ties count against), S = I / |holding's fall|, B = the 12
  months after the trough, N = I + B. Controls: the same average exposure held fixed (no
  cost), 1,000 common rotations of the positions (p_rot), premium P.
- Autocorrelation-keeping nulls (#204): gap G = rule S minus mean rotation S, against 1,000
  Gaussian AR(1) worlds with the series' own mean, sd and lag-1 acf, and 1,000 stationary
  block-bootstrap worlds (mean block 3 months) of its own returns; p_AR = the larger of the two
  p values. One source period (Macaulay throughout). Also the iid reference.
- Before scoring (first commit after this card, before any rule position): the series' lag-1
  and lag-2 acf, zero-change share, months, and whether it is "stale-suspect" by insure-1709-1's
  rule.
- **Verdict: `insure1709.verdict`, unchanged.** Fewer than 5 falls: **"Too few falls"**
  (expected: 14 years probably hold 1-4 falls of 25%; with 4 falls the smallest sign-test p is
  0.0625, so the count test cannot pass at 5%). Otherwise "Does not hold" unless the sign test
  and bootstrap of I both give p < 0.05; then "Holds, timing beyond autocorrelation" if p_rot
  < 0.05 and p_AR < 0.05, "Holds, timing not separable from autocorrelation" if p_rot < 0.05
  only, "In between" if p_rot < 0.10, else "Holds only as lower exposure".
- Shown with it, not deciding: the per-fall table (I, S, B, N), S rule / fixed / random,
  premium, calm drag; **pooled pre-1871 monthly count**: insure-1709-1's UK shares (7 of 7)
  plus these falls, sign test on the sum (a description: different markets, a few calendar
  overlaps are linked by date and named).
- Checks (description): 20% fall / 20% rise; signal one month older (the averaging check,
  since this index is time-averaged; stale-checks-1 found averaging barely moves the 12-month
  timing on US 1885-1925); 1858-1862 vs 1863-1870 split only if each half has a fall (shown
  as counts).

## Test 2: own-vol (ownvol-indep-1's code, unchanged)

- Rules and statistic: `pooled2_core.run_monthly` (`tsmom12` and `vt-own-70-x`, monthly form:
  36-month sleeve sigma, k solved for a 0.70 mean share, 24 sigmas before sizing, monthly
  reset, 5 bps at a reset, 2 bps a side on the sleeve), via `ownvolindep1.build` /
  `pooled_of` / `reading`. d = Sharpe(own-vol) - Sharpe(`tsmom12`) per market; D = equal-weight
  mean over markets; SE from the joint circular 12-month block bootstrap of calendar months
  (2,000 draws, seed 0).
- Railroad spec: `Spec("US", "P4", "p15:US railroad stock price index, smoothed (P15 b)", 1, None, 1870-12)`. **Gap g = 1**
  (e4-indep-1's convention: 1 for time-averaged or undated observations; Schwert's evidence
  says averaged). 167 returns, about 154 scored months; sizing starts after 36 + 24 + g scored
  months, so about 93 sized months (60%).
- **Deciding cell: P4+** = ownvol-indep-1's P4 (US Shiller 1871-1927, GB, DE, FR), with the US
  market extended back by the railroad segment (one market, two segments run separately and
  concatenated, as GB/DE/FR's multi-segment markets are). Readings, ownvol-indep-1's rule
  unchanged: **confirmed** if z >= 1.645; **contradicted** if D + 1.645 SE < +0.022 (the
  41-market size, #142); else **not confirmed, not contradicted**; shown: whether the upper
  bound is below +0.06.
- Shown, not deciding: railroads alone (d, SE, z, upper; the same three readings); P5 (the
  railroads as a fifth market); P4+ combined with the 41 (inverse variance, as ownvol-indep-1).
- **Power (honest): the railroads add little.** 154 scored months of one market against P4's
  171 market-years: in P4+ they add about 13 years to the US market's 55. From P4's SE (0.021
  over four markets, about 0.04 a market for ~45 years), the railroad d alone should have an
  SE near 0.07-0.10 (fewer years, 60% sized): it can confirm or contradict nothing short of an
  implausibly large d (|d| > 0.15). P4+ should move D by less than about 0.01 and its SE
  hardly at all; the expected reading is P4's, "not confirmed, not contradicted". A "not
  shown" is the likely, valid outcome.

## Logging

`tries.md`: one `note` row for the before-scoring table; `insure-check` rows (idea `rail-1`,
variants `tsmom12m@rail-1-*`) for the primary and each check; own-vol rows in ownvol-indep-1's
format (`own_vol_70@rail-1-*`, kinds `variant` for P4+ and `robustness` for the rest).
Rotations, AR/BB worlds and the fixed control are re-scorings (no rows).

## What would change the reading

Nothing here can make the insurance a pick or change the live rule. A "Too few falls" leaves
the SUMMARY claim as it is, with the railroads' per-fall numbers added as description. An
own-vol P4+ upper bound below +0.022 would move the stock lean from "not contradicted" to
"contradicted"; z >= 1.645 would be a first independent confirmation (not expected).

## Amendment (2026-12-02 ~12:00 UTC, before any rule number): the cached file is smoothed

The card's before-scoring step (lag-1 acf of the series) stopped the lane. The cached
US railroad stock price index, smoothed (P15 b) has a lag-1 acf of **+0.961** (lag 2 +0.911; 166 pairs) and a monthly sd of log changes
of 0.017, the same in 1871-1900 (+0.964) and 1901-1929 (+0.970); over 1871-1925 its monthly
changes correlate only 0.45 with Shiller's (whose sd is 0.033). Its levels move in smooth runs
(1857: 21.0, 20.6, 20.0, 19.4, 18.7, ... 15.7; the 1857 panic is a gentle slide). The publisher D doc
cites Macaulay's "The Smoothing of Time Series" (1931), and publisher D chapter XI index lists a
separate raw series **US railroad stock price index, raw (P15 a), 01/1855-07/1914, 12/1914-01/1937**, while US railroad stock price index, smoothed (P15 b) stops in 1929.
So US railroad stock price index, smoothed (P15 b) is Macaulay's smoothed (graduated) curve, not the index Schwert (1990) describes
(lag-1 acf .40, sd .05 in 1857-1862). A two-sided smoother puts later prices into each month:
any trend rule on it has look-ahead. **No test is run on it.** Seen beyond the card's list:
the US railroad stock price index, smoothed (P15 b) levels 1857-01 to 1862-12 and the statistics above; no rule position, fall
count or Sharpe.

What changes for the next lane (when US railroad stock price index, raw (P15 a) is downloaded by hand; nothing else changes): the
deciding series is **US railroad stock price index, raw (P15 a)**, read from `<cache_root>/e4-indep-1/<P15 folder>/P15 a's data file`, levels from
its first month (01/1855 per publisher D index; Schwert dates Macaulay's index from 1857, so the
next lane must read `docs/the doc file of P15 a` and use only the months that are Macaulay's index) to
1870-12. `lib/rail1.py` refuses any series whose lag-1 acf is 0.80 or more (`check_raw`).

## Addendum 2 (2026-12-08, lane rail-2, before any number on the raw file)

The raw US railroad stock price index, raw (P15 a) is now cached (hand download). The carded tests are run as written by lane
`rail-2`; the only changes (FIRST_YM 1857-01 from publisher D doc, the file pinned in
`snaps.py`, the railroad `Spec`s starting at 1857-02) are listed in
[`cards/rail-2.md`](rail-2.md).
