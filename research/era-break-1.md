# era-break-1: other era breaks (1973, 1980) on the post-1950 JST world designs, NONE vs DUM

Lane `era-break-1` (2026-12-03, UTC; WIDER methods lane, simulation; the summary-18 follow-up
"WIDER (era-fix-1): other era breaks (1973, 1980) on the post-1950 JST world designs, NONE vs
DUM"). Methodology study: no strategy, no backtest, no new gate, **no verdict changes, no count
change, nothing adopted**; the proposal below is proposed only (open decision 7 stays open).
Card [`cards/era-break-1.md`](cards/era-break-1.md) pushed before any number (a8ab7af); code
`research/lib/erabreak1.py` (imports `sizepost1950` and `annualsize1`; re-implements only the AR
step with a break-year argument) and four offline tests `tests/test_erabreak1.py` pushed before
the first run (44e2f5b). Numbers: [`results/era-break-1.md`](results/era-break-1.md) and
`results/era-break-1.json` (one run, 2026-12-03 07:36 UTC, about 5 minutes on 2 workers). No
download: cached JST R6 only (0 bytes new).

**Synthetic AR(1) doses only.** The outcomes, controls and rows are the gates' real ones
(size-post1950-1's five designs, rebuilt: 69 / 66 / 66 / 66 / 66 rows); every dose is a
synthetic AR(1) path independent of the outcome. No real dose is used, not even resampled.

## Design (from the card)

- Designs O62 (W62), O65 (W65), O71 (W71) and the auxiliary W71-shaped X71eb (equity minus
  bonds) and X71bb (bonds minus bills), as size-post1950-1. AR(1) doses phi 0.30-0.95, no step or
  +1.5 AR SDs on dose years >= 1973 or >= 1980. 90 null cells x 2,000 draws; 108 power cells
  (O62 / O65 / O71, 1x and 2x of size-post1950-1's benchmarks, b > 0) x 1,000.
- Three variants on the same draws: **NONE**, **D73** and **D80** (a dummy 1[dose year >= Y]
  in every fit: true, each earlier-dose calendar by its own dose year, every IAAFT surrogate
  fit; left out of a fit with fewer than 5 rows on one side: 1-3 late calendars at 1973, 8-10
  at 1980, k >= 33-35). The right dummy is D73 on the 1973 step, D80 on the 1980 step.
- Favoured side = sign of the era-dummy t at the break year (outcome-only, printed before the
  rates). Rules T, E (earlier-dose), I (IAAFT), B (both), SQ (E if acf1 < 0.8, else B).
- **Code check passed: NONE reproduces size-post1950-1's no-step rows exactly** (every T, E, I,
  B, SQ rate, both signs, and |t| >= 2, null and power cells).

Outcome facts (era-dummy t / raw shift in SD; 1984 from #312 for reference):

| Design | 1973 | 1980 | 1984 (#312) |
|---|---:|---:|---:|
| O62 | +0.25 / +0.05 | **+1.58** / +0.12 | +1.87 / +0.00 |
| O65 | -0.17 / -0.14 | +0.87 / -0.14 | +1.47 / -0.22 |
| O71 | -0.58 / +0.11 | +0.22 / +0.25 | -0.58 / -0.02 |
| X71eb | **-1.51** / -0.29 | -1.16 / -0.26 | -1.89 / -0.46 |
| X71bb | **+2.57** / +1.01 | **+4.66** / +1.30 | +3.08 / +1.10 |

## Result (rates in %, ranges over phi 0.30 -> 0.95; MC SE about 0.3-0.6 at these rates, 1.0
at 30%)

**Size on the favoured side, rules B and SQ** (NONE / right dummy / wrong dummy):

| Design, step | side | B NONE | B right | B wrong | SQ NONE | SQ right | SQ wrong |
|---|---|---:|---:|---:|---:|---:|---:|
| O62, 1973 | b > 0 | 0.5-1.9 | 2.0-3.6 | 0.1-0.8 | 0.5-2.2 | 2.5-4.2 | 0.1-0.9 |
| O65, 1973 | b < 0 | 1.4-2.3 | 2.2-3.5 | 5.6-6.7 | 1.4-2.9 | 2.5-4.2 | 5.9-**8.0** |
| O71, 1973 | b < 0 | 1.9-3.8 | 2.5-3.8 | 5.5-6.8 | 1.9-5.1 | 2.7-5.2 | 6.5-**8.8** |
| X71eb, 1973 | b < 0 | 4.2-5.7 | 3.0-3.9 | 3.6-5.1 | 4.9-6.2 | 3.0-4.8 | 3.8-5.9 |
| X71bb, 1973 | b > 0 | 3.7-5.7 | 1.5-2.5 | 0.1-1.1 | 4.2-6.6 | 2.5-4.6 | 0.3-1.4 |
| **O62, 1980** | b > 0 | **7.0-9.2** | 2.3-2.9 | **8.8-16.6** | **8.1-9.3** | 2.8-3.3 | **10.3-16.6** |
| O65, 1980 | b > 0 | 3.3-5.2 | 2.6-3.1 | 6.2-7.2 | 3.4-5.8 | 2.7-3.6 | 6.6-**8.1** |
| O71, 1980 | b > 0 | 2.4-3.5 | 3.1-4.0 | 5.1-6.6 | 2.5-4.2 | 3.6-4.8 | 5.5-**7.8** |
| X71eb, 1980 | b < 0 | 2.1-3.8 | 3.2-4.0 | 0.8-3.1 | 2.1-4.0 | 3.5-4.7 | 0.8-4.0 |
| **X71bb, 1980** | b > 0 | **20.7-30.4** | 2.3-3.8 | **9.5-20.8** | **24.2-30.6** | 3.5-5.8 | **12.1-20.9** |

The other side under NONE is <= 2.0% (B and SQ) everywhere: no design broke on its "other"
side (unlike O65 at 1984). Under the right dummy the other side rises to 1.6-4.2% (B) / 2.5-5.5%
(SQ): the dummy makes the step cells symmetric, as era-fix-1 found at 1914. The wrong dummy
breaks the other side at 1973: D80 on a 1973 step gives O62 b < 0 B 6.2-9.5% / SQ 6.7-9.5%,
X71bb b < 0 SQ 4.5-12.3% (earlier-dose rule E 10.6-18.4%).

The single-family rules on X71bb's 1980 step (NONE): T 69-80%, E 27-38%, I 34-44%; under D80:
T 5.5-11.6%, E 4.9-9.3% (over the line at high phi, as without a step), I 2.5-4.3%. At 1973
X71bb's t alone passes 34-49% and IAAFT alone 13-17% under NONE, but "both" stays 3.7-5.7% (the
earlier-dose calendars hold: E 4.2-7.4%). X71eb at 1973: T 11-13%, I 8.5-10.0%, B 4.2-5.7%.

**No-step cells under the dummies** (both signs, all five designs): B <= 4.3% and SQ <= 6.9%
under D73 and D80 (NONE <= 4.4 / 6.4); no cell lifted over 7.3% for B or SQ. The NW t loosens a
little (O71 |t| >= 2 6.6-10.9% -> 9.6-13.0%), as at 1914; X71bb's E stays oversized at high phi
under every variant (up to 9.9% NONE, 8.9 D73, 10.7 D80).

**Power cost of the dummy on no-step cells** (NONE minus dummy, b > 0, paired SE 0.2-1.3 (1.1-1.2 at the material cells);
phi 0.30 -> 0.95):

| Design, planted | B power NONE | cost B, D73 | cost B, D80 | cost SQ, D80 |
|---|---:|---|---|---|
| O62, 1x | 13-20 | +0.8 to +1.3 | -1.3 to +0.4 | -1.7 to +0.7 |
| O62, 2x | 37-54 | +1.5 to **+7.8** (3 of 6 > 5) | -2.2 to +2.6 | -1.7 to +2.9 |
| O65, 1x | 14-20 | +0.5 to +2.3 | -0.9 to +1.9 | -0.9 to +1.5 |
| O65, 2x | 33-51 | +1.9 to **+7.0** (3 of 6) | +0.0 to +3.5 | +0.0 to +3.4 |
| O71, 1x | 23-48 | +2.6 to **+6.3** (1 of 6) | +0.9 to +3.1 | +0.1 to +3.0 |
| O71, 2x | 73-98 | +0.3 to **+10.0** (3 of 6) | +0.9 to **+10.6** (2 of 6: phi 0.90, 0.95) | +0.7 to **+10.4** |

The cost grows with phi (the more persistent the dose, the more of its variation the dummy
absorbs). **On the step cells** (reported only, as the card says) the right dummy costs far
more because the planted effect steps with the dose: D80 on the 1980 step costs B +14 to +17
(O62 1x), +24 to +31 (O62 2x), +6 to +10 (O65 1x), +17 to +21 (O65 2x), +9 to +12 (O71 1x),
+9 to +32 (O71 2x); D73 on the 1973 step gains at 1x on O62 / O65 (-3.6 to +0.2) and costs up to
+12 on O71 2x. NONE's step-cell power is itself inflated on the favoured side (O62 1980 1x B
27-32% vs 13-20% without a step).

## The card's reading rule

- **1973: no danger.** No design-year has B or SQ over 7.3% on either side under NONE (max:
  X71bb B 5.7 / SQ 6.6, X71eb 5.7 / 6.2, O71 SQ 5.1). **Elevated** (over 4.9% in at least two
  phi cells, descriptive): X71eb (B 3, SQ 5 of 6) and X71bb (B 4, SQ 5 of 6), both on the
  favoured side named by the era-dummy t. No remedy is needed for a 1973 step on these designs.
- **1980: dangerous, DUM fixes with a material cost.** Dangerous: O62 (b > 0; B over the line in
  4 of 6 phis, SQ in 6 of 6; max 9.2 / 9.3) and X71bb (b > 0; 6 of 6, max 30.4 / 30.6). D80
  brings every dangerous cell to B <= 3.8% and SQ <= 5.8% on both signs; it lifts no cell; its
  power cost on the no-step cells is material in 2 of 36 cells for B and for SQ (O71 2x at phi
  0.90 and 0.95, +9.0 / +10.6 B, +8.2 / +10.4 SQ). Card rule: **proposed only when the dry run
  shows a dose step at 1980 of the same sign as the era-dummy t** (not adopted).
- **Era-dummy screen** (|era-dummy t| >= 1.5 predicts dangerous): **8 of 10 right**. Both misses
  are at 1973 and both are false alarms on designs that are elevated but under the line (X71eb
  -1.51: B max 5.7; X71bb +2.57: B max 5.7, SQ 6.6, with t alone 34-49%). No dangerous
  design-year was missed. Every cell over 4.9% (B or SQ) is on the side the era-dummy t names;
  the other side stays <= 2.0%. With the five 1984 design-years from #312 scored by the same
  rule (not new evidence) the screen is 13 of 15 (O65 at 1984, +1.47, broke E but not B / SQ:
  a correct "no").

## Reading (descriptive)

1. **1980 is a dangerous break year, 1973 is not, on these outcome histories.** The aligned
   step breaks the gate rule on W62's design (SQ 8.1-9.3%) and wrecks the bond-minus-bill
   design (B 21-30%, more than at 1984's 7.5-12.7% and at 1914's 9.7-12.8%): bonds lost to bills
   until about 1981 and beat them after, so a dose that steps up at 1980 meets the strongest
   outcome era shift in the post-war JST data (era-dummy t +4.66). At 1973 the earlier-dose
   calendars still hold on X71bb even though the t alone passes 34-49%.
2. **The right dummy fixes it; a wrong dummy is worse than none.** D80 restores size wherever
   1980 was dangerous. But D73 on a 1980 step leaves O62 at B 8.8-16.6% (worse than NONE's
   7.0-9.2%) and lifts O65 and O71 to SQ 8.1% / 7.8%; D80 on a 1973 step breaks the other side
   on O62 (B up to 9.5%) and X71bb (SQ up to 12.3%) and O65 / O71 SQ up to 8.0 / 8.8% (their
   favoured side). The dummy only helps if its year is the
   dose's own step year, so it cannot be applied "just in case" at a list of famous dates.
3. **Cost.** On a dose without a step, D80 is nearly free on the one-year designs (within
   +-3.5 points) and costs 9-11 points only on O71 at 2x with phi >= 0.9. Where the effect
   itself steps with the dose the dummy throws much of it away (+6 to +32 points): no remedy
   can tell an era step in a real effect from an era shift in the outcome (era-fix-1, reading 3).
4. **The era-dummy t is a usable screen, slightly over-eager.** Across 10 new design-years it
   missed no dangerous one and gave two false alarms that were elevated (5-7%); its sign named
   the side of every elevated cell. Its size does not order the damage on its own: O62 at 1980
   (+1.58) is dangerous while X71bb at 1973 (+2.57) is not, so no single threshold separates
   the ten (the earlier-dose calendars hold X71bb at 1973: E 4.2-7.4% while t alone passes
   34-49%). 1.5 errs on the safe side.
5. **No verdict changes.** No real dose was fitted with or without a dummy. W62, W65 and W71 stay
   FAIL (t < 2, which a dummy cannot raise into a pass by the size argument; whether a dummy
   would change their t is a dry-run question, not asked here). The count is unchanged.

Guess on the card, scored: X71bb dangerous at 1980 with B 8-15%: dangerous yes, B 21-30%
(higher); "probably at 1973 on the other sign": wrong (1973 not dangerous; the other side <=
0.5%); at least one gate design dangerous: yes (O62 at 1980); DUM brings B and SQ to 2-5%: B
2.3-3.8% yes, SQ up to 5.8% (about); right dummy under 5 points at 1x on the one-year designs:
yes (<= 1.9 for D80); 5-10 points on O71 somewhere: yes at 2x (+9.0 / +10.6), not at 1x;
"the wrong dummy helps little": wrong, it harms; screen >= 8 of 10: 8 of 10, yes.

## Proposed (for the lead; nothing adopted, decision 7 stays open)

- For a post-1950 annual world gate, the dry run prints the era-dummy t at 1973, 1980 and the
  half-sample cut, and the dose's own step at each (outcome-only plus the dose's level shift).
  If the dose steps at Y (same sign as the era-dummy t at Y, |era-dummy t| >= 1.5; the 1.5 is beyond the card's rule,
  post hoc), read a
  kill-only pass on that side as an 8-30% false-pass risk (O62 / X71bb at 1980), and run the
  Y dummy in every fit as a shown cell. As a gating rule: only for a Y chosen from the dose's
  own dry run (never a list of dates), with the cost on stepped effects stated.
- Joined with era-fix-1 (1914) and size-post1950-1 (1984): the remedy must use the dose's
  own break year; the trigger is the era-dummy t, not the raw outcome shift (#312).

## Limits

- One real outcome history per design (sizes are conditional on it); MC SE covers the dose
  draws only. The ten design-years share five outcome histories, so the screen's 8 of 10 is not
  ten independent tests.
- Gaussian AR(1) doses, one step shape (permanent, +1.5 AR SDs) and two years; a ramp
  (disinflation was gradual), a dose stepping at a nearby year (1979, 1981) or a smaller step
  was not run. The wrong-dummy cells (7 years apart) show that the year matters; how close is
  close enough is not measured.
- The dummy is left out of the late calendars (8-10 at 1980) where fewer than 5 rows fall after
  the dose step; the step then sits in their last rows unabsorbed.
- Power benchmarks are size-post1950-1's (O62 borrows W65's slope).

## Follow-ups (not run)

- DEEPER: the dummy year's tolerance: a dose step at 1978-1982 against a D80 dummy (and a
  ramp 1979-1983), NONE vs D80, on O62 and X71bb; card first.
- DEEPER: the era-dummy screen's threshold as a curve: step-cell false-pass rate against
  |era-dummy t| across all break years 1960-2005 on the five designs (outcome-only screen,
  synthetic doses), to replace the post hoc 1.5.
- WIDER: the same 1980 step on the post-1950 JST panel designs with DK t (W38 / W59), joined with
  size-post1950-1's WIDER panel follow-up.
