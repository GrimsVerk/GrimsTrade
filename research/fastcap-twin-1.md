# fastcap-twin-1: is the fast cap's rule-X Sharpe cost on non-stock markets "holds less" or a real cost?

Lane `fastcap-twin-1` (DEEPER; fastcap-nonstock-1 follow-up, #347), 2026-12-07 (UTC). Branch
`fastcap-twin-1`, PR #358. Research only: fake money, cached keyless data, no download (#347's 23
dividend-adjusted ETF closes copied into the git-ignored `research/data/adj/` from an older lane
worktree, 9.6 MB; pooled-2's data-long-3 cache; no Yahoo request), no change to the gym, the daily
runner, the scoreboard, the workflows, the live strategies or the `own_vol_70` paper book.
Nothing after 2025-10-31 read; the held-out year untouched. Card (pushed at 14:11 UTC before any
number, clock line corrected in a second commit at the same time):
[`cards/fastcap-twin-1.md`](cards/fastcap-twin-1.md). Tables:
[`results/fastcap-twin-1.md`](results/fastcap-twin-1.md) (+ `.json`). Code:
`lib/fastcaptwin1.py` (imports #347's modules, none edited; committed at 14:14 before the run);
tests `tests/test_fastcaptwin1.py`.

**The data are not fresh.** Every market and book was run by #347. This is a methods check on
seen data; #347's verdict stands as written whatever this shows.

## The answer on one screen

**Real cost, by the card's reading.** Held at the fast book's own mean share, slow own-vol is
still ahead by almost as much: **D_M = -0.057 (SE 0.035, -1.62 SE)** against #347's rule-X
D_X = -0.062 (-1.78 SE). The share gap (0.640 against 0.685) is worth **S = +0.006** (SE 0.004),
about **12% of the 0.048 gap** between rule C and rule X on this pair. The card expected +0.006 to
+0.01 from the slope of Sharpe on share; it came out at the low end. The fast cap's rule-X
Sharpe cost on bonds, currencies and commodities is not an artefact of it holding less.

| ns26, 26 markets, rule X unless `-C` | D | SE | D / SE | Median d | Ahead |
|---|---:|---:|---:|---:|---:|
| `fc-ewma10` - `slow-d` (#347, reproduced) | -0.062 | 0.035 | -1.78 | -0.026 | 11 |
| **`fc-ewma10` - `slow-sm` (share-matched twin, deciding)** | **-0.057** | 0.035 | **-1.62** | -0.014 | 12 |
| share part S = `slow-d` - `slow-sm` | +0.006 | 0.004 | +1.42 | +0.001 | 15 |
| reverse: `fc-sm` (fast grid at `slow-d`'s share) - `slow-d` | -0.048 | 0.033 | -1.46 | -0.010 | 13 |
| `rs-42` - `slow-smrs` (its own matched twin) | -0.029 | 0.014 | -2.00 | -0.028 | 9 |
| `rs-42` - `slow-d` (#347) | -0.023 | 0.016 | -1.51 | -0.011 | 11 |
| `fc-ewma10-C` - `slow-d-C` (#347, rule C) | -0.015 | 0.030 | -0.49 | +0.010 | 16 |

SE: #347's joint stationary block bootstrap (block 20 days, 2,000 draws, seed 0); with the
260-day block `fc - slow-sm` has SE 0.043 (D / SE -1.32). Reproduction: on every market the
grid book at 0.66 and the rule-X and rule-C books equal #347's Sharpe to 1e-9, and the pooled
D_X equals #347's; no twin share fell outside the grid (none flagged).

## What it shows (descriptive)

- **Holding less costs little here, and in the expected direction.** Across the slow rule-X
  grid, mean Sharpe rises with share by about 0.02 per 0.1 of share (0.164 at share 0.38, 0.215
  at 0.68, 0.261 at 0.93). Own-vol sizing itself costs on these markets (#347's `plain`, share 1,
  0.262). Moving the slow twin from 0.685 down to 0.640 takes 0.006 off it, and that is all the
  share explains.
- **Both directions agree.** Lifting the fast book to the slow book's share (`fc-sm`, -0.048)
  closes about as little as lowering the twin (`slow-sm`, -0.057). Neither leaves D within one SE
  of zero.
- **`rs-42` looks worse when matched** (-0.029, -2.00 SE): it holds more than `slow-d` (0.727),
  so its share-matched twin is a higher-share slow book, which earns more here.
- **Crash side at equal share** (raw sums, own-vol-scaled calendar; no per-share division
  needed): `fc-ewma10` loses 5.26 inside the 292 windows against 8.16 for `slow-sm` (ratio 0.64;
  #347 per share 0.61), and crash + rebound -4.60 against -7.13. The crash saving is real at
  equal exposure; it is bought with the calm-day drag (2.5% a year against 3.8% for `slow-sm`).
- **By class, the matched twin changes nothing.** US Treasuries -0.236 (SE 0.056, 0 of 3
  ahead), bonds together -0.162 (-3.33 SE), currencies -0.014, euro bond ETFs -0.087,
  commodities -0.033. S is +0.000 to +0.007 in every class.
- **The first two scored years** (left out of the scoring, books unchanged): D_X -0.048
  (-1.21 SE), D_M -0.039 (-1.00 SE, on the line), D_C -0.009; the C-X gap shrinks from 0.048 to
  0.039. So the warm-up years carry about 0.01 of the gap; most of it is later.
- **Where the C-X gap sits (post hoc, from the run's per-market numbers, no SE; not on the
  card).** Of the 0.048, commodities contribute 0.034 (70%), currencies 0.013, US Treasuries
  0.008, the euro bond ETFs -0.007; 18 of 26 markets have a positive gap. It is mostly the fast
  book's own Sharpe that moves (-0.068 from C to X, the slow book's -0.020). The largest gaps are
  four short commodity ETFs (CANE +0.27, CORN +0.25, CPER +0.23, SOYB +0.15). There the fast
  book's rule-C Sharpe is 0.19 to 0.33 higher than under X. With 10-19 scored years, a k solved
  on the whole window can fit the fast forecast's sigma distribution in a way an expanding k
  cannot. This is a reading of the rule-C side's in-sample advantage (kfair-1's mechanism, here
  larger for the fast forecast), not shown separately.

## Reading for the record

- #347's rule-X kill of `fc-ewma10` (K3, -1.78 SE) **is not a share artefact**: at equal share
  the book is still -1.62 SE behind (K3 would still kill if the twin had been share-matched). The
  rule-C pass is the side that needs explaining, and most of that is the in-sample k on short
  commodity histories (post hoc).
- Nothing changes anywhere. #347's verdicts stand as written; the k convention (rule X headline)
  is unaffected. If anything this supports it: here rule C flattered the fast book's own Sharpe
  by 0.068.

## Card against run (deviations and disclosures)

- None in data, books, grid, twin, pooling or readings. The share-matched twin is as carded
  (reentry-placebo-1's bracketing mix of two grid books 0.01 apart in target).
- **Clock.** The lane was cut off by the shared usage limit after the code commit (14:14 UTC)
  and resumed at 14:36; no number was computed in between. One run with `--log` (14:36-14:44).
- **A display bug, fixed after the run.** The "Book vs twin" crash table was keyed by the book
  name, so the `fc-ewma10` vs `slow-sm` row was overwritten by the `fc-ewma10` vs `slow-d` row
  (the first tables showed 0.57, which is the ratio against `slow-d`). The key was changed to
  the pair (commit after the run), and the tables were regenerated by a second run without
  `--log` (no new tries rows); all other numbers are the same in both runs. The ratio against
  `slow-sm` (0.64) is also given by the book sums, which were right in both.
- The per-market `d` uses `fastcap1.sharpe_diff`; per-market crash sums carry no SE (as #347).
- The post hoc gap decomposition above was computed from the run's JSON after the results were
  seen; it is not on the card and has no SE.

## Counts

12 rows in `tries.md`, all `robustness`: `slow-sm@ns26`, `fc-sm@ns26`, `slow-smrs@ns26`,
`slow-sm@{usb3,fx8,egb3,com12}`, and five `@ns26-late` rows (`fc-ewma10`, `slow-d`,
`fc-ewma10-C`, `slow-d-C`, `slow-sm`). Sharpe cell = mean per-market Sharpe, total and drawdown =
per-market medians. No new mechanism, no gate, no variant; the bar is not approached;
`register/BAR.md` not edited.

## Do not redo

A share-matched rule-X slow twin (grid 0.30-0.99, bracketing mix) for fastcap-nonstock-1's
`fc-ewma10` and `rs-42` on `ns26`: the rule-X Sharpe cost is real (D -0.057 at equal share,
-1.62 SE; share part +0.006, 12% of the C-X gap); the reverse match and the late-years cut
agree.

## Follow-ups

- DEEPER (low priority, methods): rule C's in-sample k flatters the fast (`ewma10`) forecast
  more than `sigma52` on short histories (here +0.068 against +0.020 of own Sharpe, mostly four
  commodity ETFs, post hoc). A planted check on synthetic short series (10-19 years) could size
  that bias by forecast speed. It only matters for old rule-C records of fast books (fastcap-1,
  reshare-1, fastcap-stocks-1); nothing new uses rule C.
- None for the fast cap itself: on single non-stock markets it is dead under rule X at equal
  share too, and its rule-C pass is not the robust side.
