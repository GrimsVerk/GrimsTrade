# reshare-1: after a fast risk cut, lift the share back on a fixed timetable

Lane `reshare-1` (DEEPER), card written 2026-12-02 13:30 UTC **before any number of this lane
was computed** (no trial run of any rule below; the commit time is the record). Seen before
writing: fastcap-1 (#253: record, card, tables, `lib/fastcap1.py`, its review note on the k
asymmetry), conformal-1 (#251), SUMMARY, `fast-reentry.md`, `bear-legs.md`,
`reentry-reconcile-1.md` and the ideas rows of the re-entry line. Research only: fake money,
cached keyless data (no download; the six's price cache is a local copy of the git-ignored
`research/data/` of an older lane worktree, identical by checksum in two of them; French daily
factors from the local cache snapshot `french/2026-11-12`), no change to the gym, the daily
runner, the scoreboard, the workflows, the live strategies or the `own_vol_70` paper book.
Nothing after 2025-10-31 is read; the held-out year is not touched.

## What was tried before, and what is new here

- fastcap-1 (#253): a 10-day EWMA forecast of the `tsmom12` sleeve's risk as a daily cap cuts
  the loss inside five fast crashes by about a third against slow own-vol (sigma52) at the same
  exposure (0.186 against 0.278), but gains less in the three months after the troughs (0.168
  against 0.277) and earns 2.9 points a year less on calm days: dead on K2 and K3. Its review
  found that the fast books' expanding k against the twin's constant in-sample k explains about
  a quarter of the Sharpe gap.
- conformal-1 (#251): the same rebound problem: the risk estimate stays high after the trough.
- #94, #96, #103 (`fast-reentry`, `arm3-12`), #178 (`reentry-reconcile-1`), `bear-legs`,
  `omori-clock`: all change the trend **signal**'s re-entry (when the sleeve holds an asset
  again), or try to tell a bear rally from the bottom; none works ("early rallies look just like
  the bottom", AUC 0.47-0.54).

**Untested, and this lane's question:** keep the trend signal as it is and change only the
**size**'s re-entry after a fast cut: once the fast share has fallen well below the slow share,
lift a floor under the share on a **fixed, pre-declared timetable** (linear from 0 back to the
slow own-vol share over N trading days), whatever the fast forecast says. The timetable needs no
reading of the rebound, so it cannot be fooled by an early rally in the way the signal rules
were; it only bets that a fast cut is worth most in its first weeks.

## Hypothesis

At the same mean exposure, the re-shared book keeps most of the fast cap's crash saving
(its F6 crash loss at most 0.75 x slow own-vol's), does not give it back in the three months
after each trough, and keeps Sharpe within one SE of slow own-vol. One direction. A pass is
**description only**: no live change, and any pick would have to clear
`research/register/BAR.md` (N_eff 510, z >= 4.70), which a risk dial cannot.

## Data

As fastcap-1, unchanged (its code is imported, not copied or edited):

- **The six (deciding):** the `tsmom12` sleeve on SPY, QQQ, TLT, GLD, BTC, ETH
  (`fastcap1.six()`: `lstrend2_run.tsmom12_sleeve()`, gym fills at the next open, gym costs,
  dividend-adjusted bars, daily excess over the 13-week bill on calendar days).
  **S = 1997-02-01..2025-10-31.**
- **US market (confirmation):** Ken French's daily market and conformal-1's paper `tsmom12`
  sleeve (`fastcap1.us()`). **US-A, 1930-07-01..1993-12-31: deciding for confirmation.**
  **US-B, 1994-01-01..2025-10-31:** shown, not deciding. Crash windows by fastcap-1's rule
  (`fastcap1.fast_falls`, 15% below the preceding 92-day maximum, merged), with fastcap-1's
  inclusion rule (peak inside the window, trough + 91 days before its end).

## Forecasts (data through day D only)

- Fast: fastcap-1's `ewma10` (half-life 10 calendar days on the sleeve's daily excess).
- Slow: own-vol's sigma52 (weekly sums over the last 52 complete weeks), fastcap-1's
  `sig52_series`.
- Robustness speeds are not re-run: fastcap-1 showed 5 and 21 days behave like 10.

## k: one rule for every book (the review's asymmetry removed)

Every book below gets a **constant k solved in-sample** (bisection) so that its **realised mean
daily share over the scored window equals T = 0.66** (fastcap-1's realised exposure). This uses
the window (in-sample), the same way for every book, so it favours none. The re-shared book has
two forecasts: its fast and slow k start at the k that give `fc-ewma10` and the twin a mean share
of 0.66 alone, and both are then multiplied by one common factor c, solved so the re-shared
book's own mean share is 0.66.

## Rules (all books: the `tsmom12` sleeve x share + bills; fastcap-1's `overlay`)

Daily decisions on every calendar day D (as fastcap-1), **lag 2** (information through D's
close, fill on D + 1, first full day D + 2), **no-trade band 0.05**, **5 bps** a reset on
|change| x sleeve gross, all from fastcap-1's constants.

- **`slow-d` (deciding twin):** target = s_D = min(1, k_s / sigma52_D).
- **`fc-ewma10` (comparator):** target = f_D = min(1, k_f / ewma10_D). Re-scored here with the
  constant k (fastcap-1 used an expanding k).
- **`rs-N` (the re-share books):** f_D and s_D as above (scaled by c). A state machine on the
  decision days, using only f and s up to D:
  - **normal:** target = f_D. If f_D < **0.75 x s_D** (the fast share at least 25% below the
    slow share: the margin), an **episode** starts on D (D0 = D, j = 0, target f_D).
  - **in an episode:** j = the number of weekdays (Monday-Friday) after D0 up to and including
    D. If f_D >= s_D the episode ends and the state is normal again (target f_D; a new episode
    can start on a later day). Otherwise **target = max(f_D, s_D x min(1, j / N))**: the
    fast cap still binds while the floor is low, the floor reaches the slow share after N
    weekdays, and from then the book holds at least the slow share until the fast share is back
    at or above it.
  - Days where either forecast is missing: no reset (fastcap-1's warm-up rule).
- **N:** main **42** trading days (about two months; selectable variant `rs-42`); robustness
  **21** and **63** (`rs-21`, `rs-63`, shown, never deciding). The margin (0.75) is fixed, not
  varied.
- **Shown only:** `fixed` (share 0.66 reset each Friday); `fc-ewma10-x` (fastcap-1's book with
  its expanding k, to tie back to its record).

## Windows and measures

fastcap-1's, unchanged: F6 = 1998-07-17..08-31, 2008-09-19..11-20, 2011-07-07..08-08,
2018-01-26..02-08, 2020-02-19..03-23 (deciding); 2018-09-20..12-24 shown; rebound = trough + 1
.. trough + 91; calm days outside every fast window and its rebound and outside 2008-crisis and
2022-rates. Measures: mean share, Sharpe (365), d against the twin (paired stationary bootstrap,
block 20, 2,000 draws, seed 0; SE = sd of draws), growth a year, worst drawdown, turnover and
cost a year, **crash loss** (minus the summed log growth over F6), **crash + rebound** (summed
log growth peak to trough + 91), per window, calm-day excess a year. Added here (descriptive):
**rebound gain** (summed log growth trough + 1..+ 91 over F6), the **part of `fc-ewma10`'s crash
saving kept** ((twin loss - book loss) / (twin loss - `fc-ewma10` loss)), the **share of days
in an episode** and **episodes a year**, and d of `rs-N` against `fc-ewma10`.

## Kill rule and pass (decided on the six, window S, `rs-42` against `slow-d`)

fastcap-1's K1-K3 form, unchanged. `rs-42` is **dead** if any holds:

- **K1** (keeps the crash saving): its F6 crash loss is not at most 0.75 x the twin's. If the
  twin's F6 crash loss is <= 0, K1 fails.
- **K2** (no give-back): its F6 crash + rebound log growth is below the twin's.
- **K3** (Sharpe): d / SE < -1 against the twin over S.

If `rs-42` survives on the six, US-A is checked with K1-K3 (its rule windows, its own matched
books): all hold -> **"pass, description only"**; otherwise **"six only, not confirmed"**. One
selectable variant. `rs-21`, `rs-63`, US-B, `fixed`, `fc-ewma10`, `fc-ewma10-x` are shown,
never deciding and never a reason to change the verdict. Five windows from one history carry
no standard error; the 25% margin of K1 is set so that a near tie fails.

## Counting (`tries.md`)

One `variant` row (`rs-42@six-S`). `baseline` rows on the six: `slow-d`, `fc-ewma10`,
`fc-ewma10-x`, `fixed`. `robustness` rows: `rs-21`, `rs-63` on the six, and every US-A and US-B
book. Appended when the run computes them (first run only).

## Tests (offline, synthetic)

- The state machine: no episode while f >= 0.75 s; an episode starts on the first day below;
  the floor is s x j / N on weekdays and reaches s after N weekdays; weekends do not advance j;
  the episode ends when f >= s; the target is never below f and never above max(f, s).
- No look-ahead: changing f or s after D leaves every target through D alone.
- The common-k scaling: the solved book's mean share equals T.
