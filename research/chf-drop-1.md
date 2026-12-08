# chf-drop-1: the inflation family's lean is not Switzerland's (W63: Japan carries it; W66: no single country) (descriptive, no gate)

Lane `chf-drop-1` (DEEPER), 2026-12-02 (UTC, from about 22:29). Follow-up 1 of w66-capital-1
(#296, open), which put 43% of W66's capital slope b_K on Switzerland. Question: how much of the
wrong-side lean of W63 (`inflation-memory`, DK t -0.70) and W66 (`inflation-uncertainty`, DK t
-1.59) on the 7-country bond panel comes from one country? Branch `chf-drop-1` (from `main`
001b934), PR #299 into `main`. Research only: fake money, keyless cached data (no new download,
0 bytes), no change to the gym, the daily runner or the live strategies. Train only.

- Card [`cards/chf-drop-1.md`](cards/chf-drop-1.md), pushed before any number (87068c9,
  22:31:17 UTC; header time then corrected to the commit clock, no rule text changed). It says
  CH was flagged by #296 and drops every country in turn so CH is not singled out post hoc.
- Code `research/lib/chfdrop1.py` (loops over country sets only; `inflmemxc1`, `wide39` and
  `hhcredit1.surrogates` imported unchanged) and offline tests `tests/test_chfdrop1.py` (4)
  pushed before the run (e0f8c7e, 22:33:21 UTC); then the one run (40 seconds), no code change
  after it.
- Output [`results/chf-drop-1.md`](results/chf-drop-1.md) (statistics only).

**Descriptive only: no gate id, no verdict change (W63 and W66 stay dead), no count change.**

The seven-country baseline reproduces both gates exactly (W63 b -1.966, t -0.70, ranks 24/29;
W66 b -6.236, t -1.59, ranks 40/36, shared-phase percentile 7.0).

## Primary: the panel without X (six countries, rebuilt by the gates' own code)

Dose demeaned and outcome relative over the six others; shifted rank and IAAFT rank 1 = highest
t of 41; S = shared-phase null, 1,000 draws (percentile of the true t). Half-way line (card):
t >= t_full / 2.

| Dropped | W63 b | W63 t | shifted / IAAFT rank | S pct | W66 b | W66 t | shifted / IAAFT rank | S pct |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| none (7) | -1.97 | -0.70 | 24 / 29 | 28.1 | -6.24 | -1.59 | 40 / 36 | 7.0 |
| CA | -4.75 | -1.31 | 35 / 35 | 15.7 | -10.81 | **-2.58** | 41 / 37 | 2.0 |
| CH | -2.47 | -0.79 | 26 / 32 | 25.9 | -5.54 | -1.43 | 41 / 38 | 11.9 |
| DE | -1.21 | -0.43 | 25 / 32 | 35.2 | -4.23 | -0.94 | 33 / 34 | 20.1 |
| GB | -1.81 | -0.55 | 19 / 26 | 33.9 | -6.94 | -1.72 | 41 / 34 | 9.7 |
| JP | -0.38 | **-0.15** (half-way) | 35 / 23 | 46.6 | -6.64 | -1.33 | 32 / 32 | 13.5 |
| NO | -1.57 | -0.53 | 19 / 30 | 31.5 | -6.23 | -1.58 | 41 / 41 | 6.8 |
| SE | -2.47 | -0.66 | 26 / 33 | 27.6 | -5.26 | -1.21 | 34 / 36 | 14.2 |

Rows 2,058-2,270 per six-country panel (2,461 with all seven). Pooled dose acf1 stays 0.68-0.72
(W63) and 0.96-0.97 (W66). Shifted medians, IAAFT medians and S P(|t| >= 2) per row are in the
output (S P(|t| >= 2) 7-13% for W63, 6-10% for W66).

## Secondary: X's rows dropped, seven-country benchmark kept; exact FWL contribution to b_y

| X | W63 t without X's rows | W63 FWL share of b_y | W66 t without X's rows | W66 FWL share of b_y |
|---|---:|---:|---:|---:|
| CA | -1.20 | -60% (+1.19) | -2.23 | -19% (+1.22) |
| CH | -0.73 | -2% (+0.04) | -1.34 | **38%** (-2.36) |
| DE | -0.42 | 55% (-1.07) | -1.04 | 30% (-1.89) |
| GB | -0.67 | 28% (-0.56) | -1.80 | 10% (-0.61) |
| JP | -0.27 | 53% (-1.05) | -1.36 | 9% (-0.55) |
| NO | -0.56 | 25% (-0.49) | -1.60 | 4% (-0.27) |
| SE | -0.68 | 2% (-0.03) | -1.37 | 28% (-1.78) |

Contributions sum to b_y exactly (checked in the output). Without rows 2020-01..2023-12: W63
seven countries t +0.40, without CH as well (six-country rebuild) +0.31; W66 seven -0.48,
without CH as well (six-country rebuild) **-0.92**.

The rows-only t's reproduce panel-tdrop-1's (#293) 1-drops (W63 JP -0.27, CA -1.20; W66 DE
-1.04, CA -2.23). #293's FWL split residualises y as well (W66: DE 38%, CH 36%, SE 22%; W63: JP
66%, DE 47%, CA -68%); both splits are exact, the country shares depend on the convention, and
this lane follows #296's (w on raw y).

## Reading (card's rule, literal)

- **W63: "another country carries it (JP)".** Only dropping Japan moves t half-way (-0.70 to
  -0.15; the line is -0.35); dropping CH makes it slightly more negative (-0.79). CH's rows
  contribute about nothing to W63 (FWL +0.04, -2%).
- **W66: "no single country carries it".** No drop reaches the line (-0.80); the nearest is DE
  (-0.94), then SE (-1.21), JP (-1.33), CH (-1.43). Dropping Canada makes the lean stronger
  (t -2.58, S percentile 2.0; Canada is the one country on the predicted side).
- **Family: not Switzerland's alone** (the card's "Switzerland's" needs CH to carry both).

So, to the brief's question: **little of it.** Without Switzerland W66's t goes from -1.59 to
-1.43 (b -6.24 to -5.54, about a tenth) and its S percentile from 7.0 to 11.9; W63's lean does
not depend on CH at all (and leans on Japan; infl-memory-xc-1's drop of Japan 1990-98 moved t
only to -0.64, so Japan's piece is later). The lean is spread: in W66 DE, SE and CH each carry a quarter to two fifths of
b_y by the FWL accounting, and Canada offsets a fifth; no single six-country panel brings t near
zero, and every six-country t sits in the 2nd-20th percentile of its own S null, as the full
panel does (7.0).

Why CH's 38% FWL share (43% of b_K in #296) moves the refit so little (post hoc arithmetic,
approximate because controls and dummies are refitted): the FWL share is an accounting of the
pooled slope, not a counterfactual. Dropping CH's rows also drops their share s of the
residualised dose variance, so b_without ~ (b - c_CH) / (1 - s): (-6.24 + 2.36) / (1 - s) =
-5.17 gives s ~ 0.25. CH's own rows are steeper than the rest (about -2.36 / 0.25 ~ -9.4 against
-5.2), but they are a quarter of the dose variance, so removing them leaves a slope of the same
sign and about the same t. Without CH the 2020-2023-free remainder is more negative (t -0.92
against -0.48), consistent with CH's piece sitting in the late return months.

**Framing correction (from the lead's review of #296, after this card was pushed):** the card's
opening paraphrases #296 as CH's piece being "the 3-month-rate part: the exit from negative
policy rates". The review of #296 found that Switzerland is on the **low-dose** side throughout
2020-2025 in W66 (mean FWL weight slightly negative): its relative short rate rose less than the
others' and its bonds gained relatively, and its 2023 contribution is mostly the spread part.
So CH is better described as the low-dose market that contributes most to the pooled slope, not
as a rate rise that drives the lean (over the whole sample CH's b_K piece is still mostly the
rate part, Kr -2.35 of -2.59; it is negative because CH's rate rose less while its dose was below
the others'). What was wrong is the "exit from negative rates drives it" story, not the
rate-part paraphrase. The card is left as pushed (no rule text depends on it);
this lane's tables do not use the rate/spread split and are unaffected.

## Guess against result

The card guessed: W66 without CH about -1.0, short of half-way (**right** on half-way; the move
was smaller, -1.43); W66 reading "no single country" 45% (**right**), "CH carries" 30% (no); W63
at least one drop half-way 70% (**right**, JP), more than one 50% (**wrong**, only JP); W63 "CH
carries" 20% (no); family "Switzerland's" 10% (no); W66 S percentile without CH above 15 (50%;
**wrong**, 11.9). CH's FWL share of W66's b_y near 40% (**right**, 38%).

## Caveats

- Seven countries; a six-country panel changes both the dose (demeaned over six) and the
  benchmark (relative to the other five), so a drop moves every remaining row's dose and outcome
  a little, not only removes rows. The secondary cells (rows dropped, seven-country benchmark
  kept) show the rows-only version; they agree in every reading (W63 JP -0.27 is the only one
  past the half-way line; W66 none).
- IAAFT draws on a six-country panel come from the same seed but a different per-country
  stream (one generator, markets in sorted order), so the IAAFT ranks are new draws. The W63
  shared-phase seed is #296's dose-A seed (6870); W63's S percentile 28.1 is new (wide-39 had S
  only for W66).
- The half-way rule reads t, not b: dropping DE halves W66's b only to -4.23 (t -0.94) because
  the remaining panel is noisier. Everything else inherits W63's and W66's caveats (BIS CPI
  vintage with DE and JP rebasing, 0.1 rounding, the stale rule, publisher A monthly-average yields).

## Count

No gate: **126 mechanisms, 29 tested by a strategy, none passed; gates unchanged.** One
`tries.md` note row.

Do not redo: leave-one-country-out of W63 or W66 as six-country panels with shifted, IAAFT and
shared-phase nulls; W66 or W63 without Switzerland. Rows-only drops and FWL country shares of
the true t are #293 panel-tdrop-1's (credited; reproduced here).

## Data size

No new download (0 bytes); `inflmemxc1.load()` (BIS CPI, publisher A long and short rates via P8 vintage).
Runtime 40 seconds (16 panels x 1,081 fits).

## Follow-up ideas (not run)

- **DEEPER**: Japan carries W63's lean (card's rule; drop JP: t -0.70 to -0.15). infl-memory-xc-1's drop of
  Japan's 1990-1998 outcome years moved t only to -0.64, so Japan's piece is later: an exact FWL
  attribution of Japan's W63 contribution by calendar year of return (as #296 did for W66's
  b_K), to see whether it is Japan's 2013-2016 QQE/negative-rate years or its 2022-2024 YCC exit.
- **WIDER**: power, not one country, limits this family (seven countries, about 205
  non-overlapping country-years). A W66-style uncertainty dose on quarterly CPI (AR residual SD
  of quarterly inflation over 40 quarters) would admit AU and NZ (quarterly CPI only) and give a
  nine-country relative panel; descriptive first (does the wrong-side lean survive more
  countries?), since W66 is dead and its mechanism counted. (k-market drops of past panel gates
  are #293 panel-tdrop-1's, not proposed here.)
