# panel-episodes-1: the leaning shifted nulls of the BIS panel gates rest partly on shared crisis episodes, Japan above all

Lane `panel-episodes-1` (2026-12-02, UTC; DEEPER methods lane, **descriptive only**). No
strategy, no backtest, no gate, no new verdict, no count change, no adoption decision. Card:
[`cards/panel-episodes-1.md`](cards/panel-episodes-1.md) (pushed before any number, 2f8f496).
Code: `research/lib/panelepisodes1.py` (lane script), `research/lib/panelnull.py` (new reusable
helpers), tests `tests/test_panelnull.py` (7, offline). Results:
[`results/panel-episodes-1.md`](results/panel-episodes-1.md) (the card's run, 16:30 UTC) and
[`results/panel-episodes-1-posthoc.md`](results/panel-episodes-1-posthoc.md) (shown after it).
No download: cached inputs only (hh-credit-1, corp-credit-1 and house-price-1 P8 vintage files,
French international returns), through `hhcredit1` / `gatenull5` (imported, not edited).

**Question.** The three cross-country BIS panel gates W53 `hh-credit` (t -2.71, passed, killed by
R53), W54 `corp-credit` (t -1.20, fails) and W55 `house-price` (t -1.37, fails, PR #261) all had
earlier-dose ("shifted", k = 13..52 quarters) nulls leaning toward the predicted b < 0 (medians
-0.91, -1.21, -0.74) without being echoes of the true dose (gate-null-5, #259). Is the "boom
6-12 years ago, relative bust now" alignment carried by one shared set of outcome episodes?

## Answer in five lines

1. **Partly, and mostly by one episode: Japan 1990-1998.** Dropping the five card episodes
   (Nordic 1990-93, Japan 1990-98, Asian 1997-98, euro periphery 2008-12, GFC US/GB 2007-09:
   155-210 of 2,500-3,114 rows) moves the shifted median toward zero by 0.60 (W53), 0.61 (W54)
   and 0.35 (W55), beyond 92-100% of 200 random pseudo-episode drops of the same shape (random
   median move about 0, 95th percentile +0.29 to +0.47).
2. **By the card's rule** (median at least half-way to zero and beyond the 90th percentile):
   W53 and W54 **carried by the shared episodes** (0.600 vs half-way 0.455; 0.607 vs 0.603, a
   hair over), W55 **not carried** (0.348 vs 0.372, a hair under). All three verdicts sit at the
   threshold: read them as "about half of the lean", not as a clean split.
3. **One episode does most of it in all three gates: Japan's bust** (JP outcome years
   1990-1998, 39 rows): alone it moves the median 0.45 / 0.37 / 0.30 (percentile 98-100 of its
   own random benchmark; the median random move is 0.00), short of half-way in each (W53 by a
   hair, 0.452 vs 0.455; W55 0.30 vs 0.37; W54 0.37 vs 0.60), so
   "carried by one episode" is not met anywhere. Nordic, Asian and GFC US/GB drops move it
   by -0.07 to +0.07; the euro periphery by +0.09 to +0.17.
4. **The true t leans on a different episode.** Dropping the euro periphery moves the true t
   most (W53 -2.71 to -2.21, W54 -1.20 to -0.56); dropping Japan moves it little (-2.60,
   -0.90). Drop all five: W53 -2.15 (still rank 1 of 41), W54 -0.15, W55 -1.33 (unchanged).
   So the true dose's fit and the placebo calendars' lean are fed by different busts: the
   2000s credit boom before the euro-periphery bust for the true dose, the 1980s boom before
   Japan's 1990s bust for the k ~ 7-9-year calendars.
5. **Post hoc caveat: W54's core leaning band survives.** The mean t_k over k = 25..37 (the
   shifts gate-null-5 found leaning) moves W53 -2.02 to -1.42 and W55 -0.85 to -0.41 with all
   five dropped, but W54 only -3.05 to -2.89: W54's median moves because shifts outside the
   band move, not the band itself. So for W54 the strongest placebo alignment is **not** in these
   five episodes.

Nothing here changes a verdict: W53 stays killed by R53, W54 and W55 stay failed, and
gate-null-5's finding (the lean is ordinary for slow panel doses; size kept) stands.

## Episodes and the drop rule (fixed on the card before any number)

| Id | Episode (Laeven-Valencia 2013/2018; Reinhart-Rogoff 2009) | Markets | Outcome years |
|---|---|---|---|
| E1 | Nordic banking crises | FI, NO, SE | 1990-1993 |
| E2 | Japan bubble bust and banking crisis | JP | 1990-1998 |
| E3 | Asian crisis | HK, SG | 1997-1998 |
| E4 | Euro-area periphery | IE, ES, IT | 2008-2012 |
| E5 | GFC, core systemic crisis markets | US, GB | 2007-2009 |

A row (market i, decision quarter d) goes when i is in the episode and its twelve-month outcome
window overlaps the episode's years. Only outcome rows go; the shifted placebo still reads
D(i, d - k) from any year. Benchmark: 200 random pseudo-episode sets (seed 5656), each episode
replaced by as many random markets and as many consecutive years at a random start in
1979-2024.

## Results (the card's run)

| Gate | Cell | rows | true t | shifted median (SD) | lean (SDs) | rank of 41 | median move to 0 |
|---|---|---:|---:|---|---:|---:|---:|
| W53 | Base | 3,114 | -2.71 | -0.91 (1.20) | -0.75 | 1 | |
| W53 | Drop all five | 2,904 | -2.15 | -0.31 (1.28) | -0.24 | 1 | +0.60 |
| W53 | Drop E2 Japan | 3,075 | -2.60 | -0.46 (1.37) | -0.33 | 1 | +0.45 |
| W53 | Drop E4 euro periphery | 3,045 | -2.21 | -0.80 (1.13) | -0.71 | 5 | +0.11 |
| W54 | Base | 3,077 | -1.20 | -1.21 (1.34) | -0.90 | 21 | |
| W54 | Drop all five | 2,867 | -0.15 | -0.60 (1.56) | -0.38 | 26 | +0.61 |
| W54 | Drop E2 Japan | 3,038 | -0.90 | -0.84 (1.44) | -0.58 | 20 | +0.37 |
| W54 | Drop E4 euro periphery | 3,008 | -0.56 | -1.04 (1.30) | -0.79 | 26 | +0.17 |
| W55 | Base | 2,500 | -1.37 | -0.74 (0.55) | -1.34 | 5 | |
| W55 | Drop all five | 2,345 | -1.33 | -0.40 (1.03) | -0.38 | 3 | +0.35 |
| W55 | Drop E2 Japan | 2,461 | -1.38 | -0.44 (0.78) | -0.57 | 1 | +0.30 |
| W55 | Drop E4 euro periphery | 2,438 | -1.34 | -0.66 (0.72) | -0.92 | 6 | +0.09 |

E1, E3, E5 alone: median moves -0.07 to +0.07 in every gate (full table in the results file).

| Gate | drop-all median move: real / random 5-50-95% / percentile | true t move: real / percentile | Japan alone: median move / percentile |
|---|---|---|---|
| W53 | +0.60 / -0.31, -0.02, +0.29 / 100 | +0.56 / 98 | +0.45 / 100 |
| W54 | +0.61 / -0.25, +0.02, +0.37 / 99 | +1.05 / 100 | +0.37 / 100 |
| W55 | +0.35 / -0.26, +0.01, +0.47 / 92 | +0.04 / 44 | +0.30 / 98 |

All three gates reproduce their records exactly (W53 t -2.71, median -0.91, SD 1.20, rank 1,
3,114 rows; W54 -1.20, -1.21, 1.34, rank 21, 3,077; W55 -1.37, -0.74, 0.55, rank 5, 2,500;
W55's dose rebuilt from house-price-1's cached files; identical to `houseprice1.doses` on main
(#261 merged; checked, 2,815 market-quarters equal).

Caveats on the benchmark. One generator (seed 5656) is shared sequentially across the gates and
their benchmarks (W53 drop-all, W53 Japan, W54 drop-all, ...), so each gate's draws differ. The
real drop-all removes more outcome rows than the median random drop (210 vs 178 / 175 for W53 /
W54, percentile 93-94; W55 155 vs 144, percentile 60), but a similar number of shifted-fit rows
(summed over the 40 shifts: percentile 57 / 64 / 51), so the median's move is not a by-product
of dropping more placebo rows. Run after the card (post hoc check of the row counts).

## rho_k, pooled and within-market (`panelnull.rho_table`)

rho_k = corr(D(i, d), D(i, d - k)) over the rows kept at shift k; "within-market" demeans both
per market first. Full tables in the results file.

- **W53**: pooled rho falls from +0.46 (k 13) through 0 (k 24) to -0.28 (k 51); within-market
  +0.43 to -0.23, about the same. At the leaning k 27-33 (t -2.0 to -2.6), pooled -0.08 to
  -0.18, within -0.14 to -0.20. corr(t_k, rho_k x t_0): pooled +0.12, within -0.02.
- **W54**: pooled +0.30 (k 14) to -0.35 (k 52); at the leaning k 26-34 (t -3.1 to -3.5) pooled
  0.00 to -0.12, within +0.03 to -0.10. corr(t_k, rho_k x t_0): +0.25, +0.21.
- **W55**: pooled +0.19 (k 13) to -0.14 (k 25-29); within-market lower (-0.24 at k 27-29).
  corr(t_k, rho_k x t_0): -0.62 pooled, -0.52 within: the leaning shifts are mild
  *anti*-copies of the true dose, so an echo would push them the other way.

Within-market and pooled rho_k tell the same story here (market dummies already absorb level
differences in the fit); the within version is the one that matches the regression and would be
the one to show (suggestion; adoption is the lead's).

## Post hoc (shown after the card's run, not carded)

`panelepisodes1.py posthoc`: mean t_k over k = 25..37 per cell.

| Gate | Base | Drop all five | Drop Japan only | Drop euro periphery only | Drop all but Japan |
|---|---:|---:|---:|---:|---:|
| W53 | -2.02 | -1.42 | -1.63 | -1.87 | -1.83 |
| W54 | -3.05 | -2.89 | -2.83 | -2.93 | -3.11 |
| W55 | -0.85 | -0.41 | -0.57 | -0.68 | -0.70 |

W54's band stays near -3 whatever is dropped: its strongest placebo alignment sits outside the
five episodes (not searched for here: that would be a hunt). Dropping all but Japan leaves the
shifted medians at -0.78 / -0.99 / -0.67: without Japan the other four episodes add little.

## What this means for the method

- gate-null-5's reading ("a few slow country busts, any slow dose large in those markets 6-9
  years earlier fits") is half right: one named bust (Japan 1990-1998) carries about a third to
  a half of each lean, the other four named episodes little, and W54's core band none of it.
- The true t and the placebo lean draw on different episodes; together with rho_k near 0 (a
  dose-only property) this fits the lean saying little about the true fit.
- Reusable: `panelnull.rho_table` (pooled + within-market rho_k), `drop_episodes`,
  `pseudo_episodes` (a random-drop benchmark) and `family`, for any future panel gate on
  `hhcredit1`'s design. Suggested (not adopted; adoption is the lead's): show the within-market
  rho_k column and a drop-Japan-1990-98 cell beside every future 21-market panel gate.

## Size and data

No download (0 bytes). Runtime about a minute on cached files; one process.
