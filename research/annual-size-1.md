# annual-size-1: size and power of the pre-1939 JST world gate rules for persistent annual doses

Lane `annual-size-1` (2026-12-02, UTC; DEEPER methods lane, simulation). Methodology study: no
strategy, no backtest, no new gate, **no verdict changes, no count change, nothing adopted**.
Card [`cards/annual-size-1.md`](cards/annual-size-1.md) pushed before any number (fecf0c9); code
`research/lib/annualsize1.py` and five offline tests `tests/test_annualsize1.py` pushed before the
first run (the vectorised NW t equals `wide41.fit_forward` to 1e-9 for the true and the forward
calendars on synthetic data with war gaps). Numbers: `results/annual-size-1.md` (tables) and
`results/annual-size-1.json`. No download: cached JST R6 only (0 bytes new). `wide42.py` taken
unchanged from branch `wide-42` (#300, unmerged at the start) to build W69's real dose.

**No real dose is fitted against the real outcome at the real alignment in this lane.** The
outcomes are the gates' real ones; the doses are synthetic AR(1) paths (independent of the
outcome), or IAAFT surrogates of the real gate-span doses (W68's and W69's breadth B, random
timing; built only to be resampled).

## Design (from the card)

- **O68**: W68's design: world equity minus bond, mean over t+2..t+4, controls Y(t+1), Y(t), world
  GDP growth, NW 3, dose years 1889-1934, 37 rows, predicted b < 0. **O69**: W69's design: world
  bond minus bill, same shape, 1880-1934, 46 rows, predicted b > 0. Both rebuilt designs
  reproduce the gates' dry runs (37 / 46 rows; forward-calendar rows 26-35 / 35-44; real B acf1
  0.69 / 0.89, SD 0.221 / 0.180).
- Doses: AR(1) phi 0.70, 0.80, 0.90, 0.95 (unit SD), without or with an upward step of 1.5 AR SDs
  from 1914 (realised on gate rows: +1.19 to +1.42 gate-row SDs, as W68's +1.22 and W69's +1.11);
  plus cell R, IAAFT copies of the real B. Realised gate-span acf1 is lower than phi on 37-55
  points (phi 0.95: 0.85-0.87 without a step, 0.89-0.90 with one; W69's 0.89 sits there).
- Per draw: true t, 40 outcome-forward calendars (k 3..42), 40 IAAFT surrogates of the draw's
  dose. Rules: **T** one-sided t >= 2; **F** T and forward rank <= 2 of 41; **I** T and IAAFT
  rank <= 2; **B** T and both; **SQ** the status quo (F if acf1 < 0.8, else B). 2,000 nulls per
  cell (SE about 0.5 points at 5%), 1,000 planted-signal controls per power cell (beta at 1x and 2x
  the gate's own b x SD: O68 -0.0225, O69 +0.0182 log points a year per dose SD, planted into
  every outcome row the forward calendars use). Seeds fixed (`default_rng([4310, cell])`).

## Result (one run, 2026-12-02 22:53 UTC; rates in %, MC SE in brackets in the results file)

**Size without a step** (both predicted signs; nominal 4.9%, mis-size line 7.3%):

| Design, dose | abs t >= 2 | T | F (forward) | I (IAAFT) | B (both) | SQ (acf rule) |
|---|---:|---:|---:|---:|---:|---:|
| O68, AR 0.70-0.95 | 2.0-6.0 | 0.9-3.1 | 0.1-1.2 | 0.8-2.8 | 0.1-1.1 | 0.1-1.2 |
| O68, real B68 IAAFT | 3.8 | 1.7-2.1 | 0.7-1.2 | 1.6-2.0 | 0.7-1.1 | 0.7-1.2 |
| O69, AR 0.70-0.95 | 27.8-50.4 | 13.3-25.3 | **7.1-11.0** | 3.8-5.0 | 3.1-4.0 | 3.9-**8.2** |
| O69, real B69 IAAFT | 63.3 | 30.4-32.9 | **15.5-17.7** | 4.3-5.9 | 3.1-4.9 | 3.2-4.9 |

**Size with the 1914 step** (the sign the real outcome's era shift favours, then the other):

| Design | T | F | I | B | SQ | other sign, SQ |
|---|---:|---:|---:|---:|---:|---:|
| O68 (favoured b < 0), AR 0.70-0.95 | 0.1-1.4 | 0.0-0.4 | 0.1-1.2 | 0.0-0.4 | 0.0-0.4 | 0.1 |
| O69 (favoured b > 0), AR 0.70-0.95 | **69.4-78.5** | **19.6-21.3** | **16.4-18.9** | **9.7-12.8** | **11.2-19.3** | 0.1-0.5 |

**Power** (the gate's sign, no step / with step):

| Design, planted | T | F | I | B | SQ |
|---|---:|---:|---:|---:|---:|
| O68, 1x (W68-sized) | 49-62 / 53-68 | 28-44 / 15-28 | 36-55 / 33-52 | 24-41 / 12-25 | 25-44 / 13-27 |
| O68, 2x | 81-87 / 96-99 | 58-78 / 51-74 | 66-79 / 69-90 | 52-73 / 42-70 | 53-77 / 43-72 |
| O69, 1x (W69-sized) | 86-98 / 99-100 | 58-81 / 68-93 | 52-81 / 81-96 | 43-72 / 62-91 | 45-80 / 63-92 |
| O69, 2x | 100 / 100 | 93-100 / 92-99 | 96-100 / 98-100 | 91-100 / 91-99 | 91-100 / 91-99 |

Ranges run over phi 0.70 -> 0.95 (power falls with phi). With the step, O69's power is inflated
by the same step-outcome alignment that makes its nulls pass (not a clean power number).

**Calibration against the real gates (descriptive).** The simulated null widths match the gates'
own: O68 forward SD 1.55-1.78 (W68 1.50), IAAFT SD 1.04-1.19 (W68 1.09); O69 with B69's spectrum
IAAFT SD 3.94 (W69 3.95), forward SD 3.37 (W69 2.60). The 1914 step alone moves O68's forward
median to +0.45..+0.61 (W68's real forward median +0.45) and O69's to -0.55..-0.71 (W69's
-1.51): W68's off-centre forward null is what an era step in an unrelated dose produces.

## Reading (no rule)

1. **Whether the NW t means anything depends on the outcome more than on the dose.** On the
   equity-minus-bond design (O68) every rule is conservative (T at most 3.1%; F, I, B, SQ at most
   1.2%), also at phi 0.95. On the bond-minus-bill design (O69, a slow outcome) |t| >= 2 in 28-50%
   of AR nulls and 63% with B69's own spectrum (W69's IAAFT null said 62%): a spurious-regression
   design where the t is no evidence at all.
2. **The outcome-forward calendar (wide-41's variant) is oversized on O69**: F 7.1-11.0% for AR
   doses and 15.5-17.7% for B69's spectrum; rank alone 10-20%. It is sized on O68 (conservative).
3. **IAAFT keeps its size everywhere without a step** (I 3.8-5.9%, B 3.1-4.9%). The status-quo
   acf rule is over the line in one cell, O69 phi 0.70 b < 0 (8.2%, SE 0.6; b > 0 7.0%): there 96%
   of draws have acf1 < 0.8, so the forward family gates alone. A W68-like dose (acf1 0.69) on a
   W69-like outcome would get the oversized rule.
4. **An era step lined up with the outcome's own era shift breaks every rule on O69**: favoured
   sign T about 70%, F and I 16-21%, "both" 9.7-12.8%, SQ 11-19%; the other sign under 2%. Neither
   family keeps the alignment (the forward calendars move the outcome past 1914; IAAFT moves the
   step), so the true fit is the only one that pairs the two steps. W69's real configuration
   (dose up 1.1 SD after 1914, outcome up 1.27 SD, acf1 0.89) is the O69 phi 0.95 step cell:
   "both" false passes 10.8% favoured. On O68 the step does no harm (the outcome's shift was
   0.38 SD, and the step makes the forward placebos lean the other way). This confirms the dry
   runs' descriptive 1914 FLAG as a real size problem when the outcome's era shift is large.
5. **Power against gate-sized effects.** A W68-sized effect (-2.25% a year per SD) on O68:
   "both" 24-41% (no step), 12-25% (step); IAAFT alone 33-55%, more than F (15-44%) at equal or
   lower size. A W69-sized effect on O69: "both" 43-72% (no step). The cost of "both" against F
   is 3-4.5 points on O68 (under #207's 5-point line); on O69 it is 9-15 points, but there F is
   oversized, so the comparison is not like for like.
6. **No verdict changes.** W68 failed its forward rank (10 of 41) and t (-1.16) on a design where
   every rule is conservative; W69 failed its IAAFT rank (3 of 41) on a design where its NW t is
   no evidence and, given its era step, even "both" would pass about 11% of nulls. Both stay dead;
   R68 and R69 stay not run.

Guess on the card, scored: NW t oversized at phi >= 0.8: only on O69 (O68 conservative); F
5-9%: 7-11% on O69, about 1% on O68; IAAFT near nominal and "both" 2-4%: yes (3.1-4.9%); step
favoured "both" 6-12%: 9.7-12.8% on O69, none on O68; power at 1x 15-35%: O68 12-41%, O69 43-91%.

## Proposed (descriptive, for the lead; nothing adopted)

- For pre-1939 JST world gates with outcome-forward calendars, let the IAAFT family gate at
  every acf (not only >= 0.8): on O69 the forward family alone is oversized at acf1 0.64-0.73,
  and on O68 IAAFT alone had more power than the forward family at no size cost.
- Treat the dry run's descriptive 1914 FLAG (easy side) as a size warning with a number: on a
  slow outcome with a 1 SD era shift, a kill-only pass on the flagged side would be a pass about
  10-19% of the time under no effect. A gate in that position can only kill.

## Limits

- One real outcome history per design: every draw meets the same outcome, so the sizes are
  conditional on it; the MC SE covers the dose draws, not the outcome's own sampling variance.
- AR(1) Gaussian doses and one step shape (a permanent step from 1914); real breadth doses are
  bounded shares with echoes (rho_k up to +0.77 / down to -0.68 for W69). Cell R keeps the real
  spectra but not the real step timing.
- The planted effect enters the regression's outcome directly (not the annual returns or the
  controls); with the step, O69's power is inflated by the step-outcome alignment.
- W62 and W65 (post-1950, 66-69 rows, one-year outcome, ordinary earlier-dose calendars, acf1
  0.42/0.65) are not simulated; nothing here extrapolates to them.

## Follow-ups (not run)

- DEEPER: an era remedy for pre-1939 JST gates (a 1914 dummy in every fit, or within-era
  demeaning of dose and outcome), simulated on O69's step cells for size and on the no-step cells
  for power cost, card first.
- WIDER: the same size grid on the post-1950 JST world designs (W62/W65's one-year outcomes,
  ordinary earlier-dose calendars, 66-69 rows), to see whether the bond-minus-bill / equity
  split in NW-t size holds after 1950.
