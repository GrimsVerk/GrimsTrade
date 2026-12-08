# regime-null-5: rule (b) holds both adoption lines on the pooled seeds across its sized class (largest size 7.0%, largest power cost 4.4 points): it qualifies for adoption under the card

Lane `regime-null-5` (2026-12-08, UTC; DEEPER methods lane, desktop lead; queued by
regime-null-4, #388, "Lead's calls"). Methods study: no strategy, no backtest, no new gate, no
re-score, no count change, **no change to gate code or `docs/DECISIONS.md`; adoption is the
lead's call**. Card: [`cards/regime-null-5.md`](cards/regime-null-5.md) (pushed before any
number, 99c5d96a). Code: `research/lib/regimenull5.py` (regime-null-4's per-sim code without the
BP t-null draws), offline tests `tests/test_regimenull5.py` (3). Numbers:
[`results/regime-null-5-sim.md`](results/regime-null-5-sim.md). **No download**; no P8-origin
file read (M48 not re-run); no request to any Yahoo host (the cached SPY file read as it is, D88).
CPU only, BLAS threads 1, three worker processes, about 1.2 GB RSS in total, about 75 minutes of
wall time.

## Answer in five lines

1. **Under the card, (b) qualifies for adoption.** Both lines hold on the pooled seeds across
   the sized class (D46, D46f, M44, M47, M48 as recorded, M49, D88, M43, M72, M77, M79J): the
   largest (b) null rate is **7.0%** (D88 S b < 0, 210 of 3,000, SE 0.47: 0.5 under the line,
   1.07 SE, just outside the card's 1-SE borderline band; see 3) and the largest power cost is
   **4.4 points** (M72; M49 3.9). Leaving out M48 changes nothing (4.3%, 4.1).
2. **The narrow margins held up on the second seed.** M44 S b < 0 under (b): 6.8% (7401), 6.3%
   (7501), **6.5% pooled** (n 6,000, SE 0.32). M49's power cost: 4.4 (7401), 3.4 (7501), **3.9
   pooled**. SQ-both replicates its oversize: M44 S 13.6 / 13.4%, M49 S 11.4 / 11.8%, M49 D
   10.7 / 11.6%.
3. **D88's 7.0% is SQ-both's own rate, not (b)'s.** STEP never fires on W88's rows (28 weekly
   rows before 2009; the break estimator's 15% trim puts the earliest break at 2011-01-04, just
   past the 104-week window), so (b) = SQ-both on D88. regime-null-3 found the same 7.0% on seed
   7301. (b) neither helps nor harms there; it is within the line on two seeds.
4. **New members:** (b) is within the line on M43 (max 5.7%), M72 (2.9%), M77 (4.3%), M79J
   (4.9%), at a power cost of 1.5, 4.4, 3.1 and 1.8 points. The oversize lives where the outcome
   shifts after 2009 on the predicted side of a dose step: SQ-both M77 S 9.0% -> (b) 4.0%. M43,
   M72, M79J have outcomes that shift the other way, so SQ-both is within the line there (max
   6.7%, M79J S b > 0) and (b) trims it (4.9%).
5. **Class screen W80-W105:** 19 of 24 gates are in the class (persistent monthly / weekly
   single-series doses with 24 rows each side of 2009); 9 have P8-origin doses; 10 can be sized
   from current inputs. Most predict a 1-month return, a kind no sized design covers (Limits).

## Size of (b) (false passes in %, b < 0 / b > 0; SQ-both in brackets)

| Design | seeds (n per cell) | G | S | D | R |
|---|---|---|---|---|---|
| D46 | 7401 (3,000) | 3.2 / 2.4 | 4.9 / 0.6 (11.5) | 4.4 / 0.5 (8.8) | 2.3 / 3.4 |
| D46f | 7401 | 3.5 / 3.0 | 2.4 / 2.4 | 5.6 / 1.2 | 3.1 / 3.8 |
| M47 | 7401 | 2.3 / 2.0 | 4.2 / 0.4 (11.2) | 4.3 / 0.3 (10.0) | 6.0 / 3.4 |
| M48 (recorded, not re-run) | 7401 | 2.4 / 2.8 | 4.3 / 0.6 (10.5) | 4.3 / 0.5 (9.9) | 3.3 / 4.2 |
| **M44** | 7401 + 7501 (6,000) | 3.2 / 2.5 | **6.5** / 0.2 (13.5) | 5.3 / 0.4 (8.4) | 2.8 / 4.1 |
| **M49** | 7401 + 7501 (6,000) | 1.8 / 2.4 | 4.3 / 0.4 (11.6) | 4.7 / 0.2 (11.1) | 4.6 / 2.3 |
| D88 | 7501 (3,000) | 2.9 / 3.1 | **7.0** / 0.7 (7.0) | 2.7 / 2.1 | 2.8 / 2.9 |
| M43 | 7501 | 3.2 / 4.0 | 1.1 / 3.3 (4.6) | 5.7 / 1.6 | 2.8 / 3.1 |
| M72 | 7501 | 1.6 / 1.6 | 0.7 / 1.3 (3.3) | 2.9 / 0.5 | not run |
| M77 | 7501 | 2.0 / 2.8 | 4.0 / 0.3 (9.0) | 4.3 / 1.0 (6.1) | not run |
| M79J | 7501 | 3.8 / 3.3 | 1.2 / 4.9 (6.7) | 4.3 / 1.7 | not run |

Outside the class, reported only ((b) = SQ-both identically): D86 (13 rows before 2009; max
6.3%, regime-null-3), D86f (max 4.4%, regime-null-3), W79's US leg (no row after 2008).

## Power (planted effect, mean of the two signs, %)

| Design | SQ-both | (b) | cost | PS (shown): SQ-both / (b) |
|---|---:|---:|---:|---|
| D46 | 25.9 | 22.1 | 3.8 | 27.1 / 17.2 |
| D46f | 24.6 | 21.3 | 3.3 | 20.6 / 14.5 |
| M47 | 22.8 | 19.0 | 3.8 | 26.3 / 14.6 |
| M48 (recorded) | 25.5 | 21.4 | 4.1 | 28.1 / 16.4 |
| M44 (pooled) | 30.7 | 27.4 | 3.4 | 29.8 / 19.3 |
| M49 (pooled) | 24.8 | 20.9 | 3.9 | 26.7 / 15.0 |
| D88 | 30.4 | 30.4 | 0.0 | 30.0 / 30.0 |
| M43 | 47.1 | 45.6 | 1.5 | 43.8 / 35.6 |
| M72 | 31.3 | 26.9 | **4.4** | 27.8 / 19.9 |
| M77 | 55.8 | 52.7 | 3.1 | 53.9 / 37.6 |
| M79J | 26.1 | 24.3 | 1.8 | 22.3 / 17.1 |

1,000 sims per sign per seed (pooled: 2,000); paired differences, SE about 1 point or less.

## Adoption rule (card, section 4), applied

- Size: every (b) rate <= 7.5%; largest D88 S 7.0% (0.5 under the line, 1.07 SE: just outside
  the 1-SE borderline band, and equal to SQ-both there), then M44 S 6.5% (pooled), M47 R 6.0%. **Met.**
- Power: every cost <= 5; largest M72 4.4 (0.6 under the line), M48 4.1, M49 3.9. **Met.**
- **(b) qualifies for adoption.** Same verdict without M48.
- Status quo (SQ-both) over the line: S b < 0 on D46, M47, M48, M44, M49, M77 (9.0-13.5%) and
  D b < 0 on D46, M47, M48, M44, M49 (8.4-11.1%).

## What adoption would change (no re-scoring here)

- A `docs/DECISIONS.md` entry, made before the card of any gate that uses it: a single-series
  gate with a monthly or weekly persistent dose fails if STEP (dose-only, card section 1 of
  regime-null-4) and #272's 2009 FLAG on the predicted side both hold. Kill-only.
- Past passes (descriptive): (b) changes none of W32, W36, W45, W79 JP (regime-null-4).
  **W99** (wide-60, killed by R99): inputs are P8-origin H.8 copies, so STEP is **not
  re-runnable (P8 retired)**. The record's 2009 line is FLAG on the easy side (Delta_x +0.98,
  Delta_y +0.19), so STEP's size condition holds; (b) would have killed W99 iff the dose's
  least-squares break lies in 2007-01..2011-01 (unknown). W99 is dead either way.
- **W111** (news-uncertainty-1, kill-only pass pending R111; after the screen's range): dose acf1
  0.674, so it is outside the class and (b) does not apply, though its 2009 line flags the easy
  side.
- Counts: unchanged (a gate rule, not a gate or mechanism). Main after recount-1: 141 mechanisms,
  30 tested by a strategy, 111 gates, seven kill-only passes (six killed, W111 pending R111), bar
  0.10 / 141 = 0.00071.

## Class screen W80-W105 (card section 5; from the records' summary lines in `gate-null.md`, no computation)

In the class iff: (1) one outcome series, (2) monthly or weekly rows with a persistent dose (not
an event study), (3) dose acf1 >= 0.9 as recorded, (4) >= 24 rows each side of 2009-01-01.
"P8-origin" = the gate's dose inputs are P8 copies (p8-exit-1's inventory or the
record's data line): sizing it would need re-sourced inputs first.

| Gate | Record | Grid, rows, span | acf1 | Class | P8-origin dose |
|---|---|---|---:|---|---|
| W80 | wide-49 | monthly, 1,011, 1940-07..2024-09 | 0.959 | **in** | yes (P8 vintage G.17 IP.B50001.S) |
| W81 | wide-50 | monthly, 543, 1979-07..2024-09 | 0.958 | **in** | yes (G.17 CAPUTL.B00004.S / G.17 CAPUTL.B50001.S copies, p8-exit-1) |
| W82 | wide-51 | monthly spells, 176, 1960-03..2023-02 | 0.862 | out (3) | - |
| W83 | wide-51 | monthly, 1,020, 1940-07..2025-06 (variance outcome) | 0.953 | **in** | yes (P8 vintage G.17 IP.B50001.S) |
| W84 | wide-52 | weekly, 249, 2021-01..2025-10 | 0.953 | out (4: no row before 2009) | - |
| W85 | wide-52 | weekly, 1,020, 2005-11..2025-09 (variance outcome) | 0.941 | **in** | no (CFTC COT) |
| W86 | wide-53 | weekly, 848, 2008-09..2025-09 | 0.966 | out (4: 13 rows before 2009) | no |
| W87 | wide-53 | weekly, 886, 2008-06..2025-09 (variance outcome) | 0.995 | **in** (28 rows before 2009) | no (CFTC TFF) |
| W88 | wide-54 | weekly, 886, 2008-06..2025-09 | 0.969 | **in**: sized here (D88) | no |
| W89 | wide-56 | monthly, 448, 1985-12..2023-03 | 0.915 | **in** | no (Treasury TIC) |
| W90 | wide-55 | monthly, 608, 1975-01..2025-08 | 0.983 | **in** | yes (H.15 RIFLGFCY10_N.B, P8 vintage CPI) |
| W91 | wide-55 | weekly, 1,084, 2004-12..2025-09 | 1.000 | **in** | no (H.4.1 file, MSPD) |
| W93 | wide-57 | weekly, 1,652, 1994-02..2025-09 | 0.972 | **in** | no (US equity implied-volatility index (P10 a)) |
| W95 | wide-58 | monthly, 608, 1975-01..2025-08 | 0.968 | **in** | no (publisher B gold) |
| W96 | wide-58 | monthly, 577, 1977-08..2025-08 | 0.960 | **in** | yes (BEA A576RC, BEA DPCERC monthly) |
| W97 | wide-59 | monthly, 944, 1947-01..2025-08 | 0.996 | **in** | yes (BEA annual via P8) |
| W98 | wide-59 | monthly, 529, 1981-08..2025-08 | 0.991 | **in** | no (Philadelphia Fed RTDSM) |
| W99 | wide-60 | monthly, 721, 1965-08..2025-08 | 0.998 | **in** (kill-only pass, killed by R99) | yes (H.8 via P8) |
| W100 | wide-60 | monthly, 409, 1991-08..2025-08 | 0.998 | **in** | yes (H.8 via P8) |
| W101 | wide-61 | monthly, 616, 1974-05..2025-08 | 0.984 | **in** | no (Philadelphia Fed RTDSM) |
| W102 | wide-61 | monthly, 832, 1956-05..2025-08 | 0.995 | **in** | yes (BEA via P8) |
| W103 | wide-62 | monthly, 578, 1977-07..2025-08 | 0.834 | out (3) | - |
| W104 | wide-62 | monthly, 578, 1977-07..2025-08 | 0.926 | **in** | no (Philadelphia Fed SPF) |
| W105 | policy-surprise-1 (#410, open) | 253 FOMC events, 1994-2025 | - | out (2: event study) | - |

W92 and W94: unused numbers. **Screened in: 19 of 24 gates** (W80, W81, W83, W85, W87, W88,
W89, W90, W91, W93, W95-W102, W104); 9 of them have P8-origin doses (W80, W81, W83, W90, W96,
W97, W99, W100, W102); 10 can be sized from P8-free inputs (W85, W87, W88
(done here), W89, W91, W93, W95, W98, W101, W104). Most are 1-month outcomes (m+2, NW 2), unlike
every design sized so far (3- and 12-month outcomes, 4-week weekly outcomes): the 2009-step
oversize needs the outcome's post-2009 shift, which a 1-month outcome carries with far less
persistence, so their SQ-both oversize is not known.

Note (D88): W88 and W87 have 28 weekly rows before 2009, but the break estimator's 15% trim
(133 of 886 rows) puts the earliest possible break at 2011-01-04, just past STEP's
104-week window (to 2010-12-30): STEP fired on no D88 dose, so (b) acted on none. The same holds for any weekly gate whose
rows start in 2008.

## Guess against result

- M44 pooled S 5.5-7.0%: right (6.5); P(over 7.5) 15%: it was not. M49 cost 3.5-5.0: right
  (3.9).
- D88: (b) brings S to 3-5%: **wrong**, (b) cannot act on D88 (STEP 0%; the trim, not the 24-row
  rule, rules it out); S 7.0% as SQ-both.
- M43 SQ-both S 6-10%: **wrong**, 1.1 / 4.6% (its outcome shifts against the step's easy side).
  M72, M77, M79J SQ-both S 8-13%: right for M77 (9.0) only; M72 3.3, M79J 6.7. (b) 4-7%: within.
- Power cost 1-5: right (0.0-4.4); P(some over 5) 30%: none was.
- P((b) qualifies) 45%: it did.
- Screen: most monthly gates in the class: right (19 of 24); about half P8-origin: 9 of 19.

## Limits

- Synthetic Gaussian AR(1) doses with a -1 SD step / dip at 2009-01; real outcomes and controls.
  Step size, dip length and the date are the design's, not estimates of any gate.
- **Margins stay narrow**: D88 S 7.0% (1 SE under, (b) inert there) and M72's cost 4.4 (0.6
  under, one seed). New designs have one seed each.
- **The class is still only partly sized**: 18 screened-in gates of W80-W105 are not sized (9
  need re-sourced inputs). Most of them predict a 1-month return (m+2, NW 2); no design here does,
  so (b)'s size and cost on that kind are unknown.
- **Weekly gates starting in 2008** (W87, W88) are out of (b)'s reach by the trim; the oversize
  regime-null-3 found there (D88 S 7.0%, D86 S 6.3%) stays under the line but unaddressed.
- R cells not run on M72, M77, M79J (their real dose starts 47-155 months after the grid start).
- Generic SQ-both (earlier-only shifts, generic family choice) on every design: W43's own gate
  used both-way shifts and W79 IAAFT per leg; their own rules may size differently.
- M48 enters as recorded (P8-origin inputs, not re-run). If #406's quarantine gate lands at
  `wide31.py` / `wide53.py` read sites, the M49 / D88 loaders use only their FDIC, French, CFTC
  and cached SPY reads, not the P8 ones.
- STEP thresholds unchanged from regime-null-4 (not tuned, not sensitivity-tested).
- Before the run: one 100-sim group of M77, D88, M44 G on a throwaway seed (timing); a reproduction
  of regime-null-4's first M49 R group on seed 7401 (exact match).

## Proposals (for the lead)

- **Adopt (b)** for single-series gates with a persistent monthly or weekly dose (DECISIONS
  entry before any gate card uses it), with the Limits above stated in the entry: it is sized on
  3- and 12-month monthly outcomes and is inert on weekly gates whose rows start in 2008.
- Do not adopt K (unchanged).

## Lead's call (Desktop lead 2026-12-07, after review of #422, reversible by the owner)

- **(b) adopted** for gate cards committed after the `docs/DECISIONS.md` entry of 2026-12-08;
  nothing re-scored; counts unchanged. Scope only the sized designs: monthly rows with a 3- or
  12-month outcome, or weekly rows (dose acf1 >= 0.9, >= 24 rows each side of 2009-01-01);
  1-month-outcome gates stay on SQ-both until a lane sizes (b) there. Accepted cost written into
  the entry: a real effect that comes with a 2009 dose step loses much more power (PS cells: M44
  29.8 -> 19.3, M47 26.3 -> 14.6, M77 PS- 76.5 -> 44.0) and cannot be told apart from a regime
  artifact by these gates. Limits listed there: 1-month not sized; weekly rows starting in 2008
  untouched; one seed per newly sized design. Pointer line in `research/protocol.md`.

## Follow-ups

- **DEEPER**: size (b) on the P8-free screened-in 1-month designs (W89, W95, W98, W101, W104
  monthly; W85, W91, W93 weekly), one seed, card first; the first test of (b) on m+2 outcomes.
- **DEEPER (low)**: the D88 / D86 weekly step oversize (7.0 / 6.3%, under the line) has no fix;
  only worth a lane if a weekly gate with 2008 rows comes near a pass.
- **Do not redo**: SQ-both / (b) / B-flag on M44, M49 (seeds 7401, 7501), D88, M43, M72, M77,
  M79J (seed 7501) with these cells.

Rows logged in `tries.md`: 1 `note`.
