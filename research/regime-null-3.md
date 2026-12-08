# regime-null-3: under the pre-stated rule the t-null is not proposed: TN alone sits at the line (D46f dip 7.7%), and in the full gate rule it holds size but costs 6.4 points on the monthly design

Lane `regime-null-3` (2026-12-07, UTC; DEEPER methods lane, desktop lead). **Confirmatory**
methods study: no strategy, no backtest, no new gate, no new verdict, no count change, **no
adoption decision** (the lead decides). Card: [`cards/regime-null-3.md`](cards/regime-null-3.md)
(pushed before any number, 42f2512). Code: `research/lib/regimenull3.py` (reuses
`regimenull2.py`), offline tests `tests/test_regimenull3.py` (5). Numbers:
[`results/regime-null-3-sim.md`](results/regime-null-3-sim.md). **No download**: cached CFTC TFF
zips, NY Fed file, French factors and Yahoo daily files cached 2026-11-12 (read as cached, **no
new request to any Yahoo host**); the research price cache (`research/data/`, gitignored) copied
from another lane's worktree, as fetched earlier. CPU only, BLAS threads 1, four to five
processes of about 0.3 GB RSS each, about 75 minutes of wall time.

**Question** (regime-null-2's lead call, #371): regime-null-2's t-null TN (the dose fixed, the
outcome with its controls block-permuted within regimes; pass if p <= 2/41) held size in 33 of
34 cell-signs, with D86f R borderline (7.8%; about 7.4% pooled over five seeds). Not adopted
until (a) a confirmatory run with a fresh seed, W88's design, and the gate's own phase / IAAFT
legs, and (b) a fixed, pre-stated regime-cut rule. This lane fixed on its card, before any
number: the cut rule (**cut list K = (2009-01-01) for every gate**: regimes are the row spans
between list dates strictly inside the row window; no date inside, one regime), the designs
(D86, D58, D46, D46f, D86f, **D88**), seed **7301**, **3,000 sims per null cell** (1 SE at 7.5%
= 0.48 points), 1,000 per power sign, B = 399 draws, and the adoption rule (S1, S2, P, N below).

## Answer in six lines

1. **Verdict under the card: 3, "not size-safe: TN not proposed"; K does not meet its line
   either.** S1 fails on one cell (point estimate decides, as pre-stated): TN alone on
   **D46f D (dip), b < 0: 7.7% (SE 0.49)**; D46 D b < 0 is 7.4% (SE 0.48). Both are within 1 SE
   of the line: borderline. P fails too: TN-both is **6.4 points** below SQ-both on D46.
2. **D86f R decided: within the line.** TN alone 6.97% (SE 0.46) on b < 0 and 7.13% (SE 0.47)
   on b > 0. Pooled with regime-null-2's five runs (secondary, descriptive): about 7.2% on b < 0
   (SE about 0.3). In the full rule (TN-both) the cell is 3.0 / 4.3%.
3. **In the full rule TN holds size everywhere** (S2 met): TN-both's largest rate is 4.4%
   (D46 D b < 0 and D58 S b > 0; SE 0.37). The gate as it stands does **not**: SQ-both (the
   status-quo rule, surrogate leg included) is **10.2%** on D46's step and **9.4%** on its dip
   (b < 0; SQ without the leg 16.1 and 14.2): the surrogate leg cuts the step's false passes
   by a third but leaves them over the line. Next: D88's step 7.0%, D86's step 6.3%.
4. **TN's power gain does not survive the gate's other legs.** TN alone beats SQ by 8-16
   points on the weekly designs (D86 53.0 against 38.9, D88 54.0 against 38.1; D58, D86f +8);
   TN-both is within -1.9 .. +1.0 of SQ-both there (D86 32.2 / 34.1, D86f 35.6 / 35.2, D88 29.5 / 31.1,
   D58 53.7 / 52.7) and **-6.4 on D46** (20.4 / 26.9), -3.9 on D46f. The shifted rank and the surrogate leg,
   not the t line, set the weekly power of the full rule.
5. **K (SQ-both and TN, kill-only)** fixes the status quo's size failures (max 4.4%, D46 D) but
   costs 6.9 points on D46 (20.0 against 26.9): over the card's 5-point line, so not proposed.
6. **D88 (W88's design) behaves like D86**: TN alone 2.0-3.6% in G, S, D, R; SQ's step 8.5%
   (b < 0), SQ-both 7.0%, TN-both 2.5%.

## Size (false passes in %, b < 0 / b > 0; 3,000 sims a cell, SE 0.3-0.5)

| Design | Cell | SQ | **SQ-both** (gate now) | **TN** | **TN-both** (candidate) | K |
|---|---|---|---|---|---|---|
| D86 | G | 3.3 / 2.5 | 2.5 / 2.1 | 2.8 / 2.9 | 1.2 / 1.4 | 1.1 / 1.2 |
| | S | 7.5 / 0.9 | 6.3 / 0.7 | 4.0 / 3.1 | 2.9 / 0.6 | 2.9 / 0.5 |
| | D | 2.8 / 2.3 | 2.3 / 2.0 | 1.8 / 3.3 | 1.0 / 1.4 | 0.8 / 1.2 |
| | R | 2.7 / 4.2 | 2.1 / 3.4 | 4.0 / 4.5 | 1.2 / 2.2 | 1.0 / 2.1 |
| D58 | G | 3.2 / 3.4 | 3.2 / 3.4 | 5.0 / 5.5 | 3.4 / 3.8 | 3.0 / 3.4 |
| | S | 1.3 / 4.8 | 1.3 / 4.8 | 5.7 / 5.0 | 3.0 / 4.4 | 1.3 / 4.3 |
| | D | 1.1 / 2.5 | 1.1 / 2.5 | 4.1 / 2.3 | 1.2 / 2.2 | 1.1 / 2.1 |
| D46 | G | 5.2 / 5.9 | 3.2 / 3.4 | 3.9 / 4.1 | 1.4 / 1.3 | 1.3 / 1.3 |
| | S | **16.1** / 0.9 | **10.2** / 0.4 | 3.5 / 5.6 | 2.5 / 0.3 | 2.5 / 0.3 |
| | D | **14.2** / 1.3 | **9.4** / 0.9 | *7.4* / 2.0 | 4.4 / 0.3 | 4.4 / 0.3 |
| D46f | G | 4.7 / 4.7 | 2.9 / 3.1 | 3.6 / 3.6 | 2.1 / 2.1 | 2.0 / 2.0 |
| | S | 3.8 / 4.0 | 2.3 / 2.8 | 3.5 / 4.6 | 1.8 / 2.1 | 1.7 / 2.0 |
| | D | **7.9** / 2.0 | 5.0 / 1.3 | ***7.7*** / 1.5 | 4.2 / 1.0 | 4.1 / 1.0 |
| D86f | G | 3.4 / 3.1 | 2.5 / 2.4 | 4.8 / 4.7 | 2.9 / 2.6 | 2.4 / 2.2 |
| | S | 4.9 / 2.0 | 3.4 / 1.3 | 5.7 / 4.7 | 3.2 / 2.0 | 3.1 / 1.3 |
| | D | 2.3 / 2.9 | 1.6 / 2.2 | 3.1 / 5.0 | 1.7 / 2.9 | 1.4 / 2.1 |
| | R | 4.0 / 5.9 | 2.6 / 4.4 | *7.0* / *7.1* | 3.0 / 4.3 | 2.5 / 4.1 |
| D88 | G | 3.9 / 4.0 | 3.0 / 3.2 | 3.0 / 3.2 | 1.7 / 2.0 | 1.5 / 1.9 |
| | S | **8.5** / 1.0 | 7.0 / 0.7 | 3.4 / 3.4 | 2.5 / 0.6 | 2.5 / 0.5 |
| | D | 3.9 / 2.8 | 2.8 / 2.1 | 2.0 / 3.6 | 1.2 / 1.7 | 1.2 / 1.5 |
| | R | 3.5 / 3.9 | 2.5 / 2.9 | 3.6 / 3.2 | 1.6 / 1.8 | 1.5 / 1.6 |

Bold: over 7.5%. Italic: within 1 SE of 7.5% (borderline). The surrogate leg gated in 100% of
sims on the persistent designs (acf1 >= 0.8) and in none on D58 (phi 0.68), so on D58 SQ-both =
SQ. Gating family IAAFT in 45-59% of the synthetic doses, about 1% of the R doses (W86's and
W88's real doses have end gaps below 1, so phase gates). The forced-family variants (phase or
IAAFT always gating; in the results file) differ from the gate's choice by at most 0.8 points
in any null cell of the persistent designs; on D58, where the leg does not gate, forcing it
would lower the rates by 0.1-1.8 points and power by 4-5 points.

**Replication of regime-null-2 on fresh draws** (seed 7301 against 7201, 3,000 against 1,000
sims): TN alone D46 S 3.5 / 5.6 (record 3.5 / 4.8), D46 D 7.4 / 2.0 (5.7 / 1.5), D46f D
7.7 / 1.5 (6.5 / 1.3), D86 S 4.0 / 3.1 (4.5 / 2.8), D86f R 7.0 / 7.1 (7.8 / 5.9); SQ D46 S
16.1 (16.6), D86 S 7.5 (8.0). The dip cells come out 1-2 points hotter than regime-null-2's
single run; regime-null-2's own limits already named the dip as only partly centred by a
single 2009 cut (the dip ends inside the later regime).

## Power (pass rate on the planted sign, mean of the two signs, %)

| Design | SQ | **SQ-both** | TN | **TN-both** | K | TN-both - SQ-both | K - SQ-both |
|---|---:|---:|---:|---:|---:|---:|---:|
| D86 (R2 1%) | 38.9 | 34.1 | 53.0 | 32.2 | 30.8 | -1.9 | -3.3 |
| D58 (1%) | 52.7 | 52.7 | 61.1 | 53.7 | 52.5 | +1.0 | -0.2 |
| D46 (5%) | 37.0 | 26.9 | 32.7 | 20.4 | 20.0 | **-6.4** | **-6.9** |
| D46f (5%) | 35.1 | 25.2 | 29.2 | 21.4 | 21.3 | -3.9 | -3.9 |
| D86f (1%) | 40.0 | 35.2 | 48.6 | 35.6 | 34.3 | +0.5 | -0.9 |
| D88 (1%) | 38.1 | 31.1 | 54.0 | 29.5 | 28.7 | -1.6 | -2.4 |
| D46 PS (shown) | 37.4 | 28.6 | 27.7 | 16.9 | 16.3 | -11.7 | -12.3 |
| D46f PS (shown) | 33.5 | 21.2 | 25.0 | 17.3 | 17.3 | -3.9 | -3.9 |

1,000 sims per sign (SE of a mean about 1.1 points; the differences are paired, so smaller).
D46 PS by sign: SQ-both 46.8 (favoured b < 0) / 10.3, TN-both 23.0 / 10.7.

## Adoption rule (card, section 4), applied

- S1 (TN alone <= 7.5% in every null cell): **failed**, D46f D b < 0 7.7% (SE 0.49;
  borderline: the pre-stated rule decides on the point estimate). Next highest: D46 D 7.4,
  D86f R 7.1 / 7.0.
- S2 (TN-both <= 7.5%): **met** (max 4.4%).
- P (TN-both not more than 5 points below SQ-both on any design): **failed**, D46 -6.4.
- N (TN alone, D46f / D86f G mean >= 2.5%): met (3.6, 4.8).
- K: size met (max 4.4%); power **failed** (D46 -6.9).
- **Verdict 3: "not size-safe: TN not proposed"; K does not meet its line.** Had S1 passed, P
  alone would give verdict 2 ("size-safe, costly") and K would still not be proposed: the
  outcome "nothing proposed" does not hinge on the borderline cell.

## Lead's calls (Desktop lead 2026-12-07, after review)

- Per the card, **TN is not adopted in any form** (neither replacing the t line nor as an extra
  kill) and **K is not adopted**: the gate stays as it is.
- The status-quo full rule's oversize (SQ-both 10.2% / 9.4% on D46's step / dip, b < 0; the
  rates were reported under the card's section 4, the reading is post hoc) is taken seriously:
  queued as the next lane **`regime-null-4`** (DEEPER, card first): size K and, as a cheaper
  alternative, a gating #272 regime flag for doses with a 2009 step, on the panel DK designs and
  the real rows of the slow monthly gates.
- Counts unchanged: 134 mechanisms, 94 gates, bar 0.10 / 134 = 0.00075.
- Count update (summary-27, 2026-12-08): the totals above were main's when this record was
  written; main after #387 (wide-59), #390 (wide-61) and #391 (wide-60) has 137 mechanisms, 29
  tested by a strategy, none passed; 100 gates, six kill-only passes (W99 pending its
  replication); bar 0.10 / 137 = 0.00073. This record's own counts are unchanged.

## Reading (the lines below beyond the card are post hoc)

- **The confirmatory run does not confirm TN alone as size-safe**: the dip cells, which
  regime-null-2 read at 5.7 and 6.5%, now sit at 7.4 and 7.7% with a third of the SE. The
  single fixed cut does not see a break inside the later regime, which is what its limits
  said; the D86f R borderline, by contrast, comes in under the line (7.0 / 7.1%).
- **Post hoc**: in the gate's full rule the t line is not what limits power on the weekly
  designs. TN alone gains 8-16 points over SQ; once the shifted rank and the surrogate leg are
  added, SQ-both and TN-both are within 2 points of each other on the weekly designs, and TN-both
  is lower on the monthly ones (D46 -6.4, D46f -3.9). Replacing the t line would buy little
  power and cost 4-6 points on the slow monthly design.
- **Post hoc, about the gate as it stands**: SQ-both (t, shifted rank, surrogate leg) passes
  10.2% of nulls on D46's step and 9.4% on its dip on the favoured sign: the status-quo rule is
  oversized on a slow monthly dose with a 2009 step, with or without the surrogate leg
  (regime-null-1 showed it for the single form). K (adding TN as an extra kill) would bring
  these to 2.5 and 4.4% at a 6.9-point power cost on D46 (0.2-3.9 points elsewhere): just over
  the card's 5-point line. Whether that trade is worth it is the lead's call; under this card it
  is not proposed.
- D88 adds nothing new: it behaves like D86 (same rows, a dose with the same post-2009 lean).

## Guess against result

- TN alone's largest cell D86f R 6.5-8.5%: **wrong cell**; D86f R 7.0 / 7.1, the largest is
  D46f D 7.7. P(S1) 50%: failed by 0.2 points.
- TN-both 1-3 points below TN: **wider** (0.1-5.3 points below, 0.5-5.3 where the leg gates;
  max 4.4%). P(S2 | S1) 85%: S2 met.
- SQ-both over 7.5% on D46 step 10-15% and dip 7-11%: right (10.2, 9.4).
- Power TN-both - SQ-both weekly +5 to +15: **wrong** (-1.9 to +1.0); D46 / D46f -3 to -9:
  right (-6.4, -3.9). P(P met) 40%: failed.
- D88 like D86: right.
- P(verdict 1) 20%, P(verdict 2 with K) 25%: neither; verdict 3.

## Limits

- Synthetic Gaussian AR(1) doses on regular grids, single-series designs only (regime-null-1/2's
  limits); real outcomes and controls. No panel designs, no #284 S kill.
- The surrogates are drawn on each synthetic dose's whole grid (an evenly spaced series),
  fresh per sim; the gate draws them on the real dose's report dates with a fixed seed.
- The 399 null draws are shared by the 100 sims of a group (30 groups per null cell): the
  rates' errors are a little larger than the binomial SE quoted.
- D58's step cell S was computed twice (two processes met on it; deterministic seeds, the same
  numbers); D58 ran after the others because the research price cache had to be copied in.
- Before the full run, a 100-sim smoke test of D86 G (the first group of the same seed stream)
  was printed to check timing: TN 4.0 / 8.0%, SQ 3.0 / 3.0% on those 100 sims. Nothing was
  changed after it.
- One cut date for all gates; a gate whose break lies elsewhere (or inside a regime, as the
  dip) keeps that part in its t. A dose-derived cut was not sized (each sim would need its own
  index maps: about 100 times the compute of this run).

## Proposals (for the lead; descriptive, nothing adopted)

- **Do not adopt TN** (neither replacing the t line nor as an extra kill) under the card's rule.
  Keep the t line.
- **The status-quo gate's oversize on slow monthly doses with a 2009 step** (SQ-both 10.2% /
  9.4% on D46 S / D) is now shown with the full rule. If the lead wants a fix for that case,
  K (SQ-both and TN, cut list K) is the sized option: size max 4.4% everywhere, power -6.9 on
  D46, -0 to -3.3 on the weekly designs. It misses this card's 5-point line by 1.9 points;
  adopting it anyway would be a new decision, not this card's.
- Keep #272's descriptive line (print the t-null's median beside the true t; regime-null-2's
  proposal) as a dry-run flag: the null median tracks the break's share closely on the step
  cells (D46 S: mean t -1.04, null median -1.08; D88 S -0.73 / -0.74).

## Follow-ups

- **DEEPER**: K on the panel DK designs and on the real gate rows of the slow monthly gates
  (the class where SQ-both is oversized), card first; or a cheaper kill for that class
  (e.g. the #272 flag made gating only when the dose has a 2009 step). QUEUED (lead
  2026-12-07) as lane `regime-null-4`.
- **DEEPER (low)**: a dose-derived cut (one change point in the dose, fixed rule) sized on the
  dip cells, with per-sim index maps on a smaller sim count.
- **Do not redo**: TN / TN-both / SQ-both / K under BP with cut list (2009-01-01) on D86, D58,
  D46, D46f, D86f, D88 with these cells (seed 7301).

Rows logged in `tries.md`: 1 `note`.
