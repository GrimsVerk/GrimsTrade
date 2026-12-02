# w38-sweden-1: Sweden's weight in W38 is joint (its dose and its returns together), from co-movement, and sits mostly in two years (outcomes 1920-1921); the card's data rule reads 'data quirk' (Sweden's 1919 jump; post hoc the same jump is in five other countries)

Lane `w38-sweden-1` (2026-12-02, UTC; DEEPER methods lane, **descriptive only**; follow-up 1 of
lomo-null-1, PR #298, after panel-tdrop-1, #293). No strategy, no backtest, no gate, no new
verdict, no count change, no adoption decision. **W38 stays failed** (jst-gates-1: t -1.88,
rank 3 of 21). Card: [`cards/w38-sweden-1.md`](cards/w38-sweden-1.md) (pushed before any number,
9e95b75). Code: `research/lib/w38sweden1.py` (pushed before the first run, 5c93112), tests
`tests/test_w38sweden1.py` (4, offline: the reading rule, the below-half share, FWL residuals
matching `paneltdrop1.fwl_split` and the exact anatomy identity, top shares / jumps / main
source). Results: [`results/w38-sweden-1.md`](results/w38-sweden-1.md) (the card's one run,
22:48 UTC); post hoc context: [`results/w38-sweden-1-posthoc.md`](results/w38-sweden-1-posthoc.md).
No download (0 bytes); the run takes seconds. W38 **reproduced** (t -1.875, 355 rows, Sweden's
FWL share 51.2%).

**Question.** W38's true t rests on Sweden (51% of b; in all 8 halving pairs; pair-halving share
at the 91st percentile of its matched null, lomo-null-1). Is Sweden's weight in its dose (the
JST `rconsbarro` consumption cycle; W38 does use `rconsbarro`, verified in
`jstgates1.cons_dose`), in its outcome (its equity excess returns), or only in the two together?
Is it a data quirk, or a few years?

## Answer in five lines

1. **Card's line: "joint (alignment)".** Replacing Sweden's dose by 200 IAAFT surrogates of
   itself takes Sweden's contribution below half its true value (against the true b) in **87.0%**
   of draws; replacing Sweden's return series likewise does so in **95.5%**. Both pass the 75%
   line: neither series alone carries the weight; it needs Sweden's actual consumption path and
   its actual returns aligned. The median t falls to -0.99 (a) and -1.01 (b), about the
   drop-Sweden t (-0.97); 4% (a) and 1% (b) of draws reach the true t.
2. **Anatomy (exact): co-movement, not leverage.** Sweden's contribution is 7.2 x the mean
   country's; in logs 78% of that comes from its within-country correlation (r -0.55 against the
   mean country's -0.12), 20% from its larger dose variance (Sx 2.2 x the mean, partly its 30 rows
   against a mean of 25.4) and 2% from its return variance (Sy 1.1 x). Norway has the same
   correlation (r -0.57) with half Sweden's dose variance (29% of b).
3. **A few years: "a few years".** Sweden's top 1 / 3 / 5 outcome years carry 36% / 76% / 96% of
   its contribution: outcomes **1921 (36%) and 1920 (25%)**, then 1931 (14%). The dose behind
   1920-1921 is Sweden's 1919-1920 consumption cycle (z +2.7 and +3.1, its two largest), followed
   by log excess returns of -0.26 and -0.30. Without Sweden's top-3 rows t is -1.22 and Sweden
   holds 16% of b. The other countries with b's sign have top-3 shares of 67% (NOR) to over
   100% (median 97%): with about 25 rows per country, few years carry each country's part.
4. **Card's line: "data quirk"** (the 1919 jump falls in a top-3 dose year). Post hoc, not
   carded: the same 1919 jump appears in NOR, DNK, DEU, GBR, NLD, so it looks like a shared
   post-WWI episode. Details: no country's `rconsbarro` is flagged smoothed or stale by `smoothscreen1`
   (all 14 "raw" on 1880-1946). Sweden has only 2 jumps (|dlog c| > 4 robust SD; 1919 +0.18,
   1946 +0.20), fewer than most (DEU, DNK, GBR, NLD, NOR 5 each). The card's literal rule fires
   because the 1919 jump is a dose year of Sweden's top-3 years (1919, 1920, 1930). Post hoc: the
   same 1919 rebound appears in Norway (+0.21), Denmark (+0.22), Germany (+0.18), Britain (+0.14)
   and the Netherlands (+0.28); Sweden's path 1913-1923 (1913 = 100: 89 in 1917, 111 in 1919, 114
   in 1920, 99 in 1921) has the shape of Norway's and Denmark's. It looks like the post-WWI
   consumption rebound and the 1920-1921 bust, not a level break of Sweden's series alone; these
   checks cannot rule out a source quirk shared by the Nordic series.
5. **The episode carries W38, not only Sweden (post hoc).** Outcome years 1920-1921 hold 58% of
   the true b across all countries (1921 39%: SWE 19%, NOR 13%; 1920 19%: SWE 13%, GBR 10%).
   Without those two outcome years in every country t is -0.89 (Sweden then holds 65% of the
   smaller b); without only Sweden's 1920 and 1921 rows, -1.55. Sweden's weight is the strongest
   instance of a post-WWI boom-bust that W38's slope leans on.

Nothing here changes a verdict: W38 stays failed (t and rank); counts unchanged.

## Cells (a) and (b)

True b -0.02358, t -1.88; Sweden c -0.01207 = 51.2% of b; half line 25.6% of the true b.

| Family | draws | t 5/50/95% | t <= true t | not halved (t <= true t / 2) | Sweden c / true b, 5/50/95% | below half (p) |
|---|---:|---|---:|---:|---|---:|
| (a) Sweden's dose by IAAFT (seed 3801) | 200 | -1.75 / -0.99 / -0.38 | 4% | 55% | -27% / 4% / 35% | **87.0%** |
| (b) Sweden's returns by IAAFT (seed 3802) | 200 | -1.51 / -1.01 / -0.51 | 1% | 62% | -22% / 2% / 25% | **95.5%** |
| (b') same draws, outcome only (shown) | 200 | -1.40 / -0.78 / -0.18 | 0% | 34% | -35% / -8% / 23% | 96.0% |

Rows stay 355 in every draw. Sweden's share against each draw's own b (shown, unstable near
b = 0): medians 7% (a), 5% (b). (b') replaces the outcome but keeps Sweden's real trailing
returns as controls; its t's sit closer to zero (median -0.78; reason not checked).

## Reading

- **Dose or outcome? Neither alone.** Both surrogate families remove most of Sweden's weight,
  as expected when the weight is co-movement (card's "expected case"). The exact anatomy agrees:
  the within-Sweden correlation of the residualised dose and return, not the size of either
  series, makes Sweden's share; its dose variance adds a fifth (in logs). A slightly larger p_b
  (95.5% vs 87.0%) says Sweden's returns of its own spectrum less often reproduce the weight than
  its dose does; with 200 draws (SE about 2-3 points) this is a small asymmetry, not a line.
- **Where the co-movement sits.** Two outcome years, 1920 and 1921, after Sweden's two largest
  consumption-cycle readings (1919-1920), carry 61% of Sweden's contribution (32% of b).
  Post hoc (not carded): the same post-war rebound-then-bust shows in Norway and Denmark (and in
  the panel's 1921 outcome year generally); lomo-null-1's "more concentrated than its null"
  (91st percentile) may then reflect one historical episode in which Sweden had the largest dose
  swing. These checks cannot rule out a source quirk shared by the Nordic series.
- **Data quirk?** By the card's literal rule, yes (the 1919 jump falls in a top-3 dose year). By
  the post hoc comparison, the jump is shared by five other countries of similar size and Sweden
  is otherwise among the cleanest series (2 jumps, raw screen). The rule did not foresee a
  common shock; it is reported as fired, with this context, and the guess "no quirk" counts as
  wrong.

## Guess against result

The card guessed: "joint (alignment)" (65%; **yes**). Median t under (a) and (b) between -1.2
and -0.6 (60%; **yes**: -0.99, -1.01). Main source co-movement (55%; **yes**, 78%). "A few years"
(60%; **yes**, 76%), around 1920-1922 or 1930-1932 (**yes**: 1921, 1920, 1931). "No quirk
found" (65%; **no** by the literal rule: the 1919 jump, shared with five countries).

## Limits

- IAAFT breaks Sweden's alignment with the other countries (common shocks) as well as with its
  own other series; part of what goes is Sweden's share of the common 1920-1921 episode.
- (b) moves Sweden's trailing-return controls with the outcome; (b') shows the outcome-only
  variant (shown: 96.0%).
- One fit (W38's); the top-3 shares have no null beyond the other countries' benchmark, which
  shows that few-year concentration is normal at about 25 rows per country.
- The (c1) jump rule is per country (robust SD of its own changes); it does not separate a
  common shock from a source quirk. The post hoc table compares levels, not sources.
- DK t on a slow dose can be oversized (panel-cycle-1, panel-dk-size-1): t's here are read as
  relative moves of the same statistic.

## Size and data

No download (0 bytes): cached JST R6 (`rconsbarro`, `eq_tr`, `bill_rate`, `eq_dp`, `cpi`). One
process; the card's run and the post hoc run take seconds.

## Rows in `tries.md`

Four `note` rows (cells (a)/(b), (d), (c1)/(c2) of the card's run, and the post hoc context),
none counted as a try of a strategy or a gate.

## Next

1. **Do not redo**: W38 with Sweden's dose or return series replaced by 200 IAAFT surrogates of
   itself; the exact FWL anatomy (co-movement / dose / outcome leverage) of Sweden's share; the
   `rconsbarro` jump and smoothing screen for the 14 W38 countries 1880-1946; Sweden's
   contribution by year (this lane).
2. **DEEPER**: an episode null for W38: how often does a 2-outcome-year window carry >= 58% of b
   in W38's own shifted-dose and surrogate fits with matched |t| (lomo-null-1's pool)? It would
   say whether "rests on 1920-1921" is unusual, as lomo-null-1 did for markets.
3. **WIDER**: the same anatomy (co-movement vs dose / outcome leverage, and top-3 years) for the
   carrier markets of the other mid-t panel gates (W54 Ireland, W55 New Zealand, W66 Germany,
   W41 Japan + New Zealand), to see whether one episode carries each.
