# size-post1950-1: size and power of the post-1950 JST world gate rules (W62, W65, W71 designs)

Lane `size-post1950-1` (2026-12-03, UTC; DEEPER methods lane, simulation; next-steps 16(l2) from
annual-size-1, #302). Methodology study: no strategy, no backtest, no new gate, **no verdict
changes, no count change, nothing adopted**. Card
[`cards/size-post1950-1.md`](cards/size-post1950-1.md) pushed before any number (bd8cb57); code
`research/lib/sizepost1950.py` (imports `annualsize1`, does not copy it) and four offline tests
`tests/test_sizepost1950.py` pushed before the first run (d31de86; the vectorised t equals
`wide36.fit(..., shift=k)` to 1e-9 for the true fit, the earlier-dose calendars and the halves).
Numbers: `results/size-post1950-1.md` and `.json` (one run, 2026-12-03 03:03 UTC, about 90 s);
post hoc diagnostic `results/size-post1950-1-posthoc.md` (a fifth test covers it). No download:
cached JST R6 only (0 bytes new).

**No real dose is used in this lane, not even resampled.** The outcomes, controls and rows are
the gates' real ones; every dose is a synthetic AR(1) path independent of the outcome. There are
no IAAFT copies of real doses, so annual-size-1's cell R alignment leak cannot arise here (no
alignment check is needed: no draw is built from a real dose).

## Design (from the card)

- **O62** (W62): world equity minus bills of t+2; controls Y(t+1), world growth (17), mean
  `eq_dp` of t+1; NW 2; 69 rows (1950-2018). **O65** (W65): equity minus bonds of t+2; controls
  Y(t+1), world growth (12), world credit level cbar(t), `eq_dp`; NW 2; 66 rows (1952-2017).
  **O71** (W71): mean equity minus bills over t+2..t+4; controls Y(t+1), Y(t), world growth; NW 3;
  66 rows (1951-2016). **X71eb / X71bb** (auxiliary, not gates): O71's shape and rows with world
  equity minus bonds / bonds minus bills. All five rebuilt designs reproduce the gates' row
  counts (69 / 66 / 66) and every earlier-dose calendar keeps all rows.
- Doses: AR(1) phi 0.30, 0.50, 0.70, 0.80, 0.90, 0.95 (unit SD), without or with a step of +1.5
  AR SDs on dose years >= 1984 (the gates' half-sample cut; realised +1.19 to +1.39 gate-row SDs).
  Realised gate-span acf1 0.27, 0.46, 0.65, 0.75, 0.84, 0.88 without a step (W62's real 0.42,
  W65's 0.65, W71's 0.38).
- Per draw: true t; 40 earlier-dose calendars (dose of t - k, k = 3..42, same rows); 40 IAAFT
  surrogates over each gate's IAAFT span; the two half-sample t's. Rules: **T** one-sided t >= 2;
  **E** T and earlier-dose rank <= 2 of 41; **I** T and IAAFT rank <= 2; **B** T and both; **SQ**
  E if acf1 < 0.8, else B. 2,000 nulls per cell (60 cells), 1,000 planted controls per power
  cell (72 cells: O62, O65, O71 at 1x / 2x of +0.0222, +0.0222, +0.0282 log points a year per
  dose SD; O62 borrows W65's slope, its own is wrong-signed). Seeds `default_rng([5150, ...])`.

Outcome-only check (no dose): outcome lag-1 acf on the gate rows O62 -0.01, O65 -0.09, O71 +0.62,
X71eb +0.56, X71bb +0.66; raw era shift at 1984 +0.00, -0.22, -0.02, -0.46, +1.10 outcome SDs.

## Result (rates in %; MC SE about 0.3-0.7 at these rates, in the results file)

**Size without a step** (both signs pooled; nominal 4.9%, mis-size line 7.3%):

| Design | abs t >= 2 | T | E (earlier-dose) | I (IAAFT) | B (both) | SQ (acf rule) | E rank only |
|---|---:|---:|---:|---:|---:|---:|---:|
| O62 (W62, 1-year) | 6.3-8.5 | 3.0-4.5 | 2.6-3.8 | 2.4-3.5 | 2.1-3.0 | 2.1-3.8 | 4.2-8.6 |
| O65 (W65, 1-year) | 5.2-8.2 | 2.6-4.4 | 2.1-3.6 | 2.0-3.4 | 1.8-2.8 | 1.8-3.6 | 4.7-8.1 |
| O71 (W71, 3-year) | 6.6-10.9 | 3.2-5.7 | 2.5-4.3 | 2.0-3.6 | 1.6-3.1 | 1.7-4.3 | 5.1-8.9 |
| X71eb (equity - bond, 3-year) | 9.5-12.9 | 4.5-6.7 | 3.2-5.2 | 3.2-5.3 | 2.5-3.8 | 2.7-4.8 | 6.0-12.0 |
| X71bb (bond - bill, 3-year) | **10.0-43.3** | 4.5-**22.1** | 3.4-**9.9** | 2.7-**7.5** | 2.4-4.4 | 3.4-6.3 | 7.1-17.8 |

X71bb by phi (0.30 / 0.50 / 0.70 / 0.80 / 0.90 / 0.95): abs t >= 2 10.0 / 11.8 / 18.2 / 23.8 /
34.1 / 43.3; E (b < 0 ; b > 0) 4.2;3.4 / 4.3;3.8 / 6.4;5.4 / 6.8;6.8 / **7.8;8.6** / **9.9;8.8**;
I up to 7.5 (b < 0, phi 0.95, SE 0.6: borderline); B <= 4.4 and SQ <= 6.3 everywhere.

**Size with the 1984 step** (favoured sign first; the other sign at most 1.2% everywhere):

| Design (favoured sign) | T | E | I | B | SQ |
|---|---:|---:|---:|---:|---:|
| O62 (b > 0) | **10.5-12.3** | **8.2-10.6** | **8.6-10.2** | 7.0-**8.9** | **7.8-9.0** |
| O65 (b > 0) | **7.8-9.2** | 6.9-**8.3** | 6.7-**7.6** | 5.9-7.0 | 6.3-7.1 |
| O71 (b < 0) | 4.2-6.1 | 3.4-4.4 | 2.8-4.6 | 2.5-3.5 | 2.7-4.4 |
| X71eb (b < 0) | **18.9-23.4** | **11.1-12.7** | **15.6-20.2** | **9.7-11.8** | **10.1-12.4** |
| X71bb (b > 0) | **56.4-68.8** | **16.7-18.9** | **17.0-21.9** | **7.5-12.7** | **7.6-17.8** |

O62's B is over 7.3% at 5 of 6 phis (7.0 at phi 0.30); O65's E at phi >= 0.70.

**Post hoc (after the run; outcome-only, changes no number): the raw era shift misnames the
favoured sign; the era-dummy t does not.** The raw outcome shift at 1984 is +0.00 SD on O62 and
-0.22 on O65, yet the step favours b > 0 on both. The NW t of a 1984 dummy in each gate's own
regression (outcome on the dummy and the gate's controls) is O62 **+1.87**, O65 **+1.47**, O71
-0.58, X71eb **-1.89**, X71bb **+3.08**: its sign is the favoured sign in all five designs, and
its size orders the damage (O71, the only design with |era-dummy t| < 1, is the only one the step
leaves sized). On O62 / O65 the controls make the post-1984
residual outcome higher although the raw mean did not move.

**Power** (b > 0; no step / with step; ranges over phi 0.30 -> 0.95; the rank rules lose power as phi rises):

| Design, planted | T | E | I | B | SQ |
|---|---:|---:|---:|---:|---:|
| O62, 1x (+2.2% a year per SD) | 22-26 / 40-48 | 17-23 / 32-37 | 15-22 / 32-38 | 13-20 / 28-31 | 13-23 / 30-33 |
| O62, 2x | 61-64 / 74-86 | 48-59 / 63-68 | 43-58 / 66-69 | 37-54 / 55-63 | 38-59 / 56-68 |
| O65, 1x (+2.2%) | 20-26 / 32-37 | 16-23 / 27-33 | 15-23 / 27-30 | 14-20 / 23-26 | 14-23 / 24-28 |
| O65, 2x | 52-62 / 68-77 | 41-55 / 59-65 | 38-54 / 60-65 | 33-51 / 53-59 | 34-55 / 54-63 |
| O71, 1x (+2.8%) | 43-64 / 19-38 | 33-54 / 14-30 | 29-54 / 11-32 | 23-48 / 9-26 | 24-54 / 9-30 |
| O71, 2x | 98-100 / 97-99 | 83-99 / 67-92 | 82-98 / 59-93 | 73-98 / 47-89 | 75-99 / 48-92 |

With the step, power is pushed up on O62 / O65 and down on O71 by the same step-outcome alignment
that moves the nulls (not a clean power number). **Power-cost line** (no step), E minus B by phi:
O62 1x 3.2-4.6 (under the 5-point line), 2x 4.9-10.9 (material in 4 of 6); O65 1x 2.1-3.5, 2x
4.0-7.8 (4 of 6); O71 1x **6.0-9.9 (material in all 6)**, 2x 1.3-10.8 (4 of 6). SQ minus E is 0
at phi <= 0.5 (same rule) and at phi 0.90-0.95 is 4.0-4.3 (O62), 2.3-2.7 (O65), **7.8-8.9 (O71)**
at 1x.

**Half-sample pattern** (H+ = one half t >= 2 on the sign named, the other half negative):

| Design | H+ no step (both signs) | H2 (sign-free) | H+ among draws with full t in [1, 2) | H+ under 1x power |
|---|---:|---:|---:|---:|
| O62 | 5.7-9.3 | 10.9-16.7 | 10.4-17.3 | 8.6-14.1 |
| O65 | 5.5-7.8 | 10.9-14.2 | 7.5-13.3 | 7.8-10.9 |
| O71 | 7.2-10.8 | 15.0-19.6 | **14.7-20.3** | 7.0-11.1 |
| X71eb | 6.9-10.2 | 13.8-17.6 | 9.3-20.1 | - |
| X71bb | 8.8-14.6 | 16.4-25.0 | 14.5-22.5 | - |

(n for the conditional column 233-353 draws per cell and sign; SE about 2 points.)

**Calibration (descriptive).** Simulated null SDs beside the gates' own: O62 earlier-dose
1.03-1.13 (W62 1.11), IAAFT 1.12-1.13 (W62 1.32, its dose ends on the 2020 spike); O65 1.01-1.15
(W65 1.05), IAAFT 1.06-1.14 (1.17); O71 0.97-1.27 (W71 1.07; at W71's acf, phi 0.30-0.50, 1.24-
1.27, wider than W71's own), IAAFT 1.05-1.27 (1.14). The true-t SD is 1.04-1.16 on the one-year
designs and up to 1.29 on O71 (NW 3 on 66 overlapping rows understates the SE a little).

## Reading (no rule)

1. **The post-war rules keep their size** (card label) on all three gate designs without a
   step: SQ <= 3.8% (O62), <= 3.6% (O65; "both", which W65 used by its card, <= 2.8%), <= 4.3%
   (O71). The one-year equity outcomes are nearly white (acf -0.01 / -0.09), and the NW t itself
   is close to nominal there (one-sided T 2.6-4.5%, abs t >= 2 5.2-8.5%).
2. **annual-size-1's split holds after 1950 in degree; by the card's literal label "partly".**
   On the same rows and controls, a bond-minus-bill outcome gives abs t >= 2 in 23.8-43.3% of
   nulls at phi >= 0.8 (pre-war O69 28-50%), the equity-minus-bond outcome 9.5-12.0% and the
   equity-over-bill outcome 6.6-10.8%. The literal label needed the two equity designs <= 7.3%
   at phi >= 0.8; their two-sided t is mildly oversized (3-year overlapping outcomes, NW 3), so
   "holds" is not met and "does not hold" is not either. The ordinary earlier-dose calendar is
   oversized on the bond-minus-bill outcome at phi 0.90-0.95 (E 7.8-9.9%), as the
   outcome-forward calendar was before 1939 (7.1-11.0%); "both" keeps size (<= 4.4%) and so does
   the acf rule (<= 6.3%), because IAAFT joins at acf >= 0.8.
3. **A dose step at 1984 breaks the rules where the outcome's controlled era shift is large.**
   With the era-dummy t at +1.87 (O62) the favoured sign passes SQ 7.8-9.0% and "both" up to
   8.9%; at -1.89 (X71eb) "both" 9.7-11.8%; at +3.08 (X71bb) T 56-69%, "both" 7.5-12.7%, SQ up to
   17.8%; at +1.47 (O65) E and I just over the line, "both" and SQ under it; at -0.58 (O71)
   nothing moves. The other sign never passes more than 1.2%. Same mechanism as annual-size-1's
   1914 cells, and the same lesson: neither placebo family keeps a dose step aligned with an
   outcome era shift (the calendars move the step to 1984 + k, IAAFT scatters it). The new part
   (post hoc): the raw outcome shift is the wrong screen on designs with trending controls; the
   era-dummy t in the gate's own regression names the sign every time here.
4. **Power against the failed gates' slopes is low on the one-year designs.** At W65's own slope
   (+2.2% a year per dose SD) "both" finds it 14-20% of the time on O65 and the earlier-dose rule
   16-23%; W65's fail (t +1.13) is therefore weak evidence against an effect of its own estimated
   size. On O71 at W71's slope (+2.8%) the earlier-dose rule has 33-54%. Requiring IAAFT as well
   costs under 5 points at 1x on the one-year designs but 6-10 points on O71 (material in every
   cell), and at 2x material in 4 of 6 cells on each design.
5. **W71's half-sample pattern is ordinary under the null.** Among null draws whose full t lands
   in [1, 2) on the predicted side, as W71's +1.58 did, 14.7-20.3% have one half past 2 and the
   other negative (all draws 7-11%). Under a planted 1x effect the rate is the same (7.0-11.1%):
   the pattern does not separate a real effect from none, so "the lean sits all in 1984-2016" is
   not evidence for a post-1984 effect.
6. **No verdict changes.** W62 (t -0.21), W65 (+1.13) and W71 (+1.58) failed on t < 2 under
   rules that keep size on their designs; nothing here makes a fail a pass. R62, R65, R71 stay
   not run; the count is unchanged.

Guess on the card, scored: one-year abs t >= 2 4-8%: 5.2-8.5%, yes; E and SQ 1-4%: 1.8-3.8%,
yes. O71 abs t >= 2 8-15% at phi >= 0.8: 6.6-10.8%, about. X71bb abs t >= 2 20-40%: 24-43%, yes;
E 6-10%: 6.8-9.9%, yes; B sized: yes. 1984 step: X71bb E and I 10-20%: 17-22%, yes; "little harm
on the equity designs": wrong (O62 and X71eb oversized; only O71 unharmed). H+ 5-10% on 3-year
designs: 7-11%, yes; 3-5% on one-year: 5.5-9.3%, low. Power of B at 1x 20-50%: O71 23-48% yes,
O62 / O65 13-20%, lower.

## Proposed (descriptive, for the lead; nothing adopted)

- For post-1950 annual world gates, print in the dry run the **era-dummy t** (NW t of a dummy
  for the half-sample cut in the gate's own regression, outcome-only) beside the dose's own step
  at that cut; with |era-dummy t| >= about 1.5 and a dose step of the same sign, read a kill-only
  pass on that side as an 8-18% false-pass risk (this lane's step cells), not a 5% one. The raw
  outcome shift is not a substitute (it misnamed the sign on O62 and O65).
- A slow (bond-minus-bill) post-war outcome: let IAAFT gate at every acf (the earlier-dose rule
  alone is oversized at phi >= 0.9), as annual-size-1 proposed before 1939.
- Do not read a single half-sample cell past 2 with the other half negative as a lead: it shows
  up in 15-20% of null gates with a full t of 1-2.

## Limits

- One real outcome history per design: every draw meets the same outcome, so the sizes are
  conditional on it; MC SE covers the dose draws only.
- Gaussian AR(1) doses and one step shape (permanent, from 1984); real doses are bounded shares
  or order parameters (W62's ends on the 2020 spike, which widens its real IAAFT null to 1.32
  against 1.12-1.13 here).
- X71eb / X71bb are auxiliary designs, not gates; their sizes say what a W71-shaped gate on those
  outcomes would face.
- The era-dummy diagnostic is post hoc (added after the run to explain the favoured sign) and
  was checked on five designs only.
- The halves of the placebos were not fitted (card): the true-dose rate is read as the gate's
  own earlier-dose null rate because each placebo is a draw of the same stationary process.

## Follow-ups (not run)

- DEEPER: the era-dummy dry-run line as a carded diagnostic across every past annual world gate
  (W38, W59, W62, W65, W68, W69, W71): its value at each gate's half cut and at 1914 / 1974, and a
  simulation of how well |era-dummy t| predicts the step-cell false-pass rate across designs
  (descriptive; would put a number on the proposal above).
- DEEPER: annual-size-1's open era remedy (16(l1)) now has two more test beds: a cut dummy in
  every fit, simulated on X71bb's and O62's 1984 step cells for size and on the no-step cells for
  power cost.
- WIDER: the same grid on the post-1950 JST *panel* designs that use DK t instead of a world mean
  (W38 / W59 country panels), where panel-dk-size-1 and panel-snull-2 measured the DK size but not
  an aligned era step.
