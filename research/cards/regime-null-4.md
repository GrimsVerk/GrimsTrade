# Card regime-null-4: two kill-only fixes for the status-quo gate's oversize on slow monthly doses with a 2009 step, sized on the class where it lives

Lane `regime-null-4` (2026-12-07, UTC; DEEPER methods lane, desktop lead; follow-up of
regime-null-3, PR #378). Methodology study: no strategy, no backtest, no new gate, no new
verdict, no re-score, no count change, **no change to gate code or `docs/DECISIONS.md`; the lead
decides on adoption**. **Card written and pushed before any number of this lane is computed.**

Numbers read before this card: regime-null-3's record and tables (SQ-both 10.2% / 9.4% on D46's
step / dip, b < 0; K 2.5% / 4.4% and -6.9 power points on D46), gate-null-6's flag table
(`results/gate-null-6-flags.md`: Delta_x / Delta_y and flags of the single-series gates), the
dose lag-1 acf and row spans of the gates in `gatenull4.load_gates()` (W44 0.969, 427 rows
1990-01..2025-07, 228 before 2009; W45 0.935, 5 rows before 2009; W46 0.995, 405 rows
1991-01..2024-09; W47 0.990, 390 rows; W48 0.983, 403 rows; W49 0.991, 402 rows; W36 0.878,
619 rows), and the run time of one 100-sim group of D46 on a throwaway seed (output discarded).
The branch carries regime-null-3's branch merged in (its code `regimenull3.py` is reused; PR #378
is open): merge #378 first.

## 1. The two candidate fixes (fixed now)

Both are **kill-only** additions to the status-quo rule **SQ-both** (s t >= 2, shifted rank <= 2
of 41, and, when the dose's lag-1 acf >= 0.8, the gating surrogate family's rank <= 2: IAAFT if
the dose's end gap > 1, else phase): they can only turn a pass into a fail.

- **(a) K** = SQ-both and TN, regime-null-3's exact implementation: TN = the within-regime
  block-permutation t-null (BP, the dose fixed, outcome with its controls permuted in blocks of
  L rows within each regime; cut list K = (2009-01-01); L = 24 monthly rows; B = 399 draws
  shared by a group of 100 sims; pass if at most 18 draws are at or beyond the true t on the
  predicted side, p <= 2/41). Applied to every gate.
- **(b) Step-gated regime flag** = SQ-both and not (STEP and FLAG):
  - **FLAG** is #272's regime line unchanged (`gatenull6.regime_flag`, cut 2009-01-01): with at
    least 24 rows on each side, Delta_x = (dose mean on rows >= cut minus mean before) / SD on
    the rows, Delta_y likewise for the outcome; FLAG when sign(Delta_x Delta_y) equals the
    predicted sign, |Delta_x| >= 0.25 and |Delta_y| >= 0.10.
  - **STEP** ("the dose has a 2009 step"), computed from the dose on the gate's rows alone (in
    calendar order, nothing from the outcome), true iff all three hold:
    1. at least 24 rows on each side of 2009-01-01;
    2. |Delta_x| >= 0.5 (twice the flag's own dose threshold);
    3. the dose's least-squares single mean break lies within 24 months of 2009-01 (104 weeks
       on a weekly gate): over every split of the rows into an earlier and a later segment,
       each at least 15% of the rows, take the split maximising |mean_later - mean_earlier| x
       sqrt(n1 n2 / n) (equivalently, minimising the two-mean residual sum of squares); its
       break date is the first row of the later segment; STEP needs that date in
       2007-01..2011-01 inclusive.
  - (b) applies to every single-series gate; it acts only where STEP and FLAG both hold.
- **Shown, not in the adoption rule** (same draws): (b-flag) the flag gating whenever it fires,
  without STEP; (K-step) TN as a kill only when STEP holds (SQ-both and (not STEP or TN)).

## 2. Designs (fixed now)

The class where the problem lives: **single-series monthly gates whose dose has lag-1 acf >=
0.9 and whose row window holds at least 24 rows on each side of 2009-01-01** (the cut rule and
the flag need both sides). Real rows, outcome, controls, NW lags and shifts of each gate; only the
dose is replaced. Sized here (those with a loader in `gatenull4.load_gates`):

| Design | Gate rows | Outcome | NW lags | Predicted | phi (dose acf1) | Power R2 |
|---|---|---|---:|:-:|---:|---:|
| **D46** | W46's rows (regime-null-3's D46: 1991-01..2024-09, 405) | US market m+2..m+13 | 12 | - | 0.98 (as regime-null-3) | 5% |
| **D46f** | D46 with the outcome demeaned within regimes (no-break twin) | | 12 | - | 0.98 | 5% |
| **M44** | W44 `revision-noise`, 427 rows 1990-01..2025-07 | US market, 3 months | 3 | + | 0.969 | 2% |
| **M47** | W47 `payout-ratio`, 390 rows 1991-04..2023-09 | 12 months | 12 | + | 0.990 | 5% |
| **M48** | W48 `inventory-build`, 403 rows 1991-03..2024-09 | 12 months | 12 | - | 0.983 | 5% |
| **M49** | W49 `bank-births`, 402 rows 1991-04..2024-09 | 12 months | 12 | - | 0.991 | 5% |

D46 doubles as W46's real-row design (same rows and outcome), so no separate M46. Shifts:
k = 25..103 months (odd), earlier only, as these gates. Monthly grid from the first row minus
103 - 52 months. The 2009 cut is placed at month index 2009-01 of each design's row months.

**Known members of the class not sized here** (no shared loader, budget; follow-up): W43
`drought-food-margin` (acf1 0.94), W72 `storage-premium` (0.96), W77 `employment-turnover`
(0.939), W79's US and JP legs (0.917, 0.976); gates W80-W96 were not screened for the class.
Excluded by the rule: W45 (5 rows before 2009), W36 (acf1 0.878).

**Panel DK designs (W39, W55, W56): out of scope, not sized.** Neither fix is defined on a
panel by an existing implementation (regime-null-3's TN and #272's flag are single-series; a
panel TN resamples per market within regime, regime-null-2's open follow-up), and shift-wave-2
found the adopted panel rule already within size there (0.8-3.3%). Listed as a follow-up.

## 3. Cells and sims (fixed now)

- **G** (Gaussian AR(1), unit SD, the design's phi), **S** (G + a -1 SD step from 2009-01),
  **D** (G - 1 SD over 2009-01..2013-12), **R** (the gate's real dose IAAFT-resampled on the
  grid, `gatenull6.iaaft_batch`; D46 / D46f use W46's dose) on every design: null cells.
- **P-/P+** (power: G with a planted effect, R2 as in the table, sign -1 / +1) and **PS-/PS+**
  (the effect planted on an S dose) on every design.
- **3,000 sims per null cell** (1 SE at 7.5% = 0.48 points <= 0.5); **1,000 per power sign**.
  6 designs x 4 null cells x 2 signs = 48 cell-signs.
- **Seed 7401** (regime-null-2 used 7201, regime-null-3 7301; generators seeded with
  [7401, base design, cell, ...]). Doses depend on (base design, cell) only, so D46 and D46f
  see the same doses.
- Per sim stored: true t, 40 shifted t, 40 phase and 40 IAAFT t, the dose's acf1 and end gap
  (on the grid), 399 BP null t, and the dose-only STEP inputs (Delta_x, break date) and
  Delta_y on the rows (per sim on P cells, where the outcome carries the planted effect).

## 4. Lines and adoption rule (fixed now; point estimates decide)

- **Size line 7.5%**: a fix is size-safe if its false-pass rate is <= 7.5% in every null cell
  (G, S, D, R) of every design, both signs. Within 1 SE (0.48) of the line is flagged
  borderline in the text; the point estimate decides; no extra seed in this lane.
- **Power line 5 points**: on every design, the fix's power (P cells, mean of the two planted
  signs) is not more than 5 points below SQ-both's. PS cells are shown, not in the rule.
- A fix **meets its lines** if it is size-safe and meets the power line.
- Verdict:
  1. Both meet: **(b) proposed** (cheaper: one dose-only rule, no resampling), unless (a)'s
     largest power cost over the designs is smaller than (b)'s by more than 2 points, then (a).
  2. Exactly one meets: that one is **proposed**.
  3. Neither: **"no fix proposed"**; the failing lines are named with their sizes; shown
     variants that would meet both lines are named as post hoc candidates for a future card,
     not proposed.
- The status quo's own size (SQ-both) per design is reported against the same line: it says
  where in the class the oversize lives; it is not part of either fix's verdict.
- Also reported: how often STEP and FLAG fire per cell (dose-only and flag rates).

## 5. Past passes (descriptive only, no re-score, proposals only)

For the five kill-only passes W32, W36, W45, W53, W73 and the near-line single-series gates
(W79's JP leg, which passed all its own conditions; any other gate the record names as within
one condition of passing, if its rows load from a shared loader): would (a) or (b) have killed
it? (a): TN p on the real rows (1,999 draws, cut list K, L 24 monthly / 13 weekly, seed 7401);
(b): STEP and FLAG on the real rows. Panel gates (W53, W73): both fixes undefined, n/a. A gate
whose rows do not load from a shared loader without new code is listed as not computed. No
verdict, count or record outside this lane changes.

## 6. Guesses (before any number)

- SQ-both over 7.5% on the S cells' b < 0 side (the easy side for a -1 step when the outcome's
  post-2009 shift is positive, Delta_y about +0.5 on these rows) on D46, M47, M48, M49
  (8-14%), dips 6-10%; M44 smaller (3-month outcome, 4-7%).
- (a) K: size met (max 3-5%), power cost 4-8 points on the 12-month designs; P(a meets) 30%.
- (b): fixes the S cells (STEP fires in 50-70% of S doses), leaves the dip cells near or above
  the line (STEP fires in 10-30% of D doses); P(b size-safe) 40%; power cost 0-3 points on P
  (STEP fires in under 15% of G doses), large on PS (shown); P(b meets) 35%.
- P(verdict 3, no fix proposed) 45%.
- Past passes: (b) changes none (W32, W36 no flag; W45 n/a); (a) kills W36 (40%), W45 (30%).

## Output

`research/regime-null-4.md` (record), `research/results/regime-null-4-sim.md` (tables),
`research/results/regime-null-4-past.md` (past passes), code `research/lib/regimenull4.py`
(reuses `regimenull2.py` / `regimenull3.py`; checkpoints per cell in the lead's scratch dir),
offline tests `tests/test_regimenull4.py` (STEP rule, break estimator, masks). One `note` row in
`tries.md` (methods study, not a try). No download: French factors, Ritter IPO, Shiller,
FRED, FDIC and Philadelphia Fed files as the gate lanes cached them; no request to any Yahoo
host. CPU only, BLAS threads 1, at most 6 processes, total RSS < 3 GB.
