# p2-size-1: at matched size proposal 2 is not more powerful than the adopted panel rule (randomised S-rank match: 4.6-11.7 points behind at r = 1%; t-line match: -3.3 to +4.8, no material difference): keep the adopted rule

Methods lane `p2-size-1`, 2026-12-07 (UTC; small DEEPER, descriptive, no new fit). Branch
`p2-size-1` (from `main` 330df05), PR #355. From panel-power-1's (#348) first follow-up. Research
only: no strategy, no gate, **nothing re-scored, no verdict or count change, nothing adopted**.
No download, no new draw: panel-power-1's stored per-draw summaries (PS, 1,000 draws per design).

- Card [`cards/p2-size-1.md`](cards/p2-size-1.md), pushed before any number (108c9ef).
- Code `research/lib/p2size1.py` (reuses `panelpower1.load_cell` / `rules`), offline tests
  `tests/test_p2size1.py` (3), pushed before the run. Table
  [`results/p2-size-1.md`](results/p2-size-1.md), every number in `results/p2-size-1.json`.

## Question

panel-power-1 found #284's proposal 2 (b < 0, DK t <= -2, shifted rank <= 2 of 41, rank <= 2 of 41
among the first 40 nested S surrogates) passing more often than the adopted full rule (d) on W55 /
W56, but at a larger size (3.2-5.9% against 1.6-3.6% at r = 0). At the full rule's own size, is
proposal 2 more powerful?

## Method (the card's, as run)

Reference size s_d = the full rule's rate at r = 0 on each design's 1,000 PS draws (2.7 / 1.6 /
3.1 / 3.6% on W39 / W55 / W56 / W53). The full rule cannot be loosened from the stored summaries,
so proposal 2 is moved to s_d:

- **Main (fm), randomised S-rank cut:** pass if S rank < m*, with probability q if S rank = m*,
  m* and q set so the r = 0 rate equals s_d exactly; power as the exact expectation. W39 m* 2,
  q 0.444; W55 1, 0.889; W56 2, 0.053; W53 1, 0.947.
- **Secondary (fc), stricter t line:** rank cut 2 kept, t <= -c with the smallest c on a 0.01
  grid whose r = 0 rate is <= s_d: c 2.21 / 2.91 / 3.39 / 3.08 (sizes 2.6 / 1.5 / 3.1 / 3.6%).

## Result (PS, predicted side, % of 1,000 draws; Delta = matched proposal 2 - full rule, paired SE)

| Design | size (d) | (d) at r 0.5 / **1** / 2% | fm at r 0.5 / **1** / 2% | Delta fm at **1%** (SE) | fc at r 0.5 / **1** / 2% | Delta fc at **1%** (SE) |
|---|---:|---|---|---|---|---|
| W39 | 2.7 | 32.4 / **54.5** / 85.8 | 27.9 / **49.9** / 80.2 | **-4.6** (0.9) | 28.9 / **51.8** / 82.9 | -2.7 (0.8) |
| W55 | 1.6 | 23.8 / **43.2** / 69.9 | 18.0 / **31.5** / 51.1 | **-11.7** (1.2) | 21.2 / **39.9** / 66.6 | -3.3 (1.0) |
| W56 | 3.1 | 18.1 / **31.5** / 51.4 | 14.6 / **25.8** / 45.6 | **-5.7** (1.1) | 22.2 / **36.3** / 56.7 | +4.8 (1.0) |
| W53 | 3.6 | 22.7 / **35.8** / 58.3 | 18.5 / **29.1** / 47.7 | **-6.7** (1.1) | 25.2 / **37.1** / 58.5 | +1.3 (0.9) |

Delta fm at r 0.5 / 2%: -4.5 / -5.6 (W39), -5.8 / -18.8 (W55), -3.5 / -5.8 (W56), -4.2 / -10.6
(W53). Delta fc at r 0.5 / 2%: -3.5 / -2.9, -2.6 / -3.3, +4.1 / +5.3, +2.5 / +0.2.

## Reading (by the card's rules)

1. **Recommend proposal 2: no.** No main design gains 5 points on either matching.
2. **Main matching: full rule more powerful** (card rule 2): Delta <= -5 on W55 (-11.7) and W56
   (-5.7), W39 -4.6, W53 -6.7. proposal 2's raw gain in #348 (+6.1 to +6.6 points on W55 / W56)
   was its larger size: cut back to the full rule's size by its own S rank, it loses.
3. **Secondary matching: no material difference** (-3.3 to +4.8; W56 +4.8, just below the
   5-point line). The two matchings give different readings, so by card rule 4 the size of the
   gap is **fragile**: how proposal 2 is cut back matters more than the rule itself. Both
   readings keep the adopted rule.
4. **Verdict: keep the adopted full rule; proposal 2 is dropped as a power improvement.** No rule
   change, nothing re-scored.

A possible reason the two matchings differ (a guess, not checked, not carded): the S rank among
only 40 surrogates is coarse (rank 1 of 41 is a one-sided cut of about 2.4%), so the randomised
match drops whole rank-2 draws whatever their t; a stricter t line drops the draws with the
weakest t first. On the slow-dose designs (W56, W53), where the nested S null is wide (median 95%
abs t 3.6 / 3.1 at r = 0, #348), a t line near 3.1-3.4 may do much of what the S kill does.

## Guess against result

Card: the full rule at least as powerful, Delta between -8 and +2 at r = 1%, reading 2 or 3
(**right on the reading** (main 2, secondary 3); **partly on the range**: main W55 -11.7 below
it, secondary W56 +4.8 above it).

## Limits

- Oracle matching on the same r = 0 draws it is judged on (MC SE of a size about 0.5 point); not
  a usable rule. PS only (PI not used); r = 0.5 and 2% shown, not scored.
- The full rule kept its own size; it cannot be loosened from the stored summaries (only its 95%
  S quantile is stored), so the comparison is at 1.6-3.6%, not at a common level across designs.
- panel-power-1's limits carry over (one outcome path per design, lag-0 linear link, W39's extra
  conditions left out, PS doses partly aligned with the real dose).

## Do not redo

Size-matched power of #284's proposal 2 against the adopted full panel rule on panel-power-1's
stored PS draws (W39, W55, W56, W53; randomised S-rank cut and stricter t line, matched to the
full rule's r = 0 size; r 0.5 / 1 / 2%).

## Follow-ups (not run)

- None needed for the rule choice. If a future lane revisits the S kill's cost (#348's widening
  null follow-up), the t-line matching here suggests a sharper t line plus a cheaper S check can
  match the full rule's power on slow-dose designs; that would need new nested S quantiles, not
  this cache.

## Rows in `tries.md`

One `note` row (the card's run), not counted as a try of a strategy or gate.
