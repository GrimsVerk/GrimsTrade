# sapower-1: at equal size most of the IAAFT rank's 18-point raw cost is t alone's oversize (7.0 / 0.5 points left: moderate in PS, cheap in PI); the S kill costs 0.2-2 points against t alone (the card's (b) - (c) is 0 by construction); the full rule stays weak (37-38%)

Methods lane `sapower-1`, 2026-12-03 (UTC; DEEPER, simulation, descriptive). Branch `sapower-1`
(from `main` 04b5347). From w73-power-1's (#322) first follow-up. Research only: no strategy, no
gate, **no verdict or count change, nothing adopted**. No new fit and no download: every number
comes from w73-power-1's cached per-draw statistics (PS / PI, 1,000 draws, tau 0-4, nested S
1,000).

Card [`cards/sapower-1.md`](cards/sapower-1.md) pushed before any number (e8a76ae); code
`research/lib/sapower1.py` pushed before the first run (91be5cb); run 2 (same cache and seeds, c943f5f) added the two carded
comparisons (h) - (e) and (b) - (e), which the first run's code had left out; all other numbers unchanged; offline tests
`tests/test_sapower1.py`. Table: [`results/sapower-1.md`](results/sapower-1.md).

## Question

w73-power-1's raw costs compare rules at different sizes: t alone is oversized (9.8 / 11.8% at
tau = 0), the other variants undersized (1.6-4.7%). At equal size, what does each part of W73's
rule (IAAFT rank, S kill, shifted family) cost in power?

## Method

- **Size adjustment (card):** one margin delta per rule shifts every t-based line by the same
  amount: b > 0 & t >= 2 + delta & [t > S 95% + delta if the rule has the S kill] & [ranks]. The
  rank parts stay pass/fail. delta_5 is set on the tau = 0 draws so that at most 50 of 1,000 pass
  (SA); SO ("oversize only") uses max(0, delta_5). For t alone, 2 + delta_5 is its null 5%
  critical value.
- **Reproduction:** at delta = 0 every rule reproduces w73-power-1's pass/fail draw by draw (the
  script stops otherwise).
- **MC SE:** paired SE with the lines fixed, and a bootstrap SE (1,000 resamples of the draws,
  tau 0 and tau > 0 jointly, delta_5 re-set each time; seed 7900, 7901), which is the one read.
  Holdout: lines set on one half of the draws and read on the other, averaged.

## Result (tau = 3 unless stated; PS / PI)

**Lines (delta_5):** t alone 2.48 / 2.77 (oversize removed); t + S 1.47 / 1.62, i.e. the S line
lowered by 0.53 / 0.38. The rank rules **cannot reach 5% by their t margin**: with only b > 0
and the ranks left, t + IAAFT passes 4.7 / 4.9% and t + both ranks 3.7 / 4.0% of the tau-0
draws. Their SA is that most permissive form, which drops both the t >= 2 floor and the S line;
so under SA (c) = (b) and (e) = (d).

| Rule (power %) | raw PS | SA PS | SA PI | raw PI | SA size PS / PI |
|---|---:|---:|---:|---:|---:|
| (a) t alone | 56.3 | **45.4** | **40.5** | 58.2 | 5.0 / 5.0 |
| (b) t + IAAFT | 38.1 | 38.4 | 40.0 | 39.7 | 4.7 / 4.9 |
| (c) t + IAAFT + S | 29.4 | 38.4 | 40.0 | 32.1 | 4.7 / 4.9 |
| (h) t + S | 31.6 | **43.4** | **40.3** | 33.2 | 5.0 / 5.0 |
| (d) t + both ranks | 36.4 | 36.7 | 38.0 | 37.8 | 3.7 / 4.0 |
| (e) full rule | 28.9 | **36.7** | **38.0** | 31.6 | 3.7 / 4.0 |

SA bootstrap SE of a rate: 1.5-1.6 points for the rank rules, 2.4-2.9 for t alone and t + S
(their lines move with the draws).

| SA cost at tau 3 (points, bootstrap SE) [holdout] | PS | PI | raw PS / PI |
|---|---:|---:|---:|
| IAAFT (a) - (b) | **+7.0 (2.9)** [+7.0] | **+0.5 (2.3)** [+2.2] | 18.2 / 18.5 |
| IAAFT on top of S (h) - (c) | +5.0 (2.9) [+5.0] | +0.3 (2.2) [+0.5] | 2.2 / 1.1 |
| S (a) - (h) | **+2.0 (1.3)** [+2.0] | **+0.2 (1.2)** [+1.9] | 24.7 / 25.0 |
| S (b) - (c), (d) - (e) | 0.0 (S line removed by SA) | 0.0 | 8.7 / 7.6, 7.5 / 6.2 |
| shifted (c) - (e) | **+1.7 (0.7)** [+1.7] | **+2.0 (1.0)** [+0.8] | 0.5 / 0.5 |
| t + S vs full (h) - (e) | +6.7 (3.1) [+6.7] | +2.3 (2.4) [+1.3] | 2.7 / 1.6 |
| t + IAAFT vs full (b) - (e) | +1.7 (0.6) | +2.0 (1.0) | 9.2 / 8.1 |

At tau 1, 2, 4 the SA costs have the same order (IAAFT PS 3.2 / 7.3 / 7.1, PI -0.6 / 1.8 / 1.4;
S (a) - (h) at most 2.8; shifted 0.9-2.2). SO (only oversized rules corrected) leaves every
undersized rule at its raw lines: SO costs equal the raw costs except where t alone enters
(IAAFT (a) - (b) 7.3 / 0.8; S (a) - (h) 13.8 / 7.3).

## Reading (by the card's rule, tau = 3)

1. **IAAFT rank: moderate (PS 7.0) vs cheap (PI 0.5); the cells disagree, the card reads the
   larger: moderate.** PS's 7.0 is 2.4 bootstrap SEs from zero and 0.7 SE above the cheap line,
   so "moderate" is not firm. Of the raw 18.2 / 18.5 points, 11.2 / 18.0 are t alone's oversize
   (size correction), not power loss. On top of the S kill, (h) - (c) is 5.0 / 0.3 (cheap at the
   card's <= 5 line; PS exactly 5.0; under SA (c) = (b), so this is t + S vs t + IAAFT, not IAAFT on top of S).
2. **S kill: cheap.** By the card's line (b) - (c) the SA cost is exactly 0, but only because
   the rank rules are already under 5% without the S kill and SA removes the S line; the
   informative comparison is t + S vs t alone at equal size: 2.0 / 0.2 points (cheap). The S
   kill's raw 6-9 points (and 25 against t alone) are size correction on these nulls: a sized
   S line (S 95% minus 0.38-0.53) loses almost nothing against t alone's sized 2.5-2.8.
3. **Shifted family: cheap** (1.7 / 2.0; raw 0.5). At SA it is compared without the S line and
   t floor, which is why it costs a little more than raw.
4. **Full rule at equal size: weak** (36.7 / 38.0% < 50%), and it cannot be made 5%-sized by its
   t margin (3.7 / 4.0% at most): the two rank cuts alone take it under 5%.
5. **Best sized variant:** t + S (43.4 / 40.3%). Against the full rule +6.7 points (2.2
   bootstrap SEs) in PS, +2.3 (1.0 SE) in PI: more than 2 SE in PS only, barely; the card's
   test is met in one cell, not robustly. Shown only; nothing proposed for adoption on one
   design. t alone at its own 5% line is the most powerful sized rule in PS (45.4) and ties in PI
   (40.5) on these S / IAAFT nulls, but it is sized here only because its line was set on this
   very null; on a real gate it needs the S null to set the line, which is what t + S does.

Guess against outcome: t alone's 5% line 2.4-2.6 (got 2.48 PS, 2.77 PI: PI above); IAAFT SA
cost moderate 5-10 (got 7.0 PS moderate, 0.5 PI cheap: half right); S SA cost moderate to
expensive (got 0.2-2.0, cheap: wrong, the S kill is nearly all size correction); shifted cheap
< 1 (got 1.7-2.0: cheap, but above 1); full rule SA 35-45% weak (got 36.7 / 38.0: right); t + S
best and within 2 SE of the full rule (best: right; within 2 SE in PI, 2.2 SE in PS).

**No verdict or count change:** W73 stays killed by R73; counts as on `main` after summary-19 and W79 (#332):
127 mechanisms, 29 tested by a strategy, none passed; 78 gates, five kill-only passes; bar
0.00079.

## Limits

- One design, one outcome, a lag-0 link, two surrogate null families; rates are conditional on
  them (as w73-power-1).
- The size adjustment moves only the t-based lines; the rank cuts (steps of 1/41) are not sized.
  Rules containing a rank cut therefore sit at 3.7-4.9% under SA, slightly favouring t alone and
  t + S (exactly 5.0%) in the comparisons.
- The sized lines are set on the same null draws they are read on; the bootstrap SE (2.3-3.1
  points for costs involving t alone or t + S) and the holdout (within 1.7 points of the
  in-sample SA costs at every tau) cover that. A real gate does not know its null's 5% t line;
  the SA numbers are an oracle comparison of power at equal size, not a usable rule.
- PS and PI disagree on the IAAFT cost by 6.5 points (SE about 3.7 for the difference): the
  shared-phase null makes the IAAFT rank cost more than the IAAFT null does, consistent with
  (not shown to be caused by) the IAAFT placebos matching PI's own null construction.

## Do not redo

Size-adjusted (equal 5% size, one t margin per rule) and oversize-only power of W73's rule
variants (t alone, t + IAAFT, t + IAAFT + S, t + S, t + both ranks, full rule) at planted lag-0
tau 0-4 on w73-power-1's PS / PI cached draws, with bootstrap and holdout SEs.

## Follow-ups (not run)

- DEEPER: size-adjust the rank cuts too (randomised rank cut, or the IAAFT / shifted p-value as
  a continuous margin) so every variant sits at exactly 5%; then re-read the IAAFT and shifted
  costs (now the rank rules sit at 3.7-4.9%).
- DEEPER: t + S with the S line at the S null's own 90% / 95% / 97.5% |t| (needs the nested S
  t's per draw, not stored by w73-power-1: one rerun of the cells storing them), to see whether
  a usable (not oracle) S line reaches t alone's sized power on this design.
- WIDER: the same size-adjusted comparison on #317's proposed second common-dose design
  (equal-weight world series, NW), joined with w73-power-1's WIDER follow-up.
