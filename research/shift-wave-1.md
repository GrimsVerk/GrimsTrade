# shift-wave-1: the wave in k is what a slow dose looks like on a 12-month outcome, and the own-norm step makes it only partly; the shifted rank alone is 2.0-3.6 times its nominal size on own-normed slow doses (W80's spectrum: 10.6-11.4%), smaller than for the same series as a level; "both" keeps its size (1.5-3.8%)

Methods lane `shift-wave-1`, 2026-12-07 (UTC, about 06:55-07:40; DEEPER, simulation, descriptive;
cloud container). Branch `shift-wave-1` (from `main` 3bbcc80). From wide-49's follow-up "DEEPER
(method): the wave in k of the shifted family". Research only: no strategy, no gate, **no verdict
or count change, nothing adopted**. No download: the cloud cache as wide-49 left it (French
factors, P8 vintage `G.17 IP.B50001.S` and `G.19 DTCTLR.M` vintages, fetched 2026-12-07).

- Card [`cards/shift-wave-1.md`](cards/shift-wave-1.md), pushed before any number (8c62874,
  07:00 UTC).
- Code `research/lib/shiftwave1.py` and offline tests `tests/test_shiftwave1.py` (8), pushed
  before the run (958ebe5; the split of the run over three worker processes 664cb94, seeds
  unchanged).
- One run, 07:06-07:27 UTC: tables [`results/shift-wave-1.md`](results/shift-wave-1.md), every
  number in `results/shift-wave-1.json`. Post hoc lines from the same stored draws (not on the
  card): [`results/shift-wave-1-posthoc.md`](results/shift-wave-1-posthoc.md).

## Question

W80's 40 earlier-dose ("shifted") placebo t's moved in a slow wave across the shift k (+2.3 to
+3.3 at k 39..55, -0.5 to -1.0 at k 65..75), as W46's, W76's and W77's did. W80's dose is a
series minus its own past 60-month mean (the "own-norm" step). Does that step make the wave? Is
the wave a sign that the true calendar's rank among the 41 is mis-sized, and by how much?

## What was already known, and what is new

Known (not redone): gate-null-2 (#207) measured the shifted rank's size for Gaussian AR(1)
**level** doses on a **next-month** outcome (5.4-7.5% at phi 0.8, 13-19% at 0.98-0.99, nominal
4.9%), found that t >= 2 hides most of it and that phase / IAAFT surrogates are near nominal;
the rule "both" for dose acf >= 0.8 came from it. gate-null-4, -5 and -6 covered a level break
at the outcome's regime break, slow cyclic panel doses and spiky weekly doses.
common-dose-size-1 (#317) found the shifted rank alone at 17-25% on W73's panel design and
guessed "the calendars are a smooth wave in k". The gates' records (W46, W51, W76, W77, W80)
described the wave and read it as "a slow dose against a 12-month overlapping outcome".

New here: the own-norm step as a paired contrast on the same raw series; a wave statistic with
its null distribution and a real gate's place in it; the shifted rank's size on a real
single-series design with a 12-month overlapping outcome, four controls and NW 12; the part of
the overlap (the same rows with a 1-month outcome); shift sets inside, beyond and far beyond
the 60-month window.

## Method (the card's, as run)

- **Designs** (real outcome, controls and rows; only the dose is replaced): **D80** = W80's
  1,011 rows 1940-07 .. 2024-09 (Mkt-RF over m+2 .. m+13, c12, c1, rv, cycle, NW 12); **D80h1** =
  the same rows and controls with the 1-month outcome (NW 3; a constructed contrast, not a
  gate); **D51** = W51's 406 rows 1991-01 .. 2024-10 (12-month outcome, c12, c1, rv, NW 12).
  Both real designs in the cloud cache gated an own-normed dose, so "a design without the
  own-norm step" is the level arm below.
- **Null doses**, no link to the outcome by construction. A raw series r, two arms from the
  same draw: **N** = r(m) minus the mean of r(m-60) .. r(m-1); **L** = r(m). Raw generators:
  white noise (WN), Gaussian AR(1) with phi 0.90 / 0.96 / 0.99, a random walk (RW), and IAAFT
  surrogates of W80's real as-known ln V (IV). One direct cell **SD**: IAAFT surrogates of
  W80's real dose. 27 cell-arms (13 on D80, 8 on D80h1, 6 on D51).
- **Per draw**: the true-calendar NW t, the 40 shifted t (k 25..103), ranks from both sides,
  the half-families (k 25..63 and k 65..103, rank 1 of 21) and, for synthetic raw series, 40
  shifts k 125..203 (FAR40). Wave statistics of the 40 shifted t: A (their SD), R1 (lag-1
  autocorrelation along k), LF (share of the sum of squares in the two lowest Fourier
  harmonics, periods 80 and 40 months of k) and the primary **WA = A x sqrt(LF)**, the size of
  the slow movement in t units. Nested IAAFT rank (40 surrogates of the draw's own dose) on the
  first 1,000 draws of every N arm and of SD.
- **Draws**: 4,000 per cell-arm (MC SE 0.3 points at 4.9%, 0.4 at 7.3%, 0.6-0.7 at 15-25%);
  nested IAAFT 1,000 (0.6-0.8). Seeds `default_rng([8007, design, generator])`.
- **Code check before any draw**: on the real doses the batched fitter equals `wide28.fit` at
  the true calendar and all 40 shifts to 5e-13 (D80, D80h1, D51); W80's gate t -1.20 and its 40
  published shifted t and W51's t -0.416 reproduce; `own_norm` rebuilds W80's dose from ln V.
- **Compute**: 20.5 minutes of wall time on three worker processes (53 CPU-minutes over the 14
  cells). The card's 40-minute limit was read as wall time; **no cell was cut**.

## Result

W80's design, 12-month outcome (rates in %, MC SE 0.4-0.7 unless shown; nominal 4.9):

| Raw series | dose acf1, N / L | rank <= 2 of 41, N | same, L | N minus L (paired SE) | t >= 2 and shifted, N | "both" with t >= 2, N (1,000 draws) | IAAFT rank alone, N | median WA, N / L | WA ratio |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|
| White noise | 0.00 / 0.00 | 6.7 | 7.2 | -0.6 (0.4) | 2.0 | 1.5 | 4.2 | 0.74 / 0.69 | 1.07 |
| AR(1) 0.90 | 0.89 / 0.90 | 9.8 | 10.7 | -0.8 (0.5) | 3.5 | 2.5 | 4.1 | 0.98 / 0.88 | 1.12 |
| AR(1) 0.96 | 0.95 / 0.96 | 13.9 | 16.0 | -2.0 (0.6) | 4.6 | 3.4 | 5.1 | 0.91 / 0.75 | 1.21 |
| AR(1) 0.99 | 0.97 / 0.99 | 16.8 | 22.4 | -5.6 (0.7) | 4.3 | 3.1 | 5.0 | 0.80 / 0.52 | 1.52 |
| Random walk | 0.97 / 0.995 | 17.4 | 26.2 | -8.8 (0.8) | 4.6 | 3.1 | 4.7 | 0.75 / 0.31 | 2.42 |
| **Surrogates of ln V (IV)** | 0.96 / 0.98 | **11.4** | 13.9 | -2.5 (0.6) | 3.9 | 3.5 | 5.5 | 0.94 / 0.56 | 1.69 |
| **Surrogates of the real dose (SD)** | 0.96 | **10.6** | - | - | 3.9 | 3.2 | 5.5 | 0.97 | - |

The other designs (rank <= 2 of 41, N / L; then the N arms' gate-level rates):

| Design | White noise | AR 0.96 | AR 0.99 | Random walk | t >= 2 alone, N | t >= 2 and shifted, N | "both" with t >= 2, N |
|---|---:|---:|---:|---:|---:|---:|---:|
| D80h1 (1-month outcome) | 4.4 / 4.4 | 11.3 / 12.9 | 14.3 / 18.0 | 14.2 / 20.1 | 2.0-3.1 | 1.8-2.7 | 1.9-2.9 |
| D51 (406 rows, 12-month) | - | 13.3 / 15.1 | 17.7 / 21.9 | 17.8 / 22.6 | 7.5-7.7 | **5.9-6.4** | 3.3-3.8 |

The mirror side (rank from the bottom) agrees within MC noise (largest gap 2.4 points, D51 AR
0.96 level arm, 2.7 SE of the difference, the largest of 27 cell-arms; for the Gaussian
generators the two sides are equal in expectation by symmetry). Other shift sets, N arms on D80 and D51: near half
(k 25..63, rank 1 of 21, nominal 4.8) 12.3-28.2%; far half (k 65..103) 9.2-27.8%; FAR40
(k 125..203, rank <= 2 of 41) 7.3-23.0%. On these two designs none is closer to nominal than
the standard family in a persistent cell (a tie at phi 0.90: 9.8% both); on the 1-month
contrast FAR40 is 10.0% against 11.3% at phi 0.96, still twice nominal.

Wave statistics, 5 / 50 / 95% over draws (W80's real family: WA 1.31, A 1.32, LF 0.98, R1 0.92,
median +0.74, max +3.30):

| Cell / arm | WA | A | LF | R1 | W80's WA at percentile |
|---|---|---|---|---|---:|
| D80h1 white noise, N | 0.14 / 0.30 / 0.51 | 0.82 / 1.01 / 1.21 | 0.02 / 0.09 / 0.24 | -0.31 / -0.04 / 0.22 | - |
| D80 white noise, N | 0.35 / 0.74 / 1.23 | 0.65 / 0.97 / 1.39 | 0.23 / 0.61 / 0.86 | 0.59 / 0.79 / 0.90 | 96.9 |
| D80 AR 0.96, L | 0.33 / 0.75 / 1.38 | 0.41 / 0.81 / 1.45 | 0.53 / 0.87 / 0.97 | 0.85 / 0.93 / 0.97 | 92.9 |
| D80 AR 0.99, N | 0.32 / 0.80 / 1.54 | 0.40 / 0.85 / 1.59 | 0.58 / 0.90 / 0.98 | 0.86 / 0.94 / 0.97 | 87.6 |
| D80 random walk, L | 0.10 / 0.31 / 0.77 | 0.12 / 0.34 / 0.83 | 0.54 / 0.86 / 0.97 | 0.85 / 0.93 / 0.97 | 99.8 |
| **D80 IV, N** | 0.44 / 0.94 / 1.55 | 0.55 / 1.01 / 1.61 | 0.53 / 0.88 / 0.97 | 0.85 / 0.93 / 0.97 | **84.9** |
| D80 IV, L | 0.26 / 0.56 / 0.95 | 0.33 / 0.61 / 1.00 | 0.50 / 0.86 / 0.97 | 0.85 / 0.93 / 0.97 | 99.8 |
| **D80 SD** | 0.45 / 0.97 / 1.63 | 0.56 / 1.05 / 1.69 | 0.55 / 0.88 / 0.97 | 0.85 / 0.93 / 0.97 | **81.5** |

## Reading (by the card's rules)

1. **Does the own-norm step make the wave? Partly.** For a near-unit-root raw series it does:
   the slow wave is 1.5 to 2.4 times as large as with the same series as a level (median WA
   0.80 against 0.52 at phi 0.99, 0.94 against 0.56 for surrogates of ln V, 0.75 against 0.31
   for a random walk; larger in 84-96% of paired draws), because the level dose's 40 shifted
   copies are near-copies of one another (mean correlation among the shifted t +0.77 to +0.89):
   an offset, not a wave. But the step is not needed for a wave. Level doses with a memory of
   about one to two years (phi 0.90, 0.96) wave as much (median WA 0.88 and 0.75, against the
   N arms' 0.75-0.94), and a **white-noise** dose already gives 0.69-0.74 on the 12-month
   outcome (R1 0.79, LF 0.6) against 0.30 on the 1-month outcome (R1 -0.04, LF 0.09). The wave
   belongs to a dose whose memory is shorter than the span of the shifts; the own-norm step is
   one way to get such a dose from a trending series. The overlap adds smoothness (R1 0.94
   against 0.82-0.85 on the 1-month outcome) and about a fifth to WA for persistent doses, and
   for a memoryless dose it makes the whole wave.
2. **Is W80's wave ordinary? In size yes; by the card's rule not on all four statistics.** Its
   WA (1.31) is at the 85th / 82nd percentile of the IV-N arm / the SD cell, A at the 82nd /
   78th, R1 at the 36th / 37th: inside the central 90%. **LF (0.98) is at the 96.5th / 96.7th**,
   just outside: the family is an unusually clean slow wave. Its maximum (+3.30) is at the 95th
   percentile and its median (+0.74) at the 90th / 94th. Four statistics were read, so one
   narrowly outside a 90% band is weak evidence of anything.
   Shown beside (descriptive; W80 stays dead on its sign): the same peak is in the data without
   the step and without the overlap. W80's **level** dose (ln V, true t +1.42) has all 40
   shifted t positive (+0.68 to +3.68, peak at k 41..45; max at the 98th percentile of the IV-L
   arm), and the real dose against the 1-month outcome peaks at k 49 (+2.66, 90th-93rd
   percentile of the own-norm arms; post hoc). So the k 39..55 bump is a feature of this
   variability history against this market history, a placebo family's maximum at about its
   95th percentile; the own-norm step only centres the family around it. W51's real family is
   ordinary everywhere (WA at the 34th-49th percentile of the D51 N arms).
3. **Is the shifted rank mis-sized? Yes, clearly, in every persistent cell, and the wave is not
   the reason.** Rank <= 2 of 41 with no effect: 9.8-17.4% for own-normed persistent doses on
   W80's design (2.0 to 3.6 times nominal; every rate minus 2 MC SE is above the 7.3% line),
   **10.6-11.4% (2.2-2.3 times) for doses with W80's own spectrum**, 13.3-17.8% on W51's rows.
   The step **improves** the size against the level arm: by 2.0, 5.6 and 8.8 points at phi
   0.96, 0.99 and the random walk and by 2.5 for surrogates of ln V (all beyond 2 paired SE);
   at white noise and phi 0.90 the difference is within noise. The overlap alone costs size: a
   white-noise dose is at 6.7-7.5% on the 12-month outcome (mean of the two sides 7.1-7.2%, at
   the line) and at 4.4% on the 1-month outcome. The D80h1 level cells (12.9% at phi 0.96,
   18.0% at 0.99) agree with gate-null-2's 10-19% at phi 0.95-0.99 on its synthetic next-month
   design.
   Within a cell (post hoc: the split of the draws by WA is not on the card) a **large wave
   goes with a better-sized rank**: the rate is about twice as high in the half of the draws
   with the smaller WA (IV-N 16.2% against 6.5%; SD 15.2% against
   6.0%; AR 0.99 N 22.6% against 11.0%). A tight family (near-copies) is the bad case; a family
   that swings covers more of the null's range. Rank 1 alone is almost as frequent as rank <= 2
   (IV-N 10.5% against 11.4%): the 40 calendars act like about 9 independent placebos for
   W80's spectrum, 5 for own-normed phi 0.99, 3 for a random-walk level, 20 for white noise on
   the 12-month outcome and 48 on the 1-month outcome (rough, post hoc: 1 / P(rank 1) - 1).
4. **At the gate's level the rule holds on W80's design and "both" holds everywhere.** With
   t >= 2 the shifted rank passes 2.0-4.6% of null doses on D80 (N arms; the t alone 2.4-6.2%)
   and 1.8-2.7% on the 1-month outcome, but **5.9-6.4% on W51's 406 rows** (mirror side
   6.3-7.7%; above 4.9% by more than 2 MC SE; the NW t alone passes 7.5-7.7% there, abs t >= 2
   in 15-17%, and the shifted rank removes little).
   With the nested IAAFT rank as well ("both", which the rule already requires for every N
   arm but white noise: acf 0.89-0.97): **1.5-3.5% on D80, 3.3-3.8% on D51** (MC SE 0.4-0.6),
   mirror side 1.7-4.4%. The IAAFT rank alone is at 4.1-5.5% (mirror 3.8-6.2%), nominal within noise.
   Beside (post hoc): the NW 12 t itself is wide on W80's design for a dose with W80's
   spectrum, SD 1.19 and abs t >= 2 in 8.7-9.1% of null draws. W80's own 40 IAAFT surrogates
   (rebuilt exactly: SD 0.94, one of 40 past abs 2, rank 39 of 41) were a narrow sample of that
   null: only 4% of blocks of 40 surrogates are that narrow. A family of 40 measures its own
   width poorly (5 / 95% of the block SD: 0.95 / 1.38); the rank is what it is for.
5. **No other choice of shifts is sized.** Stopping short of the window (near half) is worse
   than the full family (12-28% at rank 1 of 21), the far half no better (9-28%), and shifts
   beyond two windows (FAR40) are 7.3-23.0% for own-normed doses and 8.8-36.5% for level doses
   (D80 and D51).
   Nothing is proposed about the shift set. Post hoc: six shifts 14 months apart (k 25, 39,
   .., 95; rank 1 of 7, nominal 14.3%) are sized for white noise, phi 0.90 and W80's spectrum
   (12.7-14.7%) but not for phi 0.96 and up (16.8-19.7%), and a family of seven cannot give a
   4.9% step.

**Verdict (2026-12-07).** The own-norm detrending produces the wave **partly**: it turns the
offset family of a trending series into a wave family, but any dose with a memory of a year
or two shows the same wave on a 12-month overlapping outcome, a white-noise dose a smaller one.
The shifted rank **is mis-sized** on persistent doses, by a factor of 2.0-3.6 (10.6-11.4% against 4.9%
for W80's own spectrum), and would be worse without the step. A visible wave is not the
warning sign: tight families are. The rule as it stands ("both" for acf >= 0.8) passes 1.5-3.8%
of null doses in every own-norm cell here, so **no gate verdict and no rule is touched**; W80
stays dead on its sign.

Guess against result. Rule 1 "partly" with ratios 1.5-2.5 at phi 0.99 and the random walk
(**right**: 1.52, 2.42), smaller for IV (**wrong**: 1.69, between them), the phi 0.96 level
waving almost as much (**right**), a smaller and rougher wave on the 1-month outcome
(**right**). Rule 2 WA inside the central 90% and above the median (**right**; LF just outside
was not guessed). Rule 3 N arms 8-12% (**too low**: 9.8-17.4%), level phi 0.99 and random walk
14-20% (**too low**: 22.4, 26.2), the step improves the size (**right**), white noise 5-6%
(**too low**: 6.7-7.5%). Rule 4 t >= 2 with the shifted rank 2-4% (**right** on D80 within 0.6
points, **wrong** on D51: 5.9-6.4%), "both" under 3% (**roughly**: 1.5-3.8%), IAAFT alone 4-6.5%
(**right**). Rule 5 nothing proposal-worthy (**right**), FAR40 8-10% (**wrong**: up to 23%).

## Proposed (for the lead and the owner; nothing adopted)

- **No rule change.** "Both" keeps its size on own-normed slow doses on both real designs.
- **Reading convention for records**: a wave in k of the shifted family is the expected look of
  a slow dose on a 12-month outcome and need not be flagged as an anomaly; the family's SD and
  "share past abs 2" are not those of 40 independent draws (about 9 for W80's spectrum). The
  shifted rank is never a p-value of rank / 41 on an overlapping outcome, at any dose
  persistence (extends #207's warning: 6.7-7.5% even for a white-noise dose).
- **Do not change the shift set** to fix the wave: no subset or displacement tried here is
  sized.
- **Candidate for the open decisions, evidence partial**: the 0.8 line for "both" was set on
  next-month outcomes. On a 12-month overlapping outcome the shifted rank alone is already at
  the 7.3% line for a white-noise dose and at 9.8-10.7% at phi 0.90, and on a short design
  (406 rows) "t >= 2 and shifted" reached 5.9-6.4% for doses that get "both" anyway. Whether a
  dose **below** 0.8 on a short 12-month design passes "t >= 2 and shifted" too often was not
  measured (first follow-up).

## Limits

- Gaussian AR(1), random-walk and IAAFT-of-one-real-series doses; no spiky or stepped dose
  (gate-null-4 and -6 cover those on other designs). The nested family was IAAFT in every
  cell; a real gate picks phase or IAAFT by the end gap, and phase was not run.
- Three designs on one market: D51's outcome is a sub-period of D80's with other controls, not
  an independent history. No panel (DK) design: the own-normed panel gates' inputs (W39, W55,
  W56) are not in the cloud cache.
- Surrogates of the real ln V or dose can align with the real series by chance; that leak was
  not measured here (common-dose-size-1 found it immaterial on its design).
- WA is one definition of "wave" (two harmonics); A, LF and R1 are shown beside it. Reading
  rule 2 asks four statistics to sit inside a 90% band each, which a null family fails fairly
  often; W80 fails it on LF by 1.5 points of percentile.
- "Independent placebos", the thinned family and the rebuilt W80 surrogate family are post
  hoc; the first is rough.
- The 40-minute compute limit was read as wall time (20.5 minutes on three workers; 53
  CPU-minutes).

## Do not redo

Planted-null size of the shifted rank (k 25..103, half-families, k 125..203) and the wave
statistics A / R1 / LF / WA on W80's rows (12-month and 1-month outcome) and W51's rows, for
own-normed and level doses from white noise, AR(1) 0.90-0.99, a random walk and IAAFT
surrogates of W80's ln V and dose, with the nested IAAFT rank.

## Follow-ups (not run)

- **DEEPER**: the 0.8 line on overlapping outcomes: doses with acf 0 to 0.8 (white noise, AR
  0.5, 0.7, 0.8; own-normed and level) on short 12-month designs (200-400 rows, W51's and
  shorter), reading "t >= 2 and shifted" against "both"; card first. It decides whether the
  surrogate family should gate at any persistence when the outcome overlaps.
- **DEEPER**: a dependence-corrected shifted p-value (the rank scaled by the family's
  effective number of placebos, estimated from its own R1 or from the dose's rho_k), sized on
  the stored draws of this lane first; only worth it if a gate ever needs the shifted family
  alone.
- **WIDER** (needs the desktop cache): the same paired study on a panel DK design with an
  own-normed dose (W39 `lev` minus its 10-year mean, W55 / W56 house-price gaps), where
  common-dose-size-1 saw 17-25%.
- Noted, not a follow-up: W80's k 39..55 bump (also in the level dose and on the 1-month
  outcome, at about the 95th percentile of a null family's maximum) is a placebo family's
  maximum seen after the fact. Wide-49's "do not redo W80" stands.
