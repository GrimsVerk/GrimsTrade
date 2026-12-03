# w73-power-1: W73's full rule is weak at a planted t of 3 (29-32%); the S kill costs 6-8 points (moderate), the shifted family under 1 point (cheap), the IAAFT rank about 18 points over the oversized t alone

Methods lane `w73-power-1`, 2026-12-03 (UTC; DEEPER, simulation, descriptive). Branch
`w73-power-1` (from `main` b4d614f). From common-dose-size-1's (#317) first follow-up. Research
only: no strategy, no gate, **no verdict or count change, nothing adopted**. No new download
(W73's cached ALFRED vintages and French returns).

Card [`cards/w73-power-1.md`](cards/w73-power-1.md) pushed before any number (57bd3c4); code
`research/lib/w73power1.py` pushed before the first run (e3e4286; only a 5-draw timing check
before it, no rates); offline tests `tests/test_w73power1.py`. Tables:
[`results/w73-power-1.md`](results/w73-power-1.md) (PS, PI) and
[`results/w73-power-1-pb.md`](results/w73-power-1-pb.md) (PB).

## Question

#317 showed W73's full rule (b > 0, DK t >= 2, shifted rank <= 2/41 over k = 13..52, IAAFT rank
<= 2/41, t above the nested S null's 95% |t|) keeps its size on W73's rows (1.6-2.1%). What does
each part cost in power when the common dose truly moves the outcome: the #284 S kill, the
shifted family, the IAAFT rank?

## Method

- **Planted link:** every row (market i, month m) of every fit (k = 0, the 40 shifted calendars,
  the 40 IAAFT and 1,000 S surrogate fits) gets y' = y + beta x D(m), D on W73's filled grid at
  the row's own month (lag-0 link). beta_tau = tau x se_B, se_B = 21.061851 / 3.419069 = 6.160
  (W73's real DK SE of b). Planting adds exactly beta to b at k = 0 and leaves the k = 0 SE
  unchanged (tested offline), so a draw's k = 0 t rises by beta / se_draw.
- **PS / PI (main):** D = #317's S / IAAFT outer doses of B (seeds 7600 / 7601, 1,000 draws),
  #317's inner seeds, N_IN = 1,000 nested S draws (the timing check projected about 8 minutes
  per cell with 2 single-thread processes, so the card's N_IN = 1,000 held). tau 0, 1, 2, 3, 4.
- **PB (anchor, one world):** D = the real B; W73's observed fit removed first (y0 = y - b_hat x
  B(m)), then beta_tau x B planted, tau 0..6 by 0.25 and 3.419069; W73's own seeds (PB starts
  from a conditional null: b = 0 exactly on the real B, so tau 0 has t = 0 by construction; a
  single world, not a random null).
- **Reproduction:** tau = 0 equals #317's stored draws (largest |diff| in t, S 95%, IAAFT t,
  shifted t: 2.8e-14 PS, 3.4e-14 PI); PB at tau = 3.419069 gives W73's numbers exactly (b
  +21.062, t +3.419, ranks 1 and 1, S 95% 2.929).
- **MC SE:** at most 1.6 points per rate (1,000 draws); paired SEs of costs printed (0.1-1.2).

## Result (predicted side; % with MC SE)

| Rule | PS tau 0 | 1 | 2 | **3** | 4 | PI tau 0 | 1 | 2 | **3** | 4 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| (a) t >= 2 alone | 9.8 | 22.9 | 39.7 | **56.3** | 74.3 | 11.8 | 25.6 | 40.3 | **58.2** | 72.6 |
| (b) t + IAAFT | 4.4 | 11.5 | 22.3 | **38.1** | 55.2 | 4.7 | 13.4 | 25.7 | **39.7** | 56.4 |
| (c) t + IAAFT + S | 1.7 | 6.4 | 15.4 | **29.4** | 45.7 | 2.4 | 7.5 | 18.1 | **32.1** | 47.2 |
| (d) t + both ranks | 3.6 | 9.9 | 21.0 | **36.4** | 53.1 | 3.9 | 12.5 | 24.8 | **37.8** | 54.6 |
| (e) **full rule** | 1.6 | 6.1 | 15.1 | **28.9 (1.4)** | 45.1 | 2.1 | 7.1 | 17.9 | **31.6 (1.5)** | 46.6 |
| (f) t + shifted | 8.1 | 18.7 | 34.8 | **50.8** | 68.3 | 9.3 | 22.5 | 35.4 | **53.0** | 67.7 |
| (g) S kill alone | 2.2 | 6.7 | 17.0 | **31.6** | 48.6 | 2.9 | 8.3 | 19.3 | **33.2** | 50.1 |
| (e) leak-free | 1.3 | 6.7 | 15.7 | 29.7 | 47.3 | 1.3 | 8.0 | 17.6 | 33.6 | 47.8 |

| Cost (points, paired SE) | PS tau 1 | 2 | **3** | 4 | PI tau 1 | 2 | **3** | 4 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| S cost (d) - (e) | 3.8 | 5.9 | **7.5 (0.8)** | 8.0 | 5.4 | 6.9 | **6.2 (0.8)** | 8.0 |
| S cost (b) - (c) | 5.1 | 6.9 | **8.7 (0.9)** | 9.5 | 5.9 | 7.6 | **7.6 (0.8)** | 9.2 |
| shifted cost (c) - (e) | 0.3 | 0.3 | **0.5 (0.2)** | 0.6 | 0.4 | 0.2 | **0.5 (0.2)** | 0.6 |
| IAAFT cost (a) - (b) | 11.4 | 17.4 | **18.2 (1.2)** | 19.1 | 12.2 | 14.6 | **18.5 (1.2)** | 16.2 |

Mean k = 0 t at tau 0..4: PS +0.02, +0.81, +1.59, +2.38, +3.17; PI +0.08, +0.87, +1.66, +2.45,
+3.23 (surrogate doses have a DK SE about 25% above the real B's, so tau = 3 on B's scale is a
mean t of about 2.4 on these doses). Median S 95% |t| widens with the link: PS 3.04 -> 3.15, PI
3.06 -> 3.18 (tau 0 -> 4). Median shifted t falls slightly (PS +0.08 -> -0.20).

**PB (the real B, one world):** t equals tau by construction; shifted rank 17 at tau 2, 3 at
2.75, 1 from 3.0; IAAFT rank 4 at tau 2, 2 from 2.75, 1 from 3.5; S 95% |t| 2.81 at tau 0
rising to 2.94 at 3.0 and 3.15 at 6. Smallest tau from which each rule passes on the grid:
t alone 2.00, t + IAAFT 2.75, t + IAAFT + S 3.00, t + both ranks 3.00, **full rule 3.00**.

## Reading (by the card's rule, tau = 3)

1. **The full rule is weak on this design** (card label: power below 50% at tau = 3): 28.9% (PS),
   31.6% (PI); 45-47% at tau = 4. With B-spectrum doses the planted tau = 3 is a mean t of about
   2.4, and the rule needs t above about 3.1 (the S 95%), so most planted links of that size fail.
2. **S cost: moderate** (card label: > 5 and <= 10 points; the larger of PS / PI read): 7.5
   points (PS), 6.2 (PI) by (d) - (e); by (b) - (c) 8.7 / 7.6. The S null widens as the link
   grows (median 95% |t| +0.05 to +0.08 at tau 3), so the kill costs a little more as the link
   strengthens. At tau = 0 it cuts the false-pass rate by 2.0 / 1.8 points (3.6 -> 1.6, 3.9 ->
   2.1).
3. **Shifted cost: cheap** (<= 5 points): 0.5 points in both cells at tau = 3 (at most 0.6 at
   any tau). By the card's branch for "cheap" the shifted family adds size protection at little
   power cost; the numbers show it adds little of either once "t + IAAFT + S" is in place
   (size 1.7 -> 1.6, 2.4 -> 2.1). "t + IAAFT + S" keeps size (1.7%, 2.4% at tau = 0, <= 7.3%).
   The card proposes dropping the shifted family only if it is expensive, so nothing is proposed.
4. **IAAFT cost: expensive** (> 10 points): 18.2 / 18.5 at tau 3 against t alone, which is
   oversized (9.8 / 11.8% at tau 0 vs 4.4 / 4.7). The size gap accounts for at most 5-7 of those
   points; the rest is power loss that only a size-adjusted comparison can separate (follow-up).
   Once the S kill is in, the IAAFT rank costs little: t + S (= (g), since S 95% >= 2.26 in every
   draw) is sized (2.2 / 2.9%) and passes 31.6 / 33.2% at tau 3, 2.2 / 1.1 points above
   t + IAAFT + S.
5. **PB:** on the real B the full rule passes from tau = 3.00 (t + IAAFT from 2.75); W73's own
   t +3.42 was 0.42 above that line. Single world, no rate.

Guess against outcome: full-rule power 30-50% (got 29-32%, at the bottom); S cost 8-15 (got
6-8.7, moderate); shifted cost 5-10 (got 0.5, cheap: wrong); IAAFT cost < 5 (got 18 against t alone:
wrong; about 2 on top of S); PB passes from 3.0-3.5 (got 3.0).

**No verdict or count change:** W73 stays killed by R73; counts as on `main` after par-carry-1
(#319): 127 mechanisms, 29 tested by a strategy, none passed; 75 gates, five kill-only passes;
bar 0.00079.

## Limits

- One design, one real outcome; rates are conditional on it. A lag-0 linear link only: a link at
  6-12 months would leak more into the earlier calendars and could raise the shifted cost.
- tau is on the real B's SE; the surrogates' SE is larger, so the effective mean t per tau is
  about 0.8 tau. Costs between rules are paired on the same draws and do not depend on this.
- Costs are raw (not size-adjusted): rules with different sizes are compared at their own size.
- S / IAAFT planted doses stay partly aligned with the real B (r0 SD 0.24, #317); leak-free
  rates are within 2.3 points of all-draw rates in every cell.

## Do not redo

Power of W73's rule variants (t alone, t + IAAFT, t + IAAFT + S, t + both ranks, full rule,
t + shifted, S alone) with planted lag-0 links tau 0-4 (se_B scale) on #317's S and IAAFT outer
doses (1,000 draws each, nested S 1,000), and the PB anchor on the real B (tau 0-6).

## Follow-ups (not run)

- DEEPER: size-adjusted power of the rule variants on this design (each rule's thresholds set so
  its size is 5% under S / IAAFT nulls) to separate the IAAFT rank's and S kill's power cost from
  their size correction.
- DEEPER: planted links at lags 6 and 12 months (and a 12-month moving-average link) to see
  whether the shifted family's cost stays under 1 point when the link reaches the earlier
  calendars.
- WIDER: the same power grid on the second common-dose design proposed by #317 (equal-weight
  world series, NW), with its size grid.
