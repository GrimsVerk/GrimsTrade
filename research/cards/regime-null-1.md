# Card regime-null-1: a placebo family that keeps the outcome's regime alignment

Lane `regime-null-1` (2026-12-07, UTC; DEEPER methods lane, desktop lead). Methodology study:
no strategy, no backtest, no new gate, no new verdict, no count change, **no adoption
decision** (families are proposed only; nothing is re-scored). **Card written and pushed before
any number of this lane is computed.** Only numbers already in the record were read before it
(wide-53's W86 table: true t -0.78, shifted median -1.28, all 40 shifted t negative, range
-2.29 .. -0.69, rho_k 0.11-0.21 at 27-53 weeks, near 0 beyond, IAAFT median -0.18; gate-null-4
and gate-null-6 as merged).

Source: next-steps Lane queue 13(a) ("still open: a placebo family that keeps the outcome's
regime alignment", #248) and wide-53's DEEPER follow-up (ii) (W86's shifted family lies below
zero with low rho_k). Do not redo: gate-null-2 (#207), gate-null-4 (#248: remedies A centre,
B post-2008 dummy, C pre-2009 rows on the W46 design), gate-null-5 (#259), gate-null-6 (#272,
W58's lean, cell P), shift-wave-1/2, variance-null-1, W86 and W87 themselves (no new cells on
their rows beyond Part 1 below).

## Question

The earlier-dose ("shifted") family puts the dose of k weeks (months) earlier against today's
outcome. When the outcome has a regime (a level break, such as the post-2009 US rally), the true
dose's alignment with that regime is not shared by the shifted calendars: they are displaced
2-9 years, and for the first k rows of the gate window they carry dose values from **before the
window**. #248 showed this makes one predicted sign pass too often (9-12% against 0.4-0.5% for a
1 SD step). Can a placebo family that keeps the dose inside the outcome's regime blocks restore
size on both signs, at what power cost, and does it explain W86's all-negative shifted family?

## Families (fixed now)

Rows have calendar positions c (week index or month index) on a regular grid; the dose is x on
that grid. The same k set as the design's status quo (weekly 27..105 odd, monthly 25..103 odd).

- **F0 shifted (status quo)**: placebo k is x(c - k).
- **F1 window rotation**: W = [c_first, c_last], the gate rows' own span, length L; placebo k is
  x(c_first + ((c - c_first - k) mod L)). Only dose values from inside the window enter; the
  dose's window distribution is kept exactly; alignment with any break inside the window is not.
- **F2 regime-block rotation**: W split at the cut **2009-01-01** (gate-null-4's and #272's) into
  blocks; within each block of length L_b the rotation of F1 by k mod L_b. A block not longer than
  the largest shift (105 weeks / 103 months) is merged with its neighbour. Each block keeps its
  own dose values, so the dose's block means stay aligned with the outcome's blocks; timing
  inside a block is displaced. (For W86, whose rows start 2008-09, the pre-cut block has about
  17 weeks: merged, so **F2 = F1 on W86's design**; stated now.)
- **B (comparator, #248's remedy B)**: F0 with a post-2008 dummy in every fit (true and placebo).
  Shown for comparison on the new designs; it changes the true t, which F1/F2 do not.

Second family for the "both" form: 40 phase surrogates of the full grid dose (as gate-null-4;
IAAFT is not drawn, for run time). Pass rule for a family, sign s: s t >= 2 and rank of t <= 2 of
41 on the predicted side within that family ("single" form), and also rank <= 2 among the phase
surrogates ("both" form).

## Designs (real outcomes, fixed)

- **D86**: W86's rows exactly (`wide53`: SPY log return T+7 .. T+35 on report weeks
  2008-09-02 .. 2025-09-23, controls rv4, rv52, c4, c52, NW 4 over week index; 848 rows).
- **D58**: W58's rows (`gatenull6.load_design`: TLT 4-week rows 2004-03-17 .. 2025-10-01,
  four past-return controls, NW 4; 1,021 rows).
- **D46**: #248's W46-shape design (`gatenull4.real_outcome`: French Mkt-RF over m+2 .. m+13,
  controls c12, c1, rv, NW 12, rows 1991-01 .. 2024-09; 405 rows).

Synthetic doses live on a regular grid from (first row - largest shift - 52) to the last row, so
no row is dropped by a shift (the real W86 and W58 doses have shutdown gaps; a limit, stated).
Before any simulation, the vectorised statistic must reproduce each design's real true t and 40
shifted t on its real dose (W86 -0.78; W58 +1.16; for D46, W46's stored t through
`gatenull4.gate_ts`) to 1e-6 in t, else stop and say so.

## Null cells (fixed now)

Per design, synthetic dose = Gaussian AR(1), unit SD, phi = the design's: D86 **0.966** (W86's
lag-1 acf), D58 **0.68** (W58's), D46 **0.98** (#248's central cell), independent of the outcome:

| Cell | dose | sims |
|---|---|---:|
| G | AR(1), no break | 1,000 |
| S | G + a step of -1 SD from 2009-01-01 to the end | 1,000 |
| D | G + -1 SD over 2009-01-01 .. 2013-12-31 (#248's dip) | 1,000 |
| R (D86 only) | W86's real dose (its weekly values over the grid, gaps filled by the last value), IAAFT-resampled with fresh random timing (`gatenull6.iaaft_batch`, up to 100 rounds) | 1,000 |
| P+/P- (power) | G with an effect planted so the dose explains 1% (D86, D58) or 5% (D46, #248's) of the outcome's variance, sign -1 and +1 | 500 each |

A step up is the mirror of a step down, so the two predicted signs of S and D cover both
directions. Seed 7101 (cell-specific streams from it).

## Measures

Per cell and family: mean of the family's median placebo t (5/95% over sims), family SD; false
passes for b < 0 and b > 0 (single and both forms), %; in R, the share of sims whose F0 shifted
median is <= -1.28 and whose 40 shifted t are all negative (W86's pattern), and the same for F1.
Power cells: pass rate on the planted sign.

## Bar for a proposal (fixed now)

A family **qualifies as a proposal** if, on all three designs: (1) in every break cell (S, D)
the favoured-sign false-pass rate (single form) is <= 4.9% and the larger of the two signs is not
more than twice the smaller plus 2 points; (2) in G both signs are <= 4.9% (single form); (3) power
(single form, mean of the two signs) is not more than 5 points below F0's in P. A family that
passes (1)-(2) but not (3) is reported as "size-safe, costly". With 1,000 sims the SE of a 5%
rate is about 0.7 points; a cell within 1 SE of a line is called borderline, not decided.

## Part 1: real gates (descriptive only; no verdict changes)

- **W86**: F0 (reproduction), F1 family on the real dose: median, SD, rank of the true t; the dose's
  mean before the window (2006-06 .. 2008-08 report weeks) against its mean on the gate rows (SD
  units); F0's shifted median on rows from 2010-09-01 only (where no shift reaches before the
  window's first report week) and on rows before it. Reading fixed now: if F1's median is within
  +-0.5 of 0 while F0's is -1.28, the lean is the pre-window dose import (the first two years of
  rows paired with 2006-2008 doses), not a slow pattern inside 2008-2025.
- **W58** and **W46**: F0, F1, F2 and B ranks of the true t, family medians.

## Guesses (before any number)

- S and D: F0 reproduces #248's direction bias on D46 (favoured 8-12%); on D58 and D86 a smaller
  bias (3-7%), since the 4-week outcome's regime share is smaller.
- F2 restores size for the step on D46 and D58 (favoured <= 5%); for the dip, partly (5-7%), as
  the outcome's early-post-2009 rally is not kept by a rotation inside the post block.
- F1 is about as biased as F0 for steps (it moves the step around), less for W86's pattern.
- Power: F1/F2 lose 0-4 points against F0.
- W86: the lean is mostly the pre-window import (F1 median within +-0.5); R gives W86's
  all-negative pattern in under 5% of sims.
- Probability that some family qualifies under the bar: 35%.

## Output

`research/regime-null-1.md` (record), `results/regime-null-1-*.md` (tables), code
`research/lib/regimenull1.py`, offline tests `tests/test_regimenull1.py` (family index maps,
the vectorised fit against `gatepower.dk_fit`). Rows in `tries.md`: kind `note` (methods study,
not a try), one per part. Budget: CPU only, under 3 GB RSS.
