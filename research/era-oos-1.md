# era-oos-1: out-of-sample check of era-screen-1's |era-dummy t| >= 1.0 screen

Lane `era-oos-1` (2026-12-03, UTC; DEEPER methods lane, simulation; the era-screen-1 follow-up
"DEEPER (era-screen-1): out-of-sample check of the 1.0 threshold (and the post hoc 'calendar rank
of the pure step <= 12' refinement) on smaller steps and on the pre-1939 annual designs; card
first"). Methodology study: no strategy, no backtest, no new gate, **no verdict changes, no count
change, nothing adopted**; the reading below is proposed only (open decision 7 stays open).
Card [`cards/era-oos-1.md`](cards/era-oos-1.md) pushed before any number (27d790e); code
`research/lib/eraoos1.py` (imports `erascreen1`, `erabreak1`, `sizepost1950`, `annualsize1`;
adds only a step-size argument, the pre-1939 draw loop and predictors, and the scoring) and three
offline tests `tests/test_eraoos1.py` pushed before the run (5f41578). Numbers:
[`results/era-oos-1.md`](results/era-oos-1.md) and `results/era-oos-1.json` (one run,
2026-12-03 08:32-08:41 UTC, 2 workers). No download: cached JST R6 only (0 bytes new).

**Synthetic AR(1) doses only**, against the gates' real outcome designs.

## Design (from the card)

- **Frozen rules, as era-screen-1 states them**: R1 flags a design-year iff |era-dummy t at Y| >=
  1.0; R2 iff R1 and the calendar rank of the pure step (era-screen-1's `rank_cal`, over the 40
  earlier-dose / forward calendars) <= 12.
- **A1 / A2**: era-screen-1's five post-1950 designs (O62, O65, O71, X71eb, X71bb) x Y = 1960,
  ..., 2005 with a **+0.75 / +1.0 AR-SD** step (era-screen-1 used +1.5): 50 design-years each,
  the same predictors, new labels.
- **B**: annual-size-1 / era-fix-1's pre-1939 designs **O68** (W68 shape, equity minus bonds, 37
  rows) and **O69** (W69 shape, bonds minus bills, 46 rows), +1.5 AR-SD step at Y = 1895, ...,
  1930: 16 design-years (none dropped: every Y has >= 5 true rows on each side). New outcome
  histories, NW lags 3, annual-size-1's rules.
- phi 0.30-0.95 (six cells) everywhere; **696 null cells x 1,000 draws** (MC SE 0.8 points at
  7.3%); NONE only. Label (era-screen-1's): **dangerous** = B or SQ over 7.3% in >= 2 of the six
  phi cells, either side. AUC of P1 = |era-dummy t| with an MC SE (400 label re-draws from the
  cells' binomial MC SEs) and a bootstrap SE (clusters = designs in A; design-years in B).
- Code check (offline test on a toy design): the step argument at +1.5 reproduces
  era-screen-1's cell rates exactly with the same seed.

## Result

| Set | design-years | dangerous | AUC P1 (MC SE, boot SE) | R1 flagged / caught / missed / false | R2 flagged / caught / missed / false |
|---|---:|---:|---|---|---|
| A1 (+0.75 SD) | 50 | 11 | 0.946 (0.017, 0.023) | 25 / 11 / **0** / 14 | 21 / 11 / 0 / 10 |
| A2 (+1.0 SD) | 50 | 15 | 0.981 (0.010, 0.019) | 25 / 15 / **0** / 10 | 21 / 14 / 1 (b) / 7 |
| B (pre-1939, +1.5 SD) | 16 | 5 | 1.000 (0.000, 0.000) | 7 / 5 / **0** / 2 | 6 / 5 / 0 / 1 |
| Pooled | 116 | 31 | - | 57 / 31 / **0** / 26 | 48 / 30 / 1 (b) / 18 |

- **R1 misses nothing out of sample**: 31 of 31 dangerous design-years caught; hit rate 1.00 in
  each set; false-alarm share 14/25, 10/25, 2/7 (26 of 57 flags pooled). Under label noise the
  mean R1 misses are 0.00 / 0.00 / 0.00 (SD up to 0.05).
- **R2 misses one**: A2's X71bb 1975 (t +2.35, calendar rank 22; borderline label, severity
  7.6%, counted half). It saves 8 false alarms (18 vs 26). Label-noise mean R2 misses 0.14 / 0.59
  / 0.00.
- The lowest |era-dummy t| of any dangerous design-year out of sample is **1.41** (X71eb 1995,
  in A1 and A2, borderline). On the 0.25 grid the largest miss-free threshold is 1.25 in A1 and
  A2 and 3.25 in B (era-screen-1's in-sample 1.0 came from O71 1965 at -1.13, borderline, which is
  not dangerous at the smaller steps).
- **Pre-1939 (B)**: all five dangerous design-years are on O69 (bond-minus-bill) at 1910-1930,
  |t| 3.45-5.99, severity 14-38%; O68 has none (max severity 5.1%). The two R1 false alarms are
  O69 1905 (+1.84, rank 17, max 4.0%) and O68 1925 (-1.48, max 5.1%). No B design-year sits
  between 1.0 and 3.45 and is dangerous, so B confirms the screen's direction but does not test
  the 1.0 cut itself.
- The side: no design-year in any set is dangerous only on the side opposite the era-dummy t's
  sign (31 of 31 on the named side).
- Smaller steps damage less but not much less: 11 (+0.75) and 15 (+1.0) of 50 dangerous vs 18 at
  +1.5 in era-screen-1, on the same design-years ranked by the same t.

**Verdict (card reading rule)**: **R1 holds out of sample** (0 counted misses pooled; weak test: 25 of the 31 catches are guaranteed by the in-sample
result, the other 6 are at abs t >= 2.35; no missed
severity); **R2 holds** (0.5 counted misses, severity 7.6%) **but is not proposed**: its pooled
false alarms (18) exceed two-thirds of R1's (17.3). Set B shows no failure to transfer (AUC 1.000
with 5 dangerous, 2 designs).

## Reading (descriptive)

1. **The 1.0 screen did not miss on 116 design-year x step cases outside its tuning grid** (100 are the
in-sample design-years at smaller steps; 25 of A's 26 dangerous cases are in-sample dangerous
design-years with the same t, so caught by construction; two smaller steps,
   two pre-1939 outcome histories). It is conservative: out of sample nothing below 1.41 was
   dangerous, and about half its flags are false alarms on the post-1950 designs at small steps.
2. **Set A is a weak test by construction.** The predictors are the same as in-sample and a
   smaller step mostly removes danger, so A could only fail if danger appeared at a design-year
   with small t that the +1.5 step left safe. It did not (none dangerous below 1.41). A tells us
   1.0 is not too high for smaller steps; it does not test new histories.
3. **Set B is the only new-history test and it is easy.** The pre-1939 dangerous design-years
   all have |t| >= 3.45 (O69's bond-minus-bill outcome shifts strongly across the WWI era), and
   O68 has no danger at all. 16 dependent design-years on two outcomes give AUC 1.000 but no
   case near the threshold: they neither confirm nor refute 1.0 against, say, 1.25 or 1.5.
4. **The calendar-rank refinement (R2) is not worth its miss**: it removes the false alarms with
   calendar ranks 17-40 (X71bb 1970 / 1975 and X71eb 1965 / 1980 in A, O69 1905 in B) but
   drops X71bb 1975 when the step is +1.0 (rank 22, borderline
   dangerous), the same bond-minus-bill pattern era-break-1 saw at 1973.
5. **No verdict changes.** No real dose was fitted; W62, W65, W68, W69 and W71 stay as they are.
   The count is unchanged.

Guess on the card, scored: A1 0-4 dangerous at P1 >= 2: wrong (11, down to 1.41), no miss yes,
about 20 false alarms: 14; A2 5-10 dangerous: more (15), no miss yes, 10-15 false alarms: 10;
B 4-10 of 16 dangerous: 5 yes, 0-2 R1 misses: 0, AUC 0.80-0.95: higher (1.000); R2 may miss one
in B: no (it missed one in A2); overall R1 holds: yes; R2 unclear: holds (but not cheap enough).

## Proposed (for the lead; nothing adopted, decision 7 stays open)

- Keep era-screen-1's **|era-dummy t at Y| >= 1.0** as the screen in decision 7's proposal: it
  held out of sample (0 of 31 missed). Out of sample a cut of 1.25 would also have missed none;
  the evidence does not separate 1.0 from 1.25, and 1.0 is the safer, pre-registered value.
- Drop the post hoc "calendar rank <= 12" refinement (misses one, saves too few false alarms
  under the card's rule).

## Limits

- Set A reuses era-screen-1's outcome histories and predictors; only the step size is new.
- Set B: two outcome histories, 16 strongly dependent design-years, every dangerous one on O69;
  the design-year bootstrap SE (0.000 at AUC 1.000) is meaningless there.
- 1,000 draws per cell (MC SE 0.8 points): labels are noisier than era-screen-1's; 15
  borderline labels across A1 / A2 (none in B).
- Gaussian AR(1) doses, one permanent step shape; no ramp, no wrong-year step, no panel / DK t
  designs.

## Follow-ups (not run)

- DEEPER (era-oos-1): a hard out-of-sample case for the cut: outcome histories with design-years
  near |t| 1.0-1.5 that are new (e.g. the post-1950 panel designs with DK t, joined with the
  era-screen-1 WIDER follow-up, or the pre-1939 single-country JST outcomes), card first, with
  1.0 frozen.
- DEEPER (era-oos-1): a ramp or partial step (dose shift spread over 3-5 years) at the same
  design-years, scoring R1 frozen.
