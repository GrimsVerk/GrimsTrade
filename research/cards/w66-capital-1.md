# w66-capital-1 card: is W66's capital part 2021-2023 policy repricing? (descriptive, no gate)

Lane `w66-capital-1` (DEEPER), written 2026-12-02 (about 22:20 UTC), **before any number of this
lane was computed** (card pushed first). Follow-up 2 of wide-40 (#294): W66's wrong-side slope
(b_y -6.24% per unit of D, DK t -1.59) is 97% relative capital (b_K -6.04, t -1.57) and 3%
relative carry (b_C -0.20). wide-39 showed the negative sits in 2008-2024 rows (t -3.32) and that
without rows 2020-01..2023-12 the slope is -1.97 (t -0.48). Question: is the capital part the
2021-2023 policy repricing (countries whose inflation became harder to forecast saw their short
rates, and so their 10-year yields, rise relatively more), rather than anything premium-like?

**Descriptive only: no gate id, no verdict change, no count change, never a pass or kill.**

## Earlier work (searched `ideas.md`, `tries.md`, `gate-null.md`)

W66 (wide-39) shown cells: halves t +0.06 / -3.32, without 2020-2023 rows t -0.48. wide-40 (#294,
open): y = C + K split, relative spread change dS over the window on D +0.33 pp (t +0.61). Nobody
split K by source (short rate vs spread) or attributed the slope to the calendar months in which
the returns were earned. New here: an exact source split of K, an exact calendar-year and
country attribution of the pooled slopes, the same for W63's dose.

## Data, rows, doses (unchanged)

`inflmemxc1.load()` (BIS CPI; publisher A IRLTLT01 10-year yields and 3-month rates, P8 vintage cache; no
new download). Seven countries JP, GB, CH, CA, DE, SE, NO; W66's 2,461 gate rows m = 1991-01 ..
2024-07 (W63's stale rule); outcome months m+3..m+14; gate spec (own relative excess 12/36
months, country dummies, DK by month, 18 lags) through `inflmemxc1.fit`. Doses: **D** (W66:
own-detrended ln AR(4) residual SD, demeaned across countries; `wide39.country_unc`) and **A**
(W63: own-detrended DFA-1 exponent, demeaned; `inflmemxc1.country_stats(.., "dfa")`). W63's gate
rows are the same 2,461 (same stale rule; checked in the output). `wide40.carry_capital` is
copied with attribution from #294's branch (not merged).

## The exact source split (defined now)

The par-bond rebuild (`long_x.bond_step`) gives month t's capital return (%)

    cap(t) = 100 * (P(c = y0, y1, 10 - 1/12) - 1),   y0 = ly(t-1), y1 = ly(t)

(the par bond's price is exactly 1 at y0, so cap(t) = G(y1 - y0) with G(0) = 0). Write the
10-year yield change as the 3-month rate change plus the spread change,
y1 - y0 = dr + ds, dr = sr(t) - sr(t-1), ds = (ly - sr)(t) - (ly - sr)(t-1). Shapley split
(both orders averaged; exact, symmetric):

    Kr(t) = [G(dr) + G(dr + ds) - G(ds)] / 2        (short-rate part)
    Ks(t) = [G(ds) + G(dr + ds) - G(dr)] / 2        (spread part)
    Kr(t) + Ks(t) = G(dr + ds) = cap(t)

Relative versions by `inflmemxc1.relative` (own minus the other countries' mean), summed over
m+3..m+14: K = Kr + Ks on the same rows, so b_K = b_Kr + b_Ks exactly (checked in the output).
Needs sr(t) as well as sr(t-1); rows where any window month lacks sr(t) are dropped and the
count shown; if rows are lost, b_K is also shown on the reduced rows. Reading of the parts: Kr
is the capital change the bond would have had if its yield had moved one-for-one with the
realised 3-month rate (the realised policy path); Ks the part from the 10y-3m spread (expected
future policy beyond the window plus any term premium). This is accounting, not
identification: a term premium and an expected policy path both live in Ks.

Also shown (yield units, pp, on D and A): relative dR = sr(m+14) - sr(m+2) and dS = (ly -
sr)(m+14) - (ly - sr)(m+2) (dS is wide-40's cell C, recomputed), so dL = dR + dS.

## Cells (all fixed now)

For each dose (D, then A) and each outcome y, C, K, Kr, Ks:

1. **Pooled gate fit**: b, DK t, rows; for Kr and Ks also the shifted rank (k = 25..103 step 2,
   1 = highest of 41) and the shared-phase percentile of the true t (`wide39.shared_phase`,
   1,000 draws, seed **6869** for D and **6870** for A).
2. **Exact calendar attribution (FWL).** With x~ = the dose residualised on the gate controls
   and dummies over the full gate rows, b = sum_i w_i y_i, w_i = x~_i / sum x~^2. Since each
   outcome is a sum of monthly relative returns, b = sum over calendar return months t of
   sum_{rows i whose window holds t} w_i r_i(t), additive by **the calendar year in which the
   return was earned**. Shown by year 1991 .. 2025 (return months 1991-04 .. 2025-09) and for
   the fixed episodes **1991-2007, 2008-2019, 2020-2025** (the last = return months 2020-01 ..
   2025-09; the card's "2020-2024" widened to the last return month) and the years **2021,
   2022, 2023** and **2021-2023** jointly, for y, C, K, Kr, Ks.
3. **Episode refits (row months)**: the gate fit on rows m in 1991-01..2007-12, 2008-01..
   2019-12, 2020-01..2024-07: b, DK t, rows for y, K, Kr, Ks.
4. **Leave-one-year-out refits**: drop every row whose window m+3..m+14 holds any month of year
   Y (Y = 2021, 2022, 2023, and 2021-2023 jointly): b, DK t, rows for y, K, Kr, Ks.
5. **Per country**: (a) exact FWL contribution of each country's rows to the pooled b_K, b_Kr,
   b_Ks, also split into return months before 2020 and 2020-2025; (b) the country's own fit
   (its relative outcome on its dose, c12, c36, constant, NW 18 via the same DK code): t.
6. **W60 analogue (US, descriptive)**: W60's own outcome (end-of-month H.15 RIFLGFCY10_N.B, French RF) is not
   in this cache; shown instead the US publisher A rebuild (local excess, not relative) on the US DFA
   dose (own-detrended, not demeaned), rows 1991-01..2024-07, outcome m+3..m+14, c12, c36,
   constant, NW 18: b and t for y, K, Kr, Ks and the 2021-2023 FWL share. Labelled an analogue.

## Reading rule (descriptive, fixed now)

For a dose, "**the capital part is a 2021-2023 episode**" if both: (i) return months 2021-2023
contribute at least half of b_K with the same sign (FWL attribution), and (ii) the leave-2021-
2023-out refit has |b_K| at most half of the full |b_K|. "**It is the short-rate path**" if in
addition b_Kr (full sample) has the sign of b_K and |b_Kr| >= |b_K| / 2 **and** the 2021-2023
contribution of Kr is at least half of that of K with the same sign; "**the spread side**" if the
same holds for Ks instead. Both or neither can hold. "**Common to the family**" if D and A both
meet (i) and (ii). Anything else: "not one episode". No reading here changes W63's or W66's
verdict (both dead) or any count.

## Guess (before any number)

wide-39's "without 2020-2023 rows t -0.48" suggests most of W66 is late. Guess: 2021-2023 return
months contribute more than 70% of b_K for D (70%); the leave-2021-2023-out refit halves b_K
(65%); b_Kr more negative than b_K with b_Ks positive (offsetting curve flattening: relative 3m
rate rises more than the 10-year where uncertainty rose; 55%); W63's dose shows the same 2021-23
lean but weaker (50%); reading "episode + short-rate path" for D: 45%.

## Count

No gate. Counts stay as on `main` (126 mechanisms, 29 tested by a strategy, none passed). One
or two `tries.md` note rows.
