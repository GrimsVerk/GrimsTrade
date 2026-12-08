# tally-joint-1: no shared-phase joint draw passes both checks; the own-span draw J3 (marginals kept, dependence partly lost) gives r95 0.84% for tally-2's eight, and W38 / W39 drawn jointly change nothing

DEEPER / meta lane `tally-joint-1`, 2026-12-07 (UTC; descriptive, **post hoc by construction**;
desktop cache). Branch `tally-joint-1` (from `main` ab4d90e), PR #385. tally-2's (#372) DEEPER
follow-ups 1 (a joint draw passing the dependence and the marginal check together) and 2 (W38 /
W39 jointly). Research only: no strategy, no new gate, **nothing re-scored, no verdict or count
change, no mechanism resurrected, nothing adopted**. No download (0 bytes; no Yahoo request,
cached gate inputs read through the gates' own loaders); new per-draw summaries 11 MB in the
local cache (`tally-joint-1/`).

- Card [`cards/tally-joint-1.md`](cards/tally-joint-1.md), pushed before any number (563b513),
  with an addendum (after check (a) failed for the three pre-stated variants, before any rate).
- Code `research/lib/tallyjoint1.py`, offline tests `tests/test_tallyjoint1.py` (7), pushed
  before the first run (007daa9). It imports `panelpower1` (PS fitter `batch_stats`, planted
  slope, unchanged), `tally2` (fill, rule (d), pair correlation, fine grid) and the gates'
  loaders (`tally2.Joint`, `tally1.load`, `tally3.load`).
- Checks before any joint rate: [`results/tally-joint-1-check.md`](results/tally-joint-1-check.md).
  Tables: [`results/tally-joint-1.md`](results/tally-joint-1.md), every number in
  `results/tally-joint-1.json`. 1,000 joint draws per cluster and variant, nothing cut. 6
  processes of 2 BLAS threads, about 5 minutes per variant, under 0.1 GB each.

## Lead's calls (Desktop lead 2026-12-07, after review; reversible by the owner)

- **Common-r headline for tally-2's eight continuous-dose gates: about 0.84-0.91% at 95%** (J3
  uncalibrated 0.84%, tally-2's calibrated J2 0.91%), confirming tally-2's "about 0.8-0.9%".
- **S1 (1.00%, W57 bounded against the five) replaces tally-2's S2 (1.10-1.13%) as the "nothing
  assumed" reading:** W38 / W39 drawn jointly show no dependence (dose correlation -0.000, t
  correlation +0.05, r95 unchanged), so W57 is the only independence assumption left.
- The IR yardstick (tally-4) stays the headline for mixed event / continuous dose sets.
- Counts unchanged (main: 134 mechanisms, 94 gates, bar 0.10 / 134 = 0.00075).
- Count update (summary-27, 2026-12-08): the totals above were main's when this record was
  written; main after #387 (wide-59), #390 (wide-61) and #391 (wide-60) has 137 mechanisms, 29
  tested by a strategy, none passed; 100 gates, six kill-only passes (W99 pending its
  replication); bar 0.10 / 137 = 0.00073. This record's own counts are unchanged.

## Question

tally-2 drew the five quarterly gates on one 280-quarter calendar: its J2 draw kept all ten
dose correlations but gave the late-starting W56 and W59 more power than their own runs, so its
headline needed a post hoc calibration (0.81% card, about 0.9% calibrated); W38 and W39 were
taken as independent (worth up to 0.3 points in its S2). Can one joint draw keep both, by putting
every gate on its own span with the phases drawn jointly?

## Method (the card's, with its addendum)

- **PS cell and rule (d) unchanged** (panel-power-1's fitter; tally-2's rule (d)).
- **J3 (card):** tally-2's J2 union draw up to the inverse FFT; for each gate, that draw restricted
  to the gate's own span is Fourier-transformed on that span, and the gate's phase at each own
  frequency is the common rotation bringing its own spectrum closest to it (least squares,
  arg sum_m Xhat_m conj F_m); the gate's draw is `shared_phase` on its own grid with those phases
  (own amplitudes exactly, circular on its own span, rank-remapped, demeaned as its S). A gate on
  the union span (W53, W54; W39 for the JST cluster) gets iid uniform phases: **its own run's law
  exactly** (tested offline). Applied to the five quarterly gates and to W38, W39, W41n (JST years).
- **J3s(h):** the union phases from a complex Gaussian sequence smoothed over h union bins, so
  neighbouring phases co-move. h = 1, 2 pre-stated as fallbacks; h = 4, 8 post hoc (addendum),
  chosen on check (a) alone.
- **Main F(r)** = F5 (all five fail, J3 joint) x FJ (W38 and W39 both fail, J3 joint) x (1 -
  p_W57) (tally-1's own W57 draws, independent). No calibration anywhere.

## Result

**Check (a), dependence (200 draws, tolerance 0.10):** J3 **fails** two pairs, W55-W56 (+0.305
against real +0.666) and W53-W56 (+0.264 against +0.411); J3s1 / J3s2 / J3s4 still fail W55-W56
(+0.46 / +0.53 / +0.56); **J3s8 passes all ten** (W55-W56 +0.590). The JST real dose correlations
are about zero (W38-W39 -0.000, W38-W41n +0.061, W39-W41n -0.038) and every variant keeps them.

**Check (b), marginals against each gate's own PS run (48 cells, z of the difference):**

| Variant | max abs z | cells abs z > 2 (limit 5.1) | size at r 0 | (b) |
|---|---:|---:|---|---|
| J3 | 3.18 (W53 at r 2%: 65.2 against 58.3%) | 4 | 1.5-3.8% | **fail, narrowly** |
| J3s8 | 12.1 (W38 at r 4%: 40.3 against 66.4%) | 39 | W56 15.2%, W38 8.4% | **fail, badly** |

J3 brings W56 and W59 back to their own runs (W56 at r 2% 51.5 against 51.4%, W59 82.9 against
81.3%; tally-2's J2 had 62.2 and 86.4%). Its one cell beyond 3 SE is W53, whose J3 law equals its
own run's by construction: W53's J3 draws are nearly the J2 / J draws of tally-2 (same union
stream; t at r 0 correlates +0.98 with J2's), and all three sit at 64-65% against the own run's
58.3%, so this is Monte Carlo disagreement between two streams of one law, not a construction
error. W55 sits low (63.9 against 69.9% at r 2%, z -2.9; its phases are only nearly iid). J3s8's
smoothed phases make each surrogate close to a locally shifted copy of the real dose, which wrecks
the marginals (W53 size 0.1%, W56 15.2%, W39 power at r 2% 97.9 against 85.8%).

**So no variant of this family passes both checks.** Dependence across gates with different spans
needs phases that are coherent across two misaligned frequency grids; each gate's own law needs
iid phases on its own grid. With iid own-span phases the drawn correlation of a nested pair is
capped near sqrt(short / long span) of the real one, and J3 sits below that cap because an own
frequency mixes the two nearest union frequencies even for W55 (260 of 280 quarters). Smoothing
the phases buys the dependence back only by giving up the marginals.

**Readings (J3, the card's variant; numbers for J3s8 in the results file, not interpretable):**

| Reading | F at r 0.5% | 1% | 2% | r90 | **r95** |
|---|---:|---:|---:|---:|---:|
| **J3 main: five joint, W38 / W39 joint, W57 independent** | 0.160 | **0.027** | 0.0007 | **0.65%** | **0.84%** |
| J3, W38 / W39 from their own runs, independent | 0.154 | 0.027 | 0.0007 | 0.64% | 0.84% |
| J3, S1: W57 bounded with the five | 0.210 | 0.049 | 0.003 | 0.77% | 1.00% |
| J3, all eight independent (reference) | 0.108 | 0.012 | 0.000 | 0.52% | 0.69% |
| J3, the five alone, joint / independent | 0.354 / 0.244 | 0.139 / 0.062 | 0.026 / 0.003 | 1.19 / 0.85% | 1.59 / 1.11% |
| J3, W38 / W39 alone, joint / independent | 0.594 / 0.585 | 0.349 / 0.338 | 0.100 / 0.096 | 2.01% | 2.65% |
| side, post hoc set (tally-3 without W41; W41n in the JST draw, W50 independent) | 0.096 | 0.010 | 0.000 | 0.49% | 0.66% |
| tally-2: J main / J2 main / calibrated (post hoc) | | | | 0.61 / 0.61 / 0.65-0.67% | 0.81 / 0.83 / 0.89-0.91% |

MC error of the J3 main r95 (2,000 bootstrap resamples of whole joint draws): 5-95% 0.81-0.88%
(r90 0.62-0.67%), width 0.07 points, inside the 0.20 target. J3s8's main reading happens to give
the same r95 (0.84%, r90 0.68%), from wrong marginals and kept dependence.

**Dependence across draws (J3):** t correlation at r 0 W53-W54 +0.80, W55-W56 +0.58 (J2 +0.77),
W53-W56 / W54-W56 +0.51 / +0.52, W55-W59 +0.42; **W38-W39 +0.05, W38-W41n -0.05, W39-W41n
+0.05**.

## Reading

1. **The asked-for draw does not exist in this family.** Within shared-phase (Prichard-Theiler)
   surrogates, keeping every gate's own law and the cross-gate dose correlation of gates with
   different spans are in tension; the four smoothing levels show the trade-off directly (W55-W56
   +0.31 / +0.46 / +0.53 / +0.56 / +0.59 as h goes 0 / 1 / 2 / 4 / 8, while the marginals go from
   near-exact to badly wrong). A different surrogate family would be needed; not run.
2. **Best available number without calibration: about 0.84% (J3; MC 0.81-0.88%), r90 0.65%.** J3
   keeps the marginals (W56 / W59 restored) but loses part of the five's dependence (W55-W56,
   W53-W56), which leans F towards independence and the r95 low; tally-2's calibrated J2 (~0.9%)
   keeps the dependence with post hoc marginals. Together they bracket the common r ruled out at
   95% at **about 0.84-0.91%**, which is tally-2's headline range "about 0.8-0.9%" confirmed, not
   moved.
3. **W38 / W39: the independence assumption costs nothing.** Their doses do not correlate (real
   -0.000) and their t's barely co-move across joint draws (+0.05); P(both fail) joint and
   independent agree within MC error at every r (0.349 against 0.338 at r 1%), and the main r95 is
   0.84% either way. tally-2's S2 (1.10-1.13%), which bounded W38 with W39, is therefore far too
   cautious for that pair; **the one remaining independence assumption is W57** (S1: 1.00%).
4. Side reading (post hoc set): with W41n drawn jointly with W38 / W39 (their t correlations
   -0.05 / +0.05) tally-3's "without W41" figure reads 0.66% (tally-3: 0.62%, calibrated 0.66%).
5. **What it does not say:** nothing about any one mechanism, effects that differ across gates,
   other lags, or gates outside the set. No past verdict changes, no mechanism is resurrected, no
   count or rule changes.

## Guess against result

(a): J3 fails at most W55-W56 / W53-W56 (**right on the pairs, wrong on size**: W55-W56 +0.31, not
+0.58-0.62). (b) passes with W56 / W59 restored (**half right**: restored, W56 51.5%, but W53 at
3.2 SE fails the rule narrowly). Main r95 0.85-0.95% (**right at the low edge**: 0.84%), r90
0.65-0.70% (**right**: 0.65%). W38-W39 t correlation +0.3 to +0.5 (**wrong**: +0.05). MC width
about 0.1 (**right**: 0.07). Not guessed: that J3s smoothing could not pass both.

## Limits

- **Both checks fail for every variant** (J3: (a) on two pairs, (b) narrowly on W53; J3s8: (b)
  badly); J3s4 / J3s8 are post hoc (addendum, chosen on (a) before any rate). The J3 headline is a
  reading with failed checks, stated as such; no calibration was applied.
- PS error model (real outcome fixed, doses drawn) and each gate's own planted term, as tally-2;
  W57 outside the joint draws (independent; S1 bounds it).
- W53's (b) gap is attributed to Monte Carlo disagreement on the grounds that its law equals its
  own run's by construction; a second union stream for W53 was not run. (Review: on the real
  filled quarterly stack, batch 0, J3's phase minus the union phase is the same in every draw
  for W53 and W54 to 1e-14, so their J3 dose law is exactly the own run's and the gap cannot be
  a construction bias; at r 2% W53's mean t is -4.30 against -4.12 in the own run, at r 0
  -0.10 against +0.04, a stream-wide shift shared with tally-2's J / J2, t correlation +0.99 /
  +0.98.)

## Do not redo

The own-span re-phased joint draw J3 and its smoothed variants J3s(h), h = 1, 2, 4, 8, of the five
quarterly gates and of W38 / W39 / W41n, checks (a) and (b), and J3's / J3s8's readings for
tally-2's eight under rule (d), PS cell, 1,000 joint draws per cluster.

## Follow-ups (not run)

- **DEEPER:** a surrogate family that can keep both (e.g. a joint draw on each pair's overlap
  only, or a time-domain block or wavelet surrogate that is local in time, so different spans do
  not need a common frequency grid); test it on the same two checks.
- **DEEPER:** a second union stream for W53 / W54 (1,000 draws) to settle whether their 3-SE gap
  to the own runs is MC noise in tally-2's stream or in the own runs.
- Lead's call on the eight-gate headline: made, see "Lead's calls" above (about 0.84-0.91%,
  S1 replaces S2).

## Rows in `tries.md`

Two `note` rows (the joint runs and checks; the readings), none counted as a try of a strategy or
gate.

## Correction (tally-6, 2026-12-08; appended, nothing above edited)

W41n's design here came from `tally3.load`, whose y flip was reversed (mirror side; this lane's
check expected its real t at +1.273, the mirror of the record -1.27). [`tally-6`](tally-6.md)
re-ran W41n's J3 draws on the same seeds on the correct side (and tally-3's W50 draws). **The
headline does not move** (J3 main r95 0.84%, r90 0.65%: W41n's outcome does not enter W38 / W39's
draws); the side reading (without W41, W41n in the JST draw, W50) moves 0.66% -> 0.67%. The J3s8
fallback still holds W41n's mirror-side draws (not a headline; not re-run).

## Correction (tally-joint-2, 2026-12-08; appended, nothing above edited)

The J3s8 fallback's W41n draws were still mirror side after tally-6. [`tally-joint-2`](tally-joint-2.md)
re-ran them on the same seeds through the fixed code and through an independent implementation
(identical: 0 of 10,000 rule (d) booleans differ). **J3s8's main reading does not move (0.84%);
its side reading moves 0.69% -> 0.71%** (with W50's corrected own run); W41n's J3s8 check-(b) row
goes from five cells beyond 2 SE to none, and J3s8 still fails check (b) through the other gates.
The headline (J3, 0.84%) is unchanged.
