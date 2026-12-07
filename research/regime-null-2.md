# regime-null-2: a t-null from within-regime block resampling of the outcome holds size where every placebo family failed, at a small power cost on the slow dose

Lane `regime-null-2` (2026-12-07, UTC; DEEPER methods lane, desktop lead). Methodology study:
no strategy, no backtest, no new gate, no new verdict, no count change, **no adoption
decision**. Card: [`cards/regime-null-2.md`](cards/regime-null-2.md) (pushed before any number,
2570035). Code: `research/lib/regimenull2.py` (`sim`, `report`, `real`), offline tests
`tests/test_regimenull2.py` (5). Numbers:
[`results/regime-null-2-sim.md`](results/regime-null-2-sim.md),
[`results/regime-null-2-real.md`](results/regime-null-2-real.md). **No download**: the same
cached inputs regime-null-1 read (CFTC TFF zips; Yahoo daily files cached 2026-11-12, read as
cached, **no new request to any Yahoo host**; W58's NY Fed file; French factors). CPU only, three
processes of about 0.25 GB RSS each, under 3 minutes of compute per design.

**Question** (regime-null-1's DEEPER follow-up, PR #360): regime-keeping placebo families fix
the rank but not the size, because for persistent doses a break moves the true t itself and the
t >= 2 line lets it through. Here the dose is kept fixed and the **t's own null** is built by
resampling the outcome together with its controls in blocks **within** the regime blocks (rows
before / from 2009-01-01): every null draw keeps the dose's alignment with the outcome's regime
means (the break's share of t), only the timing inside each regime is random. Rule **TN**: pass if
the true t is beyond all but 2/41 of 399 null draws on the predicted side.

## Answer in six lines

1. **TN under block permutation (BP, primary) meets the card's size bar with one borderline
   cell.** Over 17 null cells x 2 signs on five designs the largest rate is **7.8%** (D86f, cell
   R, b < 0; the line is 7.5%, SE about 0.8: borderline, not decided); the next are 6.9 and 6.7%
   (D86f S and D). On the cells where everything else failed: D46 step **3.5 / 4.8%** (status quo
   16.6 / 1.2, F2 10.8, B 6.9 / 4.7), D46 dip **5.7 / 1.5%** (12.1, 9.1, 8.9), D86 step
   **4.5 / 2.8%** (8.0 / 0.4).
2. **The break's share sits in the null's centre, as designed**: on D46's step the mean true t is
   -1.05 and the mean null median -1.07; on D86's step -0.68 and -0.66; on D58's step +0.35 and
   +0.38. The dip on D46 is centred only in part (-0.68 against -0.37): the dip ends inside the
   post-2009 regime, which the 2009 cut does not see.
3. **Not over-conservative** (bar 2): on the no-break designs D46f / D86f, cell G, TN gives
   3.5 / 3.8% and 5.3 / 4.6% (means 3.7 and 5.0, line 2.5). It also sizes the slow dose's plain
   NW t: the null SD of t is 1.22 on D46 and 1.31 on D46f (above 1), the over-dispersion that the
   t >= 2 line alone does not correct (SQ's D46 G 7.0 / 5.9%).
4. **Power** (planted R^2 1% weekly, 5% monthly; mean of the two signs, TN against SQ): D86
   **51.0 against 36.3** (+14.7), D58 58.2 / 50.3 (+7.9), D86f 45.8 / 38.3 (+7.5), D46
   **32.9 / 36.9 (-4.0)**, D46f 28.9 / 35.4 (-6.5). A real effect through a dose with a regime
   step (PS, D46): 28.2 against 35.9 (-7.7), but SQ's PS figure is its break bias (57.6% on the
   favoured sign, 14.2% on the other; TN 28.0 / 28.4, symmetric). No design loses more than 10
   points: **not "costly"** under the card's line.
5. **Secondary readings**: SB (stationary bootstrap) sizes like BP (max 7.2%, D46f D; D86f R
   6.9) with 1-6 points less power on the monthly designs; TN+t (t line kept) has the lowest
   rates everywhere (max 6.0%) but loses 7.8 points on D46 and 15.5 on D46's PS (costly);
   TN+F0 sits between. Block length: D86 is flat in L (7 / 13 / 26); on D46 L = 12 (equal to the
   12-month overlap) inflates the step to 7.9% (b > 0), L = 24 and 48 do not.
6. **No verdict changes, nothing re-scored** (Part C, descriptive): W86's t -0.78 sits at its
   t-null's median (-0.84; p 0.48 on its predicted b > 0), W58's +1.16 at p 0.83 (predicted
   b < 0), W46's -1.09 at p 0.19. All three stay dead as recorded.

## The null and the rules (as on the card)

- Rows i in calendar order at grid positions c_i, outcome y, controls z, dose x on the rows. A
  null draw maps every row to a row of the same regime; t* is the design's own NW t of x in OLS of
  y[pi] on z[pi] and x, NW over the rows' calendar positions (the dose's time order),
  `gatenull4.nw_t_cols`. The identity map is the true t.
- **BP**: per regime, a random circular offset, blocks of L rows in random order; every row once,
  so each regime's means of y and z are kept exactly. **SB**: stationary bootstrap within each
  regime (circular, geometric blocks, mean L), with replacement.
- L = 13 weekly rows (D86, D58), 24 monthly rows (D46); D86's pre-2009 regime has 13 rows (17
  calendar weeks), so it is exactly one block of 13 (no merging, no remainder) and its null draws
  are only its 13 circular rotations. B = 399 draws per group of 100 sims (shared by the group's sims).
- **TN**: at most 18 of 399 draws at or beyond the true t on the predicted side (p <= 2/41).
  **TN+t**: and s t >= 2. **TN+F0**: and rank <= 2 of 41 among the shifted calendars.
  Comparators on the same doses: **SQ** (s t >= 2 and shifted rank <= 2 of 41), regime-null-1's
  **F2** and **B** (single form).

## Size (false passes in %, b < 0 / b > 0; 1,000 sims a cell)

| Design | Cell | SQ | F2 | B | **TN BP** | TN+t BP | TN+F0 BP | TN SB |
|---|---|---|---|---|---|---|---|---|
| D86 | G | 3.7 / 3.2 | 3.8 / 4.2 | 4.5 / 4.4 | 3.3 / 3.8 | 1.7 / 2.4 | 2.7 / 2.3 | 3.8 / 4.1 |
| | S | **8.0** / 0.4 | **10.3** / 0.5 | 5.5 / 4.1 | 4.5 / 2.8 | 4.0 / 0.3 | 3.9 / 1.9 | 4.8 / 3.2 |
| | D | 1.6 / 2.7 | 1.9 / 2.6 | 2.7 / 5.1 | 1.8 / 4.6 | 1.1 / 1.5 | 1.1 / 3.1 | 2.1 / 4.8 |
| | R | 3.0 / 4.6 | 3.6 / 5.1 | 6.3 / 7.1 | 4.3 / 4.1 | 2.0 / 2.6 | 3.5 / 3.1 | 4.3 / 4.8 |
| D58 | G | 1.9 / 2.2 | 2.3 / 2.0 | 1.8 / 2.2 | 3.2 / 4.1 | 2.4 / 2.8 | 2.3 / 2.8 | 3.0 / 4.2 |
| | S | 0.8 / 4.6 | 0.7 / 3.7 | 3.0 / 3.2 | 5.5 / 4.2 | 1.0 / 4.0 | 3.0 / 3.6 | 3.8 / 3.0 |
| | D | 1.0 / 2.7 | 0.9 / 2.7 | 1.0 / 2.1 | 4.5 / 2.7 | 3.1 / 2.3 | 1.1 / 2.6 | 4.1 / 2.8 |
| D46 | G | 7.0 / 5.9 | 5.3 / 5.5 | 5.1 / 6.0 | 4.0 / 4.3 | 2.3 / 2.7 | 3.1 / 4.0 | 3.0 / 3.8 |
| | S | **16.6** / 1.2 | **10.8** / 1.2 | 6.9 / 4.7 | 3.5 / 4.8 | 3.3 / 0.8 | 3.2 / 3.1 | 3.9 / 2.2 |
| | D | **12.1** / 1.0 | **9.1** / 0.7 | **8.9** / 1.5 | 5.7 / 1.5 | 4.3 / 0.4 | 5.1 / 1.3 | 6.2 / 0.7 |
| D46f | G | 4.2 / 5.1 | 4.9 / 5.5 | 5.1 / 6.0 | 3.5 / 3.8 | 2.7 / 3.4 | 3.0 / 3.1 | 2.7 / 3.6 |
| | S | 3.7 / 3.2 | 4.0 / 3.9 | 6.9 / 4.7 | 3.7 / 3.3 | 2.9 / 2.5 | 3.1 / 2.5 | 3.7 / 1.9 |
| | D | 6.8 / 1.9 | **7.9** / 2.6 | **8.9** / 1.5 | 6.5 / 1.3 | 5.4 / 1.0 | 5.7 / 0.9 | 7.2 / 0.5 |
| D86f | G | 4.0 / 3.5 | 4.0 / 3.7 | 4.5 / 4.4 | 5.3 / 4.6 | 3.9 / 3.6 | 5.1 / 4.0 | 5.3 / 4.7 |
| | S | 5.3 / 2.6 | 5.6 / 2.5 | 5.5 / 4.1 | 6.9 / 3.8 | 6.0 / 2.6 | 5.7 / 3.5 | 6.6 / 4.3 |
| | D | 2.1 / 4.0 | 2.0 / 3.9 | 2.7 / 5.1 | 2.8 / 6.7 | 2.0 / 4.4 | 2.6 / 5.4 | 3.5 / 6.6 |
| | R | 3.9 / 5.8 | 4.0 / 6.1 | 6.3 / 7.1 | *7.8* / 5.9 | 4.1 / 5.0 | 7.0 / 5.0 | 6.9 / 6.4 |

Bold: over 7.5%. Italic: borderline (within 1 SE of 7.5%). SQ, F2, B reproduce regime-null-1's
pattern on fresh draws (seed 7201 against 7101): D46 step 16.6 against its 15.8, F2 10.8 against
9.8, B 6.9 / 4.7 against 6.6 / 6.5; D86 step 8.0 against 7.2.

## Power (pass rate on the planted sign, mean of the two signs, %)

| Design | SQ | F2 | B | **TN BP** | TN+t BP | TN+F0 BP | TN SB | TN - SQ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| D86 (R^2 1%) | 36.3 | 37.6 | 41.8 | 51.0 | 36.9 | 39.8 | 52.9 | +14.7 |
| D58 (1%) | 50.3 | 49.2 | 50.4 | 58.2 | 55.3 | 50.9 | 58.7 | +7.9 |
| D46 (5%) | 36.9 | 35.5 | 35.1 | 32.9 | 29.1 | 29.7 | 31.1 | -4.0 |
| D46f (5%) | 35.4 | 37.5 | 33.7 | 28.9 | 28.9 | 25.6 | 27.8 | -6.5 |
| D86f (1%) | 38.3 | 38.4 | 38.4 | 45.8 | 41.3 | 40.9 | 47.4 | +7.5 |
| D46 PS (5%, S dose) | 35.9 | 31.1 | 31.7 | 28.2 | 20.4 | 23.7 | 22.1 | -7.7 |
| D46f PS | 33.4 | 36.2 | 30.3 | 25.6 | 25.6 | 22.2 | 19.7 | -7.8 |

D46 PS by sign: SQ 57.6 (favoured b < 0) / 14.2, TN 28.0 / 28.4. SQ's PS mean carries its break
bias; against the unfavoured sign TN gains 14 points.

**Why TN gains on the weekly designs and loses on the monthly one.** TN has no fixed t line, so
it uses its whole nominal level where the null SD is near 1 (D86, D58: the status quo's G rates
of 2-4% show SQ is conservative there). On D46 the slow dose's share of signal that lies between
the regimes is put into the null's centre (a planted effect through x moves the regime means of
y too, and BP keeps them), and the null SD is 1.22-1.31, so the threshold is wider than t = 2.

## Block length (TN BP, b < 0 / b > 0)

| Design | L | G | S |
|---|---:|---|---|
| D86 | 7 | 3.1 / 3.1 | 3.8 / 2.6 |
| | **13** | 3.3 / 3.8 | 4.5 / 2.8 |
| | 26 | 3.9 / 3.8 | 4.8 / 3.2 |
| D46 | 12 | 4.8 / 5.1 | 4.8 / **7.9** |
| | **24** | 4.0 / 4.3 | 3.5 / 4.8 |
| | 48 | 4.0 / 3.0 | 3.9 / 4.5 |

A block equal to the outcome's overlap (12 months on a 12-month outcome) is too short; twice the
overlap or more is stable.

## Part C: the real gates against the t-null (descriptive; no re-score)

| Gate | rows | true t | null median | null 5% / 95% | p (predicted sign) |
|---|---:|---:|---:|---|---:|
| W86 | 848 | -0.78 | -0.84 | -2.28 / +0.71 | 0.475 (b > 0) |
| W58 | 1,021 | +1.16 | -0.04 | -1.90 / +1.92 | 0.832 (b < 0) |
| W46 | 405 | -1.09 | +0.09 | -2.09 / +2.10 | 0.192 (b < 0) |

W86's t-null is centred at -0.84, where W86's t is: the null carries the alignment of W86's dose
with the 2008-09 crash rows (regime-null-1's Part 1 reading), and the true t is not unusual
against it. True t reproduce the gates (-0.78, +1.16, -1.09). Nothing changes.

## Bar (card) and reading

- TN BP: bar 1 (both signs <= 7.5% in all 17 null cells): met in 33 of 34 cell-signs, **one
  borderline** (D86f R 7.8%, within 1 SE; not decided). Bar 2 (no-break G mean >= 2.5%): met
  (3.7, 5.0). Bar 3: no design more than 10 points below SQ (worst -7.8 on D46f PS): not
  costly. Reading under the card: **size-safe with one borderline cell; not costly**.
- Secondary readings (six were looked at; not pre-registered as the result): TN+t meets 1-2
  cleanly (max 6.0%) but is costly on D46 PS (-15.5); TN+F0 meets 1-2 (max 7.0%), costly on D46
  PS (-12.2); TN SB meets 1 (max 7.2%), costly on D46 PS (-13.8) and D46f PS (-13.7).

## Guess against result

- TN BP holds D46's step, favoured 5-8%: **better** (3.5 / 4.8%); the dip 5-8%: right (5.7%).
- G weekly 4-6%: slightly lower (3.2-4.1%); D46 G 5-9% (over-rejection risk): **wrong**, 4.0 /
  4.3%, no over-rejection.
- No-break designs 3-6%: right (3.5-5.3% in G).
- SB 0-2 points more conservative: about right on size; on power it loses up to 6 points on
  the monthly designs (more than guessed).
- Power weekly 0 to +15: right (+7.5 to +14.7). D46 -5 to -15: **slightly better** (-4.0).
  PS loss 10-25: **better** (-7.7), partly because SQ's PS is inflated by its bias.
- TN+t below TN and SQ in size: right; below both in power: wrong on the weekly designs (about
  SQ's power there).
- Probability TN BP meets 1-2: 45%; also not costly: 30%. Result: met with one borderline cell,
  not costly.

## Limits

- One break date (2009-01-01) cut into two regimes; a break inside a regime (D46's dip ends in
  2013) is only partly centred (D46 D: mean t -0.68, null median -0.37; D46f D still 6.5%). The
  null keeps what the cut says is a regime; a wrong or missing cut leaves that part in the t.
- The cut is fixed by the analyst. Chosen per gate, it would be a forking path; a protocol use
  would have to fix it once (2009-01-01 for US post-crisis designs) or derive it mechanically.
- Synthetic Gaussian AR(1) doses on regular grids (regime-null-1's limits); single form only
  (no phase / IAAFT leg, no #284 S kill, no panel designs).
- The 399 null draws are shared by the 100 sims of a group, so the rates' errors are a little
  larger than binomial; with ten groups per cell the effect is small but not measured.
- D86f's borderline cell is R (W86's real dose IAAFT-resampled) on the flattened outcome; why the
  flat twin of D86 runs about 1-2 points hotter than D86 under TN (G 5.3 / 4.6 against 3.3 / 3.8)
  was not traced (D86's pre-cut regime has only 13 crisis rows, a single block).
- One seed; the borderline cell would need a second run (fresh seed) to be decided.

## Proposals (for the lead; descriptive, not adopted)

- **Candidate rule for single-series gates with a slow dose and a known regime cut**: replace
  the "s t >= 2" line by TN under BP (cut 2009-01-01, L at least twice the outcome's overlap,
  399+ draws, p <= 2/41), keeping the shifted rank and the other legs. On these designs it holds
  size where SQ, F2 and B fail and costs at most 4-8 points of power on the monthly design while
  gaining 8-15 on the weekly ones. Before any adoption: a confirmatory run with a fresh seed and
  the full gate (phase / IAAFT legs) on one more design, and a fixed rule for the cut.
- **Kill-only variant** (if the lead prefers not to loosen anything): add TN as an extra kill to
  the status quo (SQ and TN). Not sized here as such; TN+F0 and TN+t bound it from above.
- **Dry-run line** (descriptive, as #272's): print the t-null's median beside the true t; a
  median beyond +-0.5 marks a t carrying a regime share (W86: -0.84).

## Follow-ups

- **DEEPER**: confirmatory run of TN BP with a fresh seed on the same cells plus W88's design
  (wide-54's TFF dealers, the same post-2009 lean), with the gate's phase / IAAFT legs; decide the
  D86f R borderline. Card first.
- **DEEPER**: TN on the panel DK designs (shift-wave-2's W39 / W55 / W56) with the regime cut
  per market; the panel analogue resamples (y, z) per market within regime.
- **DEEPER (low)**: a mechanical cut (e.g. the largest break in the outcome's mean by a
  pre-specified test on data before the gate window) instead of a fixed 2009-01-01.
- **Do not redo**: TN / TN+t / TN+F0 under BP and SB on D86, D58, D46, D46f, D86f with these
  cells (seed 7201).

Rows logged in `tries.md`: 2 `note` (Parts A/B, Part C).

## Review check (2026-12-07, PR reviewer; outside the card)

The committed code reproduces D46 S and D86f R exactly (SQ, F2, B, TN BP; seed 7201). An
independent re-implementation of TN BP (own block permutation, same `nw_t_cols`, 1,000 sims x
399 draws) with fresh seeds: D46 S 3.3 / 5.2% (record 3.5 / 4.8), D86 R 5.0 / 4.8 (4.3 / 4.1),
and D86f R over four seeds 7.9 / 5.1, 7.7 / 6.9, 6.1 / 7.3, 7.3 / 7.2 (record 7.8 / 5.9; MC SE
about 0.8 each). D86f R b < 0 pools to about 7.4% over the five runs: at the 7.5% line, so the
borderline is real (about 1.5 times the nominal 4.88%), not a seed-7201 fluke. The reading
stands. Correction in review: D86's pre-2009 regime has 13 rows, not 17 (17 is its calendar
weeks, regime-null-1's figure).

## Lead calls (desktop lead, 2026-12-07)

- **TN is not adopted now.** Adoption would need (a) the confirmatory run (fresh seed, W88's
  design added, the gate's phase / IAAFT legs, deciding the D86f R borderline) and (b) a fixed,
  pre-stated rule for the regime cut. The confirmatory run is queued as lane `regime-null-3`
  (next window); card first.
- **Kill-only variant** (TN as an extra kill beside the status quo): not sized here, so not
  adopted.
- Nothing re-scored; counts unchanged (main: 132 mechanisms, 90 gates, bar 0.10 / 132 =
  0.00076).
