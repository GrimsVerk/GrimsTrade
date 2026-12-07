# Card: breadth-ind-1 (fixed 2026-12-07 ~14:15 UTC, before any number of this test)

Record: [`../breadth-ind-1.md`](../breadth-ind-1.md). Follow-up 2 of combo-3 (#352,
[`../combo-3.md`](../combo-3.md)): the breadth switch `bw-ew` failed on the six live assets
because the havens (TLT, GLD) stayed in trend in 2008 and kept breadth above a third while
stocks fell. This card runs **the same switch, unchanged**, on a book with no haven: Ken
French's 10 US industries (value weighted, daily), 1927-2025. It asks the atlas's untested
reading directly: is an out-of-trend asset bad news only when most of the book is out with it?

## What had been seen when this was written

- combo-3's card, record and `results/combo-3.json` (the switch on the six and on the three
  out-of-universe sets; the 2008 failure and its post hoc cause), `results/deep-1-atlas.md`
  section 2b (the threshold's source, six assets only).
- The 10-industry book with the same gym rule and fills, in committed rows: `tsmom12` against
  equal weight 1.07 against 0.62 (1927-07..1961-12, trend-1926 era 1) and 0.97 against 0.91
  (1962-2001, era 2); `tsmom12@US-ind10` 0.98 against `hold@US-ind10` 0.86 (1945-07..2025-11,
  seasonal-20y). trend-1926's anatomy (the 1929-1933 out spell does the work on the market).
- insure-1's table of the US market's falls of 25% or more 1927-2025 (`results/insure-1.md`,
  "The market's episodes"), from which the slow-bear windows of bar 3 are taken, and its
  per-series episode results (the rule lost less than holding in 20 of 21 market falls).
- Not seen: any breadth count of the 10 industries, the switch on any French series, any
  state split of the industries' returns. No number of this test.

## Data

- `10_Industry_Portfolios_daily_CSV.zip` (value-weighted block) and the daily factors file
  (`RF`, for the second reading only), cache snapshot 2026-11-12, read with trend-1926's
  parsers (`lib/trend_1926.py`: `parse_industries`, `parse_factors`, `bars`, primary fill:
  open = previous close). Nothing after 2025-10-31 is parsed (insure-1's cut; the protocol's
  held-out year starts 2025-11-11 and is not touched).
- Bars from 1926-07-01; first decision 1927-07-02 (a year of bars, trend-1926's start); last
  decision the day before the last bar. Costs as trend-1926's primary: 2 bps a side, no fee.
- No new download, no request to any host.

## The rule (combo-3's A, unchanged; no free parameter)

**`bw-ew`**, exactly `combo3.bw_ew_raw` (the function is imported, not rewritten): each
Friday, breadth b = share of eligible industries whose 365-calendar-day return is above zero
(`tsmom12`'s signal). If b > 1/3 (4 or more of 10 in trend): hold all eligible industries at
an equal slot 1/n. Else (3 or fewer): `tsmom12` (equal slots, held only while in trend).
Weights repeated on other days; the gym's fills, costs and 1% band unchanged. Only A is run:
B (`bw-ov`, A under own-vol) is not, since its result on the six was its own-vol dial, not
the switch.

## Twin and comparators

- Twin: `tsmom12` on the same 10 industries over the same span.
- Also shown, not twins: equal weight of the 10 (bar 5).

## Readings

Primary (protocol): cash earns 0, Sharpe against 0. Second reading, binding as on combo-3's
card: idle cash earns the French T-bill return and Sharpe is taken above it (trend-1926's
`above_bills`, a re-score of the same runs: the bill earned on the cash share, from the day
after each decision). A pass needs both readings.

## Bar (combo-3's, adapted only where the data force it; all must hold)

Whole span: decisions 1927-07-02 .. 2025-10-30 (or the day before the last bar).

1. **Project bar:** d = Sharpe(`bw-ew`) - Sharpe(`tsmom12`), SE from the paired stationary
   bootstrap (block 20 days, 2,000 draws, seed 0), z = d / SE >= **4.72** (`register/BAR.md`,
   rows through 2026-12-07 10:55: N 1,187, measured N_eff 538), on both readings.
2. **Eras** (combo-3 used the protocol's eras; here five fixed blocks): ahead of the twin in at
   least 4 of 1927-45, 1946-61, 1962-81, 1982-2001, 2002-25 (protocol: 4 if 5 exist).
3. **Insurance kept:** worst drawdown not more than 5 points deeper than the twin's, AND total
   return inside each slow stock bear not more than 5 points below the twin's. Slow bears =
   the market's falls of 45% or more with more than 200 days peak to trough in insure-1's
   table, 1929-1932 taken as one window from the first peak to the deepest trough:
   1929-09-03..1932-07-08, 1937-03-10..1938-03-31, 1973-01-11..1974-10-03,
   2000-03-24..2002-10-09, 2007-10-09..2009-03-09 (the protocol's 2008 window).
4. **Independent eras** (replaces combo-3's out-of-universe bar; the industries are the
   out-of-universe test here): d > 0 in both 1927-07..1961-12 and 1962-01..2001-12 (Sharpe
   difference inside each, from the same runs).
5. Sharpe above equal weight of the 10 (whole span).
6. Since 2003-01-01 not behind the twin.

Family bar of the combination line, reported only: no new pick is added (see Tries), so it
stays at combo-3's 11 picks, one-sided p < 0.0091.

## Kill rules (combo-3's)

- d <= 0 on either reading: dead.
- Bar 3 fails: dead even if bar 1 passed.
- Any other bar fails: fails the card, reported as a fail, no rescue variant in this lane.
- **What a pass would and would not mean:** `bw-ew` stays dead on the six (killed by its own
  card); a full pass here would only show that the breadth state works on a haven-free stock
  book, i.e. motivate combo-3's follow-up 1 (a haven-aware breadth on the six) on its own
  card. No held-out year is looked at in either case.

## Prediction (written before any number)

The industries' 12-month signals move together, so breadth should sit mostly at the ends
("on" most weeks, "off" in the broad bears). Against `tsmom12` the switch then (a) exits later
in every bear (it stays fully in until 7 of 10 industries are out, while `tsmom12` leaves each
one as it turns), and (b) re-enters fully when 4 of 10 turn up (earlier on the laggards).
Expected: a tie on Sharpe (|d| < 0.05, z far below the bar), behind in 1927-45 (the front of
1929-32 and 1937), ahead in the rebound years; bar 3 likely fails in at least one slow bear.
Descriptive check of the mechanism (below): the slots `tsmom12` keeps empty earn more than
cash in "mixed"/"on" weeks and less in "off" weeks, as on the six; if they also earn more in
"off" weeks, the state does not separate anything on stocks.

## Reported, not bars

Per era Sharpe of the three books, total return inside each slow bear and in the 182 days
after its trough, worst drawdown and worst 12 months, average exposure, turnover; share of
Fridays with breadth off (<= 1/3), mixed, on (>= 2/3); and the atlas 2b split: return a year
of the out-of-trend industries (equal weighted, next-week close to close, per unit) by
breadth state, by era. The same quantities above bills where they are Sharpe-based.

## Tries (logged by `lib/harness.py`)

- `robustness` (idea `breadth-ind-1`): `bw-ew@F25-ind10` (1 row). Same configuration as
  combo-3's logged `bw-ew` variant on other data, so by `tries.md`'s definition a robustness
  row, not a new pick (N for the bar unchanged).
- `baseline`: `tsmom12@F25-ind10`, `equal-weight@F25-ind10` (2 rows; not logged on this span
  before).
- The bills reading is a re-score of the same runs (no row).

One script, `lib/breadthind1.py`, committed before its logged run; one logged run. A plumbing
run with `DRY=1` (last 120 days, nothing logged, output to /dev/null and its result file
deleted unread) is allowed before that commit. If the run crashes, the fix is noted and the
run repeated; rows already written stay.
