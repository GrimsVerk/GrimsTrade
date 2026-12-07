# fastcap-twin-1: is fastcap-nonstock-1's rule-X Sharpe cost "holds less" or a real cost? A share-matched twin

Lane `fastcap-twin-1` (DEEPER; fastcap-nonstock-1 follow-up, #347), card written 2026-12-07
~14:10 UTC (clock line corrected from "~14:25" in a second commit, still before any number) **before any number of this lane was computed** (no grid book built, no twin mixed, no
Sharpe or share printed; only the cached files were listed and copied; the commit time is the
record). Seen before writing: the record, card, tables and code of fastcap-nonstock-1 (#347), the
records of kfair-1 (#267) and reentry-placebo-1 (#279, its share-matched twin design), the k
convention in `docs/DECISIONS.md` (2026-12-02) and `research/protocol.md`. Research only: fake
money, cached keyless data (no download; the 23 dividend-adjusted ETF closes of #347 copied into
the git-ignored `research/data/adj/` from an older lane worktree, 9.6 MB, and pooled-2's
data-long-3 cache; no Yahoo request), no change to the gym, the daily runner, the scoreboard, the
workflows, the live strategies or the `own_vol_70` paper book. Nothing after 2025-10-31 is read;
the held-out year is not touched.

**The data are not fresh.** All 26 markets and every book here were run by #347, whose numbers are
known: under rule X (target 0.66) `fc-ewma10 - slow-d` D = -0.062 (SE 0.035, -1.78 SE, K3 kills),
mean daily share 0.640 against 0.685; under rule C D = -0.015 (SE 0.030), both at 0.66. This lane
is a **methods check on seen data**: it re-scores nothing, and #347's verdict stands as written
whatever the result (the convention: old records are not re-scored).

## Question

Under rule X the fast book holds less than its slow twin (0.640 against 0.685 mean daily share on
`ns26`). Is the rule-X D of -0.062 (a) **"holds less"**: the gap closes when the slow twin is held
at the fast book's own share; or (b) **a real cost**: the fast book is behind a slow own-vol book
of the same mean share by about as much?

## Design (fixed)

Everything below reuses #347's code unchanged (`fastcap_nonstock1`, `fastcap_stocks1`,
`fastcap1`, `kfair1`, `reshare1`, `pooled2`; imported, not edited): the same 26 deciding markets
(`ns26` = `usb3` 3 + `fx8` 8 + `egb3` 3 + `com12` 12), the same sleeve (`tsmom12` on each
market's level), forecasts (`sigma52`, `ewma10`), overlay (lag 2 calendar days, band 0.05, 5 bps
a reset), scored windows, rule X (`kfair1.expanding_k_x` + `kfair1.x_share`) and measures.

1. **Grid.** Per market, rule-X `slow-d` books (sigma52) at targets 0.30, 0.31, ..., 0.99 (70
   books), each with its own expanding k at that target (the same rule X, only the target
   differs), and their mean daily share over the market's scored window (`b.share[win].mean()`,
   #347's share measure). The k solver may be a faster, numerically equivalent form of
   `fastcap1.solve_k` (same bracket, same 60 bisection steps on mean(min(1, k / sigma))); a test
   checks it against `kfair1.expanding_k_x` (k equal to 1e-9) and the run stops unless the grid
   book at 0.66 reproduces #347's `slow-d` X Sharpe on every market (1e-9).
2. **Share-matched twin (deciding).** For market m, the twin `slow-sm` is the mix of the two
   adjacent grid books whose mean shares bracket `fc-ewma10`'s mean share in m, with the weight
   that reproduces it exactly (daily excess returns, shares, trades and costs mixed with the same
   weight; a mix of two tradable rule-X books, itself tradable): reentry-placebo-1's twin. If the
   share lies outside the grid's range, the nearest grid book is used and the market is flagged
   (listed).
3. **Quantities.** Per market d_m = Sharpe(`fc-ewma10` X) - Sharpe(`slow-sm`), `fastcap1.sharpe_diff`
   SE. **D_M** = mean over the 26 markets; SE by #347's joint stationary block bootstrap on the
   common grid (`fastcap_stocks1.pooled_se`, block 20 days, 2,000 draws, seed 0; the 260-day
   block shown). **Share part S** = D_M - D_X = mean Sharpe(`slow-d` X) - mean Sharpe(`slow-sm`),
   its SE by the same bootstrap (pair `slow-d` against `slow-sm`). Share of the C-X gap explained
   = S / (D_C - D_X), with D_C and D_X recomputed here (must equal #347's -0.015 and -0.062).

## Readings (fixed now; descriptive, never a verdict change)

- **"Real cost"** if D_M / SE(D_M) < -1: at the fast book's own share, slow own-vol is still ahead
  by more than one SE; #347's rule-X K3 kill does not come from the share gap.
- **"Holds less"** if D_M / SE(D_M) >= -1 **and** S / SE(S) >= 1: matching the share moves D by
  at least one SE of S and takes it inside one SE of zero.
- **"Fragile, not share"** if D_M / SE(D_M) >= -1 but S / SE(S) < 1: D_M crosses the line by a
  move no larger than noise; the kill was close to the line, not explained by the share.

Expectation, stated before numbers: **real cost.** On `ns26` the full slot (share 1) has a mean
Sharpe 0.044 above the slow twin at 0.685 (#347's `plain` 0.262 against 0.218), about 0.014 per
0.1 of share if linear; the share gap is 0.045, so S of about +0.006 to +0.01 at most, far short
of the 0.047 C-X gap.

## Shown, never deciding

- **By class**: D_M, S and pos for `usb3`, `fx8`, `egb3`, `com12`, bonds (`usb3` + `egb3`).
- **Markets with d_m > 0** against `slow-sm` (count; #347's K4 line was 10 of 26).
- **Crash conditions against `slow-sm`** (raw, no per-share division needed at equal share):
  summed crash loss ratio and crash + rebound, by #347's own-vol-scaled calendar.
- **Reverse twin**: `fc-sm`, `fc-ewma10` rule-X grid books (same 70 targets) mixed to `slow-d`
  X's share per market; D' = Sharpe(`fc-sm`) - Sharpe(`slow-d` X).
- **`rs-42`**: its own share-matched slow twin (the same grid mixed to `rs-42`'s share), D_M for
  `rs-42`.
- **Warm-up years**: D_X, D_C and D_M with each market's first two scored years left out of the
  scoring (books unchanged, scored from the first day two years after the scored start; markets
  then under 5 scored years are listed and kept), to see whether the C-X gap lives in the early
  years where the expanding k rests on few sigmas (#347's ETF guess).
- The share-vs-Sharpe curve of the slow grid pooled (mean share and mean Sharpe per target).

## Tries rows (logged by the run with `--log`, kind `robustness`, one row each)

`slow-sm@ns26`, `fc-sm@ns26`, `slow-smrs@ns26` (rs-42's twin), `slow-sm@<class>` for the four
classes, and `fc-ewma10@ns26-late`, `slow-d@ns26-late`, `fc-ewma10-C@ns26-late`,
`slow-d-C@ns26-late`, `slow-sm@ns26-late` (first two scored years dropped): 12 rows. Sharpe cell
= mean per-market Sharpe, total and drawdown = per-market medians (#347's convention). No variant
and no baseline row: nothing here can be selected. No new mechanism, no gate; the bar is not
approached; `register/BAR.md` not edited.
