# dfa-grid-1: most of the rolling DFA dose's month-to-month movement is box-grid noise; on a planted 1% link it roughly halved W60's and W63's power, but neither gate is reopened

Lane `dfa-grid-1`, 2026-12-02 (UTC, from about 21:42). DEEPER methods lane, **descriptive only**:
no strategy, no gate, no new W id, no count change. Follow-up 2 of infl-memory-xc-1 (#281) and of
wide-35 (W60). Branch `dfa-grid-1` (from `main` be25dbe). Keyless cached data only (no new
download, 0 bytes). CPU only, about 75 s run time.

- Card [`cards/dfa-grid-1.md`](cards/dfa-grid-1.md), pushed before any number (d125efe, 21:45 UTC).
- Code `research/lib/dfagrid1.py` and offline tests `tests/test_dfagrid1.py` (6) pushed before
  the run (acf1099, 21:48 UTC). One run; output
  [`results/dfa-grid-1.md`](results/dfa-grid-1.md).
- **W60 and W63 stay closed.** No fit of the real bond outcome on any new dose was run. Part (b)
  uses the real outcomes only after rotating them in time, at least 24 months away from the real
  alignment.

## Question

The rolling monthly DFA-1 (Hurst) dose of W60 (US) and W63 (7 countries) has lag-1 acf only 0.88
(US) and 0.69 (pooled panel), low for a 120-month window. infl-memory-xc-1 suggested a cause:
`wide35.dfa_alpha` lays its non-overlapping boxes from the window's first month, so the whole box
grid moves one month every month. (a) How much of the dose's movement is grid noise? (b) Did
that noise cost W60's and W63's gate designs power to find a real, small term-premium link?

## Method (card)

- **Three estimators on the same p\* and window**, all with scales {6, ..., 30} and the slope of
  ln F on ln s. *Current*: boxes at window positions 0, s, 2s, ... (offset 0; a test checks it
  equals `wide35.dfa_alpha` to 1e-10 on every window). *Grid-averaged*: F^2(s) averaged over all
  s box offsets (the current one is the offset-0 member). *Calendar-anchored* (part a only):
  boxes start at absolute months that are multiples of s. Box residuals do not depend on which
  window the profile is cut from (the linear fit absorbs the constant and the slope), so each
  box is computed once.
- **(a)** On the gate months: SD, lag-1 acf, SD of the month-to-month change, corr(current,
  grid), jitter share = var(a_cur - a_grid) / var(a_cur). Premise (card): grid noise is the cause
  if the grid dose's month-to-month SD is at least 20% below the current one's in the US and in
  at least 5 of 7 countries.
- **(b)** A planted-signal control on each gate's own design (rows, controls, statistic, 40
  shifts k = 25..103, surrogate rule decided by each dose's own acf as on the cards). Noise: the
  real monthly outcome series rotated circularly (W60: bond excess and daily-yield rv, 1990-03 ..
  2025-10; W63: the 7-country relative-excess panel jointly, 1989-02 .. 2025-08), outcomes and
  controls rebuilt; offsets 24, 26, ..., L-24 (191 and 196 draws). Plant: y + beta * D_true with
  beta set per draw so the planted part is R^2 = 0, 0.5, 1 or 2% of y. Truth A (primary): the
  link runs through the grid-averaged dose. Truth B (shown): through the current dose.

## Part (a): the current dose is mostly grid noise

| Series | months | dose acf1 current / grid / calendar | month-to-month SD of the dose, grid / current | corr(a_cur, a_grid) | jitter share |
|---|---:|---|---:|---:|---:|
| US (W60, CPIAUCNS) | 405 | 0.894 / 0.996 / 0.974 | 0.18 | 0.54 | 0.85 |
| CA | 403 | 0.784 / 0.996 / 0.980 | 0.14 | 0.42 | 1.12 |
| CH | 403 | 0.797 / 0.998 / 0.985 | 0.09 | 0.82 | 0.35 |
| DE | 267 | 0.797 / 0.996 / 0.978 | 0.11 | 0.67 | 0.59 |
| GB | 403 | 0.756 / 0.997 / 0.962 | 0.09 | 0.76 | 0.44 |
| JP | 403 | 0.690 / 0.997 / 0.974 | 0.09 | 0.75 | 0.48 |
| NO | 191 | 0.737 / 0.996 / 0.979 | 0.09 | 0.45 | 0.91 |
| SE | 403 | 0.831 / 0.998 / 0.974 | 0.12 | 0.66 | 0.69 |

- **Premise holds clearly**: averaging over box offsets cuts the dose's month-to-month SD by 82%
  in the US and by 86-91% in every country (card bar: 20%). The panel's pooled acf goes from
  **0.694 to 0.990** (calendar-anchored 0.971); the US dose acf (W60's whole-span number) from
  0.883 to 0.996. Run reproduces the gates' numbers for the current dose (US 0.883, SD 0.116;
  panel 0.694).
- **The level of the exponent is mostly grid noise too**: corr(a_cur, a_grid) is only 0.42-0.82;
  the variance of the difference is 35% to 112% of the current exponent's own variance (above
  100% for CA: the two share little). So W60 and W63 tested an exponent whose month-to-month and
  much of its year-to-year movement says which months the boxes started on, not how persistent
  inflation was. The exponent's level SD barely changes (US 0.116 vs 0.107): the grid-averaged
  one moves as much, but slowly.
- The calendar-anchored grid also removes most of the jitter (acf 0.96-0.99) but keeps a jump
  whenever a box enters or leaves at the window's ends (month-to-month SD 3 to 4.4 times the grid
  average's).

## Part (b): planted link, pass share of the gate rule

| Design | truth | R^2 | current dose | grid-averaged dose |
|---|---|---:|---:|---:|
| W60 (US, 405 rows) | none (size) | 0 | 6.8% | 3.7% |
| W60 | A: grid | 1% | **7.9%** | **15.2%** |
| W60 | A: grid | 2% | 9.9% | 23.0% |
| W60 | B: current | 1% | 11.0% | 8.9% |
| W63 (7 countries, 2,461 rows) | none (size) | 0 | 11.7% | 2.6% |
| W63 | A: grid | 1% | **24.0%** | **42.3%** |
| W63 | A: grid | 2% | 28.6% | 60.2% |
| W63 | B: current | 1% | 54.1% | 11.2% |

Full table (shifted-only pass, share t >= 2, b > 0, median t, R^2 0.5%) in the results file.

- **Card reading (truth A, R^2 1%): jitter cost both designs power**: W60 7.9% -> 15.2% (+7.3
  points; paired, grid alone passes in 27 draws, current alone in 13 of 191), W63 24.0% -> 42.3%
  (+18.4 points; 56 vs 20 of 196). The bar was +5 points.
- **W60 could not find a 1% link with either dose** (both below 20%): with 405 overlapping
  monthly rows and a 0.996-acf dose, a 1% term-premium link is below what the shifted-calendar
  rank rule can see. Even at R^2 2% the grid dose passes 23%.
- **Size, for the reading of the current gates:** with no link, the current dose's rule passed
  6.8% (W60) and **11.7% (W63)** of the rotated outcomes, against the rank rule's nominal 2/41 =
  4.9% for one family. W63's current dose faced only the shifted family (its acf 0.69 < 0.8 kept
  the surrogates out); the grid dose's 0.990 would have made the surrogates gate (size 2.6%). So
  part of the current dose's apparent W63 power is false passes; a size-matched comparison would
  widen the gap under truth A.
- **Truth B flips the answer**: if the link ran through the current, grid-dependent exponent,
  the grid-averaged dose would lose most of it (W63 54.1% -> 11.2%). Truth B is implausible on
  economics (no investor's view of inflation persistence depends on which month a box grid
  starts), but it shows the two estimators measure different things, not the same thing with
  different noise.
- The draws are overlapping rotations of one ~430-month history, so their effective number is
  far below 191/196; the paired differences are descriptive, no p-value is claimed.

## Verdict

The DFA dose used by W60 and W63 is dominated by an estimator artifact: averaging over box
offsets removes 82-91% of its month-to-month movement, and the current and grid-averaged
exponents correlate only 0.42-0.82. On rotated real outcomes with a planted link of R^2 1% that
runs through the grid-free exponent, the gate rule passed about twice as often with the
grid-averaged dose (W60 15% vs 8%, W63 42% vs 24%). So yes, **jitter cost W60/W63 power** —
but W60's design was underpowered for a 1% link with either dose, and W63's current rule was also
oversized (11.7% false passes). **This does not reopen either gate**: their real outcomes were seen,
and no fit of the real outcome on the grid-averaged dose was or will be run here. Methods lesson
for any future rolling DFA/Hurst dose: average F^2 over box offsets (or use all overlapping boxes)
before any gate; the current `wide35.dfa_alpha` stays unchanged for reproducibility.

## Files

- `research/cards/dfa-grid-1.md`, `research/lib/dfagrid1.py`, `tests/test_dfagrid1.py`,
  `research/results/dfa-grid-1.md`, this record; rows in `research/tries.md`; a short section
  in `research/gate-null.md`.
