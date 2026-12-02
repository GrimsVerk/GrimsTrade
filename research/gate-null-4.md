# gate-null-4: a shared post-2008 break makes the shifted null favour one predicted sign

Lane `gate-null-4` (2026-12-02, UTC; DEEPER methods lane). Methodology study: no strategy, no
backtest, no new gate, no new verdict, no count change, **no adoption decision**. Card:
[`cards/gate-null-4.md`](cards/gate-null-4.md) (pushed before any number, e869aee). Code:
`research/lib/gatenull4.py` (`gates`: Part 1; `sim`: Parts 2-3), tests
`tests/test_gatenull4.py` (offline; the vectorised statistic equals `gatepower.dk_fit` to
1e-8). Numbers: `results/gate-null-4-gates.md`, `results/gate-null-4-sim.md`. No download:
cached French factors and the gates' own cached doses.

**Question** (from wide-31, #245). W49 `bank-births`' earlier-dose ("shifted") null was
off-centre (median t -0.80). Its dose was low after 2008 (a 2009-2013 dip, about -2 SD), when the US market rallied;
W46's 2008-2024 half carried all its sign. Does a level shift in a slow dose at the outcome's own regime break push the shifted
null off-centre, and does that make one predicted sign pass more easily than the other? This
is not #207's question (the rank rule is liberal for any persistent dose) or #234's (the
family count).

## Answer in five lines

1. **Yes, material by the card's rule.** With a dose that steps down 1 SD at 2009-01, the
   status-quo rule ("both": t <= -2, rank <= 2 of 41 among shifted calendars and among phase
   surrogates) falsely passes a **b < 0 prediction in 9.3-11.8%** of nulls and a **b > 0
   prediction in 0.4-0.5%** (phi 0.95-0.99, 2,000 simulations each, SE about 0.7 points). A
   0.5 SD step: 6.2-7.4% against 1.3-1.9%. A five-year dip (the shape a 5-year detrend makes of
   a step, as in W49, about -2 SD there): 6.9-10.3% against 0.4-0.5%. Without a break: 3.8-4.2% / 2.9-3.8%.
2. **The shifted null is off-centre in the break's direction**: mean median -0.47 to -0.51
   (1 SD step), -0.27 to -0.32 (0.5 SD step and dip). But the median of a single gate's shifted
   null wanders widely even with no break (5/95% -1.75/+1.69 at phi 0.99): W49's -0.80 happens
   in 26% of no-break nulls at phi 0.99 (45% with a 1 SD step). So an off-centre median alone
   does not show a break; the bias lives in the alignment of the true dose with the outcome's
   break, which the shifted calendars (displaced by 2-9 years) and the phase surrogates (no
   date at all) do not share.
3. **No remedy passes the card's bar.** Centring the t (A) leaves the favoured sign at
   5.7-7.1% with a 1 SD step or dip. A post-2008 regime dummy (B) fixes the steps (3.6-4.5%, power cost 0-2.5 points)
   but not the five-year dip (6.7-7.0%). Pre-2009 rows only (C) fixes size everywhere
   (3.1-4.4%) but costs 8-16 points of power (29.5% -> 13.5% at phi 0.95). **No remedy is proposed** under
   the card's rule; B is the nearest, for step-like breaks only.
4. **Real gates**: all stored t and shifted medians reproduce exactly. Across the five
   1991-2024 gates plus W36 and W45 the shifted median follows the shifted doses' post-2008 shift (pooled
   corr(t_k, Delta_k) +0.36, 280 placebos); within one gate the link is noisy. Two failed gates
   sat on the favoured side (W44 Delta_0 +0.70 with b > 0; W49 -0.42 with b < 0) and W36's pass
   had Delta_0 -0.21 with b < 0.
5. **Verdicts: none of the 1991-2024 gates flips** (W44, W46-W49 fail under every remedy).
   Context gate W36 (1974-2025): its shifted-only pass becomes a fail under A (t -2.31 - median
   -0.44 = -1.87); it already failed "both" (phase rank 3) and died in R36. W45: B and C cannot
   be fitted (2008-2023 rows); A keeps its pass (t +3.20). Descriptive only.

## Part 1: the real gates

Rows by card month m; Delta = (post-2008 mean minus earlier mean of the dose on the gate rows)
/ SD; Delta_k the same for the calendar shifted by k. Seven gates: the five 1991-2024 monthly
gates with earlier-only calendars (W44, W46-W49), plus W36 (1974-2025) and W45 (2008-2023)
as context.

| Gate | predicted | shifted median | surrogate median | Delta_0 | median Delta_k | corr(t_k, Delta_k) |
|---|:-:|---:|---:|---:|---:|---:|
| W44 `revision-noise` | + | +0.53 | +0.09 | +0.70 | +0.51 | +0.51 |
| W45 `arms-fear` | + | +0.30 | +0.53 | -0.37 | +0.24 | +0.12 |
| W46 `ipo-heat` | - | -0.09 | -0.42 | +0.12 | +0.21 | +0.70 |
| W47 `payout-ratio` | + | +0.56 | +0.63 | +0.03 | +0.06 | +0.68 |
| W48 `inventory-build` | - | +0.06 | -0.05 | +0.07 | -0.01 | +0.44 |
| W49 `bank-births` | - | -0.80 | +0.37 | -0.42 | -0.49 | -0.50 |
| W36 `grid-load-premium` | - | -0.44 | -0.00 | -0.21 | -0.31 | +0.43 |

- Across gates, the median shifted t lines up with the median Delta_k (W44 +0.51 / +0.53,
  W49 -0.49 / -0.80, W36 -0.31 / -0.44; W47 is the exception, +0.06 / +0.56). Pooled over gates
  and k: corr +0.36, slope +1.13 t per SD of regime shift. The outcome's own break: the
  12-month excess return averaged 13.6% on rows from 2009 against 5.0% before (SD 15.8).
- Within a gate, Delta_k barely varies over k and t_k swings with the dose's own cycles
  (W46: -3.0 at k 89, +1.3 at k 59), so per-gate correlations are noise (W49's is -0.50).
- W49's shifted calendars are *more* post-2008-low than its true dose (median Delta_k -0.49
  against Delta_0 -0.42): the 2009-2013 birth drought, moved 2-9 years, still sits in the
  2009-2024 rows. So W49's null was off-centre, but its true t was not favoured over the
  placebos (rank 14): the bias in Part 2 needs the true dose to align *better* than the
  shifted ones.

## Part 2: simulation against the real outcome

Outcome fixed at the real US market (French Mkt-RF over m+2..m+13, controls c12, c1, rv, NW
12, rows 1991-01..2024-09, 405 rows: the W46 shape). Dose: Gaussian AR(1) over 1966-01..
2025-10 (unit SD), independent of the outcome, plus a break at 2009-01. Per simulation the
true t, 40 earlier-dose calendars (k = 25..103 odd) and 40 phase surrogates of the full
series. 2,000 simulations per cell. False passes, %, for a b < 0 / b > 0 prediction:

| phi | break | shifted median, mean (5/95%) | rank only | shifted only | both (status quo) |
|---:|---|---|---|---|---|
| 0.95 | none | +0.02 (-1.33 / +1.35) | 15.3 / 14.8 | 5.5 / 5.4 | 3.8 / 2.9 |
| 0.95 | step -0.5 | -0.28 | 18.9 / 11.6 | 9.9 / 3.2 | 6.2 / 1.9 |
| 0.95 | step -1.0 | -0.47 | 23.4 / 8.8 | 14.1 / 0.7 | **9.3 / 0.4** |
| 0.95 | dip -1.0 | -0.27 | 21.6 / 9.8 | 10.9 / 1.1 | 6.9 / 0.5 |
| 0.98 | none | +0.01 (-1.55 / +1.64) | 19.1 / 18.8 | 7.0 / 5.9 | 4.0 / 3.8 |
| 0.98 | step -0.5 | -0.29 | 25.1 / 15.1 | 10.0 / 2.3 | 6.2 / 1.3 |
| 0.98 | step -1.0 | -0.48 | 30.3 / 10.5 | 17.0 / 1.0 | **10.9 / 0.8** |
| 0.98 | dip -1.0 | -0.30 | 28.3 / 12.3 | 14.8 / 1.1 | 9.4 / 0.4 |
| 0.99 | none | +0.01 (-1.75 / +1.69) | 24.8 / 19.6 | 6.5 / 4.9 | 4.2 / 3.1 |
| 0.99 | step -0.5 | -0.30 | 28.0 / 15.5 | 11.6 / 2.5 | 7.4 / 1.6 |
| 0.99 | step -1.0 | -0.51 | 35.2 / 10.7 | 17.5 / 0.8 | **11.8 / 0.5** |
| 0.99 | dip -1.0 | -0.32 | 30.0 / 13.2 | 14.7 / 0.8 | 10.3 / 0.5 |

- **Direction bias: material** (card: favoured-sign status-quo rate > 4.9% and at least twice
  the other sign's, in a break cell with |delta| <= 1 SD). Every break cell meets it. A step
  up favours b > 0 by the same amount (the mirror).
- **Off-centre: yes** for the 1 SD step (|mean median| 0.47-0.51 >= 0.30); the 0.5 SD step and
  the dip sit at the line (0.27-0.32). Phase-surrogate medians stay at 0.00 in every cell.
- Side finding, not the card's question: with this 12-month overlapping outcome and NW 12,
  the shifted-only rule's no-break false-pass rate is 5.5-7.0% (#207's 1-month NW 3 shape gave
  1-3%); "both" brings it to 2.9-4.2%. The 3-month shape (shown, phi 0.98): 4.9-5.0% with no
  break, 17.3% / 0.4% shifted-only and 12.4% / 0.2% "both" with a 1 SD step.

## Part 3: remedies (proposed, not adopted; none qualifies)

False passes under the null, "both" form, b < 0 / b > 0, %:

| phi | break | status quo | A centre | B regime dummy | C rows <= 2008-12 |
|---:|---|---|---|---|---|
| 0.95 | none | 3.8 / 2.9 | 3.5 / 2.5 | 3.1 / 3.6 | 4.0 / 4.0 |
| 0.95 | step -1.0 | 9.3 / 0.4 | 6.9 / 0.4 | 3.7 / 3.0 | 3.1 / 3.9 |
| 0.95 | dip -1.0 | 6.9 / 0.5 | 5.7 / 0.6 | 4.7 / 1.1 | 3.1 / 3.9 |
| 0.98 | none | 4.0 / 3.8 | 3.5 / 2.8 | 4.2 / 3.0 | 4.2 / 2.8 |
| 0.98 | step -1.0 | 10.9 / 0.8 | 7.1 / 0.7 | 4.2 / 3.1 | 3.4 / 4.2 |
| 0.98 | dip -1.0 | 9.4 / 0.4 | 6.8 / 0.4 | **6.7** / 1.1 | 4.0 / 3.7 |
| 0.99 | none | 4.2 / 3.1 | 2.8 / 2.5 | 4.2 / 3.6 | 4.3 / 3.5 |
| 0.99 | step -1.0 | 11.8 / 0.5 | 5.9 / 0.4 | 4.5 / 3.5 | 3.9 / 4.0 |
| 0.99 | dip -1.0 | 10.3 / 0.5 | 7.0 / 0.4 | **7.0** / 1.0 | 3.5 / 5.1 |

(0.5 SD steps and the shifted-only forms in `results/gate-null-4-sim.md`.)

Power, "both", effect planted so the dose explains 5% of the 12-month outcome's variance
(1,000 simulations per power cell: a deviation from the card's 2,000; SE about 1.5 points), no
break, b < 0 / b > 0: status quo 29.5 / 26.6 (phi 0.95), 19.9 / 20.5 (0.98), 15.7 / 18.9
(0.99); A 27.5 / 25.8, 17.6 / 17.7, 12.6 / 15.0; B 29.6 / 26.6, 17.4 / 19.4, 13.7 / 17.3;
C 13.5 / 13.2, 8.6 / 8.3, 7.5 / 7.7.

By the card's rule (every break cell's favoured-sign rate <= 4.9%, power loss <= 5 points on
no-break doses):

- **A (centre)**: fails size (5.7-7.1% with a 1 SD step or dip, 4.5-5.1% with a 0.5 SD
  step). It removes about 40-80% of the excess over the no-break rate, since the rank still
  compares a well-aligned true dose with displaced placebos; it also costs 1-4 points of power.
- **B (post-2008 dummy, = demeaning by regime)**: passes the steps (3.6-4.5%) at a power cost
  of 0-2.5 points, fails the dip (6.7-7.0% at phi 0.98-0.99). A dummy that matches the dip
  would have to be chosen after seeing the dose: post hoc.
- **C (pre-2009 rows)**: passes size everywhere (max favoured 4.4%; the 5.1% for b > 0 in one
  dip cell is on the disfavoured side) but costs 8-16 points of power.
- With a break *and* a real planted effect, the status quo's "power" (b < 0: 44-55%) is mostly
  the break: B gives the no-break power back (17-29%), which is the honest number; C its own
  (8-14%).

**No remedy proposed.** The nearest is B for step-like breaks. The record's guard against this
bias is the same as for #207's: the replication in another period, where the break is absent.
A cheap, pre-registrable diagnostic (not evaluated here): print Delta_0 and the outcome's
regime shift in every gate's dry run, and flag a gate whose predicted sign agrees with the
sign of Delta_0 times the outcome's shift.

## What this changes in the record

Nothing in any verdict: every 1991-2024 gate failed and fails under A, B and C. It refines
#207/#234's picture: on 1991-2024 US data a slow dose that happened to move with the 2009
break gets about 2-3x the nominal false-pass rate **on one side only**, and the earlier-dose
calendars plus phase surrogates do not see it. Three gates sat on the favoured side (W44,
W49, W36); only W36 passed (shifted-only), and centring alone would have failed it. W45
passed from the disfavoured side (Delta_0 -0.37 with b > 0), so the bias does not explain it.

## Guess against result

The card guessed the direction and the off-centre median (about -0.5 for a 1 SD step: -0.47
to -0.51) but underestimated the size (guessed 5-8% favoured at phi 0.98-0.99, found
10.9-11.8%), guessed that B fixes size at 2-4 points (it fixes steps at 0-2.5 points, not the
dip), and that no past verdict flips (none of the 1991-2024 gates does; context gate W36's
shifted-only pass would flip under A).

## Limits

- One outcome path (the real one) and one break date (2009-01, guessed from wide-31, not
  estimated). Other break dates, other shapes (a ramp), real doses' skew: not simulated.
- Gaussian AR(1) doses; the gates' doses are detrended counts and ratios.
- The W46 window (12-month outcome, NW 12, three controls); the 3-month shape shown at one phi.
- Part 1's Delta uses the gate rows' own SD; seven gates, so the cross-gate relation is
  descriptive.
- Phase surrogates only (the IAAFT family was not simulated; IAAFT also drops the date).
- Remedy C's row cut is on the row month, so rows from mid-2007 to 2008-12 still carry
  outcomes into 2009-2010; a cleaner cut (outcomes ending before 2009) would cost more power.

## Review fixes (2026-12-02)

A fresh review found the record overstated how many real doses have the simulated shape: only
W49 has the post-2008 dip (2009-2013 mean minus pre-2009 mean: W46 -0.10 SD, W47 -0.15, W48
+0.20, W49 -2.00). Wording fixed; no number or conclusion changed. Smaller wording fixes:
-0.27 (not -0.28), the gate list, and C's power.
