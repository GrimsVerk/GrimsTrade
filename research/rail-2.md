# rail-2: rail-1's carded tests on the raw NBER railroad index, US 1857-1870

Lane `rail-2`, 2026-12-08 (UTC). Branch `rail-2`. Research only: fake money, cached files, no
fetch, no change to the gym, the daily runner, the scoreboard or the live strategies. Card:
[`cards/rail-1.md`](cards/rail-1.md) (#242) with its amendment, run as written; the only
changes are in the addendum [`cards/rail-2.md`](cards/rail-2.md) (pushed before any number):
FIRST_YM 1857-01, the file pinned, the railroad `Spec`s from 1857-02. Code: `lib/rail1.py`,
tests `tests/test_rail1.py`.

## Data and terms

- **NBER Macrohistory m11005**, "American railroad stock prices", F.R. Macaulay (NBER 1938),
  pp. A142-A161; monthly 01/1855-07/1914, 12/1914-01/1937; dollars per share, a chain index of
  13-month segments weighted by shares outstanding each year. 1855-1856 are an unweighted
  splice NBER calls unreliable: not used (FIRST_YM 1857-01).
- Hand download by the CoS browser agent (data.nber.org disallows scripts), 2026-12-07, about
  20 KB, pinned as `snaps.MANUAL_NBER_PIN` (`<cache_root>/manual-2026-12-07/nber/`), a
  byte-identical copy in `<cache_root>/e4-indep-1/nber/` for the own-vol path; sha256 of the
  `.dat` `c6f03bd3...6c6a7a` (full value in `lib/rail1.py`, checked on every run).
- **Terms:** NBER Macrohistory Database, free for research use, cited here. The raw file is
  never committed or republished; records show statistics only (licensed-data rule). One glance
  at raw rows happened (the first five 1855 levels, outside the window, a format check).

## Before scoring (card): the raw file is not smoothed

Computed and pushed before any rule number (`rail1.py before`):

| Series | Months | Missing inside | Lag-1 acf (pairs) | Noise line | Lag-2 acf | Zero-change months | Mean, sd of log returns | Stale-suspect |
|---|---:|---:|---:|---:|---:|---:|---|---|
| m11005 raw, 1857-01 to 1870-12 | 168 | 0 | +0.240 (166) | 0.128 | -0.063 | 0.6% | +0.0037, 0.0412 | yes |
| m11005a smoothed (rail-1, for comparison) | 168 | 0 | +0.961 (166) | 0.128 | +0.911 | 9.0% | sd 0.017 | (refused) |

- 167 monthly returns, lag-1 acf +0.240: the CoS manifest's "about +0.24, n 167" checks out.
  It is what a time-averaged monthly index shows (Schwert 1990: .26 for Macaulay 1857-1862,
  Working's 0.25 for averages of a random walk), far from the smoothed curve's +0.96; lag 2 is
  near zero (-0.063), as averaging (one-month overlap) predicts and a two-sided smoother does
  not. The sd (0.041) is close to Schwert's 0.051 for 1857-1862 and 2.4 times m11005a's.
  `check_raw` (lag-1 below 0.80) passes.
- **Stale-suspect: yes** by insure-1709-1's rule (lag-1 above the noise line), as the card
  expected for an averaged index: the AR(1) and block-bootstrap nulls (p_AR) are the deciding
  timing nulls, and GAP 1 (signal one month older than the last average) stays.
