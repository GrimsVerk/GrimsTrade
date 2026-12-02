# fastcap-stocks-1: the fast cap (and the re-share timetable) on single stock markets, pooled

Lane `fastcap-stocks-1` (WIDER), card written 2026-12-02 ~16:40 UTC **before any number of this
lane was computed** (no trial run of any rule below; the commit time is the record). Seen before
writing: fastcap-1 (#253: record, card, `lib/fastcap1.py`), reshare-1 (#256: record, card,
`lib/reshare1.py`), pooled-1 (#142: record, `lib/pooled1.py`, `lib/pooled1_core.py`) and the
Lane queue item 11. Research only: fake money, cached keyless data (no download), no change to
the gym, the daily runner, the scoreboard, the workflows, the live strategies or the
`own_vol_70` paper book. Nothing after 2025-10-31 is read; the held-out year is not touched.
Next-steps item 11(a) (own-vol reset frequency) belongs to lane `vol-reset-1`: not touched here.

## What was tried before, and what is new here

- fastcap-1 (#253): a 10-day EWMA forecast of the `tsmom12` sleeve's risk as a daily cap
  (`fc-ewma10`) is dead on the six (K2, K3) and on US 1930-1993 (K3). The Sharpe loss sits in the
  coin years; on the plain US market 1994-2025 (US-B, **seen after the verdict, shown only**)
  it held all three conditions.
- reshare-1 (#256): with the same constant in-sample k for every book (mean share 0.66),
  `fc-ewma10` still dies on the six (d -0.131, SE 0.069) and on US-A (K3, d -0.126, SE 0.057),
  holds all three on US-B; the 42-weekday re-share timetable (`rs-42`) is better than the plain
  cap everywhere but still dies on K3 (six d -0.063, SE 0.054; US-A -0.055, SE 0.045); on US-B
  level with the twin (d -0.017, SE 0.051), K1 fails there.

**Untested, and this lane's question:** does the US-B sighting (a fast cap that holds up on a
plain stock market) carry to **other stock markets**, which neither lane looked at? The test
markets are the stock indices outside the US. All US series (the US market, the US industries,
US-listed US-stock ETFs) share the sighting's market and calendar: they are **shown, never
deciding**. No coins, no bonds, no commodities.

## Hypothesis

On single non-US stock markets, at the same mean exposure, a fast (10-day EWMA) cap on the
`tsmom12` sleeve, with or without reshare-1's 42-weekday timetable, loses at least a quarter
less than slow own-vol inside each market's fast crashes, does not give it back in the 91 days
after the troughs, and keeps Sharpe within one SE, pooled across markets. One direction. A pass
is **description only**: no live change (the live book holds coins, where the cap failed), and
any pick would have to clear `research/register/BAR.md`, which a risk dial cannot.

## Data (all already in the local cache)

- **Test set `nonus23` (deciding):** pooled-1's 23 non-US stock indices (insure-2's Yahoo files,
  cache `insure-2/raw-2026-11-18/yahoo/`, loaded by `pooled1.load_indices`): DEV13 (Japan,
  Canada, UK, Australia, Hong Kong, Germany, Singapore, France, Switzerland, Belgium,
  Netherlands, Austria, Spain) and WIDE10 (Italy, New Zealand, Israel, Korea, Taiwan, India,
  Brazil, Mexico, Malaysia, Indonesia). Price indices in local currency (the DAX is a total
  return index), not cleaned (pooled-1's caveat), each from its own first day.
- **Shown only (US, not independent of the US-B sighting):** `us10`, the 10 French US industries
  (daily, cache snapshot `french/`, `pooled1.load_us10`); `etf-us`, IWM and VNQ (dividend-adjusted
  closes, git-ignored `research/data/adj/`, a local copy of an older lane worktree's cache).
- **Shown only (non-US but baskets of the test indices, so not added to the pool):** EFA, EEM.
- Excluded as not stock markets: IEF, LQD (bonds), DBC, SLV (commodities); the six (coins).
  The plain US market itself was scored by fastcap-1 and reshare-1 (US-A, US-B) and is not
  re-run.

## Sleeve, forecasts and books (fastcap-1 / reshare-1 code, imported, not edited)

- **Sleeve per market:** fastcap-1's paper `tsmom12` on one index (`fastcap1.us_sleeve`: Friday
  close against 365 days earlier, long or flat from the next session, 2 bps a side), with the
  bill rate set to 0 (no local bill series; pooled-1's "cash at 0"), so the sleeve's excess is
  position x the index's daily return. Calendar-day grid, 0 on non-trading days (as fastcap-1's
  US frame).
- **Forecasts:** `sigma52` (`fastcap1.sig52_series`, own-vol's weekly 52-week forecast, from the
  sleeve's first invested day) and `ewma10` (`fastcap1.ewma_sigma`, half-life 10 calendar days).
- **Books (all: daily decisions, lag 2 calendar days, no-trade band 0.05, 5 bps a reset;
  `fastcap1.overlay`):**
  - `slow-d`: min(1, k / sigma52) (the twin);
  - `fc-ewma10`: min(1, k / ewma10);
  - `rs-42`: reshare-1's state machine (`reshare1.reshare_targets`, margin 0.75, N = 42
    weekdays) on the fast and slow shares, with the common scale c applied to both k's.
  - **k rule (reshare-1's, symmetric):** per market and book, a constant k (or scale c for
    `rs-42`, with the market's `fc-ewma10` and `slow-d` k's) solved in-sample by bisection so the
    mean daily share over the market's scored window is **0.66**. Disclosed: in-sample, same for
    every book.
- **Scored window per market:** from the first 1st of a month at least 371 days after the
  sleeve's first invested day (sigma52 and the EWMA both warm) to 2025-10-31. Markets with
  fewer than 5 scored years are dropped (listed in the record).

## Windows (fastcap-1's US rule, applied to each market's own index)

- **Fast crashes:** `fastcap1.fast_falls` on the market's price index (a day at least 15% below
  the maximum of the preceding 92 calendar days opens or extends an episode; overlapping
  episodes merge). A window counts if its peak lies inside the scored window and its trough +
  91 days before 2025-10-31. **Rebound:** trough + 1 .. trough + 91. **Calm days:**
  `fastcap1.calm_mask` (outside every window and rebound, and outside the 2008 and 2022 slow
  windows). Markets with no counted window keep their Sharpe d in the pool but add nothing to
  K1 / K2 (listed).

## Measures

Per market and book: `fastcap1.measures` (share, Sharpe on daily excess with the 365
convention, worst drawdown, turnover, crash loss = minus the summed log growth over the market's
windows, crash + rebound = summed log growth peak to trough + 91, calm-day excess a year).
Per market d (`fc-ewma10` and `rs-42` each against `slow-d`, and `rs-42` against `fc-ewma10`):
`fastcap1.sharpe_diff` (paired stationary bootstrap, mean block 20 days, 2,000 draws, seed 0).

**Pooling (fixed here):**

- **Pooled D** = the plain mean of the per-market Sharpe differences over the set's markets.
- **Pooled SE**: a **joint** stationary block bootstrap on the common calendar grid (mean block
  20 days, 2,000 draws, seed 0): each draw resamples the same calendar days for every market at
  once (keeping the correlation across markets, which share crash dates), recomputes each
  market's Sharpe difference on its resampled days inside its scored window, and averages; SE =
  sd of the draws. A 260-day mean block is run as a check (shown).
- **Pooled crash loss / crash + rebound:** the sums over every market's windows (each market
  weighted by its windows).
- **Share of markets with d > 0**, and the share of markets that survive K1-K3 on their own
  (descriptive: single markets have few windows).

## Kill rule and pass (decided on `nonus23`, each of `fc-ewma10` and `rs-42` against `slow-d`)

fastcap-1's K1-K3, applied to the pooled sums and the pooled D:

- **K1:** pooled crash loss of the book not at most 0.75 x the twin's (twin's <= 0: fails).
- **K2:** pooled crash + rebound of the book below the twin's.
- **K3:** pooled D / pooled SE < -1.
- **K4 (breadth):** d > 0 in fewer than 9 of the 23 test markets (the binomial 5% lower tail
  at p = 0.5 when markets were independent is 7; 9 allows for their correlation; set now).

A book is **dead** if any of K1-K4 holds. If neither book is dead: "pass on non-US stock
markets, description only". Two selectable books: a pass of either is reported as one of two.
Shown, never deciding: DEV13 and WIDE10 separately, `us10`, `etf-us`, EFA, EEM, the 260-day
block check, per-market verdicts, `rs-42` against `fc-ewma10`. Not a reason to change the
verdict.

## Counting (`tries.md`, appended by the run, first run only)

One row per book x set: sets `nonus23` (deciding), `dev13`, `wide10`, `us10`, `etf-us`,
`efa-eem`. Rows on `nonus23`: `fc-ewma10`, `rs-42` = `variant`; `slow-d` = `baseline`. All
other sets: `robustness`. Sharpe cell = the mean per-market Sharpe; total and drawdown cells =
the per-market medians; turnover = mean a year.

## Tests (offline, synthetic, `tests/test_fastcap_stocks1.py`)

- The sleeve built with rf = 0 equals position x return; the scored window starts on a 1st at
  least 371 days after the first invested day.
- The joint bootstrap draws the same days for every market (a market duplicated gives pooled
  draws equal to the single market's).
- Pooled K1-K4 on hand-built inputs (each condition kills alone).
- No look-ahead: changing returns after day D leaves every book's share through D + 1
  unchanged.
