# gate-null-5: a slow panel dose's off-centre shifted null is ordinary, and it does not flag false passes

Lane `gate-null-5` (2026-12-02, UTC; DEEPER methods lane). Methodology study: no strategy, no
backtest, no new gate, no new verdict, no count change, **no adoption decision**. Card:
[`cards/gate-null-5.md`](cards/gate-null-5.md) (pushed before any number, 2459fd7). Code:
`research/lib/gatenull5.py` (`real`: Part 1; `sim`: Parts 2-3), tests
`tests/test_gatenull5.py` (7, offline; the vectorised statistic equals `hhcredit1.fit` to 1e-8,
shifts included). Numbers: `results/gate-null-5-real.md`, `results/gate-null-5-sim.md`. No
download: W53's cached inputs through `hhcredit1` (imported, not edited; this branch merges
`origin/hh-credit-1`, PR #255, merged 2026-12-02).

**Question** (from hh-credit-1, #255). W53 `hh-credit` passed its panel gate (t -2.71, rank 1 of
41 in both families) and died in replication. Its earlier-dose ("shifted") null leaned toward
the predicted sign (median -0.91, SD 1.20, k = 27..33 quarters all past -2). Is that a sign that
the shifted family is biased for slow (possibly cyclic) cross-country doses, does the gate's
rule then pass false effects too often, and would a remedy help? gate-null-4 (#248) asked a
related question for one US series with a post-2009 break; this is the panel version, with no
break and with cyclic doses whose period the shifts k = 13..52 can match.

## Answer in six lines

1. **An off-centre shifted median is ordinary for slow panel doses**: under the null, |median|
   >= 1 family SD in 3.5-5.5% of simulations at an 8-year cycle, 18-19% at 12 years, 31-32% at
   15 years and **41% for an AR(2) fitted to W53's own dose** (card: ordinary if >= 20% in some
   cell). A lean toward b < 0 as large as W53's (0.76 family SD) occurs in 5-27% of nulls (27%
   in the calibrated cell).
2. **Size is fine**: the status-quo "both" rule falsely passes 2.9-3.6% of nulls (mean of the
   two signs; nominal 4.9%; card's line 5.9%). Not material. Per-sign rates differ only by
   noise (they are equal in expectation by the x -> -x symmetry; the largest gap, 4.3 / 2.6 in
   the calibrated cell, shrank to 3.5 / 3.2 on 4,000 fresh draws).
3. **The lean is not a warning sign for a pass, and it is not an echo.** Under the null a lean
   toward the predicted sign makes a pass *less* likely (P(pass | lean) 0.0-0.9% in the cyclic
   cells, 2.9% calibrated, against 3.0-4.4% without a lean): the shifted median is negatively
   correlated with the true t for cyclic doses (-0.30 to -0.39; the half-period shifts are
   anti-copies) and uncorrelated for the calibrated dose (-0.04). Among passes, the share with a
   W53-like lean is the same under the null and under a real effect (0-5% vs 0-3% cyclic; 22% vs
   24-26% calibrated): **not informative** by the card (gap < 15 points).
4. **No remedy is needed, so none is proposed.** All three keep size (A centring 3.0-4.0%, B
   in-phase shifts 2.9-3.6%, C per-market circular shifts 2.7-3.6%). Power against the status
   quo at R^2 1% (W53's own slope is about R^2 1.3%): A -0.6 to +0.1 points in the cyclic cells
   but -4.7 calibrated; B -0.3 to +0.2 (it is the status quo wherever the dose has no usable
   cycle, which includes W53's); C +0.2 to +4.9. C looks best in the simulation, but on the real W53 dose its own family sat off-centre
   the other way (median +0.97), so it is not a neutral fix either.
5. **Verdicts, descriptively**: W53 fails under A (t - median = -2.71 + 0.91 = -1.80), passes
   under B (falls back: its dose has no AR(2) cycle) and C (rank 1 of 41). W33 and W39 cannot
   change: both fail their own t (W33 +0.05, W39 +0.17 with b < 0 predicted), and only A
   touches the t condition, moving W33 further away (-1.65) and W39 to -0.06. **Correction of
   the premise**: W39's shifted null (median +0.23, k = 20-29 near +2) leaned *away* from its
   predicted sign (b < 0); only W33 and W53 leaned toward theirs.
6. **Post hoc (after the card): W54 `corp-credit`** (#258, fails, t -1.20) has the same
   structure: lean -0.90 family SDs from shifts (k 25-37) nearly orthogonal to its dose. A
   W54-calibrated null leans that far in 17% of simulations and keeps size (3.6 / 3.4%): the
   simulation's reading carries over.

## Part 1: the real W53 gate

Reproduced exactly: b -0.260, t -2.71 (3,114 rows; the vectorised copy -2.7122), shifted median
-0.91, SD 1.20, rank 1; IAAFT rank 1 (median +0.16, SD 1.00). W53's lean: -0.75 family SDs.

- **The dose has no AR(2) cycle.** Pooled acf of D: +0.982 at lag 1, +0.862 at lag 4. The
  pooled AR(2) (a1 +1.451, a2 -0.473) has real roots: a smooth persistent process, not an
  8-15-year oscillation. Remedy B has no period to use.
- **The lean is not an echo of the true dose.** The shifts that carry it, k = 27..33 (t -2.03 to
  -2.64), are nearly orthogonal to the true dose: rho_k = corr(D(i, d), D(i, d - k)) on the
  kept rows is -0.08 to -0.18 there. Over the 40 shifts, t_k on rho_k x t_0: slope +0.23,
  corr +0.12. rho_k falls from +0.46 (k 13) through 0 (k 24) to -0.28 (k 52); t_k instead runs
  -0.57 (k 13) to -2.64 (k 31) to +1.85 (k 51), a wave of its own.
- So the earlier-dose calendars seven to eight years back fit this outcome about as well as
  the true dose, without sharing its values. A reading (not tested): the relative-return panel
  has a few slow country episodes (2008-2010 busts above all), and any slow dose with a large
  value in the right markets about 7-8 years before them fits; the true dose is one such
  alignment, the k ~ 30 calendars another. This is the same shared-episode picture as
  hh-credit-1's own cells (without 2008-2010: t -1.61).
- Remedies on the real gate: status quo PASS; A FAIL (-1.80); B = status quo (no cycle); C:
  40 per-market circular shifts (seed 5355) give median +0.97, SD 0.98, 5/95% -0.65 / +2.48,
  extremes -1.44 / +2.81, rank 1 of 41: PASS. The rotations break the quarter-by-quarter
  demeaning and each market's trend, which these real doses have; the simulation's stationary
  doses do not, which is why C is centred there and not here.

## Post hoc: W54 `corp-credit` as an out-of-sample check (after the card and the simulation)

The run lead asked, after this card was frozen and the simulation had run, to check W54
(corp-credit-1, PR #258: BIS corporate credit / GDP, W53's design; t -1.20, ranks 21 and 7 of
41, fails). Its shifted null leaned harder toward the predicted sign (median -1.21, SD 1.34:
-0.90 family SDs; k 24-37 all past -2). **Post hoc, not carded.** `gatenull5.py w54` rebuilds
W54's dose from its cached P8 vintage files with `hhcredit1`'s functions (no corp-credit-1 file
read or edited; #258 merged later) and reproduces it exactly (t -1.20, median -1.21,
SD 1.34, ranks 21 / 7). Results `results/gate-null-5-w54.md`.

- **Same structure as W53.** No AR(2) cycle (a1 +1.090, a2 -0.156: real roots; acf1 +0.94,
  acf4 +0.72). The leaning shifts are again nearly orthogonal to the true dose: k 25-37 give t
  -2.1 to -3.5 with rho_k +0.02 to -0.18 (slope of t_k on rho_k x t_0 +1.33, corr +0.25, a
  weak link because t_0 is small).
- **The simulation's prediction holds.** A null cell with an AR(2) fitted to W54's dose, on
  W54's rows (2,000 simulations): |median| >= 1 family SD in 27.5%, a lean toward b < 0 at
  least as large as W54's in 17.0%; "both" false passes 3.6 / 3.4%; P(pass | lean) 2.2%
  against 3.8%; corr(t0, median) -0.11. So W54's lean is ordinary, and its true t fails as the
  simulation says a lean predicts nothing about the pass.
- Remedies: W54 fails under all (A: t - median = +0.01; B falls back; C rank 4 of 41, its
  family again off-centre the other way, median +0.71).
- **What the two gates share** (a reading, not a test): both credit doses' shifted calendars
  6-9 years back fit the same outcome with t -2 to -3.5 while being nearly uncorrelated with
  the true doses. The two doses co-move in the big booms (corp-credit-1: with both in one
  regression the household slope is unchanged), so the two leans are not two independent
  draws. The common source is the outcome panel: a few slow relative busts (2008-2010 above
  all) that sit 6-9 years after credit booms in the same markets. Whether credit growth 6-9
  years earlier predicts relative returns is a post hoc pattern found in placebo families; it
  would need its own card and a replication on other years before it means anything.

## Part 2: simulation against the real outcome

Outcome fixed at W53's real panel (3,114 rows, 21 markets, 100 x 12-month relative USD return,
c12, c36, market dummies, DK by quarter, 6 lags). Doses: x(i, d) = sqrt(c) lambda_i f(d) +
sqrt(1 - c) u_i(d), unit-SD AR(2) with modulus 0.97 and peak period P (or the AR(2) fitted to
the real D), on each market's real dose quarters, demeaned by quarter. Per simulation: true t,
40 shifts k = 13..52, 40 phase surrogates per market, the remedy families. 2,000 null
simulations per cell (SE of a 5% rate about 0.5 points; of the two-sign mean about 0.35).

| Cell | acf1 / acf4 | SD shifted / surr | median 5/95% | abs(median) >= 1 SD | lean >= W53's toward b<0 | corr(t0, median) | "both", b<0 / b>0 (mean) |
|---|---|---|---|---:|---:|---:|---|
| P 32 q, c 0 | +0.97 / +0.70 | 1.09 / 1.20 | -0.77 / +0.74 | 3.5% | 4.7% | -0.33 | 2.5 / 3.3 (2.9) |
| P 32 q, c 0.5 | +0.97 / +0.70 | 1.08 / 1.20 | -0.75 / +0.78 | 5.5% | 6.7% | -0.37 | 3.6 / 3.0 (3.3) |
| P 48 q, c 0 | +0.98 / +0.84 | 0.93 / 1.20 | -1.04 / +1.02 | 18.2% | 15.0% | -0.30 | 3.2 / 2.5 (2.9) |
| P 48 q, c 0.5 | +0.98 / +0.84 | 0.96 / 1.20 | -1.03 / +1.06 | 19.1% | 14.9% | -0.31 | 3.1 / 2.9 (3.0) |
| P 60 q, c 0 | +0.99 / +0.88 | 0.94 / 1.24 | -1.41 / +1.39 | 31.0% | 21.9% | -0.39 | 3.2 / 3.0 (3.1) |
| P 60 q, c 0.5 | +0.99 / +0.88 | 0.93 / 1.24 | -1.44 / +1.40 | 32.1% | 22.4% | -0.35 | 3.5 / 3.7 (3.6) |
| calibrated, c 0.5 | +0.97 / +0.82 | 0.83 / 1.24 | -1.44 / +1.55 | 41.0% | 27.1% | -0.04 | 4.3 / 2.6 (3.5) |

- The calibrated cell is the closest to W53's dose (acf +0.97 / +0.82 against +0.98 / +0.86)
  and gives the most off-centre shifted medians: a smooth, persistent dose moved 3-13 years
  against an outcome with a few slow episodes gives a family of 40 placebos that share one or
  two alignments, so their median wanders (5/95% -1.44 / +1.55). The true t's own SD is 1.27,
  wider than the shifted family's 0.83: the shifted family is narrow *and* off-centre, the
  surrogate family wide and centred (SD 1.24).
- Rank-only rates are 13-22%, as #207 found for persistent doses; the t condition and the
  surrogate rank bring them to 3-4%.
- Shown, after the card (post hoc check of the one large sign gap): the calibrated cell again
  with 4,000 fresh draws (`run_cell`, cid 17): "both" 3.52 / 3.15, shifted-only 4.85 / 4.03,
  A 3.52 / 2.93, C 3.70 / 3.48; |median| >= 1 SD 39.1%, W53-like lean 25.8%, P(pass | lean)
  1.7% against 3.9%. The first gap was noise.

### The echo check

| Cell | lean rate (either sign) | P(pass given lean) | P(pass given no lean) | lean share among null passes | among true passes, R^2 1% / 3% |
|---|---:|---:|---:|---:|---|
| P 32 q, c 0 | 5.2% | 0.0% | 3.0% | 0% (of 115) | 0% / 0% |
| P 32 q, c 0.5 | 6.3% | 0.4% | 3.5% | 1% (133) | 0% / 0% |
| P 48 q, c 0 | 14.7% | 0.9% | 3.3% | 4% (116) | 2% / 0% |
| P 48 q, c 0.5 | 15.0% | 0.3% | 3.5% | 2% (121) | 2% / 1% |
| P 60 q, c 0 | 22.2% | 0.7% | 3.8% | 5% (125) | 3% / 0% |
| P 60 q, c 0.5 | 22.5% | 0.8% | 4.4% | 5% (143) | 2% / 1% |
| calibrated, c 0.5 | 26.5% | 2.9% | 3.7% | 22% (139) | 24% / 26% |

For cyclic doses a lean toward the predicted sign almost rules out a pass (null and effect
alike). A reading, not measured shift by shift: the median of k = 13..52 is dominated by
half-period (anti-phase) shifts, so a median on the predicted side tends to come with a true
t on the other side. For the smooth calibrated
dose the lean is independent of the pass. In neither case does a lean separate false passes
from true ones.

## Part 3: remedies (proposed only if needed; none needed)

False passes (two-sign mean, %): status quo 2.9-3.6; A 3.0-4.0; B 2.9-3.6; C 2.7-3.6 (full
table, per sign, in `results/gate-null-5-sim.md`). Power, planted b < 0 (1,000 simulations,
SE about 1.5 points):

| Cell | R^2 | status quo "both" | A centre | B in-phase | C circular | surrogates only |
|---|---:|---:|---:|---:|---:|---:|
| P 32 q, c 0 | 1% / 3% | 70.0 / 98.2 | 69.9 / 98.1 | 69.8 / 98.1 | 72.7 / 99.4 | 74.7 / 99.4 |
| P 32 q, c 0.5 | 1% / 3% | 70.2 / 97.7 | 69.9 / 97.7 | 70.4 / 97.5 | 75.1 / 98.9 | 77.8 / 99.3 |
| P 48 q, c 0 | 1% / 3% | 71.5 / 98.2 | 70.9 / 98.2 | 71.4 / 97.9 | 73.3 / 99.2 | 75.2 / 99.2 |
| P 48 q, c 0.5 | 1% / 3% | 72.1 / 97.6 | 71.7 / 97.6 | 71.8 / 97.5 | 74.2 / 99.0 | 75.2 / 99.0 |
| P 60 q, c 0 | 1% / 3% | 71.1 / 98.5 | 70.7 / 98.4 | 70.9 / 98.5 | 71.3 / 98.7 | 73.6 / 99.1 |
| P 60 q, c 0.5 | 1% / 3% | 71.3 / 97.9 | 71.4 / 97.8 | 71.0 / 97.7 | 73.0 / 98.3 | 74.3 / 98.4 |
| calibrated, c 0.5 | 1% / 3% | 59.1 / 91.3 | 54.4 / 88.4 | 59.1 / 91.3 | 63.3 / 94.6 | 64.9 / 94.9 |

- By the card's rule a remedy is proposed only if size is material or the lean informative;
  neither holds, so **none is proposed**. Had the rule been applied anyway, every remedy would
  meet its size line (<= 5.5%) and its power line (<= 5 points lost at R^2 3%; A loses 2.9 in
  the calibrated cell).
- **A (centring)** buys nothing here and costs power where the dose is most like W53's (-4.7
  points at R^2 1%). It is the only remedy that would have failed W53.
- **B (in-phase shifts)** behaves like the status quo where it applies (100% of simulations at
  P 32-48, 34-40% at P 60, 0% for the calibrated dose and for W53's own dose). For slow credit
  doses demeaned across countries, a dominant period is mostly not there to use.
- **C (per-market circular shifts)** keeps size and gains 0-5 points at R^2 1%: it drops no
  rows and its placebos are about as wide as the surrogates. But on the real W53 dose its
  family was centred at +0.97: rotations mix each market's trend and break the demeaning by
  quarter, so C has its own bias on real, trending doses. The surrogate family already covers
  what C adds.
- R^2 3% is near the power ceiling (91-99%); R^2 1% shows the differences. W53's own slope
  corresponds to about R^2 1.3% (b -1.67% per SD of D against the outcome's SD of 14.4% on
  the gate rows): the R^2 1% cells are the relevant ones.

## What this changes in the record

Nothing in any verdict. It changes how to read an off-centre shifted median in a panel gate
with a slow dose: **ordinary (a quarter to two fifths of nulls for doses like W53's), not a
bias of the gate's size, and not a marker of a false pass.** The status-quo "both" rule held
its size (2.9-3.6%) on every simulated slow panel dose. W53's lean, on our reading (not tested), came from earlier calendars
that share its alignment with a few slow episodes in the outcome without sharing its values,
which is the same lesson as hh-credit-1's cells (2008-2010 carries much of t) and the reason
its replication was the right judge. gate-null-4's one-sided bias needs a deterministic
alignment of the dose with an outcome break; random slow doses, cyclic or not, do not create
one.

## Guess against result

The card guessed: echo (wrong: cyclic shifted medians are *negatively* correlated with the true
t, and W53's lean came from shifts orthogonal to its dose), off-centre ordinary at P 32-48
(partly: 3.5-5.5% at P 32, 18-19% at P 48, 31-41% for slower doses), size 3-5% (right:
2.9-3.6%), lean uninformative (right), A conservative at 1-3% with 10+ points lost (wrong:
3.0-4.0%, 0-5 points), B conservative with little power (wrong: equal to the status quo), C
like the surrogates (right, in the simulation), W53 fails under A (right, -1.80), W33/W39
cannot change (right).

## Limits

- One outcome path (the real one): a different country panel could hold other slow episodes.
- Gaussian stationary doses; real credit doses trend and are skewed (C's real-data offset shows
  this matters for rotations). The calibrated cell uses W53's AR(2), not its trends.
- Phase surrogates in the simulation (W53 used IAAFT; same for Gaussian doses up to the
  amplitude step).
- The common component uses random loadings lambda_i ~ N(0, 1); a common cycle with
  market-specific lags (credit booms that travel) was not simulated.
- Power is planted on the true dose at d only; a mechanism with long lags (a dose 7-8 years
  earlier) would also move the shifted placebos and was not simulated.
- W33 and W39 read from their records; not recomputed.

## Rows in `tries.md`

Four `note` rows (Parts 1-3 and the post hoc W54 check), none counted as a try of a strategy or
a gate.
