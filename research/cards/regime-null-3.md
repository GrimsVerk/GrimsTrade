# Card regime-null-3: confirmatory run of the within-regime t-null (TN) under a fixed, pre-stated cut rule, with the gate's full rule ("both") sized

Lane `regime-null-3` (2026-12-07, UTC; DEEPER methods lane, desktop lead). Methodology study,
**confirmatory**: no strategy, no backtest, no new gate, no new verdict, no count change, **no
adoption decision** (the lead decides; this card fixes the rule the lead will read the result
against). **Card written and pushed before any number of this lane is computed.** Numbers read
before it: regime-null-2's record and tables (PR #371, `research/regime-null-2.md`), its review
check (D86f R over five seeds, pooled about 7.4% on b < 0), wide-54's record (W88's dry-run
lines: 886 rows, lag-1 acf of the dose 0.969, end gap 0.96, 28 rows before 2009-01-01).

Source: regime-null-2's lead call ("TN is not adopted now. Adoption would need (a) the
confirmatory run (fresh seed, W88's design added, the gate's phase / IAAFT legs, deciding the
D86f R borderline) and (b) a fixed, pre-stated rule for the regime cut"). Do not redo:
regime-null-2's TN / TN+t / TN+F0 under BP and SB on its cells (seed 7201); regime-null-1's
families. Here only TN under BP is read (SB, TN+t, TN+F0 are not re-run).

## 1. The regime-cut rule (fixed now, for any gate)

- **Cut list K = (2009-01-01).** One list for every gate, every market, every frequency.
- For a gate, the regimes are the spans of its rows between the dates of K that fall strictly
  inside its row window: a row whose calendar date (its grid position) is on or after a cut is
  in the later regime. Nothing is chosen per gate, nothing is read from the outcome.
- Every non-empty regime is kept, however short (a regime shorter than one block is one block,
  so its null draws are its circular rotations; D86's 13 pre-2009 rows, as in regime-null-2).
- No date of K inside the window (e.g. a gate starting after 2009): one regime, i.e. plain
  circular block permutation of the outcome with its controls over all rows.
- Why 2009-01-01: it is the cut #272's dry-run regime flag already prints for every gate, and
  the one break that regime-null-1/2 found in all their designs (the 2008 crisis rows against
  the post-crisis era). Adding a date to K would be a protocol change (a `docs/DECISIONS.md`
  entry by the lead) made before the card of any gate that uses it, never inside a gate.
- Block length (fixed now, as regime-null-2's tested default): **L = the smallest of 13 weekly
  rows / 24 monthly rows that is at least twice the outcome's overlap**, i.e. 13 rows for 4-week
  weekly outcomes and 24 rows for 12-month monthly outcomes (all designs here).

## 2. The null and the statistics (fixed now)

- **TN (BP)**: regime-null-2's null unchanged: per regime a random circular offset, blocks of L
  rows in random order, every row once; the dose fixed; t* = the design's own NW t
  (`gatenull4.nw_t_cols`, NW over the rows' calendar positions). **B = 399 draws** per group of
  100 sims (shared by the group). TN passes on sign s if at most 18 of the 399 draws are at or
  beyond the true t on side s (p <= 2/41).
- **Gate legs, per sim** (the gate's own, `wide53.run_gate` / `gatenull2`): the 40 shifted
  calendars (k = 27..105 odd weeks; 25..103 odd months on D46), **40 phase surrogates and 40
  IAAFT surrogates** of the sim's dose (the synthetic dose on its whole grid, as one evenly
  spaced series; `gatenull2.phase_surrogates`, `gatenull6.iaaft_batch`), fresh random draws per
  sim. The surrogate leg **gates** when the dose's lag-1 acf (on the grid) is >= 0.8; its family
  is IAAFT if the dose's end gap |x_last - x_first| / SD > 1, else phase (the gate's rule,
  applied mechanically per sim dose). Ranks count from the predicted side, rank <= 2 of 41.
- Rules read (all single form):
  - **SQ**: s t >= 2 and shifted rank <= 2 (regime-null-2's comparator).
  - **SQ-both** (the status-quo gate rule): SQ and, when the surrogate leg gates, the gating
    family's rank <= 2.
  - **TN**: TN alone (regime-null-2's primary).
  - **TN-both** (the candidate gate rule): TN replacing the "s t >= 2" line, the shifted rank
    and the gating surrogate leg kept.
  - **K** (kill-only, secondary candidate): SQ-both and TN.
  - Shown, not in the rule: SQ-both and TN-both with the phase family forced and with the
    IAAFT family forced (always gating).

## 3. Designs and cells (fixed now)

- **D86, D58, D46** (regime-null-1/2's designs, their loaders; real outcomes and controls),
  **D46f, D86f** (the no-break twins: outcome minus its regime mean plus its overall mean, as
  regime-null-2), and **D88**: W88 `dealer-cushion` (wide-54): SPY log return from the first bar
  >= T+7 to the first bar >= T+35, controls rv4, rv52, c4, c52, NW 4 over weeks, rows
  2008-06-17 .. 2025-09-23 (`wide53.rows_for`, the W88 dose's report weeks), weekly grid,
  AR(1) phi 0.969 (W88's dose acf), predicted sign b > 0, L 13, R2 1% for power.
- Cells as regime-null-2: **G** (Gaussian AR(1), unit SD, the design's phi), **S** (G + a -1 SD
  step from 2009-01-01), **D** (G + -1 SD over 2009-01-01 .. 2013-12-31), **R** on D86, D86f
  (W86's real dose IAAFT-resampled, `gatenull6.iaaft_batch`) and on D88 (W88's real dose
  likewise), **P-/P+** (power: G with a planted effect, R2 1% weekly / 5% D46, sign -1 / +1),
  **PS-/PS+** on D46, D46f (the effect planted on an S dose; secondary).
- **Sims: 3,000 per null cell** (G, S, D, R): 1 SE at 7.5% = 0.48 points (<= 0.5); **1,000 per
  power sign** (P-, P+, PS-, PS+). 21 null cells x 2 signs = 42 cell-signs.
- **Seed 7301** (regime-null-2 used 7201; the generators are seeded with [7301, design, cell,
  ...], disjoint from every stream regime-null-2 drew). Doses depend on (base design, cell)
  only, so D86 / D86f and D46 / D46f see the same doses.

## 4. Adoption rule (fixed now; point estimates decide)

- **S1 (confirms regime-null-2's primary)**: TN alone, every null cell of every design, both
  signs **<= 7.5%**.
- **S2 (full rule)**: TN-both, every null cell, both signs <= 7.5%.
- **P (power)**: on every design's P cells (mean of the two planted signs), TN-both is **not
  more than 5 points below SQ-both**. PS cells are shown, not in the rule (SQ's PS figure
  carries its break bias, regime-null-2).
- **N (not over-conservative)**: TN alone on D46f and D86f, cell G, mean of the two signs
  >= 2.5%.
- Verdict, in this order:
  1. S1, S2, P and N all met: **"TN-both proposed for adoption"** (single-series gates with a
     persistent dose; cut rule of section 1).
  2. S1 and S2 met, P failed: **"size-safe, costly"**; then K is proposed instead iff K is <=
     7.5% in every null cell and K's power is not more than 5 points below SQ-both on every
     design; otherwise nothing is proposed.
  3. S1 or S2 failed: **"not size-safe: not proposed"** (failing cells named); K is still read
     against its line and reported.
- A cell within 1 SE (0.48) of 7.5% is flagged borderline in the text, but the point estimate
  decides; no further seed is run inside this lane.
- **D86f R** is reported with its SE (b < 0 and b > 0, TN and TN-both); pooling it with
  regime-null-2's five runs is shown as a secondary, descriptive line.
- The status quo's own size (SQ-both) is reported against the same line; SQ-both failing a
  cell is a finding about the gate as it stands, not part of TN's verdict.

## 5. Guesses (before any number)

- TN alone: largest cell D86f R b < 0 at 6.5-8.5%; P(S1 met) 50%.
- TN-both: every cell 1-3 points below TN (the extra legs); P(S2 met | S1 met) 85%.
- SQ-both still over 7.5% on D46 step b < 0 (10-15%) and D46 dip (7-11%).
- Power TN-both - SQ-both: weekly +5 to +15; D46 / D46f -3 to -9; P(P met) 40%.
- D88: like D86 (TN G 3-5%; power above SQ).
- P(verdict 1) 20%; P(verdict 2 with K proposed) 25%.

## Output

`research/regime-null-3.md` (record), `research/results/regime-null-3-sim.md` (tables), code
`research/lib/regimenull3.py` (reuses `regimenull2.py`; checkpoints per cell to the lead's
scratch dir), offline tests `tests/test_regimenull3.py` (the cut rule, the gating-family rule,
the full-rule masks). One `note` row in `tries.md` (methods study, not a try). No download:
cached CFTC TFF zips, NY Fed file and French factors as regime-null-2 read them, Yahoo daily
files cached 2026-11-12 read as cached, **no new request to any Yahoo host**. CPU only, BLAS
threads 1, at most 3 processes, total RSS < 3 GB.
