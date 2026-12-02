# panel-cycle-1: no slow cycle beyond small-sample bias in the relative-return panel, and none behind the shifted nulls' lean

Lane `panel-cycle-1` (2026-12-02, UTC; DEEPER methods lane, **descriptive only**). No strategy,
no backtest, no gate, no new verdict, no count change, no adoption decision. Lane queue 14(b),
sharpened by wide-34 (#274). Card: [`cards/panel-cycle-1.md`](cards/panel-cycle-1.md) (pushed
before any number, 3d7a8a3). Code: `research/lib/panelcycle1.py` (pushed before the first run,
dee1eeb), tests `tests/test_panelcycle1.py` (11, offline; the DK covariance equals
`gatepower.dk_fit` to 1e-8 and the gate fit equals `hhcredit1.fit`). Results:
[`results/panel-cycle-1.md`](results/panel-cycle-1.md) (the card's run, 18:23 UTC),
[`results/panel-cycle-1-posthoc.md`](results/panel-cycle-1-posthoc.md) (shown after it) and
[`results/panel-cycle-1-null.md`](results/panel-cycle-1-null.md) (post-review null, added after
the lead's review of #277, not carded). No
download (0 bytes): cached French international returns and each gate's cached dose inputs
through the existing loaders (imported, not edited). All five gates reproduce their records
exactly (t, shifted median, rows).

**Question.** W53-W56's earlier-dose ("shifted") nulls have extreme placebos on the negative
side at k 24-41 quarters, W59's on the positive side at k 24-27, all with rho_k near 0. Does the
relative-return panel have its own slow cycle (6 and 8-10-year reversal or continuation) that a
slow dose lines up with, making the shifted nulls lean?

## Answer in five lines

1. **The card's rule fires, but the test is oversized, and L6/L9 cannot be told apart from
   small-sample bias.** On the 21-market panel the next year's relative return falls with the
   relative return 5-7 years earlier (L6: b -0.049, t -2.37) and 7-10 years earlier (L9:
   b -0.053, t -2.51); DK Wald chi2(2) 9.06, p 0.011 < 0.05, so the card's rule says "slow cycle
   found". **Post-review null (not carded):** 500 calendar-year permutations of the real
   cross-section (no dependence across years) give a null centre of b -0.028 / -0.025. That is
   about half the real b's, the market-dummy small-sample (Stambaugh/Nickell) bias of a past
   return block that overlaps each market's mean. The same test rejects at p < 0.05 in **27%**
   of null draws (DK over-rejection on top of the bias), and the real p sits at the **13th
   percentile** of the null p's (real b at the 30th / 18th percentile). A reviewer's
   independent-normal null gave the same picture (43% rejections, null centre b -0.029 /
   -0.028). Other cells agree that there is no robust L6/L9 effect: the 18-market panel
   p 0.32 (t -1.46, -0.99); Fama-MacBeth t -1.79 / -1.94; the d 1984Q4-2000Q4 half (card label
   "1978-2000": rows need ten years of past returns) p 0.000, but its real p is at the 12th
   percentile of its own null; the 2001-2024 half's b (-0.045 / +0.002) is at or above its null
   centre (-0.050 / -0.040).
2. **Only years 3-5 (L4) may go beyond the null, and the periodic-cycle signature is not met.**
   With L4 (years 3-5) and L12 (years 10-13) added, L4 is the strongest (b -0.115, t -4.48)
   against a null centre of b -0.047, t -1.32: real b at the 7th percentile, t at the 1st (the
   wider cell's Wald p at the 3rd). That is weak evidence of the classic 3-5-year country
   reversal (Richards 1997; Balvers, Wu and Gilliland 2000 `[memory]`), not of a 6-10-year
   cycle; in the same cell L6, L9 and L12's b sit at the 33rd-37th percentiles. The own-lag
   profile on the shifted grid is negative almost everywhere (P21 median t -1.41), but so is
   the null's centre (a reviewer's year-permutation check: mean t -0.65 at k 26, -0.49 at
   k 33). The variance ratios fall from 1.10 (1 year) to 0.67 (12 years) but stay inside the
   calendar-year bootstrap's 5-95% band (percentile 22-38 at 6-10 years); that bootstrap already
   builds the small-sample bias in. The 6-10-year spectral share is high (0.21 against a
   bootstrap 95% of 0.19; percentile 98 on P21, 100 on P18). The card's Part B signature needed
   both the VR outside its band and the band share outside its band, so it is **not met**.
3. **It explains none of the five leans.** Adding L6 and L9 as controls to every shifted fit
   moves the shifted median toward zero by -0.19, -0.10, -0.01, -0.01, +0.02 of itself (W53,
   W54, W55, W56, W59; card line +0.5) and the leaning band's mean t_k by -0.24, -0.13, -0.01,
   -0.15, -0.07: the leans stay or **grow** (W53's band -2.34 to -2.91, W54's -3.07 to -3.48,
   W56's -2.71 to -3.13). By the card's rule the cycle explains the lean in **0 of 5 gates**,
   so **no null is proposed**.
4. **Why (post hoc, shown after the run):** the L6/L9 term can reach a placebo only through a
   correlation of the shifted dose D(i, d - k) with the outcome's own past L6 / L9 at d. In the
   negative-leaning bands that correlation is small and **negative** (W53 -0.10 / -0.19, W54
   +0.02 / -0.12, W56 -0.09 / -0.15), so with b < 0 on L6/L9 that term pushes those t_k
   *up*, against the lean; controlling for it removes that offset. This holds for the in-sample
   slopes whatever their source (bias or reversal). W59's band has +0.17 with L9,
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
a half of W53-W55's leans) stand; this lane rules out the outcome's own slow dynamics (L6/L9) as a third
source.

## Part A: the primary test (P21) and shown cells

| Panel | Cell | rows | b L6 (t) | b L9 (t) | Wald chi2(2) | p |
|---|---|---:|---|---|---:|---:|
| P21 | **All rows (the test)** | 3,080 | -0.049 (-2.37) | -0.053 (-2.51) | 9.06 | **0.011** |
| P21 | d 1978-2000 (rows from 1984Q4) | 1,085 | -0.100 (-2.32) | -0.122 (-4.15) | 18.02 | 0.000 |
| P21 | d 2001-2024 | 1,995 | -0.045 (-1.91) | +0.002 (+0.11) | 3.64 | 0.162 |
| P21 | Without 2008-2010 outcomes | 2,765 | -0.050 (-2.24) | -0.066 (-3.11) | 10.78 | 0.005 |
| P21 | Without Japan 1990-98 | 3,041 | -0.055 (-2.43) | -0.048 (-2.30) | 8.21 | 0.017 |
| P21 | + L4, L12 (L4 -0.115, t -4.48; L12 -0.045, t -1.71) | 2,828 | -0.064 (-4.27) | -0.054 (-3.03) | 20.75 | 0.000 |
| P21 | Fama-MacBeth (160 quarters, NW 4) | 3,080 | -0.050 (-1.79) | -0.039 (-1.94) | | |
| P18 | All rows | 2,648 | -0.033 (-1.46) | -0.025 (-0.99) | 2.29 | 0.318 |
| P18 | d 1978-2000 (rows from 1984Q4) | 938 | -0.063 (-1.40) | -0.076 (-2.44) | 5.95 | 0.051 |
| P18 | + L4, L12 (L4 -0.096, t -4.11; L12 -0.055, t -2.26) | 2,432 | -0.034 (-1.63) | -0.022 (-1.07) | 2.95 | 0.229 |
| P18 | Fama-MacBeth | 2,648 | -0.027 (-0.81) | -0.020 (-0.79) | | |

Rows need ten years of a market's past, so they run d 1984Q4-2024Q3 (21 / 18 markets). b is %
of next-year relative return per % of past relative return. Single-block cells and the other
P18 cells are in the results file. The "1978-2000" label is the card's; with ten years of past
returns those rows start at d 1984Q4. **Post-review (not carded):** under the calendar-year
permutation null (`panelcycle1.py null`, 500 draws, seed 7373) the test rejects in 27% of draws
(early half 47%, late 37%, wider cell 36%). The null centres are b -0.028 / -0.025 (all rows),
-0.062 / -0.048 (early) and -0.050 / -0.040 (late). The real p's sit at the 13th, 12th and 56th
percentiles and the wider cell's at the 3rd. Only L4 in the wider cell is clearly beyond the
null centre (b at the 7th percentile, t at the 1st). Full table in `results/panel-cycle-1-null.md`.
Read "found" as an artefact of the statistic (market-dummy bias plus DK over-rejection), not as
a 6-10-year reversal.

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
  puts power at periods of 6-10 years, which fits L4 (point 2). The card's signature (VR outside
  its band **and** the band share outside its band) is not met: the VR stays inside.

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
(next in a random cyclic order with both defined). This restricted cyclic derangement deviates
from the card's wording ("a random derangement"), so the benchmark percentiles are approximate.
It cannot change the 0 of 5: no real share comes near the card's +0.5 line. Where the real
share is at a low percentile
(W53, W54, W56's band) the own controls *deepen* the lean more than another market's would.

Two things the table shows beside the question (descriptive, no verdict):
- **The row cut alone moves some true t a lot**: W55 -1.37 on its 2,500 rows, -2.42 on the
  2,314 that have ten years of past returns (the 186 dropped rows are rows before about 1985
  and each late-starting market's first ten years);
  W59 -0.23 to -0.80. These are subsets, not gates; the movement says W55's fit is sensitive to
  which early rows it has.
- **L6/L9 controls weaken the true t** of W53 (-2.61 to -2.09), W54 (-1.40 to -1.01) and W56
  (-1.92 to -1.46) on R'. Part of these doses' true fit overlaps with the market's own relative
  returns 5-10 years back, which c12/c36 (at most three years back) do not absorb. That
  overlap is not evidence of a reversal: the L6/L9 slopes are within their small-sample null.

## Post hoc (shown after the card's run, not carded)

`panelcycle1.py posthoc`: within-market corr of D(i, d - k) with L6 / L9 at d on R'.

| Gate | band k | mean over the band (L6 / L9) | mean over k 13-52 | max abs over k |
|---|---|---|---|---:|
| W53 | 27-33 | -0.10 / -0.19 | -0.06 / -0.07 | 0.21 |
| W54 | 24-37 | +0.02 / -0.12 | -0.04 / -0.02 | 0.20 |
| W55 | 24-41 | -0.06 / -0.06 | -0.04 / +0.03 | 0.25 |
| W56 | 32-41 | -0.09 / -0.15 | -0.05 / -0.04 | 0.18 |
| W59 | 24-27 | -0.06 / +0.17 | +0.00 / +0.06 | 0.27 |

With the in-sample b < 0 on L6/L9 (whatever its source), an omitted L pushes a placebo slope by
b_L x corr: negative corr gives a
positive push. So in the negative-leaning gates the L6/L9 term works *against* the
lean, which is why controlling for it deepens the bands. The lean comes from elsewhere
(panel-episodes-1: Japan 1990-98 for a third to a half; the rest, including W54's core band,
open).

## What this means for the method

- The shifted nulls of these panel gates do not lean because of the outcome's own slow
  dynamics. The card's proposal rule did not fire (0 of 5), so **no new null is proposed**; a
  "lag-controlled shifted null" would deepen, not remove, the leans seen so far.
- A separate point (suggestion, not adopted; adoption is the lead's): L6/L9 controls move some
  true t by about 0.4-0.5 (overlap with the market's own returns 5-10 years back), and only L4
  (years 3-5) may carry a reversal beyond the null (b at the 7th percentile of the permutation
  null). A future panel gate could show the true t with L4, L6 and L9 added as controls as a
  shown cell, next to "no controls".

### For future panel gates (open method question, for the lead and a gate-null follow-up)

On the 21-market panel with market dummies, a DK t on a slow regressor can be oversized.
Here, under a no-dependence null, a Wald test on two slow past-return blocks rejected at p < 0.05
in about 27-43% of draws, with a coefficient bias of about half the real slopes. The gates'
own guard is their rule of ranking the true t against the shifted (and surrogate) nulls, which
face the same bias. This lane does not show how much a gate's t alone is oversized for a slow
dose: that is an open question (next-steps item 14(g)).

## Guess against result

The card guessed: Wald p > 0.05 (60%) (**wrong** on P21, p 0.011, though the post-review null
shows that rejection is ordinary under no dependence; right on P18, 0.32), L6
slightly negative (right, and L9 too), explained shares under 0.3 in most gates (right: all
<= +0.02), W59's lean not matched by a continuation (right: no continuation anywhere), proposal
15% (did not fire).

## Limits

- One outcome path; P21 and P18 share 18 markets, so they are not two independent tests.
- The card's "found" rests on an oversized statistic. The post-review permutation null (not
  carded) puts the real p at the 13th percentile, and the rows of the card's "1978-2000" half
  start at d 1984Q4. Fama-MacBeth and the variance ratios do not reject either. The permutation
  null leaves gaps in late-starting markets' permuted histories (fewer rows per draw).
- Rows need ten years of past returns, so Part C compares on R', not on the gates' rows; the row
  cut alone moves W55's and W59's true t (shown).
- L6/L9 are the card's two blocks; the profile and the wider cell show negative slopes at 3-13
  years (only L4 beyond the null), and controls at other lags were not used in Part C (that would be a new cell
  after seeing the result).
- The calendar-year bootstrap keeps cross-market correlation and within-year dependence but
  not trends or level shifts; VR small-sample bias is in the null, so it is compared like for
  like.

## Size and data

No download (0 bytes). Runtime about two minutes on cached files; one process.

## Rows in `tries.md`

Four `note` rows (Part A, Parts B-C, the post hoc check, the post-review null), none counted as a
try of a strategy or a gate.
