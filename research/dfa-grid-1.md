# dfa-grid-1: most of the rolling DFA dose's month-to-month movement is box-grid noise; on a planted 1% link it roughly halved W60's and W63's power, but neither gate is reopened

Lane `dfa-grid-1`, 2026-12-02 (UTC, from about 21:42). DEEPER methods lane, **descriptive only**:
no strategy, no gate, no new W id, no count change. Follow-up 2 of infl-memory-xc-1 (#281) and of
wide-35 (W60). Branch `dfa-grid-1` (from `main` be25dbe). Keyless cached data only (no new
download, 0 bytes). CPU only, about 75 s run time.

- Card [`cards/dfa-grid-1.md`](cards/dfa-grid-1.md), pushed before any number (d125efe, 21:45 UTC).
- Code `research/lib/dfagrid1.py` and offline tests `tests/test_dfagrid1.py` pushed before the
  first run (acf1099, 21:48 UTC); first run output
  [`results/dfa-grid-1.md`](results/dfa-grid-1.md). After the lead's review (#288) one
  disclosed post-review clean control run (`CLEAN=1`, code 5b21f09):
  [`results/dfa-grid-1-clean.md`](results/dfa-grid-1-clean.md).
- **W60 and W63 stay closed; no re-gate.** Part (b) uses the real outcomes only after rotating
  them in time, and no number from a real-aligned fit was printed or read. **But the card's
  promise ("rotations that would put the real alignment back are excluded") was not met in the
  first run for the shifted placebo columns** (post-review finding): the true-dose column of
  every draw stays at least 24 months from the real alignment, but after the circular wrap the
  placebo D(m - k) meets the real outcome at the real alignment when the offset o is near n - k
  (W63: exactly, for o = 336..414, 40 of 196 draws; W60: within one month, o = 324..404, 41 of
  191; counting all placebos within 24 months, 52 W60 and 51 W63 draws). Those placebo t-values
  were computed inside the shift ranks but never printed or read. The clean run keeps only
  o <= n - 127 (W60 o = 24..300, 139 draws; W63 o = 24..312, 145 draws), where no column is
  within 24 months of the real alignment, and prints pass shares only.

## Question

The rolling monthly DFA-1 (Hurst) dose of W60 (US) and W63 (7 countries) has lag-1 acf only 0.88
(US, over the whole dose span) and 0.69 (pooled panel), low for a 120-month window.
infl-memory-xc-1 suggested a cause:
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
  controls rebuilt; offsets 24, 26, ..., L-24 (191 and 196 draws; post-review clean run only
  o <= L-127: 139 and 145 draws). Plant: y + beta * D_true with beta set per draw so the planted
  part is a nominal R^2 = 0, 0.5, 1 or 2% of y. Truth A (primary): the
  link runs through the grid-averaged dose. Truth B (shown): through the current dose.

## Part (a): a large part of the current dose is grid noise

| Series | months | dose acf1 current / grid / calendar | month-to-month SD of the dose, grid / current | corr(a_cur, a_grid) | jitter share |
|---|---:|---|---:|---:|---:|
| US (W60, BLS CUUR0000SA0) | 405 | 0.894 / 0.996 / 0.974 | 0.18 | 0.54 | 0.85 |
| CA | 403 | 0.784 / 0.996 / 0.980 | 0.14 | 0.42 | 1.12 |
| CH | 403 | 0.797 / 0.998 / 0.985 | 0.09 | 0.82 | 0.35 |
| DE | 267 | 0.797 / 0.996 / 0.978 | 0.11 | 0.67 | 0.59 |
| GB | 403 | 0.756 / 0.997 / 0.962 | 0.09 | 0.76 | 0.44 |
| JP | 403 | 0.690 / 0.997 / 0.974 | 0.09 | 0.75 | 0.48 |
| NO | 191 | 0.737 / 0.996 / 0.979 | 0.09 | 0.45 | 0.91 |
| SE | 403 | 0.831 / 0.998 / 0.974 | 0.12 | 0.66 | 0.69 |

- **Premise holds clearly**: averaging over box offsets cuts the dose's month-to-month SD by 82%
  in the US and by 86-91% in every country (card bar: 20%). The panel's pooled acf goes from
  **0.694 to 0.990** (calendar-anchored 0.971). The US dose acf: 0.883 -> 0.996 over the whole
  dose span (W60's surrogate-rule number), 0.894 -> 0.996 on the gate months (table). The run
  reproduces the gates' numbers for the current dose (US 0.883 and SD 0.116 over the whole span;
  panel 0.694).
- **A large part of the exponent's level variance is grid noise too**: corr(a_cur, a_grid) is
  only 0.42-0.82, and var(a_cur - a_grid) is 35% to 112% of var(a_cur) (median about 0.64;
  above 100% for CA, where the two share little). So a large part of what W60 and W63 tested
  says which months the boxes started on, not how persistent inflation was. The exponent's
  level SD barely changes (US 0.116 vs 0.107): the grid-averaged one moves about as much, but
  slowly.
- The calendar-anchored grid also removes most of the jitter (acf 0.96-0.99) but keeps a jump
  whenever a box enters or leaves at the window's ends (month-to-month SD 3 to 4.4 times the grid
  average's).

## Part (b): planted link, pass share of the gate rule

R^2 here is the nominal signal share set by beta in each draw (beta^2 var(D_true) over beta^2
var(D_true) + var(y_noise)), not the realised partial R^2 of the fit with controls.

**Post-review clean run** (o <= n - 127; W60 139 draws, W63 145 draws; no column within 24
months of the real alignment), the run to read:

| Design | truth | nominal R^2 | current dose | grid-averaged dose | shifted family only: current / grid |
|---|---|---:|---:|---:|---|
| W60 (US, 405 rows) | none (size) | 0 | 5.0% | 4.3% | 5.0% / 10.1% |
| W60 | A: grid | 1% | **6.5%** | **17.3%** | 7.2% / 32.4% |
| W60 | A: grid | 2% | 7.9% | 26.6% | 8.6% / 38.8% |
| W60 | B: current | 1% | 9.4% | 10.1% | 10.1% / 23.7% |
| W63 (7 countries, 2,461 rows) | none (size) | 0 | 9.0% | 3.4% | 9.0% / 10.3% |
| W63 | A: grid | 1% | **18.6%** | **41.4%** | 18.6% / 45.5% |
| W63 | A: grid | 2% | 22.8% | 58.6% | 22.8% / 60.7% |
| W63 | B: current | 1% | 47.6% | 13.8% | 47.6% / 19.3% |

First run (all offsets 24..n-24; 191 / 196 draws; 52 / 51 of them have placebo columns within 24
months of the real alignment, see above; kept for the record, not the run to read):

| Design | truth | R^2 | current dose | grid-averaged dose |
|---|---|---:|---:|---:|
| W60 | none (size) | 0 | 6.8% | 3.7% |
| W60 | A: grid | 1% | 7.9% | 15.2% |
| W60 | A: grid | 2% | 9.9% | 23.0% |
| W60 | B: current | 1% | 11.0% | 8.9% |
| W63 | none (size) | 0 | 11.7% | 2.6% |
| W63 | A: grid | 1% | 24.0% | 42.3% |
| W63 | A: grid | 2% | 28.6% | 60.2% |
| W63 | B: current | 1% | 54.1% | 11.2% |

R^2 0.5% and the paired counts are in the results files.

- **Card reading (truth A, R^2 1%): jitter cost both designs power, in both runs.** Clean run:
  W60 6.5% -> 17.3% (+10.8 points; paired, grid alone passes in 22 draws, current alone in 7 of
  139), W63 18.6% -> 41.4% (+22.8 points; 40 vs 7 of 145). First run: +7.3 and +18.4 points.
  The bar was +5 points.
- **W60 could not find a 1% link with either dose** (both below 20%): with 405 overlapping
  monthly rows and a 0.996-acf dose, a 1% term-premium link is below what the rank rule can see.
  Even at R^2 2% the grid dose passes 27%.
- **Size, for the reading of the current gates:** with no link, the current W63 rule (shifted
  family alone, because its jittery dose's acf 0.69 is below the 0.8 line) passed 9.0% of the
  clean rotated outcomes (11.7% in the first run), against the rank rule's nominal 2/41 = 4.9%
  for one family; W60's current rule 5.0%. The grid dose's 0.990 acf makes the surrogates gate
  (size 3.4%; its shifted family alone 10.3%). So part of the current dose's W63 pass share is
  false passes; a size-matched comparison would not narrow the gap under truth A. These sizes
  come from overlapping rotations of one history (effective number far below the draw count),
  carry no p-value, and change nothing about W63's FAIL (t -0.70, wrong sign).
- **Truth B flips the answer**: if the link ran through the current, grid-dependent exponent,
  the grid-averaged dose would lose most of it (clean W63 47.6% -> 13.8%). Truth B is implausible
  on economics (no investor's view of inflation persistence depends on which month a box grid
  starts), but it shows the two estimators measure different things, not the same thing with
  different noise.
- The draws are overlapping rotations of one ~430-month history, so their effective number is
  far below 139/145 (191/196); the paired differences are descriptive, no p-value is claimed.

## Verdict

The DFA dose used by W60 and W63 is dominated by an estimator artifact: averaging over box
offsets removes 82-91% of its month-to-month movement, and the current and grid-averaged
exponents correlate only 0.42-0.82. On rotated real outcomes with a planted link of nominal R^2
1% that runs through the grid-free exponent, the gate rule passed two to three times as often
with the grid-averaged dose (clean run: W60 17% vs 6.5%, W63 41% vs 19%). So yes, **jitter cost
W60/W63 power**, but W60's design was underpowered for a 1% link with either dose, and W63's
current rule was also oversized (9-12% false passes). **This does not reopen either gate**: no
fit of the real outcome on the grid-averaged dose was run; in the first run some shifted placebo
fits were real-aligned (disclosed above) but their t-values were never printed or read, and the
clean run has none. Methods recommendation for any future rolling DFA/Hurst dose: average F^2
over box offsets (or use all overlapping boxes) before any gate; the current `wide35.dfa_alpha`
stays unchanged for reproducibility.

## Files

- `research/cards/dfa-grid-1.md`, `research/lib/dfagrid1.py`, `tests/test_dfagrid1.py`,
  `research/results/dfa-grid-1.md` (first run), `research/results/dfa-grid-1-clean.md`
  (post-review clean run), this record; rows in `research/tries.md`; a short section in
  `research/gate-null.md`.
