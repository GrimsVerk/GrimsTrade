# Card p2-size-1: is #284's proposal 2 more powerful than the adopted panel rule at matched size?

Lane `p2-size-1` (2026-12-07, UTC; small DEEPER methods lane, descriptive, no new fit). From
panel-power-1's (#348) first follow-up. Methods study only: no strategy, no gate, **no verdict
or count change, nothing re-scored, nothing adopted by this lane**. **Card written and pushed
before any number of this lane is computed.** Known before the card: panel-power-1's table (full
rule (d) sizes 2.7 / 1.6 / 3.1 / 3.6%, proposal 2 (f) at rank <= 2 of 41 sizes 3.2 / 3.8 / 4.9 /
5.9% on W39 / W55 / W56 / W53, PS) and the lead's post hoc check at rank 1 of 41 (sizes 1.8 / 3.0
/ 3.8%, power at r = 1% 35.4 / 25.1 / 30.7% against the full rule's 43.2 / 31.5 / 35.8% on W55 /
W56 / W53).

## Question

panel-power-1 found proposal 2 (b < 0, DK t <= -2, shifted rank <= 2 of 41, rank <= 2 of 41
among the first 40 nested S surrogates) passing more often than the adopted full rule (d) (b < 0,
t <= -2, shifted rank <= 2, IAAFT rank <= 2, abs t above the nested S 95% abs t) on W55 / W56, but
at a larger size. **At the full rule's own size, is proposal 2 more powerful?**

## Data (fixed; no new fit, no new draw)

Only panel-power-1's stored per-draw summaries in the local cache (`panel-power-1/`, cell PS,
1,000 draws per design, r in {0, 0.25, 0.5, 1, 2, 4}%): per draw and r, b, t, shifted rank rS,
IAAFT rank rI, nested S 95% abs t s95, rank rP among the first 40 nested S. Read with
`panelpower1.load_cell` and `panelpower1.rules`. Designs W39, W55, W56 (main) and W53 (shown).
PI is not used (the brief asks for PS).

## Size matching (fixed in advance)

Reference size s_d = rate of the full rule (d) at r = 0 on the design's 1,000 PS draws. The full
rule cannot be loosened from the stored summaries (only its 95% S quantile is stored), so the
matching moves proposal 2 to s_d.

- **Main, randomised S-rank cut (exact size):** P_m = b < 0 & t <= -2 & rS <= 2 & 1 <= rP <= m
  (P_0 passes nothing). m* = the smallest m in 0..41 with rate_0(P_m) >= s_d. If equal, the
  matched rule is P_m*. Otherwise q = (s_d - rate_0(P_(m*-1))) / (rate_0(P_m*) -
  rate_0(P_(m*-1))) and a draw that passes P_m* but not P_(m*-1) (S rank exactly m*) passes with
  probability q. Reported power is the exact expectation (per-draw pass probability 1, q or 0;
  no random numbers), so the matched rule has size s_d exactly on these draws. Paired SE of the
  difference to (d) from the per-draw differences of pass probabilities.
- **Secondary, deterministic t line:** proposal 2 with rank cut 2 kept and its t line tightened
  to t <= -c, c the smallest value >= 2 on a 0.01 grid with rate_0 <= s_d (achieved size reported;
  steps of 0.1 point).
- **Ties:** rP and rS are as stored ("1 + placebos strictly beyond t on the predicted side", so a
  tie counts for the draw; exact ties of continuous t have probability zero). Rates at r = 0 that
  tie are handled by the formulas above (q in (0, 1], the smallest m or c that reaches the line).
  Draws whose rP / rI / s95 were not computed fail t at every r and so fail every rule here.

Both matchings use the same r = 0 draws they are judged on (in sample, MC SE of a size about 0.5
point); this is an oracle comparison of the two rules' discrimination, not a usable rule.

## Comparison (fixed)

Power of the matched proposal 2 (main and secondary) and of the full rule (d) at r = 0.5, 1 and
2% on W39, W55, W56, W53 (PS), the paired difference Delta = matched (f) - (d) in points with its
SE, and each rule's size.

## Reading (fixed in advance)

On the main matching at r = 1%:

1. **Recommend proposal 2 to the owner** (as a candidate rule change, for the lead and the
   owner; this lane adopts nothing) if Delta >= +5 points on at least two of the three main
   designs and no main design or W53 has Delta <= -5.
2. **Full rule more powerful** if Delta <= -5 on at least two of three main designs: keep the
   adopted rule, proposal 2 dropped.
3. **Otherwise no material difference:** keep the adopted rule (the status quo needs no change
   without a clear gain), proposal 2 dropped as a power improvement.
4. The secondary matching is a robustness check: if it gives a different reading from the main
   one, the record says the result is fragile. r = 0.5 and 2% are shown, not scored.

## Guess (before any number)

The full rule is at least as powerful at matched size: Delta between -8 and +2 points on every
design at r = 1%, reading 2 or 3 (the lead's rank-1 check points that way).

## Outputs

`research/p2-size-1.md` (table and verdict), `research/lib/p2size1.py` (the matching, reusing
`panelpower1`), an offline test of the matching, one or two `note` rows in `research/tries.md`
(not tries of a strategy or gate), a DONE line in `next-steps.md`.
