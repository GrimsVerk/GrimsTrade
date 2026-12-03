# w38-anatomy-2: W38's oversized DK t under shared-phase nulls comes from the real outcome panel meeting a dose with common timing, not from the dose alone and not from the war-adjacent rows; "resting on 1920-1921" is ordinary for its matched null by the card (86.7th percentile), at the edge post hoc (90.4th)

Lane `w38-anatomy-2` (2026-12-03, UTC; DEEPER methods lane, **descriptive only**; next-steps
14(g3), from panel-snull-2 #305, and 14(j3a), from w38-sweden-1 #301). No strategy, no backtest,
no gate, no re-scoring, no verdict change, no count change, no adoption decision. **W38 stays
failed** (jst-gates-1: t -1.88, rank 3 of 21). Card:
[`cards/w38-anatomy-2.md`](cards/w38-anatomy-2.md) (pushed before any number, 362848e). Code:
`research/lib/w38anatomy2.py` (pushed before the first run, 0b9394f; imports `panelsnull2`,
`paneldksize1`, `lomonull1`, `w38sweden1`, `paneltdrop1`, `panelnull`, `jstgates1`, copies
nothing), offline tests `tests/test_w38anatomy2.py` (8). Results:
[`results/w38-anatomy-2.md`](results/w38-anatomy-2.md) (the card's one run, 02:50 UTC),
[`results/w38-anatomy-2-posthoc.md`](results/w38-anatomy-2-posthoc.md) (post hoc, not carded).
No download (0 bytes); cached JST R6 and panel-snull-2's cached W38 draws; run time 157 s on one
core (post hoc about 1 minute).

**Reproduction.** W38 t -1.8753, 355 rows; panel-snull-2's 1,000 S draws regenerated from its
seed give its stored t's to 1e-12 and P(|t| >= 2) 18.8%; lomo-null-1's pool gives its 82 matched
fits (60 used). All three checks passed before any cell.

## Answer in five lines

1. **Card's label (g3): "outcome-panel driven, not the war rows alone".** W38's S doses on an
   iid outcome give P(|t| >= 2) 9.0% (R1 no: the dose with a 30-year, 2-lag DK panel is not
   oversized by itself; every dose family sits at 8.7-9.4% on iid outcomes, the short panel's own
   DK baseline). Without the war-adjacent rows (outcome years 1920, 1921, 1947) the S rate is
   still 16.5%, at the 31st percentile of 200 pseudo-episode drops of the same shape (10/50/90%
   15.2 / 17.6 / 20.3%; R2 no). The strict cell (also 1922-1924 out) gives 15.2% (26th percentile).
2. **What does it: the real outcome's common, slow structure meeting a dose whose markets keep
   their common timing.** On the real outcome: S 18.8%, S with independent phases per market (SI)
   10.1%, an iid dose 7.1%. With S doses: Gaussian common factor (c 0.38, the real mean pairwise
   correlation) 11.4%, independent AR(1) 0.5 12.6%, the real cross-sections in permuted calendar
   years 11.2%, each country's own years shuffled 9.7%. Each piece (common shocks, persistence)
   adds a little; only the real outcome with its year order adds the full 10 points.
3. **The dose's heavy tails play no part:** S with normal-score values (Sg) gives 18.7% on the
   real outcome (S 18.8%). The war years' extreme consumption swings, kept as values in S, are
   not the cause.
4. **(j3a) Card's read: "ordinary".** True E2 (best calendar-adjacent pair of outcome years) is
   58.0% of b, 1920-1921, as w38-sweden-1 found. Among the 60 matched null fits (lomo-null-1's
   pool), 52 lie strictly below: percentile 86.7; 13% of null fits put at least 58% of b on some
   adjacent pair (null 50/90% 45 / 62%). All 82 matched: 89.0; without the two surrogates with
   |corr| > 0.5 to the real dose: 86.2; top-2 years (not adjacent): 73.3.
5. **Post hoc (not carded): at the edge.** Against 197 of panel-snull-2's S draws with matched
   |t| (x1.25 window) the true E2 is at the 90.4th percentile (10% of draws at or above), just past
   the card's 90 line. As for lomo-null-1's market concentration (91st percentile), W38's episode
   concentration is high but within reach of its nulls. What is specific is the episode itself:
   null fits put >= 1/3 of b on 1920 + 1921 in 11 of 60 (S matched: 31 of 197), and the true
   fit's 58% there is above all 60 (a statistic chosen from the true fit: no line read on it).

Nothing here changes a verdict or a count: W38 stays failed; no gate is re-scored.

## Part 1 table (P(|t| >= 2) in %, 1,000 draws per cell, Monte Carlo SE about 1)

| outcome | S | SI | Sg | iid dose |
|---|---:|---:|---:|---:|
| O0 real | **18.8** | **10.1** (at the line) | **18.7** | 7.1 |
| O1 iid | 9.0 | 9.2 | 8.7 | 9.4 |
| O2 AR(1) 0.5 | **12.6** | **11.5** | **12.4** | - |
| O3 Gaussian common factor (c 0.38) | **11.4** | 8.9 | **11.0** | - |
| O4 own years shuffled | 9.7 | 9.4 | 9.7 | - |
| O5 calendar years permuted (rows 305-330) | **11.2** | 9.7 | 9.6 | - |

Bold: the card's "oversized" (>= 10%). S 95% |t|: 2.88 (O0), 2.37 (O1), 2.51 (O3), 2.70 (O2).
Read: S (shared timing) is the only dose column that reaches 18.8%; Sg (no dose tails) matches
it; SI and the iid dose on the real outcome sit at or near the iid-outcome baseline (about 9%).

## Reading

- **The short DK panel is part of the floor, not the excess.** On an iid outcome every dose gives
  8.7-9.4% (not 5%): Driscoll-Kraay with 2 lags on 30 outcome years is a little oversized
  everywhere. The card's line is 10%, so this counts as "not oversized", but it is close (within
  one SE for three of four dose families).
- **The excess (about 10 points above that floor) needs both sides:** the real outcome with its
  year order (O5 and the synthetic outcomes reach only 11-13%) and a dose whose markets move
  together with their real leads and lags (SI 10.1% on the real outcome). This is panel-dk-size-1's
  finding for W53 (S 36.5% vs SI 7.5% on the real outcome), here on a short annual panel with
  equity returns: the outcome's slow common episodes (the 1920s, the Depression) line up with a
  common-timing dose in many ways, and 30 years with 2 DK lags cannot see that slow common score.
- **Not the war rows.** Dropping 1920, 1921 and 1947 lowers the rate by 2.3 points, less than a
  typical random drop of the same shape (benchmark median 17.6%, so a drop of 1.2 points; the war
  drop is at the 31st percentile). The excess is spread over the interwar years, not held by the
  post-war episode, although that episode holds 58% of the true b. So the two items have
  different answers: the true slope leans on one episode; the null's oversizing does not.
- **The 1920-1921 lean is high but not beyond what matched null fits do** (card: 86.7th
  percentile, "ordinary"; post hoc 90.4th against matched S draws, at the line). Most null fits'
  best pair is in the Depression (1929-1931: 30 of 60) or 1920-1921 (8 of 60): those outcome
  years carry large cross-sections in any fit of this panel.

## Guess against result

Card guesses: S x O1 near nominal 5-9% (70%; **yes**, 9.0%, at the top of the range); S x O3 near
nominal (55%; **no**, 11.4%); O5 oversized (55%; **yes**, 11.2%, just); label "war-panel" 40%,
"outcome-panel, not the war rows alone" 45%, "dose" 15% (**the 45% one**). Part 2: true E2 about
58% (90%; **yes**, 58.0%); "ordinary" 55% (**yes**, 86.7); null fits leaning >= 1/3 on 1920-1921
in 30% or more of fits (50%; **no**, 18%).

## Limits

- One outcome path (the real one) for O0, N1, N2; the synthetic outcomes are stylised (Gaussian,
  one AR coefficient, one factor share with unit loadings). The controls stay the real trailing
  returns in every synthetic cell (`out_y`), so they do not track the synthetic outcome's own lags.
- O5 drops rows whose source year is missing for that country (305-330 rows instead of 355).
- The card's bridge (E2 of every S draw against its own b) is not informative: shares against a
  b near 0 are unstable (median E2 86% for |t| < 2 draws); it is shown in the results and
  replaced by the post hoc matched version.
- Part 2's pool mixes 3 shifts and 57 shared-phase surrogates (lomo-null-1's cap sample); E2 is a
  max over 27 adjacent pairs, so it is upward-biased for every fit alike (the comparison is like
  with like).
- The 1920 + 1921 share has no fair null: the years were chosen from the true fit.

## Size and data

No download (0 bytes); cached JST R6 and panel-snull-2's `W38-S.npz` (read only, for the check).
One process, light; 157 s for the card's run.

## Rows in `tries.md`

Three `note` rows (Part 1, Part 2, the post hoc matched S null), none counted as a try of a
strategy or gate.

## Next

1. **Do not redo**: W38's S doses (panel-snull-2's draws) against iid / AR(1) 0.5 / Gaussian
   common factor / own-years-shuffled / calendar-permuted outcomes with S, SI, normal-score and
   iid dose columns; W38's S null without 1920, 1921, 1947 (and 1920-1924, 1947) with a
   pseudo-episode benchmark; the E2 episode null on lomo-null-1's pool and on matched S draws
   (this lane).
2. **DEEPER (method)**: the iid-outcome floor of 8.7-9.4% says DK with 2 lags on 30 years is
   oversized by itself; a small-T correction (fixed-b critical values for the Bartlett kernel, or
   a t with T - 1 degrees of freedom) simulated on W38's and W39's designs, card first, would say
   whether the S-null kill condition is needed on top of it for short annual panels.
3. **WIDER**: the same outcome-swap diagnosis (S vs SI, iid vs real outcome) for W50 and W63
   (11.0% each in panel-snull-2), to see whether "real outcome x common-timing dose" is the
   general source of the S-null excess outside the BIS panels.
