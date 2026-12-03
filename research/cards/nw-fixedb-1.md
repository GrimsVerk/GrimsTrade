# Card nw-fixedb-1: fixed-b critical values and wild / block-wild bootstraps for the single-series annual Newey-West t of the JST world gate designs (W62, W65, W68, W69, W71)

Lane `nw-fixedb-1` (2026-12-03, UTC; WIDER methods lane, **descriptive only**; the summary-18
follow-up "WIDER (dk-smallt-1): fixed-b / wild bootstrap on the single-series annual NW gates
(W62, W68-W71); check annual-size-1 first"). No strategy, no backtest, no gate, no re-scoring,
no verdict change, no count change. Any rule change this lane finds is **proposed, not
adopted** (open decision 8, fixed-b for panels, stays open). **Card written and pushed before
any number of this lane is computed.**

## Question

dk-smallt-1 (#313) found that a fixed-b critical value and a wild bootstrap by period remove the
short Driscoll-Kraay panel's own small-T oversizing (iid floor), but no correction fixes a slow
dose meeting a persistent outcome. Does the same hold for the single-series annual NW t of the
JST world gates? On the gate designs annual-size-1 (#302) and size-post1950-1 (#312) built, what
is the size of the NW t at |2| against (a) a fixed-b critical value, (b) a wild bootstrap, (c) a
block wild bootstrap, under those lanes' null doses, and what does each cost in power on their
planted links?

## What is already measured (do not redo; this lane extends it)

annual-size-1 (O68, O69) and size-post1950-1 (O62, O65, O71, X71eb, X71bb) measured, for AR(1)
doses (and IAAFT copies of the real B for O68 / O69, cell R), the NW t at the cut 2 only: abs
t >= 2, the one-sided T, and the placebo rules F / E, I, B, SQ, plus power at 1x / 2x of the
gates' own slopes. **No critical value other than 2 and no bootstrap was measured.** This lane
regenerates exactly their null and power draws (same seeds, same code: `annualsize1.draw_stats`
and `sizepost1950.draw_stats`, imported) and adds only new tests on the same true t's.
**Code check (stop rule):** abs t >= 2 and every rule rate of the regenerated cells must equal
the stored `results/annual-size-1.json` / `results/size-post1950-1.json` values to 1e-9; a
family that fails gets no cells.

## Designs (the gates' real outcomes, controls and rows; rebuilt by the earlier lanes' code)

| Design | gate | rows T | NW lags L | b = (L + 1) / T | outcome |
|---|---|---:|---:|---:|---|
| O62 | W62 | 69 | 2 | 0.043 | world equity minus bills, t+2 (one year) |
| O65 | W65 | 66 | 2 | 0.045 | world equity minus bonds, t+2 |
| O71 | W71 | 66 | 3 | 0.061 | world equity minus bills, mean t+2..t+4 |
| X71bb | auxiliary (not a gate) | 66 | 3 | 0.061 | world bonds minus bills, W71's shape |
| O68 | W68 | 37 | 3 | 0.108 | world equity minus bonds, mean t+2..t+4 (pre-1939) |
| O69 | W69 | 46 | 3 | 0.087 | world bonds minus bills, mean t+2..t+4 (pre-1939) |

T for fixed-b is the number of rows (as dk-smallt-1 used periods with rows; O68 / O69 have war
gaps inside their spans). X71eb is left out (its results sit between O71 and X71bb in #312).
**W70 is not in scope**: it is a Driscoll-Kraay panel gate (zero curves, #303), not a
single-series NW gate; its kind of t is dk-smallt-1's.

## Cells

Null doses (2,000 draws per cell, no step: era steps are era-fix-1 / era-break-1's subject and
no bandwidth correction can see an aligned step):
- O62, O65, O71, X71bb: AR(1) phi 0.30, 0.50, 0.70, 0.80, 0.90, 0.95 (size-post1950-1's grid,
  seeds `[5150, ...]`).
- O68, O69: AR(1) phi 0.70, 0.80, 0.90, 0.95 (annual-size-1's grid, seeds `[4310, ...]`), and
  **cell R**: IAAFT copies of the real gate-span B. Cell R on O69 partly re-fits the real
  alignment (annual-size-1's post-review check); its rates are shown for all draws and for the
  draws with abs(r0) <= 0.5, and read as an upper reading.

Power (1,000 planted-signal controls per cell, the earlier lanes' planted effect and draws, the
gate's predicted sign): O62, O65, O71 at phi 0.30, 0.70, 0.90; O68, O69 at phi 0.70, 0.90; 1x and
2x of the benchmark slopes (O62 / O65 +0.0222, O71 +0.0282, O68 -0.0225, O69 +0.0182 log points
a year per dose SD).

## Tests (all on the same NW t; two-sided, nominal 5%)

- **t2**: abs t >= 2 (the gates' cut; their one-sided "t past 2 on the predicted side" is half
  of this rate under a symmetric null).
- **FB**: abs t >= cv_FB = t_{nu, 0.975} / sqrt(c), with (c, nu) = `forward._ref(T, L)` (the
  codebase's fixed-b approximation, the one dk-smallt-1 used).
- **KV**: abs t >= Kiefer and Vogelsang's (2005) Bartlett cubic, 1.96 + 2.9694 b + 0.4160 b^2 -
  0.5324 b^3 (shown beside FB; dk-smallt-1 found it 0.012-0.018 above FB).
- **WB**: wild bootstrap, Rademacher multiplier per row, null imposed: y* = Z g + e w, with g and
  e from OLS of the outcome on the controls Z alone, the dose fixed, the same NW t on y*; reject
  if 1 + #(abs t* >= abs t) <= 0.05 (B + 1), B = 199 per draw (fresh multipliers per draw).
- **BWB**: block wild bootstrap, as WB but one Rademacher multiplier per block of l = 2(L + 1)
  consecutive rows (6 for L = 2, 8 for L = 3; blocks start at the first row), to keep the
  outcome's short dependence (the 3-year overlap) inside a block.
- **SA** (power only): abs t >= the 95% abs t of the same design and phi's null cell
  (size-adjusted; not a feasible test, the benchmark for power cost).
- **Gate translation** (shown, one-sided as the gates): B and SQ with the t condition sign t >= 2
  replaced by sign t >= cv_FB (B_FB, SQ_FB); the placebo ranks unchanged.

## Reading rule (fixed now)

- Mis-size line 7.3% (gate-null-2's); MC SE at 2,000 draws 0.49 points at 5%, 1.0 at 30%; power
  at 1,000 draws up to 1.6 points.
- A test **keeps size** in a cell if its rate is <= 7.3%.
- Per design, a correction **fixes** the design if t2 is over 7.3% in at least one AR null cell
  and the correction is <= 7.3% in every AR null cell of that design; **does not fix** if it
  leaves any AR cell over the line; **not needed** if t2 is already <= 7.3% everywhere.
- **Power cost**: t2 minus the correction, and SA minus the correction, per power cell;
  material if over 5 points.
- **Proposal condition**: a correction is proposed for the t condition of new single-series
  annual NW gates only if it keeps size in every AR null cell of the five gate designs (O62,
  O65, O71, O68, O69; X71bb and cell R shown, not counted) **and** its power cost against SA is
  under 5 points in every power cell. Otherwise no proposal; the result is descriptive. Either
  way nothing is adopted; the bearing on open decision 8 is stated, not decided.

## Guess (before any number)

- t2 (known from #302 / #312): O62 / O65 6.3-8.5 / 5.2-8.2%, O71 6.6-10.9%, X71bb 10-43%, O68
  2.0-6.0%, O69 28-50%.
- FB and KV (critical values 2.09-2.29) bring the one-year designs to 4-6% and O71 to 5-8%
  (70%); they move X71bb and O69 by a few points only, still far over the line (90%).
- WB (row-wise) loses the 3-year overlap and is **more** oversized than FB on O71, X71bb and O69
  (65%); BWB is between FB and t2's level on the slow designs, still over the line on O69 and
  X71bb at phi >= 0.9 (75%).
- No correction meets the proposal condition (O69 alone rules it out) (90%).
- FB's power cost against t2 2-5 points, against SA under 2 (65%).

## Limits (known before the run)

- One real outcome path per design: rates are conditional on it; MC SE covers the dose draws.
- Gaussian AR(1) doses, no step; cell R carries annual-size-1's partial-alignment caveat.
- The bootstraps keep the dose fixed and resample the restricted outcome residuals; they cannot
  reproduce outcome dependence longer than a block (BWB) or any at all (WB).
- Two-sided tests; the gates' one-sided t condition is shown only in the gate translation.

## Files

Code `research/lib/nwfixedb1.py` (imports `annualsize1`, `sizepost1950`, `gatenull4`,
`grimstrade.forward`), offline tests `tests/test_nwfixedb1.py`, results
`research/results/nw-fixedb-1.md` / `.json`, record `research/nw-fixedb-1.md`; `note` and
`control` rows in `research/tries.md`, none counted as a try of a strategy or gate. No download
(cached JST R6 only).
