# fastcap-nonstock-1: the fast cap and the re-share timetable on single bond, FX and commodity markets, pooled

Lane `fastcap-nonstock-1` (DEEPER, Lane queue item 11, open (a)), card written 2026-12-07 ~09:50
UTC **before any number of this lane was computed** (no trial run of any book below, no crash
calendar drawn, no data loaded beyond listing which cached files exist; the commit time is the
record). Seen before writing: the records, cards and code of fastcap-1 (#253), reshare-1 (#256),
vol-reset-1 (#263), fastcap-stocks-1 (#266), kfair-1 (#267), calm-drag-2 (#269), pooled-2 (#159),
reentry-lean-1 (#276) and commod-flip-1 (#297), the k convention in `docs/DECISIONS.md`
(2026-12-02) and `research/protocol.md`. Research only: fake money, cached keyless data (no
download), no change to the gym, the daily runner, the scoreboard, the workflows, the live
strategies or the `own_vol_70` paper book. Nothing after 2025-10-31 is read; the held-out year is
not touched.

## What was tried before, and what is new here

- fastcap-1 / reshare-1: the 10-day EWMA cap (`fc-ewma10`) and the 42-weekday re-share
  (`rs-42`) on the `tsmom12` sleeve are dead on the six and on the US market 1930-1993.
- fastcap-stocks-1 (#266): on 23 single non-US stock indices both are dead narrowly
  (`fc-ewma10` on K4, 8 of 23 ahead; `rs-42` on K1, 0.77). On stocks the fast cap cuts the
  crash loss by over a quarter and keeps a net gain through the rebound, but a calm-day drag of
  about 2 points a year leaves pooled Sharpe -0.01 to -0.03 behind slow own-vol. kfair-1 (#267):
  under rule X `fc-ewma10` would pass that card (9 of 23), `rs-42` stays dead.
- calm-drag-2 (#269): after fast-vol spikes the stock sleeve's return is not lower.
- fastcap-stocks-1's record: "Whether the six's extra cost is 'coins' or 'a multi-asset sleeve'
  this lane cannot say (no bond or commodity market was in scope)."

**Untested, and this lane's question:** on single **non-stock** markets (government bonds,
floating currencies, commodities), each with **its own crash calendar**, does the fast cap (with
or without the re-share timetable) cut crash losses by a quarter at the same exposure, keep the
saving through the rebound, and hold Sharpe within one SE of slow own-vol? Never run: no lane put
a fast cap on any bond, FX or commodity series alone.

## Hypothesis

On single non-stock markets, per unit of mean exposure, the fast (10-day EWMA) cap on the
`tsmom12` sleeve, with or without reshare-1's 42-weekday timetable, loses at least a quarter less
than slow own-vol inside each market's own fast crashes, does not give it back in the 91 days
after the troughs, keeps pooled Sharpe within one SE, and is ahead in enough markets. One
direction. A pass is **description only**: no live change (the live book holds coins, where the
cap failed), and any pick would have to clear `research/register/BAR.md`, which a risk dial
cannot.

## Data (all already in the local cache; daily data only)

A 10-day EWMA needs daily data, so only **daily** series count. The monthly series of pooled-2 /
reentry-lean-1 (GOV9 foreign 10-year bonds, monthly EUR, COM8's PPI spot indices and monthly
gold) and the long monthly or annual histories of insure-bonds-1 (#219), fx-peg-1 (#222) and
insure-jstbonds-1 (#225) cannot host the forecast and are **not used**.

**Test set `ns26` (deciding), 26 series, each from its own first day to 2025-10-31:**

- `usb3` (3): pooled-2's US Treasury 2, 10 and 30-year constant-maturity bonds, total return in
  excess of the 3-month bill, from P8 vintage daily yields (`pooled2.load_bonds`, unchanged).
- `fx8` (8): pooled-2's floating currencies against the US dollar (JPY, GBP, CHF, CAD, AUD, NZD,
  SEK, NOK), long the foreign currency, spot plus the monthly short-rate carry, from 1973-03
  (`pooled2.load_fx_daily`, unchanged; the level the sleeve holds is the carry-inclusive excess).
- `egb3` (3): euro government bonds, the iShares 1-3, 7-10 and 15-30 year ETFs (IBGS, IBGM,
  IBGL; dividend-adjusted closes in euros, git-ignored `research/data/adj/`, from 2008).
- `com12` (12): one single-commodity exchange-traded product per commodity (dividend-adjusted
  closes in US dollars, same folder): gold GLD, silver SLV, platinum PPLT, palladium PALL, WTI
  crude USO, natural gas UNG, gasoline UGA, copper CPER, corn CORN, wheat WEAT, soybeans SOYB,
  sugar CANE (2004-2011 starts). These hold futures (USO, UNG, UGA, CPER and the grains) or
  bullion (the metals), so the roll yield is in the return.

The ETF files are a local copy (9.6 MB) of an older lane worktree's git-ignored cache, as in
fastcap-stocks-1.

**Shown only (not deciding):** `baskets` DBC, DBA, DBB (commodity baskets of the test
commodities) and BNO (second crude product); `us-etf` SHY, IEF, TLT (US Treasury ETFs, overlap
`usb3`) and LQD (US corporate bonds).

Return convention: `usb3` and `fx8` are excess returns over the US bill (pooled-2's levels); the
ETFs use the bill rate 0 (fastcap-stocks-1's rule for its indices), disclosed; it affects every
book of a market alike.

## Sleeve, forecasts and books (fastcap-1 / reshare-1 / kfair-1 code, imported, not edited)

- **Sleeve per market:** fastcap-1's paper `tsmom12` on the market's level
  (`fastcap_stocks1.market_frame`: Friday close against 365 days earlier, long or flat from the
  next session, 2 bps a side, bill rate 0 on that level), calendar-day grid, 0 on non-trading
  days.
- **Forecasts:** `sigma52` (`fastcap1.sig52_series`) and `ewma10` (`fastcap1.ewma_sigma`,
  half-life 10 calendar days), as fastcap-stocks-1.
- **Books (daily decisions, lag 2 calendar days, no-trade band 0.05, 5 bps a reset;
  `fastcap1.overlay`):** `slow-d` min(1, k / sigma52) (the twin); `fc-ewma10` min(1, k / ewma10);
  `rs-42` reshare-1's state machine (margin 0.75, N = 42 weekdays) on the fast and slow shares.
  Shown: `plain`, the sleeve at the full slot (share 1), the unsized rule.
- **k rule (the adopted convention, `docs/DECISIONS.md` 2026-12-02): headline = rule X** for
  every book, target 0.66: k re-solved at each month's first day from the book's own earlier
  sigmas, one year of warm-up at 0.66 (`kfair1.expanding_k_x`, `kfair1.x_share`; `rs-42` = the
  state machine on the two rule-X shares, no scale), exactly kfair-1's re-score of
  fastcap-stocks-1. **Rule C** (fastcap-stocks-1's in-sample constant k, mean share 0.66,
  `fastcap_stocks1.build_books`) runs as a **labelled secondary check** beside it. Both books of
  every pair use the same rule.
- **Scored window per market:** fastcap-stocks-1's (from the first 1st at least 371 days after
  the sleeve's first invested day, to 2025-10-31); fewer than 5 scored years: dropped (listed).

## Crash calendar: each market's own, by one pre-set rule

fastcap-1's US rule (a day at least 15% below the maximum of the preceding 92 calendar days opens
or extends an episode; overlaps merge; `fastcap1.fast_falls`) was set for stocks. A 15% fall
almost never happens on a 2-year bond and is routine on natural gas, so the **drop is scaled to
the market's own volatility**:

drop_m = 0.15 x sigma_m / 0.16,

where sigma_m is the standard deviation of the market's daily log changes (trading days, x
sqrt(252)) over its scored window, and 0.16 is a round long-run annual volatility of the US stock
market for which the 15% rule was written (fixed here, not fitted). Span 92 days, merge rule,
rebound (trough + 1 .. trough + 91), the counting rule (peak inside the scored window, trough + 91
before 2025-10-31) and the calm days (`fastcap1.calm_mask`, unchanged: outside every window and
rebound and outside fastcap-1's 2008 and 2022 slow windows) are fastcap-stocks-1's. The level is
the one the sleeve holds (excess level for `usb3` and `fx8`, adjusted close for the ETFs). The
calendar is a measuring device, the same for every book of a market; sigma_m uses the market's
whole scored window (not tradable, not a rule input). Markets without a counted window keep their
Sharpe d in the pool and add nothing to K1/K2 (listed). The unscaled 15% calendar is shown only.

## Measures and pooling (fastcap-stocks-1's, unchanged)

Per market and book: `fastcap1.measures`; per market d: `fastcap1.sharpe_diff` (paired stationary
bootstrap, mean block 20 days, 2,000 draws, seed 0). Pooled D = plain mean of per-market d;
pooled SE = fastcap-stocks-1's joint stationary block bootstrap on the common calendar grid (mean
block 20 days, 2,000 draws, seed 0; the 260-day block shown); crash sums over every market's
windows; count of markets with d > 0; count passing K1-K3 alone (descriptive).

**Exposure statement (convention point 3):** rule X lets the realised share drift and differently
by forecast, so the crash conditions K1 and K2 are **judged per unit of mean share**: each
market's crash loss and crash + rebound are divided by that book's mean daily share over the
market's scored window before summing. The raw sums and the rule-C sums are shown beside.

## Kill rule and verdict (decided on `ns26`, rule X, each of `fc-ewma10` and `rs-42` against `slow-d`)

- **K1:** pooled crash loss per unit share of the book not at most 0.75 x the twin's (twin's <=
  0: fails).
- **K2:** pooled crash + rebound per unit share of the book below the twin's.
- **K3:** pooled D / pooled SE < -1.
- **K4 (breadth):** d > 0 in fewer than **10 of 26** markets (the binomial 5% lower tail at
  p = 0.5 for 26 independent markets is 8; +2 for correlation, as fastcap-stocks-1's 7 + 2; set
  now). Convention point 4: the count under rule C is reported beside; the verdict uses rule X.
  If markets are dropped, the threshold is recomputed the same way (5% tail + 2) and stated.

A book is **dead** if any of K1-K4 holds, **alive** ("passes on non-stock markets, description
only") if none does. Two books: a pass of either is reported as one of two. Shown, never
deciding: the per-class pools (`usb3`, `fx8`, `egb3`, `com12`; also bonds = `usb3` + `egb3`),
the rule-C run, raw (not per-share) crash sums, the unscaled 15% calendar, `baskets`, `us-etf`,
the 260-day block, `plain`, `rs-42` against `fc-ewma10`, per-market verdicts. Not a reason to
change the verdict.

Expectation, stated before numbers: the cap is dead here too. pooled-2 found own-vol costs on the
commodity currencies (vol spikes come after `tsmom12` has left); commod-flip-1 found jump and
supply-shock re-entries pay more on commodities. Both point to a fast cap that cuts after spikes
that the sleeve's return does not follow, i.e. a calm-day and rebound drag like the stocks'.

## Counting (`tries.md`, appended by the run, first run only)

One row per book x set. `ns26` rule X: `fc-ewma10`, `rs-42` = `variant`, `slow-d` = `baseline`,
`plain` = `robustness`. All others `robustness`: `ns26` rule C (3, labelled `-C`), `usb3`, `fx8`,
`egb3`, `com12` rule X (3 each), `baskets`, `us-etf` rule X (3 each). Sharpe cell = mean
per-market Sharpe; total and drawdown = per-market medians; turnover = mean a year.

## Tests (offline, synthetic, `tests/test_fastcap_nonstock1.py`)

- The scaled drop: a series with twice the volatility gets twice the drop; the calendar on a
  hand-built level finds the hand-placed falls.
- Per-share pooled K1/K2 on hand-built inputs (each of K1-K4 kills alone); K4 threshold for 26
  is 10.
- No look-ahead in the rule-X books: changing returns after day D leaves every book's share
  through D + 1 unchanged.
