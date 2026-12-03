# dk-smallt-1: fixed-b critical values and a wild bootstrap by period remove the short DK panel's own oversizing for an iid dose on an iid outcome (W38 8.4% -> 5.8% / 5.2%; with AR(1) or real outcomes FB and WB stay at the edge, 6.4-7.0%), T - 1 degrees of freedom do not; no correction fixes a slow common-timing dose meeting a persistent or real outcome, so the S-null kill condition is still needed for W38, W39 and W53; no correction meets the card's proposal condition

Lane `dk-smallt-1` (2026-12-03, UTC; DEEPER methods lane, **descriptive only**; follow-up 2 of
w38-anatomy-2, PR #308). No strategy, no backtest, no gate, no re-scoring, no verdict change,
no count change. **No correction met the card's condition for a proposal**; the suggestion in
line 6 is the lane's own, outside the card's rule, and is **not adopted**. Card:
[`cards/dk-smallt-1.md`](cards/dk-smallt-1.md) (pushed before any number, f6e4307). Code:
`research/lib/dksmallt1.py` (pushed before the first run, 38cb83b; imports `paneldksize1`,
`panelsnull2`, `gatenull5`, `paneltdrop1`, `hhcredit1`, `grimstrade.forward`, copies nothing),
offline tests `tests/test_dksmallt1.py` (8; among them: the vectorised wild bootstrap equals
`gatenull5.dk_t` on each bootstrap outcome to 1e-9). Results:
[`results/dk-smallt-1-real.md`](results/dk-smallt-1-real.md) (reproduction and critical values,
before any cell), [`results/dk-smallt-1.md`](results/dk-smallt-1.md) (the card's cells),
[`results/dk-smallt-1-posthoc.md`](results/dk-smallt-1-posthoc.md) (post hoc, not carded). No
download (0 bytes); cached JST R6 and BIS inputs through the gates' loaders; per-draw arrays 1.6
MB in the local cache. Run time about 2 / 9 / 14 minutes (W38 / W39 / W53), mostly the nested S
cells.

**Reproduction.** All three designs reproduce before any cell: rebuilt t = the gate's own fit
(W38 -1.875289, W39 +0.173413, W53 -2.712229) within 1e-6, the records to 4 decimals, rows
exact; the first 1,000 S draws regenerated from panel-snull-2's and panel-dk-size-1's seeds give
their stored t's to 3e-14. No S draw reaches |corr| 0.95 with the real dose (largest 0.57 /
0.68 / 0.82), so none was dropped by the card's rule.

**Partial alignment in W53's real-outcome cells (post hoc, found in review, not carded).** W53's
slow dose lets S draws partly align with the real dose: in S-O0 the t correlates -0.70 with the
draw's correlation to the real dose, and 355 of 2,000 draws have |corr| >= 0.5 (W38 4, W39 22).
On the 1,045 W53 draws with |corr| < 0.3: t2 22.6, FB 20.6, WB 20.3% (all 2,000: 32.8 / 30.9 /
29.8); nested SK 5.2% on the 271 such draws of the first 500 (all: 7.8%). W38 and W39 move by at
most 0.5 points (W38 |corr| < 0.3: 18.3 / 12.9 / 11.5; W39 5.2 / 4.7 / 3.8). So part of W53's
real-outcome excess is the real dose-outcome link leaking in through correlated null doses; the
rest (about 20%) is still far over the line under every correction.

**Critical |t| (two-sided 5%).** t2 2 (what the gates use); FB, fixed-b from `forward._ref`
(b = (L + 1) / T): W38 2.243 (T 30, b 0.100), W39 2.050 (T 88), W53 2.059 (T 187, L 6); the
fixed-b asymptotic by simulation (FBs) is within 0.013 of FB in all three; T1 = t_{T-1}: 2.045 /
1.988 / 1.973; Tk = t_{T-k}: 2.060 / 1.989 / 1.973. **FB's accuracy:** `forward._ref` is a
Student-t approximation to the fixed-b law; it sits 0.012-0.018 below Kiefer and Vogelsang's
(2005) cubic for the Bartlett kernel (2.261 / 2.062 / 2.072); at the cubic's value the size cells
would be 0.2-0.65 points lower (largest for W38). The offline test's target for the simulated
value was changed from 2.261 (the cubic, from memory) to FB's 2.243 in 417a7d4, after the
reproduction run; no cell depends on it.

## Answer in six lines

1. **For an iid dose on an iid outcome the short panel's floor is a small-T problem and
   fixed-b fixes it; T - 1 df does not.** I-O1: t2 rejects 8.4% (W38), 6.0 (W39), 5.9 (W53);
   FB 5.8 / 5.4 / 5.1, the wild bootstrap (WB) 5.2 / 5.5 / 5.4; T1 8.0 / 6.2 / 6.5 and Tk 7.7 /
   6.2 / 6.5 barely move (their critical values are 1.97-2.06). With an iid dose on W38's AR(1) or
   real outcome FB and WB are at the edge (7.0 / 6.7; 6.7 / 6.4).
2. **With W38's own S doses even an iid outcome stays oversized under FB (7.3%, at the
   mis-size line); WB keeps size (5.9%).** Post hoc: the S doses' leverage after controls sits on
   about 18 of 30 years (the real dose 16.3; iid doses 25.7), so the DK variance rests on fewer
   scores than T says. FB with T replaced by each dose's effective periods (FBe, **post hoc, not
   carded**) gives 5.1% there.
3. **No correction fixes a slow common-timing dose meeting a persistent or real outcome.** S-O2
   (AR(1) 0.5 outcome): best 7.3 (W38, WB), 10.8-11.7 (W39), 7.4 (W53, WB). S-O0 (real
   outcome): W38 11.4-17.3 under every correction (t2 18.3), W53 29.8-33.6 (t2 32.8; about 20%
   without the partly aligned draws, above); W39 is near nominal on its real outcome under every
   test (3.9-5.5).
4. **By the card's rule the S-null kill condition (SK) is still needed on top: yes for W38, W39
   and W53.** SK alone (nested, 500 draws, 399 surrogates of each draw's own dose) keeps size in
   8 of 9 S cells (1.8-6.4%); W53 S-O0 7.8%, at the edge (5.2% on its leak-free draws, post hoc).
5. **Power.** Best correction per design (card's rule): WB for W38 and W53, FB for W39. Where
   they keep size, FB and WB lose at most 1.3 points against the size-adjusted power SA, except
   WB in W39 S-O0 (4.4 points, where its size is 3.9%); no correction costs power by the card's
   line. WB's power is 1-10 points below t2's (most for W38) because t2 is oversized. **By the
   card's measure SK on top costs 2.6-18.0 points against the best correction, over the 5-point
   line in 8 of 9 nested cells** (W38 +2.6 / +6.8 / +8.2, W39 +7.2 / +9.8 / +5.6, W53 +14.2 /
   +18.0 / +13.2). Against SA instead (**not carded**), most of that is the correction's excess
   size: SK's power is within 1 point of SA for W38 (74.2 / 75.0 / 77.4 vs 74.6 / 74.4 / 76.4),
   4-8 points below for W39 S-O1 and S-O0, and 9-12 points below for W53 S-O1 and S-O2, where SK
   is conservative (1.8%, 3.6%).
6. **The card's proposal condition is not met.** The card proposes a correction only if it keeps
   size in all four synthetic cells of W38 and W39 at a power cost under the line; none does
   (W38: FB 1 of 4, WB 2 of 4, T1 and Tk 0 of 4; W39: FB 3 of 4, WB 3 of 4, T1 and Tk 1 of 4).
   **The lane's own suggestion, outside the card's rule (not adopted):** for new panel gates,
   judge the t condition against the fixed-b critical value of `forward._ref` (2.24 at T 30,
   2.05 at T 88) instead of 2, beside SK, not instead of it; drop T - 1 or T - k degrees of
   freedom. FB over WB, although WB keeps size in one more W38 cell: FB is a closed form already
   in the codebase (no per-gate bootstrap code, no seed, the same number for every reader), it
   removes the iid floor, and the cells where WB beats it are S-dose cells that SK covers anyway.
   SK's threshold on the real gates (S null 95% |t| 2.88 / 2.08 / 3.47 in panel-snull-2 and
   panel-dk-size-1; this lane's S-O0 2.89 / 2.00 / 3.49) is above FB in all three, so the change
   matters only where the S null is narrow (W39-like); its value is to make the displayed "t
   past the line" honest for short annual panels. Nothing is re-scored.

## The card's table (size, % rejecting at nominal 5%; 2,000 draws per cell, SE 0.49 at 5%)

| design | cell | t2 | FB | T1 | Tk | WB | null 95% abs t | FBe (post hoc) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| W38 (T 30) | S-O1 | **10.3** | **7.3** | **9.6** | **9.3** | 5.9 | 2.47 | 5.1 |
| | S-O2 | **12.9** | **8.6** | **12.0** | **11.7** | **7.3** | 2.60 | 6.3 |
| | S-O0 | **18.3** | **12.9** | **17.3** | **16.9** | **11.4** | 2.89 | **8.7** |
| | I-O1 | **8.4** | 5.8 | **8.0** | **7.7** | 5.2 | 2.34 | 5.1 |
| | I-O2 | **10.2** | 7.0 | **9.8** | **9.8** | 6.7 | 2.48 | 6.6 |
| | I-O0 | **9.6** | 6.7 | **9.0** | **8.6** | 6.4 | 2.40 | 6.2 |
| W39 (T 88) | S-O1 | 6.3 | 5.6 | 6.5 | 6.4 | 4.9 | 2.10 | 4.9 |
| | S-O2 | **12.7** | **11.7** | **12.7** | **12.7** | **10.8** | 2.62 | **11.4** |
| | S-O0 | 5.1 | 4.7 | 5.2 | 5.2 | 3.9 | 2.00 | 4.1 |
| | I-O1 | 6.0 | 5.4 | 6.2 | 6.2 | 5.5 | 2.08 | 5.3 |
| | I-O2 | 5.3 | 4.8 | 5.5 | 5.4 | 4.8 | 2.01 | 4.5 |
| | I-O0 | 5.9 | 5.1 | 5.9 | 5.9 | 4.5 | 2.06 | 4.9 |
| W53 (T 187) | S-O1 | **7.3** | 6.5 | **7.8** | **7.8** | 5.7 | 2.16 | 5.8 |
| | S-O2 | **9.2** | **8.2** | **9.5** | **9.5** | **7.4** | 2.40 | 7.2 |
| | S-O0 | **32.8** | **30.9** | **33.6** | **33.6** | **29.8** | 3.49 | **28.8** |
| | I-O1 | 5.9 | 5.1 | 6.5 | 6.5 | 5.4 | 2.06 | 4.8 |
| | I-O2 | 5.7 | 4.9 | 6.1 | 6.1 | 5.0 | 2.05 | 4.7 |
| | I-O0 | 5.7 | 5.0 | 6.0 | 6.0 | 5.6 | 2.04 | 4.8 |

Bold: mis-sized (>= 7.3%). Cells: dose S (shared-phase surrogates of the gate's own dose) or I
(iid per row); outcome O1 iid, O2 AR(1) 0.5 per market, O0 the real outcome (no real dose at
the real alignment). Power, SA and the nested SK cells are in the results file.

**Power at the planted effect (2.8 null SDs of b; a test knowing that SD has 80%)**, selected:
W38 I-O1 t2 82.2 / FB 75.9 / WB 74.2 / SA 74.0; S-O1 84.8 / 80.2 / 74.5 / 74.6. W39 S-O1 80.7 /
79.5 / 77.3 / 78.5. W53 I-O1 79.8 / 78.2 / 78.5 / 78.0. FB's and WB's power sits on SA wherever
they keep size; t2's extra power is its extra size.

**Nested SK cells (500 draws)**, size / power: W38 S-O1 6.0 / 74.2, S-O2 3.6 / 75.0, S-O0 5.2 /
77.4; W39 6.4 / 74.2, 6.0 / 77.6, 5.8 / 70.4; W53 1.8 / 66.0, 3.6 / 67.0, 7.8 / 80.8.

## Reading

- **Two different problems.** The "iid floor" w38-anatomy-2 found (8.7-9.4%) is the ordinary
  small-T bias of a Bartlett DK variance with b = 0.1: the variance estimate is biased down (c
  0.90) and noisy (nu about 15), and a 2 cut-off ignores both. Fixed-b corrects exactly this
  (I-O1 5.8%). A t with T - 1 df is the wrong correction for a HAC variance: it treats the
  variance as if estimated from 29 free scores, not about 15.
- **The dose matters even on an iid outcome.** W38's S doses concentrate their leverage in a few
  years (top year 12% of the dose's sum of squares after controls, against 7% for iid doses), so
  the effective number of scores is about 18, not 30; fixed-b at T = 30 under-corrects (7.3%).
  The wild bootstrap by period handles uneven score sizes and keeps size (5.9%); FBe, fixed-b on
  the effective periods, does too (5.1%), post hoc.
- **What none of the corrections touch** is the slow common score: a persistent dose with its
  markets' real common timing against an outcome with slow common episodes (W38's interwar
  years, W53's relative-return panel, or simply an AR(1) outcome against W39's slow leverage
  dose). These are dependence beyond the 2 (or 6) DK lags across periods, which no small-T
  correction for a fixed bandwidth can see. That is what the S-null kill condition is for, and
  on these designs it is the only test that holds size there (W38 S-O0 5.2%, W39 S-O2 6.0%,
  W53 S-O0 7.8%, at the edge; 5.2% without the partly aligned draws).
- **SK is not free.** Where nothing needs it (W39 S-O1, S-O0; W53 S-O1, S-O2) SK costs 4-12
  points of power against the size-adjusted test (against SA, not carded; card's measure for
  W38 +2.6 / +6.8 / +8.2, two over the line); for W53 its nested threshold is conservative
  on synthetic outcomes (1.8%, 3.6%), which this lane did not explain. For W38 it costs nothing
  measurable (against SA, not carded; card's measure for W38 +2.6 / +6.8 / +8.2, two over the
  line).
- **W53 as contrast**: with T 187 the corrections move the floor by about one point (t2 5.9 ->
  FB 5.1), as expected; its 30% on the real outcome is partly the real dose leaking in through
  S draws that correlate with it (about 20% without them, post hoc) and otherwise the
  shared-timing problem, untouched by any correction.

## Guess against result

FB brings W38's synthetic cells to 5.0-6.5% (65%): **no** (only I-O1, 5.8; S-O1 7.3, S-O2 8.6,
I-O2 7.0). T1 and Tk barely move W38, still >= 7.3% (75%): **yes**. WB keeps size on the iid
cells but not S-O2 (60%): **yes**, reading "iid cells" as the iid-outcome cells S-O1 and I-O1
(5.9 / 5.2; S-O2 7.3). W53 every correction within 1 point of t2
(80%): **no** by the letter (FB within 1.0 in five cells, 1.9 in S-O0; WB 3.0 in S-O0). W39 in
between: **yes**. W38 S-O0 mis-sized under every correction (85%): **yes** (11.4-17.3). SK
needed for W38 (80%): **yes**; W39 "no" or "partly" (60%): **no** (yes, from S-O2 11-13%); W53
yes (90%): **yes**. FB's power cost under 5 points (70%): **yes** (none).

## Limits

- Synthetic outcomes are stylised (Gaussian, one AR coefficient, no common factor); controls
  stay the real ones in every cell, so they do not track a synthetic outcome's own lags.
- O0 is one real outcome path per design; its rates are conditional on it.
- T for fixed-b is the number of periods with rows; W38's 30 years span a 44-year grid (empty
  years are zero scores in the DK sum). FBe is post hoc and was read on the same draws that
  suggested it; it needs its own card before any use.
- The nested SK cells use 500 draws and 399 surrogates per draw (SE about 1 point at 5%, 2 at
  80%); SK's threshold noise from 399 surrogates is part of its measured power cost.
- The card's "cost of SK on top" compares with the best correction even where that correction
  is oversized; the SA comparison in line 5 is added, not carded.
- The card's leak rule (drop |corr| >= 0.95) did not catch W53's partial alignment; the
  |corr| < 0.3 cut is post hoc (found in review).
- The gates' own rules are one-sided ("t past 2 on the predicted side") with extra conditions;
  this lane measures the two-sided t condition only.

## Size and data

No download (0 bytes). Cached JST R6 (W38, W39) and BIS inputs (W53) through the gates' own
loaders; per-draw arrays 1.6 MB in the local cache (`dk-smallt-1/`). One light process per
design.

## Rows in `tries.md`

Three `note` rows (the card's cells; the post hoc leverage diagnostic and FBe; the review
additions: the proposal condition not met and W53's partial alignment), none counted as a try
of a strategy or gate.

## Next

1. **Do not redo**: FB / FBs / T1 / Tk / WB size and power with S and iid doses against iid,
   AR(1) 0.5 and real outcomes, and nested SK, on W38, W39 and W53 (this lane).
2. **DEEPER**: a card for FBe (fixed-b with b = (L + 1) / effective periods of the dose's
   leverage, computed from the dose alone) on the other panel designs (W50, W63, W41n, W54-W59)
   with fresh draws, and why SK's nested threshold is conservative on W53's synthetic outcomes
   (S of an S draw against an iid outcome: 1.8%); and a leak rule for S nulls of slow doses
   tighter than |corr| >= 0.95 (W53: 355 of 2,000 draws at |corr| >= 0.5 carry part of the real
   link into the null).
3. **WIDER**: the same fixed-b / wild-bootstrap check on the single-series annual gates with
   Newey-West errors (W62, W68-W71: 60-100 years, 3+ lags), where b is larger still; check
   annual-size-1 (#302) first for overlap.
