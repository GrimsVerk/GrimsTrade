# Card w38-anatomy-2: why W38's DK t is oversized under shared-phase nulls, and is "resting on 1920-1921" unusual?

Lane `w38-anatomy-2` (2026-12-03, UTC; DEEPER methods lane, **descriptive only**; next-steps
14(g3), from panel-snull-2 #305, and 14(j3a), from w38-sweden-1 #301). No strategy, no backtest,
no gate, no re-scoring, no verdict change, no count change, no adoption decision. **W38 stays
failed** (jst-gates-1: t -1.88, rank 3 of 21). **Card written and pushed before any number of
this lane is computed.** (Read to write it: the records of panel-snull-2, panel-dk-size-1,
w38-sweden-1 and lomo-null-1, and W38's row layout: 355 rows, 14 countries, outcome years
1904-1913, 1920-1938 and 1947, dose grid 1880-1946 with 17 markets.)

## Questions

1. **(g3)** Under 1,000 shared-phase (S) surrogates of its own dose, W38's DK t is past |2| in
   18.8% of draws (panel-snull-2; S 95% |t| 2.88). Is that the **dose** (its values, timing
   pattern and the short DK panel: T = 30 outcome years, 2 lags) or the **outcome panel** (real
   equity excess returns 1904-1947 with their shared war-time and post-war episodes)?
2. **(j3a)** Outcome years 1920-1921 carry 58% of W38's true b across all countries
   (w38-sweden-1, post hoc). How often does a 2-outcome-year window carry that much of b in W38's
   matched null fits (lomo-null-1's pool)? Is "W38 rests on 1920-1921" unusual?

## Data and code

Cached JST R6 (no download). W38 rebuilt with its own loader and fit (`jstgates1`, through
`w38sweden1.load` and `lomonull1.load_gate`; imported, not edited). S draws: regenerated exactly as
panel-snull-2's (`panelsnull2.dose_grid`, `grid_doses`, `SEED`, `BATCH`;
`paneldksize1.shared_phase`, `demeaned=False`, rng `[1442, 0, 1]`); the run asserts that the
regenerated draws give panel-snull-2's stored t's (cache `panel-snull-2/W38-S.npz`) to 1e-12.
Matched null pool: `lomonull1`'s (`load_gate`, `matched`, `cap_sample`, `N_OWN`, `N_EXTRA`,
`SEED`); FWL residuals: `paneltdrop1.capture_design` and `w38sweden1.fwl_resid`; percentiles:
`panelnull.percentile` (strictly below, ties half). New code: `research/lib/w38anatomy2.py`, tests
`tests/test_w38anatomy2.py` (offline). Results: `research/results/w38-anatomy-2.md`.

**Reproduced** when the true t is within 0.006 of -1.88 with exactly 355 rows, the S cell on the
real outcome gives panel-snull-2's 18.8% (same draws), and lomo-null-1's pool gives its 82
matched fits (60 used). If not, no cell is run and the record says so.

## Part 1 (g3): cells, fixed now

Every cell: W38's own fit (`jstgates1.stat`, rows, country dummies, controls: the real trailing
1- and 3-year log excess returns and `eq_dp`, DK 2 lags), dose at k = 0. The outcome is replaced
through `stat(..., out_y=...)`; the controls stay the real ones. Per cell: P(|t| >= 2) (Monte
Carlo SE), SD of t, the 95% |t|, rows per draw.

**Doses (columns).**
- **S**: panel-snull-2's 1,000 S draws (shared phases: each market's own values, rank-remapped;
  one random phase per frequency common to all markets; real cross-market lead/lag pattern kept).
- **SI** (shown): the same generator with independent phases per market (`shared=False`), 1,000
  draws, seed `[2382, 1]`: each market's values and spectrum, no common timing.
- **Sg** (shown): the S draws with each market's values replaced, rank for rank, by normal scores
  with the market's real mean and SD: S's timing, no heavy tails in the dose.
- **iid** (shown, against O0 and O1 only): N(0, 1) per row, 1,000 draws, seed `[2382, 4]`.

**Outcomes (rows).** Seed `[2382, 2]`; one outcome draw per dose draw (draw j of every dose
column meets outcome draw j).
- **O0 real**: the real outcome (S x O0 must reproduce 18.8%).
- **O1 iid**: N(0, 1) per row.
- **O2 AR(1)**: independent per country, rho 0.5, unit innovations, stationary start, on the
  calendar grid 1900-1947, read at the rows.
- **O3 Gaussian common factor**: y = sqrt(c) f(t) + sqrt(1 - c) u(i, t), f and u iid N(0, 1),
  loading 1 for every country, c = the real outcome's mean pairwise correlation over the row years
  (pairs with >= 10 common years; computed at the run and reported).
- **O4 own years shuffled**: each country's real outcome values permuted among its own row years
  (a derangement: no row keeps its own year): each country's real marginal (tails included), no
  common timing, no serial dependence.
- **O5 calendar years permuted**: one permutation of the 30 outcome years for all countries (a
  derangement); country i's outcome in year t is its real outcome in year pi(t); a row whose
  source year has no outcome for that country drops (rows reported): the real cross-sections
  (shared shocks and their tails) kept, serial dependence and the year order removed.

Clean offsets: the S, SI, Sg and iid doses carry no real timing (panel-snull-2: no S draw
correlates >= 0.95 with the real dose), so no outcome permutation can re-create the real
dose-outcome alignment; the permutations are derangements in any case.

**War-row cells** (S doses, real outcome O0):
- **N1 without the war years (direct; read)**: rows whose outcome year or dose year (t1 - 1) lies
  in 1914-1920 or 1939-1946 dropped: outcome years 1920, 1921 and 1947 (W38's rows already skip
  outcome years 1914-1919 and 1939-1946), 27 outcome years left.
- **N2 strict (shown)**: also rows whose dose inputs (Hamilton filter: consumption of t, t-2,
  t-3) or trailing-return controls (t-2..t) touch those spans: outcome years 1920-1924 and 1947,
  24 left.
- **Pseudo-episode benchmark** (protocol, last section): for N1, 200 random sets of one adjacent
  pair of outcome years plus one other outcome year (seed `[2382, 5]`; the real set {1920, 1921,
  1947} excluded); for N2, 200 random sets of a run of five consecutive outcome years plus one
  other outcome year (seed `[2382, 6]`; the real set excluded). Per set: P(|t| >= 2) over the
  same 1,000 S draws on the remaining rows. Reported: the benchmark's 10/50/90% and the war cell's
  percentile among the sets.

**Bridge (shown):** for S x O0, the E2 statistic of Part 2 on every S draw; median E2 for draws
with |t| >= 2 and with |t| < 2, and P(|t| >= 2) by E2 tercile.

### Reading rule, Part 1 (fixed now)

Line: a cell is **oversized** when P(|t| >= 2) >= 10.0% (panel-snull-2's line; a cell within one
Monte Carlo SE of 10%, i.e. 9.1-10.9% at 1,000 draws, is also flagged "at the line" but labelled
by the literal >= 10.0%).

- **R1 (dose alone)**: S x O1 (iid outcome) oversized.
- **R2 (war rows)**: N1 not oversized (< 10.0%) **and** N1 below the 10th percentile of its
  pseudo-episode benchmark (share of sets with a strictly lower P, ties half, < 10).

| R1 | R2 | label |
|---|---|---|
| yes | either | **dose driven**: W38's S doses oversize the DK t even on an outcome with no structure (the dose with a 30-year, 2-lag DK panel); R2 reported beside it |
| no | yes | **war-panel driven**: the excess needs the real outcome and goes away without the war-adjacent rows (1920, 1921, 1947), more than when other years of the same shape are dropped |
| no | no | **outcome-panel driven, not the war rows alone**: the excess needs the real outcome but stays (or falls no more than for other dropped years) without the war-adjacent rows |

Secondary description (no label rests on it): which synthetic outcomes are oversized with S
doses (O2-O5), and whether SI and Sg (shown) stay oversized on O0: "common shocks" if O5 is
oversized and O4 is not; "per-country tails" if O4 is oversized; "persistence" if O2 is.

## Part 2 (j3a): cells, fixed now

For a fit with rows R, b = sum over rows of c_r, c_r = x~_r y~_r / sum x~^2 (FWL residuals of
the dose and the outcome on the other columns; the c_r sum to b exactly). The share of b of a set
of outcome years is the sum of their c_r divided by the fit's own b (sign-free: a share in b's
direction is positive).

- **E2** = the largest share of b carried by two **calendar-adjacent** outcome years (t, t+1),
  both outcome years with rows in the fit (W38: pairs inside 1904-1913 and 1920-1938; 1913-1920
  and 1938-1947 are not adjacent). True E2 is expected near 58% (1920-1921); the true value is
  computed, not assumed.
- **Pool (lomo-null-1's)**: W38's earlier-dose shifts k = 4-23 (no k < 4, no k = 0) and
  shared-phase surrogates from W38's own generator (`jstgates1.phase_panel`: its own 40, seed 381,
  and 360 more, seed 7171); matched when |t| is within x1.25 of 1.88 (either sign); the same
  fixed-seed cap sample of 60 as lomo-null-1 (expected 82 matched, 60 used). Each null fit is
  W38's own fit with that dose at that k (its own rows).
- **Read**: the true E2's percentile among the 60 used null fits (`panelnull.percentile`: share
  strictly below, ties counted half). **"Unusual" (more episode-concentrated than its null) when
  the percentile is above 90**, i.e. the true E2 above the null's 90th percentile in that tie
  convention (with 60 fits and no ties: at least 55 null fits strictly below); **"less
  concentrated" when below 10**; else **"ordinary"**. Also reported: the share of null fits with
  E2 >= the true E2 (the direct "how often"), the null's 50/90% of E2.
- **Shown (not read)**: the same on all 82 matched fits; on the shifts and the surrogates
  separately; E2 against the top-2 statistic (largest two outcome years, adjacent or not); the
  share of b each null fit puts on 1920-1921 specifically (how often the null leans on the same
  two years); a leak check: the pooled within-country correlation of each used surrogate dose with
  the real dose (`panelsnull2.pooled_corr`), and the percentile without fits whose |corr| > 0.5.

## Guesses (before any number)

- Part 1: S x O1 (iid outcome) near nominal, 5-9% (70%); S x O3 (Gaussian common factor) near
  nominal too (55%); O5 (real cross-sections in permuted years) oversized (55%); label
  "war-panel driven" 40%, "outcome-panel driven, not the war rows alone" 45%, "dose driven" 15%.
- Part 2: true E2 about 58% (90%); "ordinary" 55%, "unusual" 40%, "less concentrated" 5%; null
  fits leaning on 1920-1921 for at least a third of b in 30% or more of fits (50%).

## What would change anything

Nothing here can change a verdict or a count: W38 stays failed; none of the older gates is
re-scored (`docs/DECISIONS.md` 2026-12-02 applies the S-null rule only to gates carded after
#284). A "dose driven" or "war-panel driven" label informs how the S-null kill condition should
be read on short historical panels (a proposal at most); an "unusual" E2 says W38's lean is one
episode beyond what its null fits show.

## Rows in `tries.md`

`note` rows only (one per part, one for any post hoc cell), none counted as a try of a strategy
or gate.
