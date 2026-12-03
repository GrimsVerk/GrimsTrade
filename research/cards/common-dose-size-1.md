# Card common-dose-size-1: size of W73's full rule for a common (non-demeaned) world dose

Lane `common-dose-size-1` (2026-12-03, UTC; DEEPER methods lane, simulation, descriptive).
next-steps 16(m1), from wide-45 (#311). Methodology study: no strategy, no backtest, no new
gate, **no verdict or count change, nothing adopted**. **Card written and pushed before any
number of this lane is computed** (W73's own numbers, from `research/wide-45.md`, are known).

## Question

W73 `contraction-prevalence-monthly` was the first panel gate with one common dose under the
#284 convention: B(m) (share of 17 economies with higher unemployment than a year earlier) is
the same for all 21 French markets, the outcome is each market's absolute USD excess (not
relative), and the S null is a rank-remapped shared-phase surrogate of B, not demeaned by
period. It passed kill-only (DK t +3.42, rank 1/41 shifted, rank 1/41 IAAFT, above the S 95%
|t| 2.93) and was killed by R73. Its shifted null leaned toward the predicted side (median t
+1.46) and its S null was wide (P(|t| >= 2) 20.9%). On W73's own design:

1. What is the false-pass rate of W73's **full rule** (b > 0 and t >= 2; rank <= 2 of 41 among
   the earlier-dose calendars k = 13..52; rank <= 2 of 41 among 40 IAAFT surrogates when the
   dose's acf1 >= 0.8; t > the S null's 95% |t|) under null doses with no link to the outcome,
   and of each component?
2. What does the S null's 95% |t| look like across null doses (is W73's 2.93 typical)?
3. Is the shifted null's lean (W73: median +1.46) ordinary under these null doses?

Not redone: panel-dk-size-1 (#284) sized the rule for **relative, period-demeaned** doses of
W53-W57/W59 (quarterly/annual); panel-snull-2 (#305) the S null's own variants; gate-null-5
the off-centre shifted null of slow relative panel doses; annual-size-1 / size-post1950-1 the
JST world designs (annual, NW, 37-69 rows). None sized a monthly common dose against a pooled
absolute outcome with market dummies and DK t, nor the S kill nested per null draw.

## Data and code

No new download. W73's cached inputs only (ALFRED vintages in the cache's `wide-45/`, French
returns). Code `research/lib/commondosesize1.py`, offline tests `tests/test_commondosesize1.py`.
Imported from `wide45` (not copied): vintages, `gate_flags`, `prevalence`, `filled`, `only`,
`common`, `base_rows`, `fit`, `Spec`, `SHIFTS`, `iaaft_doses`, `s_doses`, `acf`, `rank_high`,
`s95`, `passes`. New: a batched version of `wide45.fit` for a common dose (Frisch-Waugh on the
fixed controls and dummies, the same Driscoll-Kraay sums as `gatepower.dk_fit`, no small-sample
factor), because the nested S kill needs about 10^6 fits per cell.

**Reproduction check (stop if it fails):** the rebuilt design gives W73's 9,691 rows and
b +21.06, t +3.42; the batched fitter equals `wide45.fit` (|diff| < 1e-6 in b and t) on the real
B at k = 0 and at k = 13, 33, 52 and on 5 S draws. These are W73's published numbers, not new.

## Design

**Outcome and rows:** W73's, fixed: 21 markets' USD log excess over the US bill over
m+1..m+12, own 12/36-month excess controls, market dummies, DK t by month with 18 lags, gate
months 1984-05..2024-10 where B is defined (482; B undefined 2014-07..10, as in W73). The real
outcome is used unchanged in every cell.

**Null doses (each draw D plays the role of B; built on W73's filled 486-month grid, fitted
only on the months where B is defined, as W73's own nulls were):**

- **S**: shared-phase surrogates of B (`wide45.s_doses`, the S null's own generator; one
  common series, rank-remapped to B's values, not demeaned).
- **I**: IAAFT surrogates of B (`wide45.iaaft_doses`, 100 iterations).
- **A1**: Gaussian AR(1) with phi = B's lag-1 acf on the filled grid (wide-45: +0.960),
  stationary start. Independent of B.
- **A12** (secondary): AR(1) with phi = (B's lag-12 acf)^(1/12) (wide-45: 0.342^(1/12),
  about 0.915), because B's acf decays faster than an AR(1) with its lag-1 value (0.96^12 =
  0.61 vs 0.34).

**Per null draw D, W73's whole procedure re-run with D as the dose:** b, t (k = 0); the 40
earlier-dose calendars of D (k = 13..52; same row sets as W73's placebos); 40 IAAFT surrogates
of D (gating if acf1(D) >= 0.8, the acf rule as W73 applied it); the S kill **nested**: N_IN
shared-phase draws of D itself and their 95% |t|. Rule: `wide45.passes`. Shortcut, shown beside:
the S kill at W73's fixed 2.93.

**Draws and seeds:** 1,000 outer draws per cell (MC SE of a 5% rate 0.69 points, of 7.3% 0.82);
N_IN = 1,000 inner S draws (W73's count). If a timing check on 5 outer draws (no rates printed)
projects more than 4 hours of wall time with at most 3 parallel processes, N_IN = 500 and the
record says so. Seeds fixed in the code before the first run: outer seed 7600 + cell index,
inner S seed 7700000 + 10,000 x cell index + draw, inner IAAFT seed 7800000 + 10,000 x cell
index + draw.

**Alignment check (S and I are built from the real B):** r0 = corr(D, B) over the defined gate
months, per draw; its SD, share |r0| > 0.3, share r0 > 0.8, near-rotations (best circular shift
of D within +-24 months with corr > 0.8), corr(r0, t). **Leak-free rates** beside the full rates:
the same rates among draws with |r0| <= 0.10 (count printed). Shown for A1/A12 too (chance
alignment of an independent slow series). No real dose is fitted against the real outcome
except in the reproduction check.

## What is reported (fixed now)

Per cell, on the predicted side (b > 0; the mirrored side b < 0 shown once per cell): rates of
(i) t >= 2 and |t| >= 2; (ii) shifted rank <= 2 alone; (iii) IAAFT rank <= 2 alone; (iv) S kill
alone (t > own S 95% |t|); (v) t and shifted; (vi) t and IAAFT; (vii) t and both ranks (the
kill-only rule without S); (viii) **full rule, nested S**; (ix) full rule with the fixed 2.93;
share of draws with IAAFT gating. MC SEs beside every rate. S-null 95% |t| across draws: median,
5/95%, share above 2.93. Shifted lean: per-draw median of the 40 shifted t's: median, 5/95%,
share >= +1.46 (and the same for the IAAFT and S nulls' per-draw medians).

## Labels and reading rule (descriptive, fixed now; no rule is adopted)

- Nominal 5%; a rule **keeps its size** in a cell if its false-pass rate on the predicted side
  is <= 7.3% (gate-null-2's mis-size line), **oversized** above it. The full rule's reading
  uses the full-draw rate; the leak-free rate is shown beside, and if the two straddle 7.3% the
  record says so and reads the cell as "unclear (alignment)".
- Main cells S, I, A1: the full rule (nested) keeps size in all three -> "W73's full rule keeps
  its size on its own design"; oversized in any -> named, with a proposed (not adopted) fix.
- Nested vs shortcut differ by more than 2 MC SE -> say so.
- Lean: W73's +1.46 inside the 5-95% band of per-draw shifted medians of a cell -> "ordinary
  under that null"; above its 95% -> "unusual under that null".
- No verdict changes: W73 stays killed by R73; counts unchanged.

## Guess (before any number)

t >= 2 alone oversized (one-sided 9-12%, since W73's own S null had 20.9% past |2|); shifted
rank alone 6-15% (slow common dose, wave leans); IAAFT rank alone near 5%; S kill alone near
2.5% for S and I doses; full rule 0.5-2.5% in every cell, so the rule keeps size; S 95% |t|
median 2.6-3.0 for S/I/A1; W73's lean +1.46 inside the band (ordinary).
