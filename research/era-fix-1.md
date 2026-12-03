# era-fix-1: a 1914 era remedy for pre-1939 JST world gates (dummy vs within-era demeaning)

Lane `era-fix-1` (2026-12-03, UTC; DEEPER methods lane, simulation; next-steps 16(l1) from
annual-size-1, #302). Methodology study: no strategy, no backtest, no new gate, **no verdict
changes, no count change, nothing adopted**; the recommendation below is proposed only.
Card [`cards/era-fix-1.md`](cards/era-fix-1.md) pushed before any number (25b5058); code
`research/lib/erafix1.py` (imports `annualsize1`, copies nothing) and six offline tests
`tests/test_erafix1.py` pushed before the first run (349119a). Numbers:
[`results/era-fix-1.md`](results/era-fix-1.md) and `results/era-fix-1.json` (one run,
2026-12-03 02:48 UTC, about 90 s; regenerated after review with a label fix in the
reading-rule table, JSON byte-identical, numbers unchanged). No download: cached JST R6 only (0 bytes new).

**Synthetic AR(1) doses only.** No real dose is used at all (no cell R, so annual-size-1's cell R
alignment leak cannot arise). The outcomes are the gates' real ones, rebuilt by
`annualsize1.designs()` (37 / 46 rows, forward rows 26-35 / 35-44, as the gates' dry runs).

## Design (from the card)

- Remedies, applied identically to every fit (true fit, 40 outcome-forward calendars, 40 IAAFT
  surrogate fits): **DUM** adds D(t) = 1[dose year t >= 1914] to the regressors; **DEM** demeans
  the dose and the outcome within the two eras on each fit's own rows (controls untouched). Era
  by the row's dose year; in the true fit this equals the outcome's era (the WWI gap leaves no
  row straddling 1914). Every fit has at least 10 rows in each era.
- annual-size-1's 16 AR null cells (O68 = W68's equity-minus-bond design, O69 = W69's
  bond-minus-bill design; phi 0.70-0.95; step 0 or +1.5 AR SDs from 1914) at 2,000 draws and
  its 32 power cells (1x / 2x the gate's own b x SD) at 1,000 draws, **with annual-size-1's own
  seeds and call order**, so NONE (no remedy), DUM and DEM are computed on the same doses and the
  same IAAFT surrogates (paired). **Code check passed: NONE reproduces annual-size-1's AR rows
  exactly** (every T, F, I, B, SQ rate, both signs, and |t| >= 2, all 48 cells).
- Rules: T one-sided NW t >= 2; F T and forward rank <= 2 of 41; I T and IAAFT rank <= 2; B T and
  both; SQ F if the raw dose's acf1 < 0.8, else B. Size line 7.3%; material power cost > 5 points
  (NONE minus remedy, paired SE).

## Result

**Size on the W69-design step cells, favoured sign b > 0** (NONE / DUM / DEM, %, phi 0.70 -> 0.95;
MC SE about 0.3-1.1):

| Rule | NONE | DUM | DEM |
|---|---:|---:|---:|
| abs t >= 2 | 69.6-79.7 | 21.9-44.3 | 19.7-41.8 |
| T | 69.4-78.5 | 10.7-22.6 | 9.6-21.5 |
| F (forward) | 19.6-21.3 | **5.8-11.5** | **5.8-12.4** |
| I (IAAFT) | 16.4-18.9 | 2.3-5.0 | 2.2-5.6 |
| **B (both)** | **9.7-12.8** | **1.8-3.4** | **1.8-3.9** |
| **SQ (acf rule)** | **11.2-19.3** | **3.4-4.0** | **3.3-4.2** |

The other sign on these cells moves from 0.0-0.1% (B) to 2.2-4.1% (DUM) and 2.3-4.5% (DEM): the
remedies make the step cells symmetric, as the no-step cells are. On that other sign the
forward rule F rises from 0.1-1.1% to 5.8-10.2% (DUM) / 6.1-10.7% (DEM), over the line at phi
>= 0.8 (7.7-10.7%), and T from 0.1-1.7% to 10.1-21.7%: the same oversize as the no-step cells,
now on both signs.

**Size elsewhere** (for B and SQ, the card's rules, no cell is lifted over the line by either
remedy; F and T are lifted on the step cells' other sign, above, and O68's |t| >= 2 doubles):

- O69 no step: B 3.1-4.0 -> 2.6-4.5 (DUM) / 2.7-4.7 (DEM); SQ 3.9-8.2 -> 4.5-5.9 / 4.5-6.3
  (annual-size-1's borderline 8.2% cell falls to 5.9 / 6.3); F 7.1-11.0 -> 5.8-11.3 /
  5.4-11.2 (still oversized at phi >= 0.9, 8.2-11.3%; at the line, 7.1-7.4%, at phi 0.80); I up to 7.0% at phi 0.95, b < 0 (both remedies; just
  under the line); |t| >= 2 27.8-50.4 -> 21.6-44.2 / 20.3-41.2 (the NW t is still no evidence).
- O68 (all cells): B, F and SQ stay <= 1.9%; I <= 4.5%. The t itself loosens: |t| >= 2 doubles
  from 0.5-6.0% to 6.0-12.4% (oversized against the nominal 5%), one-sided T rises from 0.1-3.1%
  to 2.9-6.6% (under the 7.3% line); the rank rules absorb it.

**Power cost** (NONE minus remedy, rule B, the gate's sign; points, paired SE 1.3-1.9;
positive = the remedy loses power):

| Cells | Planted | DUM | DEM |
|---|---:|---:|---:|
| O68 no step, phi 0.70 / 0.80 / 0.90 / 0.95 | 1x | **+6.2** / +3.2 / +0.1 / -0.1 | **+5.7** / +2.9 / -0.7 / -0.3 |
| O68 no step | 2x | +1.3 / +1.9 / +4.3 / +1.0 | -0.2 / +1.0 / +2.3 / +0.3 |
| O68 step | 1x | -4.5 / -2.1 / -2.0 / -2.1 | -4.4 / -2.3 / -2.1 / -2.3 |
| O68 step | 2x | **+12.9 / +12.8 / +11.4 / +9.6** | **+12.7 / +12.8 / +11.8 / +9.2** |
| O69 no step | 1x | -21.2 / -24.4 / -21.9 / -21.4 | -21.5 / -25.5 / -22.3 / -22.6 |
| O69 no step | 2x | -0.2 / -0.8 / -2.8 / -4.9 | -0.2 / -0.7 / -2.3 / -4.7 |
| O69 step (reported only; NONE inflated) | 1x | +13.7 / +15.1 / +19.1 / +20.5 | +12.4 / +14.1 / +18.5 / +20.9 |
| O69 step (reported only) | 2x | +0.4 / +1.4 / +8.6 / +17.1 | +0.8 / +1.4 / +8.8 / +16.4 |

Power levels (B, NONE -> DUM): O68 no step 1x 24-41% -> 24-35%; O68 step 1x 12-25% -> 14-29%,
2x 42-70% -> 32-57%; O69 no step 1x 43-72% -> 65-94%. SQ's costs track B's on O68 (within 1.2
points; worst +12.7 DUM, +12.2 DEM); on O69 without a step SQ gains less at 1x (14-21 points).

**The card's reading rule** (computed in the results file): for B and for SQ, both remedies fix
size (O69 step favoured-sign max 3.4% DUM, 3.9% DEM for B; 4.0% / 4.2% for SQ; for B and SQ nothing
lifted elsewhere) but cost material power in 5 of 24 power-cost cells (the four O68 step 2x cells,
+9.6 to +12.9 DUM / +9.2 to +12.8 DEM, and O68 phi 0.70 no step 1x, +6.2 DUM / +5.7 DEM, about 4 paired SE over zero and
within one SE of the line). Reading: **fixes size with a material cost: proposed only for gates
whose dry run shows the 1914 FLAG on the easy side**; worst costs 12.9 (DUM) and 12.8 (DEM)
points are within 2, so **DUM** is preferred (card rule).

## Reading (descriptive)

1. **Both remedies remove the aligned-step false passes.** A pure dose step is absorbed exactly in
   the true and forward fits (tested), so the step cells fall back to the no-step rates: "both"
   from 9.7-12.8% to 1.8-3.9% on the favoured sign. DUM and DEM are almost the same (within 1.0
   point for F, I, B and SQ in every null cell, 1.8 for T; within 2.0 points in B's power cost); partialling the era out of the controls (DUM)
   adds nothing measurable.
2. **They do not fix the slow outcome.** On O69, |t| >= 2 is still 20-44% and the forward rule F
   is still 5.4-12.4% on the step and no-step cells (over the line at phi >= 0.9). Only the IAAFT family keeps the rules sized;
   annual-size-1's proposal (IAAFT gates at every acf) stands with or without the remedy.
3. **The cost is where the effect itself is era-shaped.** On O68 with the step, a planted effect
   on a stepped dose carries a between-era step in the outcome; the remedies throw that away by
   construction (T falls from 96-99% to 63-78% at 2x), costing B 9-13 points at 2x, while at 1x
   they gain 2-4.5 points (NONE's forward placebos lean against the gate's sign there, median
   +0.45..+0.61; the remedies centre them). No remedy can tell an era step in a real effect from
   an era shift in the outcome; this is the price of the size fix, not a flaw of one remedy.
4. **On the slow outcome without a step, the remedies gain 21-26 points at 1x** (O69): removing
   the outcome's 1.27 SD era shift narrows both null families (forward SD 1.82-3.00 -> 1.75-2.48,
   IAAFT SD 1.79-3.05 -> 1.61-2.30) and a planted within-era effect stands out. On O68 they widen
   both families slightly (forward +0.05-0.12, IAAFT +0.14-0.18), consistent with the +6 points
   at phi 0.70 (not shown to be its cause).
5. **No verdict changes.** W68 and W69 stay FAIL; R68 and R69 stay not run; no real dose was fitted
   with or without a remedy.

Guess on the card, scored: favoured-sign B 2-5% under a remedy: 1.8-3.9% (yes); |t| >= 2 on O69
15-35%: 20-44% (higher at phi 0.95); cost growing with phi: no (on O68 no step it is largest at
phi 0.70 and gone at 0.90; on O69 the remedies gain); O68 step gains +5-15: +2-4.5 at 1x but
-10 to -13 at 2x (wrong); DUM and DEM within 2 points: yes; reading (FLAG-only, DUM): yes.

## Proposed (for the lead; nothing adopted)

- For a pre-1939 JST world gate whose dry run shows the 1914 FLAG on the easy side: add the 1914
  dose-year dummy to every fit (true, every forward calendar, every IAAFT surrogate fit) and gate
  with "both" (IAAFT gating at every acf, annual-size-1's proposal). On W69-like designs this
  brings the false-pass rate from 10-13% to 2-3%; the price is up to 13 points of power against
  a 2x effect that itself steps with the dose.
- Post hoc, not part of the card's rule (two outcome histories only): the false passes need a
  large outcome era shift (O69 1.27 SD; O68's 0.38 SD gave none), while W68 also carried the
  easy-side FLAG and there the remedy only costs power. A future card could trigger the remedy
  on FLAG plus an outcome shift of about 1 SD or more; that threshold is untested here.

## Limits

- One real outcome history per design (sizes are conditional on it); AR(1) Gaussian doses and
  one step shape (a permanent level step from 1914); the remedies absorb exactly that shape. A
  ramp, a step at another year, or a step only in some countries would leave a residue.
- The forward fits partial the era by dose year only, so the outcome's own 1914 shift (at outcome
  year t+k+2) stays in them; this makes the forward family slightly conservative under a remedy,
  not liberal.
- The IAAFT surrogates are of the raw (stepped) dose, as the gates draw them; surrogates of the
  within-era dose were not tried.
- The acf rule (SQ) reads the raw dose's acf1; under a remedy the fitted dose is the within-era
  one, whose acf1 is lower. Not tried.
- Same draws as annual-size-1 (by design, for the paired comparison and the reproduction check):
  the NONE column is not new evidence.
- W62, W65 and W71 (post-1950 designs) are not simulated.

## Follow-ups (not run)

- DEEPER: the trigger. Synthetic outcomes with an era shift of 0, 0.5, 1.0 and 1.5 SD (O69's
  slow shape) and the same AR step doses, NONE vs DUM, to set the outcome-shift threshold above
  which the dry run's easy-side FLAG should switch the dummy on; card first.
- WIDER: other era breaks on the post-1950 JST world designs (W62, W65, W71: 1973 Bretton Woods
  end, 1980 disinflation) with the same NONE / DUM comparison, joined with 16(l2)'s size grid.
