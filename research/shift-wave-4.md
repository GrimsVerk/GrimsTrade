# shift-wave-4: the gate rule is sized below the 0.8 line on W72's and W75's 3-month overlapping designs; "t >= 2 and shifted" passes 1.9-4.7% of null doses (none over 5% at 2 SE in 16 cell-arms), "both" 1.7-3.4%; W75's fail is unaffected; no rule change

Methods lane `shift-wave-4`, 2026-12-07 (UTC, about 15:00-15:30; DEEPER, simulation, descriptive;
desktop cache). Branch `shift-wave-4` (from `main` 0c3b8fa), PR #373. Follow-up of
shift-wave-3 (#361, merged during this lane): "the same size check for a 3-month overlapping outcome (NW 3) on
short rows, the design of W72 (333 rows) and W75 (249 rows, acf 0.72, gated on TS alone)".
Research only: no strategy, no gate, **nothing re-scored, no verdict or count change, nothing
adopted**. No download (0 bytes); cached files read as they are (wide-44's EIA files, wide-46's
Federal Register counts, French factors 2026-11-12, wide-32's ALFRED vintages for D200); no
Yahoo file read. Per-draw arrays (20 npz files, 2.2 MB) stay in scratch.

- Card [`cards/shift-wave-4.md`](cards/shift-wave-4.md), pushed before any number (3504bb9).
- Code `research/lib/shiftwave4.py` (imports `shiftwave1`, `wide44`, `wide46`, `wide28`,
  `wide32`; re-implements shift-wave-3's small helpers rather than importing its unmerged
  module) and offline tests `tests/test_shiftwave4.py` (6), pushed before the run (74978ee).
- **Code check before any draw (passed)**: the batched fitter equals the gate's own fitter on
  the real dose at all 41 calendars: W72 (`wide44.fit`) to 9e-14, t -0.2838 (published -0.28);
  W75 (`wide28.fit`) to 5e-13, t -0.2583 (published -0.26); D51 (`wide28.fit`, for D200) to
  6e-13, t -0.4163 (published -0.416). Rows contiguous (333, 249, 406); D200 = 2008-03 ..
  2024-10. Real dose acf1 over rows + 103 months: W72 0.96, W75 0.70.
- One run, 15:05:40-15:14:48 UTC: four CPU workers (W72, W75, power, optional D200), one
  thread each; total RSS about 0.4 GB when sampled at the start (peak not logged; the arrays per
  batch are small). Main part done 15:12:58, power 15:07. A first launch at 15:05:40 exited at
  once (exit 127: `/usr/bin/time` is not installed on this machine); it computed nothing and was
  relaunched unchanged without the timer. **No cell was cut.** The optional section ran in the
  fourth slot at the same time rather than after the main part (the card's wording was "only if
  the main part is done inside the budget"; it was, with no slot taken from it).
- Tables [`results/shift-wave-4.md`](results/shift-wave-4.md), every number in
  `results/shift-wave-4.json`.

## Question

The single-series gate rule (gate-null-2, #207) asks for "t >= 2 and shifted rank <= 2 of 41"
(TS) and, when the dose's lag-1 acf is 0.8 or more, also rank <= 2 of 41 among surrogates
("both", TSB). shift-wave-3 found TS sized below the line on 12-month overlapping designs. Is
it also sized on the two real gates with a **3-month** overlapping outcome on short rows: W72
(WTI futures excess return, 333 rows, favoured sign b < 0) and W75 (French Mkt-RF, 249 rows,
favoured sign b > 0, gated on TS alone at dose acf 0.72)? And could W75's verdict be affected?

## Method (the card's, as run)

- **Designs**: each gate's real outcome (summed over m+2 .. m+4), controls (own past 12-month and
  1-month return, realised variance, constant) and rows; NW 3; shifts k 25..103.
- **Null doses**: Gaussian AR(1), phi 0 (WN), 0.5, 0.7, 0.8 and the reference 0.9; arm N = raw
  minus its past 60-month mean, arm L = raw (paired). 20 cell-arms x 4,000 draws. Nested IAAFT
  rank (40 surrogates of the draw's own dose) on the first 1,000 draws and on every draw passing
  TS on either side, so TSB is exact over all 4,000.
- **Bar** (the lead's): TS on the favoured sign is "over" if rate minus 2 MC SE > 5.0%.
- **Power**: level arm of WN, AR50, AR80 on both designs, 1,000 draws, planted slope with the
  favoured sign and partial R^2 1%.
- **Optional** (declared on the card): log-normal (LN0 iid, LN80 of a unit-variance AR 0.8,
  acf 0.70) and spike doses (J0 iid: 5% jumps of SD 5 on SD 0.2 noise; J70: the same fed into
  an AR 0.7) on shift-wave-3's D200 (12-month outcome, NW 12, 200 rows), against 4.88%.

## Result

Rates in % on the gate's favoured sign (MC SE 0.2-0.4 for T, TS, TSB, S; 0.6-0.8 for I on
1,000 draws). Ranges over both arms:

| Design | Dose | mean acf1 (share >= 0.8) | T | **TS** | **TSB** | S | I | abs t >= 2 | TS other sign |
|---|---|---|---|---|---|---|---|---|---|
| W72 (333 rows) | WN | 0.00 (0%) | 2.1-2.2 | **1.9-2.0** | 1.7-1.8 | 4.4-4.5 | 4.3-4.6 | 5.0-5.2 | 2.6-2.7 |
| | AR 0.5 | 0.49-0.50 (0%) | 3.2-3.4 | **2.7-2.8** | 2.2-2.3 | 4.9-5.0 | 4.5 | 6.8-7.0 | 2.9-3.0 |
| | AR 0.7 | 0.69 (0%) | 4.4-5.0 | **3.2-3.5** | 2.6-3.0 | 5.5-5.8 | 5.3-5.6 | 8.8-9.6 | 3.2 |
| | AR 0.8 | 0.79 (42-43%) | 4.1-4.6 | **3.2-3.5** | 2.6-2.8 | 5.8-6.1 | 5.1-5.2 | 8.3-9.1 | 3.2-3.5 |
| | AR 0.9 (reference) | 0.89 (100%) | 3.9-4.2 | 3.0-3.1 | 2.4-2.5 | 7.5-7.7 | 5.2-5.3 | 7.8-8.3 | 3.1-3.2 |
| W75 (249 rows) | WN | 0.00 (0%) | 2.9-3.0 | **2.6** | 2.3-2.4 | 5.2-5.3 | 5.0-5.3 | 5.5-5.6 | 2.3-2.4 |
| | AR 0.5 | 0.49-0.50 (0%) | 4.2 | **3.3** | 2.5 | 5.3-5.4 | 3.8-4.3 | 8.3-8.4 | 3.0-3.3 |
| | AR 0.7 (nearest W75's own dose) | 0.69 (0%) | 6.0 | **4.0-4.1** | 3.0-3.1 | 6.0 | 4.6-5.6 | 11.0-11.1 | 3.5-3.6 |
| | AR 0.8 | 0.79 (42-44%) | 7.1 | **4.5-4.7** | 3.3-3.4 | 6.6-6.7 | 4.3-5.1 | 13.3-13.4 | 4.2 |
| | AR 0.9 (reference) | 0.89 (100%) | 7.0-7.2 | 4.8-4.9 | 3.2-3.3 | 8.6-9.0 | 5.6-6.2 | 13.9-14.1 | 5.1-5.2 |

Power at partial R^2 1% on the favoured sign (level arm, 1,000 draws; cost = TS minus TSB,
paired SE):

| Cell | T | TS | TSB | cost of "both" |
|---|---:|---:|---:|---:|
| W72 WN | 50.6 | 48.9 | 46.9 | 2.0 (0.4) |
| W72 AR 0.5 | 35.5 | 30.2 | 27.8 | 2.4 (0.5) |
| W72 AR 0.8 | 29.6 | 24.5 | 20.5 | 4.0 (0.6) |
| W75 WN | 40.1 | 37.3 | 35.2 | 2.1 (0.5) |
| W75 AR 0.5 | 30.6 | 26.2 | 22.4 | 3.8 (0.6) |
| W75 AR 0.8 | 29.7 | 23.0 | 17.8 | 5.2 (0.7) |

Optional (D200, 12-month outcome, predicted side b > 0, 4,000 draws per cell-arm):

| Dose | mean acf1 | T | **TS** | TSB | S | I | abs t >= 2 |
|---|---|---|---|---|---|---|---|
| LN0 (log-normal, iid) | 0.00 | 5.2-5.4 | **3.3-3.4** | 2.6-2.8 | 5.7-5.8 | 4.7-5.5 | 8.3-8.7 |
| LN80 (log-normal, acf 0.7) | 0.69-0.70 | 8.3-9.3 | **4.7-4.8** | 2.9-3.2 | 6.4-6.7 | 5.8-6.0 | 15.4-16.3 |
| J0 (spikes, iid) | 0.00 | 6.7-7.4 | **4.2-4.6** | 2.6-3.0 | 6.4-6.7 | 3.9-5.5 | 12.3-13.8 |
| J70 (spikes with decay) | 0.69 | 7.4-8.1 | **4.5-4.8** | 3.1-3.2 | 6.3-6.7 | 3.7-4.4 | 15.3-16.7 |

## Reading (by the card's rules)

1. **Rule 1: "holds".** 0 of 16 below-the-line cell-arms over the 5.0% bar on the favoured sign
   (other sign: 0 of 16; against shift-wave-3's 4.88%: 0 of 16). TS rises with the dose's memory
   on W75 (WN 2.6%, AR 0.8 4.5-4.7%) and hardly on W72 (1.9-3.5%); the highest below-the-line
   cell is W75 AR80-L at 4.7% (SE 0.3).
2. **Rule 2: not applicable** (TS over nowhere). "Both" passes 1.7-3.4% in every cell,
   including the AR 0.9 reference cells.
3. **W75 (question 3): "W75 was gated on a sized rule."** The cells nearest W75's own dose
   (AR 0.7, acf 0.69) pass TS 4.0-4.1% (SE 0.3), under the bar; AR 0.8 (42-44% of draws at or
   above the line) 4.5-4.7%. As pre-stated on the card, W75's fail (t -0.26 against a predicted
   b > 0, shifted rank 30 of 41) cannot be turned by a size problem of TS in either direction;
   the numbers add that the rule it was gated on was not lenient on its design either. **No lead
   decision is needed.**
4. **Rule 4 (power): "costly"**, on one cell: "both" costs 5.2 points (SE 0.7) at W75 AR 0.8;
   2.0-4.0 points elsewhere. With rule 1 holding, this is a reason **not** to extend "both"
   below the line on such designs, not a finding about the gate.
5. **Optional: "holds"** (0 of 8 over 4.88%). Skewed and spiky doses below 0.8 raise the plain
   t a lot on D200 (T to 9.3%, abs t >= 2 to 16.7%) but TS stays at 3.3-4.8% and "both"
   at 2.6-3.2%. The LN80 and J70 cells sit close to the line (4.5-4.8%, SE 0.3): under, not with
   much room.

What the numbers show beside the rules: on W75's 249 rows NW 3 is too narrow for persistent
doses (T 6.0-7.1% one-sided at AR 0.7-0.8, abs t >= 2 11-14%; W72's longer rows 8-10%), and the
shifted rank alone is near nominal (4.4-6.7% below the line, closer than on 12-month designs,
4.8-10.4% in shift-wave-3). The full TS rule hides the wide t below the line: the rank and the
t are not independent, but together they stay under the bar. Above the line (AR 0.9) TS on W75
reaches 4.8-5.2% on either sign, which is where the rule already adds "both" (3.2-3.6%).

**Verdict (2026-12-07).** On the real 3-month overlapping designs of W72 (333 rows) and W75
(249 rows) the adopted rule is sized below the 0.8 line: "t >= 2 and shifted" passes 1.9-4.7%
of null doses with acf 0 to 0.8 on the favoured sign (0 of 16 cell-arms over 5% at 2 SE) and
"both" 1.7-3.4%; extending "both" below the line would cost 2-5 points of power for no size.
W75's fail is unaffected (wrong sign) and its gating rule was sized for its design. Skewed and
spiky doses below 0.8 on a short 12-month design also hold (TS 3.3-4.8%). **No rule change
proposed; nothing re-scored.**

Guess against result. T 3-6% (**right** on W72, 2.1-5.0; **too low** on W75 at AR 0.7-0.8,
6.0-7.1); TS 2-4.5% and "holds" (**right**: 1.9-4.7, "holds"); S 4.5-8% (**right**: 4.4-6.7);
TSB 1.5-3.5% (**right**: 1.7-3.4); I 4-6% (**right** within noise: 3.8-5.6); W75's AR 0.7 arms
3-4.5% and sized (**right**: 4.0-4.1); power TS 25-45% for WN (**right** on W75 37.3, **too
low** on W72 48.9), 15-30% for AR 0.8 (**right**: 23.0-24.5); "both" costs 1-4 points, "in
between" (**wrong**: 2.0-5.2, "costly" by one cell); optional TS 2-5% and "holds" (**right**:
3.3-4.8).

## Proposed (for the lead and the owner; nothing adopted)

- **No rule change.** Keep "both" at acf >= 0.8 for 3-month overlapping single-series gates;
  together with shift-wave-3 this covers the overlapping outcomes the single-series gates have
  used (3 and 12 months, 200-406 rows).
- Reading convention (extends shift-wave-1 / -3): on a short overlapping design neither the
  one-sided NW t alone (up to 7.1% here) nor the shifted rank alone is a sized test; only the
  full rule is.

## Limits

- Gaussian AR(1) doses on the main designs; skewed and spiky doses only on D200 (12-month), not
  on W72 / W75. The nested family was IAAFT in every cell (W72's real gate used phase
  surrogates, chosen by its end gap).
- Two real designs, each one market history; W72's outcome is a futures return, W75's the
  equity market. No panel design.
- An AR 0.8 arm has a mean acf of 0.79 with 42-44% of its draws at or above 0.8, which a real
  gate would send to "both"; the card counted the whole arm as below the line, so its TS is if
  anything a slight over-statement of what the rule lets through.
- Power is one alternative (a planted linear slope, partial R^2 1%), level arm only.
- Peak memory was not logged (one sample at the start, 0.4 GB for the four workers).

## Do not redo

Planted-null size of "t >= 2 and shifted", "both", the shifted rank alone and the IAAFT rank
alone on W72's (333 rows) and W75's (249 rows) real 3-month overlapping designs, own-normed and
level AR(1) doses with phi 0, 0.5, 0.7, 0.8, 0.9, both signs; planted-slope power (R^2 1%) for
level WN / AR 0.5 / AR 0.8 on both; log-normal (iid, AR 0.8 underneath) and spike (iid, AR 0.7)
doses on D200 (W51's last 200 rows, 12-month outcome).

## Follow-ups (not run)

- **DEEPER** (low priority): skewed / spiky doses on a 3-month design (W75's rows); the D200
  LN80 / J70 cells sit at 4.5-4.8% against 4.88%, so a shorter or more skewed design might cross.
- **DEEPER** (low priority): the phase family as the nested rank on W72's design (its real gate
  used phase surrogates); IAAFT was used throughout here.
- The 0.8 line on overlapping single-series outcomes is now covered for 3 and 12 months; no
  further size study is needed unless a gate uses a new outcome horizon or fewer than 200 rows.
