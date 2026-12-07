# panel-power-1: the adopted panel rule is underpowered at partial R^2 1% (full rule 32-55% on W39 / W55 / W56, 36% on W53); (post hoc) most of the gap to t alone is t's oversize, and the S kill's own null widens with a true link

Methods lane `panel-power-1`, 2026-12-07 (UTC; DEEPER, simulation, descriptive; desktop cache).
Branch `panel-power-1` (from `main` f33a2f1), PR #348. From Lane queue 14(g1) and shift-wave-2's
(#342) power follow-up. Research only: no strategy, no gate, **nothing re-scored, no verdict or
count change, nothing adopted**. No download (0 bytes); per-draw summaries (2.9 MB) in the local
cache (`panel-power-1/`).

- Card [`cards/panel-power-1.md`](cards/panel-power-1.md), pushed before any number (96efbb9).
- Code `research/lib/panelpower1.py` and offline tests `tests/test_panelpower1.py` (7), pushed
  before the run (bc636bf) with the code check
  [`results/panel-power-1-check.md`](results/panel-power-1-check.md); report module
  `research/lib/panelpower1_report.py`. Design loading copied from shift-wave-2's
  `shiftwave2.load` (attributed in the code).
- Tables: [`results/panel-power-1.md`](results/panel-power-1.md), every number in
  `results/panel-power-1.json`. One run, no cell cut; N_IN = 1,000 nested S draws (the timing
  check projected 0.14-0.20 s per draw), so W53 ran too (PS, as carded; its PI cell also ran,
  **beyond the card**, shown as such).

## Question

Many panel gates have failed. Is that because their mechanisms are dead, or because the adopted
rule (b < 0, DK t <= -2, rank <= 2 of 41 among 40 shifted calendars, rank <= 2 of 41 among 40
per-market IAAFT surrogates, and #284's kill: abs t above the 95% abs t of a shared-phase S null
of the gate's own dose) cannot see a realistic effect on these designs?

## Method (the card's, as run)

- **Designs:** the real rows, outcome, controls, DK lags and shifts of W39 (JST annual, 16
  countries, 1,285 rows, DK 2, k 5..44 years), W55 and W56 (21 / 18 markets' 12-month relative
  USD return, quarterly, 2,500 / 2,615 rows, DK 6, k 13..52) and W53 (3,114 rows). All
  outcomes are one-year returns.
- **Planted link:** every row of every fit (k = 0, the 40 shifted calendars, the 40 IAAFT and
  the 1,000 nested S fits) gets y' = y + beta x D(i, d), D the draw's dose at the row's own
  period (lag 0). Exact and cheap by Frisch-Waugh: b and the DK variance are linear / quadratic
  in beta (tested against `gatenull5.dk_t` on the explicit y' to 1e-9; code check max diff
  4e-13).
- **Effect size:** per draw, beta gives the planted term partial R^2 r against the real outcome
  net of the k = 0 controls and dummies; r 0, 0.25, 0.5, 1, 2, 4%. In Sharpe-like units a
  linear one-year timing position per market has an annual information ratio of about 0.050,
  0.071, 0.100, 0.140, 0.196 (r 0.25-4%), before costs. In outcome units a 1-SD dose moves the
  one-year relative return by sqrt(r / (1 - r)) x the residual SD: at r = 1% 1.25, 1.34 and
  1.43 percentage points on W55, W56, W53 (residual SD 12.5, 13.4, 14.3) and 0.021 in log-return units (about 2.1 percentage points) on W39 (residual SD 0.21, one-year
  log excess return).
- **Cells:** PS (main) = shared-phase surrogates of the real dose on the earlier lanes' streams,
  1,000 draws (r = 0 reproduces their stored t to 3e-14); PI = independent-phase surrogates
  (#284's SI streams, reproduced to 7e-16; W39 a lane seed), 500 draws; PB = the real dose
  after removing the real fit, one world, r 0..6% by 0.05%.
- **Rules:** (a) t alone; (b) + shifted rank; (c) + IAAFT rank; (d) **full rule** = (c) + S
  kill; (e) t + S kill; (f) #284's proposal 2 = (b) + rank <= 2 of 41 among the first 40 nested
  S. W39's halves, no-suspect and bootstrap conditions left out (upper bound).

## Result (PS, predicted side, % of 1,000 draws; MC SE <= 1.6)

| Design | r = 0 (size) a / d | (a) t alone at r 0.5 / **1** / 2% | (d) full rule at r 0.5 / **1** / 2% | (e) t + S kill at 1% | (f) proposal 2 at 0 / 1% | MDE of (d): 50% / 80% | mean t at 1% |
|---|---|---|---|---:|---|---|---:|
| W39 | 3.5 / 2.7 | 39.4 / **64.6** / 91.0 | 32.4 / **54.5** / 85.8 | 58.2 | 3.2 / 56.6 | 0.88% / 1.79% | -2.48 |
| W55 | 8.6 / 1.6 | 48.6 / **68.3** / 88.6 | 23.8 / **43.2** / 69.9 | 44.9 | 3.8 / 49.8 | 1.22% / 2.86% | -2.75 |
| W56 | 18.2 / 3.1 | 53.7 / **68.3** / 86.0 | 18.1 / **31.5** / 51.4 | 32.1 | 4.9 / 37.6 | 1.92% / 3.78% | -3.16 |
| W53 | 17.2 / 3.6 | 50.0 / **63.4** / 85.4 | 22.7 / **35.8** / 58.3 | 36.5 | 5.9 / 41.9 | 1.59% / 3.44% | -2.89 |

Stage costs at r = 1% (points, paired SE 0.5-1.4): shifted (a) - (b) 4.0 / 5.5 / 6.2 / 6.7;
IAAFT (b) - (c) 2.6 / 7.2 / 5.7 / 3.8; **S kill (c) - (d) 3.5 / 12.4 / 24.9 / 17.1** (W39 / W55 /
W56 / W53). Leak-free draws (abs corr with the real dose < 0.3; 918 / 681 / 637 / 549) give the
full rule 54.1 / 42.6 / 28.4 / 30.1% at r = 1%, within 0-6 points of all draws.

**PI** (independent timing per market): full rule at r = 1% 91.6 (W39), 50.6 (W55), 44.6 (W56),
53.6% (W53, beyond the card); S kill cost 1.4 / 10.2 / 16.2 / 13.6 points. W39's dose is not
demeaned across countries, so its shared-phase surrogates carry a common component that its
independent-phase ones lack: at the same r the mean t is -2.48 in PS against -3.91 in PI. On the
quarterly designs (demeaned by period) PS and PI give similar mean t (-2.75 / -3.04 on W55).

**PB** (the real dose, one world): the full rule passes from r = 0.65% (W39), 1.90% (W55),
1.65% (W56), 2.75% (W53); t alone from 0.65 / 0.75 / 0.40 / 0.70%. The real fits themselves have
partial R^2 0.00% (W39, wrong sign), 0.35% (W55), 0.48% (W56) and 1.24% (W53, t -2.71): W53's
observed effect sits below the 2.75% its own dose needs, consistent with its S-kill fail in #284.

## Reading (by the card's rules)

1. **Underpowered at realistic sizes: yes** (card rule 1: 2 of 3 main designs below 50% at
   r = 1%). Full rule at r = 1%: W39 54.5% (adequate), W55 43.2% (weak), W56 31.5% (weak); W53
   35.8% (weak). The rule finds r = 1% (an information ratio of about 0.10 per market-year) about one time in
   three on W56 and W53 (31.5 / 35.8%), 43% on W55; 80% power needs r of 1.8% (W39) to
   3.8% (W56), an information ratio of 0.13-0.19.
2. **Costs** (card rule 2, raw, PS): W39 every stage cheap (<= 4 points). W55 shifted and IAAFT
   moderate (5.5, 7.2), **S kill expensive (12.4)**. W56 shifted and IAAFT moderate (6.2, 5.7),
   **S kill expensive (24.9)**. W53 shifted moderate (6.7), IAAFT cheap (3.8), **S kill expensive
   (17.1)**. PI gives the same labels except W56's shifted cost (4.8 in PI: cheap; PS read,
   moderate); PI's S kill costs 1.4 (W39), 10.2 (W55), 16.2 (W56).
3. **Proposal 2: sized (3.2-5.9% at r = 0; W53 exactly at the 5.9% line) and +6.6 / +6.1 points
   over the full rule on W55 / W56 (W39 +2.1), so by the card's letter it is proposed** (not
   adopted). Caveat that weakens it (strict reading): its gain appears to come mostly from its larger
   size, not from better discrimination; the lead's review checked this post hoc (S rank 1 of 41,
   about one-sided 2.4%: sizes 1.8 / 3.0 / 3.8% against the full rule's 1.6 / 3.1 / 3.6%, power
   at r = 1% 35.4 / 25.1 / 30.7% against 43.2 / 31.5 / 35.8% on W55 / W56 / W53). Rank <= 2 of 41 among S surrogates is a one-sided test at
   about 4.9%; the S kill is a two-sided 95% line, a one-sided test at about 2.5%. At r = 0 (f)
   passes 4.9 / 5.9% on W56 / W53 against (d)'s 3.1 / 3.6%. A size-matched comparison (first
   follow-up) should come before the lead weighs it.
4. **What this implies, and what it does not** (card rule 4): a failed panel gate is weak
   evidence against its mechanism for effects below the rule's MDE (here r about 1-2% at 50%
   power). It says little about effects of r 0.25-1% (an information ratio of 0.05-0.10 per
   market), which the full rule misses in 45-88% of PS draws on these designs. **No past verdict
   changes** (old records are not re-scored; a fail stays a fail), no count change, no rule
   change by this lane. Nothing here says any failed mechanism is real.

## Why: the design, more than the rule (post hoc, not on the card; same stored draws)

- **t alone is not a usable comparator:** it passes 8.6-18.2% of null draws on W55 / W56 / W53
  (#284's oversize). Judged against a fixed line set on the same cell's null draws (an oracle:
  the design's true null known), t alone at one-sided 2.5% has power at r = 1% of 55.8 (W39),
  50.8 (W55), 44.2 (W56) and 39.8% (W53); at one-sided 5%, 71.8 / 59.9 / 49.4 / 46.1%. So even a
  perfectly sized t test sees r = 1% at most about half the time on the quarterly designs, at the
  S kill's 2.5% level.
- **The ranks cost little once the S kill is in:** (e) t + S kill and (d) the full rule differ
  by 0.6-3.7 points at r = 1%.
- **The per-draw S null widens with the link:** the median nested S 95% abs t goes from 2.63 to
  2.96 (W55), 3.59 to 4.05 (W56) and 3.07 to 3.32 (W53) between r = 0 and 1%: shared-phase
  surrogates of a slow dose stay partly aligned with it and pick up part of the planted effect.
  That costs the kill 0-12 points against the oracle line at the same level on W55 / W56 / W53
  (W56 44.2 vs 32.1,
  W55 50.8 vs 44.9, W53 39.8 vs 36.5, W39 none). A real gate's S null is computed against the
  real outcome, so the same widening applies whenever the effect is real.

## Guess against result

Card: all three main designs weak at r = 1% (15-35%) (**partly**: W56 31.5 and W55 43.2 weak,
W39 54.5 adequate); MDE(50%) of the full rule about 2-4% (**wrong, lower**: 0.88-1.92%); t alone
30-55% at 1% (**wrong, higher**: 63-68%, oversized); S kill cheap on W39 (**right**, 3.5) and
moderate to expensive on W55 / W56 (**right**, 12.4 / 24.9); shifted cheap to moderate
(**right**, 4.0-6.7); IAAFT moderate (**partly**: 2.6-7.2); proposal 2 not proposed (**wrong
by the letter**: proposed, with the size caveat); PI kill cheap everywhere (**wrong**: cheap only
on W39, 10-16 points on the quarterly designs); PB full rule from r 1.5-3% (**right** for W55,
W56 and W53's 2.75; W39 0.65%).

## Limits

- One outcome path per design (the real one). The lagged-return controls (own excess 12 / 36
  months; W39's controls) keep their real values and are not moved by the planted term, which
  slightly overstates power. r is the planted term's variance share by construction; the sample
  partial R^2 of a draw averages about r, with the median below it. A lag-0 linear link only; a link at longer lags
  leaks more into the shifted calendars and would raise the shifted cost (w73-power-1's
  follow-up, still open).
- PS planted doses are surrogates of the real dose, so a slice of each draw stays aligned with
  the real dose and inherits part of the real outcome's real-dose fit (most for W53 / W56's slow
  doses); the leak-free rows bound that (0-6 points).
- Effect sizes are defined against the real outcome's residual SD on each draw's own dose; a
  surrogate with a different residual variance than the real dose gets a different beta for the
  same r.
- W39's extra conditions left out (its rates are upper bounds). PI has 500 draws (MC SE up to
  2.2). Raw costs compare rules at their own sizes; the oracle lines are post hoc.
- The information-ratio translation assumes a Gaussian linear timing position per market, before
  costs and ignoring cross-market correlation of the positions.

## Proposed (for the lead; nothing adopted)

- **Each new panel gate card states the rule's MDE on its own design** (PS at r = 1%, or the
  r at 50% power; `panelpower1.run` takes a few minutes per design), so a fail reads as "no
  effect of r above X" rather than "no effect".
- **Proposal 2** passes the card's bar by the letter; given the size caveat, the lane suggests
  the lead treats it as untested until the size-matched check below.
- **No change to the S kill is proposed:** it is what holds size on these designs (t alone
  8.6-18.2% at r = 0), and most of its raw cost is that size correction. Its extra cost from the
  widening null (up to 12 points on W56) is a candidate for a follow-up, not a reason to drop it.

## Do not redo

Power of the panel rule stages (t alone, + shifted, + both ranks, full rule with nested S 1,000,
t + S kill, #284's proposal 2) against a planted lag-0 slope of partial R^2 0-4% on the real
designs of W39, W55, W56 and W53, PS (1,000 draws) and PI (500), plus the PB anchor on the real
doses (r 0-6% by 0.05%).

## Follow-ups (not run)

- **DEEPER:** size-matched power of proposal 2 against the full rule (set each rule's line so
  both pass 2.5% of the r = 0 draws; sapower-1's method on these stored draws, no new fit).
- **DEEPER:** the S kill's widening null: compute the nested S null of the draw's dose against
  y with the planted term partialled out (or against an outcome bootstrap) and price the
  difference; tells whether a cheaper kill keeps the size.
- **DEEPER:** links at lags 4 and 8 quarters (and a 12-month moving-average link) on W55 / W56,
  to price the shifted family when the link reaches the earlier calendars.
- **WIDER, beyond the card (the card excluded pooling from this lane's options):** an evidence
  tally across the failed panel gates: with power about 0.3-0.55 per gate
  at r = 1%, the chance that ten independent gates with r = 1% all fail is small; a carded
  pooled reading (not a re-scoring) would say which effect sizes the run of fails excludes.

## Rows in `tries.md`

Two `note` rows (the card's run; the post hoc oracle-line and S-widening lines), none counted as
a try of a strategy or gate.
