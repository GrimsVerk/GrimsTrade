# panel-cycle-1: the relative-return panel reverts slowly, but that does not make the shifted nulls lean

Lane `panel-cycle-1` (2026-12-02, UTC; DEEPER methods lane, **descriptive only**). No strategy,
no backtest, no gate, no new verdict, no count change, no adoption decision. Lane queue 14(b),
sharpened by wide-34 (#274). Card: [`cards/panel-cycle-1.md`](cards/panel-cycle-1.md) (pushed
before any number, 3d7a8a3). Code: `research/lib/panelcycle1.py` (pushed before the first run,
dee1eeb), tests `tests/test_panelcycle1.py` (10, offline; the DK covariance equals
`gatepower.dk_fit` to 1e-8 and the gate fit equals `hhcredit1.fit`). Results:
[`results/panel-cycle-1.md`](results/panel-cycle-1.md) (the card's run, 18:23 UTC) and
[`results/panel-cycle-1-posthoc.md`](results/panel-cycle-1-posthoc.md) (shown after it). No
download (0 bytes): cached French international returns and each gate's cached dose inputs
through the existing loaders (imported, not edited). All five gates reproduce their records
exactly (t, shifted median, rows).

**Question.** W53-W56's earlier-dose ("shifted") nulls have extreme placebos on the negative
side at k 24-41 quarters, W59's on the positive side at k 24-27, all with rho_k near 0. Does the
relative-return panel have its own slow cycle (6 and 8-10-year reversal or continuation) that a
slow dose lines up with, making the shifted nulls lean?

## Answer in five lines

1. **The outcome has a slow reversal, and the card's rule calls it found, narrowly and on one
   panel.** On the 21-market panel the next year's relative return falls with the relative
   return 5-7 years earlier (L6: b -0.049, t -2.37) and 7-10 years earlier (L9: b -0.053,
   t -2.51); DK Wald chi2(2) 9.06, **p 0.011 < 0.05: "slow cycle found"**. But on the 18-market
   panel p is 0.32 (t -1.46, -0.99), Fama-MacBeth gives t -1.79 / -1.94, and the effect is a
   1978-2000 one (p 0.000; 2001-2024 p 0.16, L9 t +0.11). Size: one SD of L6 (22.8%) or L9
   (29.3%) moves the next year's relative return by about -1.1% and -1.6% (outcome SD 14.2%).
2. **It is long-horizon reversal, not a cycle with a period.** With years 3-5 (L4) and
   10-13 (L12) added, L4 is the strongest (b -0.115, t -4.48), then L6, L9, L12 (t -4.27,
   -3.03, -1.71): the classic 3-5-year country reversal (Richards 1997; Balvers, Wu and
   Gilliland 2000 `[memory]`) with a tail to about ten years. The own-lag profile on the shifted
   grid is negative almost everywhere (P21 median t -1.41). Variance ratios fall from 1.10
   (1 year) to 0.67 (12 years) but stay inside the calendar-year bootstrap's 5-95% band
   (percentile 22-38 at 6-10 years); the 6-10-year spectral share is high (0.21 against a
   bootstrap 95% of 0.19; percentile 98 on P21, 100 on P18).
3. **It explains none of the five leans.** Adding L6 and L9 as controls to every shifted fit
   moves the shifted median toward zero by -0.19, -0.10, -0.01, -0.01, +0.02 of itself (W53,
   W54, W55, W56, W59; card line +0.5) and the leaning band's mean t_k by -0.24, -0.13, -0.01,
   -0.15, -0.07: the leans stay or **grow** (W53's band -2.34 to -2.91, W54's -3.07 to -3.48,
   W56's -2.71 to -3.13). By the card's rule the cycle explains the lean in **0 of 5 gates**,
   so **no null is proposed**.
4. **Why (post hoc, shown after the run):** the reversal can reach a placebo only through a
   correlation of the shifted dose D(i, d - k) with the outcome's own past L6 / L9 at d. In the
   negative-leaning bands that correlation is small and **negative** (W53 -0.10 / -0.19, W54
   +0.02 / -0.12, W56 -0.09 / -0.15), so with b < 0 on L6/L9 the reversal pushes those t_k
   *up*, against the lean; controlling for it removes that offset. W59's band has +0.17 with L9,
   which would push its t_k down, against its positive lean. The doses also barely move with
   relative returns around their own dates (within-market corr of D with c12 / c36: -0.17 to
   +0.08).
5. **Own-lag profile against the gates' profiles: no match.** corr over k of the outcome's own
   t^y_k with each gate's t_k on its own panel: W53 +0.03, W54 +0.23, W55 +0.03 (P21), W56
   -0.20, W59 +0.50 (P18; W59's positive band k 24-27 sits where P18's own profile is near 0,
   t^y -0.86 to +0.91, not where it is positive). P21's own profile dips at k 24-26 and 31-34
   (t^y -2.1 to -3.0), with a gap at k 27-29 where W53's and W54's bands are deepest.

Nothing here changes a verdict: W53 stays killed by R53; W54, W55, W56, W59 stay failed.
gate-null-5 (lean ordinary, size kept) and panel-episodes-1 (Japan 1990-98 carries a third to
a half of W53-W55's leans) stand; this lane rules out the outcome's own slow reversal as a third
source.

## Part A: the primary test (P21) and shown cells

| Panel | Cell | rows | b L6 (t) | b L9 (t) | Wald chi2(2) | p |
|---|---|---:|---|---|---:|---:|
| P21 | **All rows (the test)** | 3,080 | -0.049 (-2.37) | -0.053 (-2.51) | 9.06 | **0.011** |
| P21 | d 1978-2000 | 1,085 | -0.100 (-2.32) | -0.122 (-4.15) | 18.02 | 0.000 |
| P21 | d 2001-2024 | 1,995 | -0.045 (-1.91) | +0.002 (+0.11) | 3.64 | 0.162 |
| P21 | Without 2008-2010 outcomes | 2,765 | -0.050 (-2.24) | -0.066 (-3.11) | 10.78 | 0.005 |
| P21 | Without Japan 1990-98 | 3,041 | -0.055 (-2.43) | -0.048 (-2.30) | 8.21 | 0.017 |
| P21 | + L4, L12 (L4 -0.115, t -4.48; L12 -0.045, t -1.71) | 2,828 | -0.064 (-4.27) | -0.054 (-3.03) | 20.75 | 0.000 |
| P21 | Fama-MacBeth (160 quarters, NW 4) | 3,080 | -0.050 (-1.79) | -0.039 (-1.94) | | |
| P18 | All rows | 2,648 | -0.033 (-1.46) | -0.025 (-0.99) | 2.29 | 0.318 |
| P18 | d 1978-2000 | 938 | -0.063 (-1.40) | -0.076 (-2.44) | 5.95 | 0.051 |
| P18 | + L4, L12 (L4 -0.096, t -4.11; L12 -0.055, t -2.26) | 2,432 | -0.034 (-1.63) | -0.022 (-1.07) | 2.95 | 0.229 |
| P18 | Fama-MacBeth | 2,648 | -0.027 (-0.81) | -0.020 (-0.79) | | |

Rows need ten years of a market's past, so they run d 1984Q4-2024Q3 (21 / 18 markets). b is %
of next-year relative return per % of past relative return. Single-block cells and the other
P18 cells are in the results file. The P21 rejection rests on the DK statistic (about 160
quarters, overlapping outcomes; known to over-reject somewhat) and on the 1978-2000 rows; read
"found" as "present on P21 before 2001, weaker since, and weak on the 18-market panel".

## Part B: own-lag profile, variance ratio, spectrum

- **Own-lag profile** (100 y on the year ending k quarters before d, k 13..52, with c12, c36,
  dummies): P21 t^y_k median -1.41 (mean -1.52 over k 24-41), at or past -2 at k 13-14, 17,
  24-26, 31-34 and 50-52; P18 median -1.04 (-0.52 over k 24-41; between -0.86 and +1.19 at
  k 20-29). Full table
  beside every gate's t_k in the results file.
- **Variance ratio** (month-weighted over markets; 1,000 calendar-year block bootstraps, seed
  7171): P21 VR(12) 1.10, VR(60) 0.94, VR(120) 0.74, VR(144) 0.67; the bootstrap medians fall
  too (small-sample bias: 1.01, 0.94, 0.83, 0.79), so the real values sit at percentile 93
  (1 year) down to 22-38 (6-12 years), inside the 5-95% band throughout. P18 the same
  (percentile 21-29 at 5-10 years).
- **Spectrum**: share of calendar-year relative-return variance at periods of 6-10 years (mean
  over markets with >= 30 years): P21 0.210 against bootstrap 5/50/95% 0.119 / 0.153 / 0.192
  (percentile 98); P18 0.221 (percentile 100). A negative autocorrelation at lags of 3-5 years
  puts power at periods of 6-10 years, which fits point 2.

## Part C: the leans with and without L6 and L9 as controls

On each gate's rows that also have L6 and L9 (R'):

| Gate | rows record / R' | true t: record / R' / R' + controls | shifted median: record / R' / R' + controls | band k | band mean t_k: record / R' / R' + controls |
|---|---|---|---|---|---|
| W53 | 3,114 / 2,856 | -2.71 / -2.61 / -2.09 | -0.91 / -0.96 / -1.14 | 27-33 | -2.36 / -2.34 / -2.91 |
| W54 | 3,077 / 2,839 | -1.20 / -1.40 / -1.01 | -1.21 / -1.31 / -1.44 | 24-37 | -2.98 / -3.07 / -3.48 |
| W55 | 2,500 / 2,314 | -1.37 / -2.42 / -2.28 | -0.74 / -1.15 / -1.16 | 24-41 | -0.83 / -1.27 / -1.28 |
| W56 | 2,615 / 2,498 | -2.24 / -1.92 / -1.46 | -1.21 / -1.24 / -1.25 | 32-41 | -2.46 / -2.71 / -3.13 |
| W59 | 3,030 / 2,539 | -0.23 / -0.80 / -0.67 | -0.44 / -0.53 / -0.52 | 24-27 | +2.33 / +1.92 / +2.06 |

| Gate | bridge corr(D, c12) / (D, c36) | explained share, median (benchmark 50% / 90%; percentile) | explained share, band mean (benchmark; percentile) |
|---|---|---|---|
| W53 | -0.10 / -0.17 | -0.19 (-0.01 / +0.06; 4) | -0.24 (-0.00 / +0.08; 0) |
| W54 | -0.02 / -0.14 | -0.10 (-0.00 / +0.04; 2) | -0.13 (-0.00 / +0.03; 0) |
| W55 | -0.07 / -0.01 | -0.01 (-0.00 / +0.11; 49) | -0.01 (+0.00 / +0.10; 42) |
| W56 | -0.04 / +0.02 | -0.01 (-0.00 / +0.06; 48) | -0.15 (-0.00 / +0.05; 0) |
| W59 | -0.08 / +0.08 | +0.02 (+0.01 / +0.13; 59) | -0.07 (-0.00 / +0.04; 5) |

Benchmark: 200 draws (seed 7272) with L6 and L9 taken from another market at the same quarter
(next in a random cyclic order with both defined). Where the real share is at a low percentile
(W53, W54, W56's band) the own controls *deepen* the lean more than another market's would.

Two things the table shows beside the question (descriptive, no verdict):
- **The row cut alone moves some true t a lot**: W55 -1.37 on its 2,500 rows, -2.42 on the
  2,314 that have ten years of past returns (the 186 dropped rows are rows before about 1985
  and each late-starting market's first ten years);
  W59 -0.23 to -0.80. These are subsets, not gates; the movement says W55's fit is sensitive to
  which early rows it has.
- **The own-reversal controls weaken the true t** of W53 (-2.61 to -2.09), W54 (-1.40 to
  -1.01) and W56 (-1.92 to -1.46) on R': part of these doses' true fit overlaps with the
  outcome's slow reversal, which c12/c36 (at most three years back) do not absorb.

## Post hoc (shown after the card's run, not carded)

`panelcycle1.py posthoc`: within-market corr of D(i, d - k) with L6 / L9 at d on R'.

| Gate | band k | mean over the band (L6 / L9) | mean over k 13-52 | max abs over k |
|---|---|---|---|---:|
| W53 | 27-33 | -0.10 / -0.19 | -0.06 / -0.07 | 0.21 |
| W54 | 24-37 | +0.02 / -0.12 | -0.04 / -0.02 | 0.20 |
| W55 | 24-41 | -0.06 / -0.06 | -0.04 / +0.03 | 0.25 |
| W56 | 32-41 | -0.09 / -0.15 | -0.05 / -0.04 | 0.18 |
| W59 | 24-27 | -0.06 / +0.17 | +0.00 / +0.06 | 0.27 |

With b < 0 on L6/L9, an omitted L pushes a placebo slope by b_L x corr: negative corr gives a
positive push. So in the negative-leaning gates the outcome's reversal works *against* the
lean, which is why controlling for it deepens the bands. The lean comes from elsewhere
(panel-episodes-1: Japan 1990-98 for a third to a half; the rest, including W54's core band,
open).

## What this means for the method

- The shifted nulls of these panel gates do not lean because of the outcome's own slow
  dynamics. The card's proposal rule did not fire (0 of 5), so **no new null is proposed**; a
  "lag-controlled shifted null" would deepen, not remove, the leans seen so far.
- A separate point (suggestion, not adopted; adoption is the lead's): the relative-return
  outcome has a slow reversal beyond c36's reach (L4 t -4.5 on P21), and it moves some true t
  by about 0.4-0.5. A future panel gate could show, beside its verdict, the true t with L4, L6
  and L9 added as controls (a shown cell like "no controls"), so a dose that merely tracks
  returns 3-10 years back is visible.

## Guess against result

The card guessed: Wald p > 0.05 (60%) (**wrong** on P21, p 0.011; right on P18, 0.32), L6
slightly negative (right, and L9 too), explained shares under 0.3 in most gates (right: all
<= +0.02), W59's lean not matched by a continuation (right: no continuation anywhere), proposal
15% (did not fire).

## Limits

- One outcome path; P21 and P18 share 18 markets, so they are not two independent tests.
- The "found" verdict rests on DK with about 160 quarters and on 1978-2000; Fama-MacBeth and
  the variance ratios do not reject.
- Rows need ten years of past returns, so Part C compares on R', not on the gates' rows; the row
  cut alone moves W55's and W59's true t (shown).
- L6/L9 are the card's two blocks; the profile and the wider cell show the reversal is broader
  (3-13 years), and controls at other lags were not used in Part C (that would be a new cell
  after seeing the result).
- The calendar-year bootstrap keeps cross-market correlation and within-year dependence but
  not trends or level shifts; VR small-sample bias is in the null, so it is compared like for
  like.

## Size and data

No download (0 bytes). Runtime about two minutes on cached files; one process.

## Rows in `tries.md`

Three `note` rows (Part A, Parts B-C, the post hoc check), none counted as a try of a strategy
or a gate.
