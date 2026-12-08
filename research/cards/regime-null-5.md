# Card regime-null-5: rule (b) on a second seed, on the unsized members of its class, and the pooled adoption rule

Lane `regime-null-5` (2026-12-08, UTC; DEEPER methods lane, desktop lead; queued by
regime-null-4, PR #388, "Lead's calls"). Methodology study: no strategy, no backtest, no new
gate, no new verdict, no re-score, no count change, **no change to gate code or
`docs/DECISIONS.md`; adoption stays the lead's call**. **Card written and pushed before any
number of this lane's simulations is computed.**

Numbers read before this card: regime-null-4's record and tables (seed 7401; (b) largest size
6.8% on M44 S b < 0, largest power cost 4.4 on M49), regime-null-3's record (seed 7301;
SQ-both on D86, D86f, D88), the W80-W105 records' summary lines in `research/gate-null.md`
(frequency, rows, dose acf1, regime-line flags; used only for the screen in section 5), and
these **design facts** from the loaders (no simulation): rows, span, rows each side of
2009-01, NW lags, controls, the dose's lag-1 acf on the rows, and how many grid months come
before the real dose's first value:

| Design | rows | span | pre / post 2009 | lags | controls | acf1 (rows) | grid months before dose start |
|---|---:|---|---|---:|---:|---:|---:|
| M44 (W44) | 427 | 1990-01..2025-07 | 228 / 199 | 3 | 4 | 0.968 | 0 |
| M49 (W49) | 402 | 1991-04..2024-09 | 213 / 189 | 12 | 3 | 0.990 | 0 |
| D88 (W88, weekly) | 886 | 2008-06..2025-09 | 28 / 858 | 4 | 4 | 0.975 | 0 |
| M43 (W43) | 786 | 1960-01..2025-06 | 588 / 198 | 3 | 0 | 0.936 | 0 |
| M72 (W72) | 333 | 1996-03..2023-11 | 154 / 179 | 3 | 3 | 0.968 | 52 |
| M77 (W77) | 849 | 1954-01..2024-09 | 660 / 189 | 12 | 3 | 0.942 | 47 |
| M79J (W79 JP leg) | 458 | 1986-07..2024-08 | 270 / 188 | 18 | 0 | 0.976 | 155 |
| D86 / D86f (W86, weekly) | 848 | 2008-09..2025-09 | **13** / 835 | 4 | 4 | 0.928 | 0 |
| M79U (W79 US leg) | 457 | 1952-01..1990-01 | 457 / **0** | 18 | 0 | 0.917 | 94 |

Also, before this card: one 100-sim group each of M77, D88 and M44 cell G on a throwaway seed
(1) to time the run (18, 13 and 8 s; output discarded).

FRED retirement (fred-exit-1, lane rules 01:00 UTC): no FRED-origin file is read. M48 (W48's
rows, FRED INVCMRMTSPL) is **not re-run (FRED retired)**; its regime-null-4 numbers stand as
recorded and enter the rule as recorded (section 4). Inputs here: private dataset P6 (registry id; source name removed after the 05:36 UTC data rule, design unchanged) and
French factors (M44), FDIC (M49), CFTC TFF and the cached Yahoo SPY file read as it is (D88; no
request to any Yahoo host), NOAA nClimDiv and French industries (M43), EIA (M72), BLS CES json
(M77), Japan MOF JGB curve (M79J). No download.

## 1. Rule under test (unchanged from regime-null-4)

**(b)** = SQ-both and not (STEP and FLAG), exactly regime-null-4's card section 1 and code
(`regimenull4.masks`): SQ-both = s t >= 2, shifted rank <= 2 of 41 (earlier-only k 25..103
months / 27..105 weeks), and, when the dose's acf1 >= 0.8, the gating surrogate family's rank
<= 2 (IAAFT if end gap > 1, else phase); FLAG = #272's regime line at 2009-01-01 (|Delta_x| >=
0.25, |Delta_y| >= 0.10, sign(Delta_x Delta_y) = predicted sign, >= 24 rows a side); STEP = >= 24
rows a side, |Delta_x| >= 0.5, the dose's least-squares single mean break (15% trim) within 24
months (104 weeks) of 2009-01. Shown, not in the rule: B-flag (SQ-both and not FLAG). **K (a) is
not computed** (not adopted, fails its power line twice; no BP t-null draws in this lane).

The per-sim code is `regimenull4.run_cell` minus the BP draws (which use their own generator,
so the doses, planted effects and placebo legs follow the same stream). As in regime-null-4,
every design uses the generic SQ-both (earlier-only shifts, generic family choice), not each
gate's own variant (W43's own gate used both-way shifts; W79's IAAFT per leg).

## 2. Designs and seeds (fixed now)

- **Second seed 7501** (disjoint from 7201, 7301, 7401; generators seeded
  [7501, base design, cell, ...]).
- **M44, M49**: regime-null-4's designs (phi 0.969 / 0.991, power R2 2% / 5%), all eight cells,
  seed 7501; **pooled** with regime-null-4's seed-7401 checkpoints (same code path).
- **Newly sized on seed 7501** (one seed each): **D88** (regime-null-3's design: phi 0.969,
  R2 1%, weekly, sign +), **M43** (W43: Food minus beta x market m+2..m+4, NW 3, intercept only,
  sign -, phi 0.94, R2 2%), **M72** (W72: WTI futures excess m+2..m+4, controls c12 c1 rv, NW 3,
  sign -, phi 0.96, R2 2%), **M77** (W77: French market m+2..m+13, controls c12 c1 rv, NW 12,
  sign +, phi 0.939, R2 5%), **M79J** (W79's JP leg: 12-month 10-year zero excess m+2..m+13,
  intercept only, NW 18, sign +, phi 0.976, R2 5%). phi = the gate's recorded dose acf1; R2 as
  regime-null-4 (2% on 3-month outcomes, 5% on 12-month, 1% weekly).
- **Cells**: G, S (-1 SD step from 2009-01), D (-1 SD 2009-01..2013-12), R (real dose
  IAAFT-resampled on the grid) null; P-/P+, PS-/PS+ power. **R is not run on M72, M77, M79J**:
  their real dose starts 47-155 months after the grid start (table), so the grid copy would be
  a flat fill; their null cells are G, S, D.
- **Sims per cell (as regime-null-4)**: 3,000 per null cell, 1,000 per power sign, per seed.
  Pooled M44 / M49: 6,000 per null cell (1 SE at 7.5% = 0.34), 2,000 per sign.
- **Outside the class, not re-run, reported**: D86 and D86f have 13 rows before 2009 (< 24),
  so STEP and FLAG cannot fire and (b) = SQ-both identically; their (b) rates are regime-null-3's
  SQ-both rates (seed 7301; re-running them would redo a "do not redo" analysis and add nothing
  on (b)). W79's US leg has no row after 2008: (b) = SQ-both identically; not simulated.
- D46, D46f, M47: regime-null-4's seed-7401 numbers, recomputed from its checkpoints (one seed).

## 3. Pooled-seed rule (fixed now)

A design's rate is the pooled rate over every seed run on it with this code: the per-sim
arrays of the seeds are concatenated and the rate read once (equal n, so the mean of the two
seeds' rates). Pooled designs: M44, M49 (7401 + 7501). All others: their one seed. Per-seed
rates of M44 and M49 are shown, not in the rule.

## 4. Adoption rule (fixed now; point estimates decide)

The **sized class** = D46, D46f, M44, M47, M48 (as recorded), M49, D88, M43, M72, M77, M79J.
(b) **qualifies for adoption** only if both lines hold on it:

- **Size line 7.5%**: (b)'s false-pass rate <= 7.5% in every null cell run of every design of
  the sized class, both signs (pooled where two seeds). Within 1 SE of the line is flagged
  borderline; the point estimate decides.
- **Power line 5 points**: on every design of the sized class, (b)'s power (P cells, mean of the
  two signs, pooled where two seeds) is at most 5 points below SQ-both's.
- M48 enters as recorded by regime-null-4 (largest (b) rate 4.3%, cost 4.1 points); the record
  also states whether the verdict would differ without M48.
- D86, D86f, W79 US are reported, not in the rule ((b) cannot act there).
- If (b) qualifies, the record says what adoption would change (a `docs/DECISIONS.md` entry
  before the card of any gate that uses it; past passes; counts). This lane re-scores nothing.
- SQ-both's own size is reported against the same line (where the oversize lives), not part
  of the rule.

## 5. Class screen of W80-W105 (rule fixed now; from the records, no computation)

A gate is **in the class** (the regime flag and STEP can act on it) iff all hold: (1) one
outcome series (not a panel or cross-section); (2) a monthly or weekly row grid with a
persistent dose, not an event study; (3) the dose's lag-1 acf >= 0.9 as the record prints it;
(4) at least 24 rows on each side of 2009-01-01 in the gate's row window. Each gate W80-W105
(W92, W94 unused) gets a row: in / out (which condition), and whether its inputs are
FRED-origin (sizing then not re-runnable). Screened-in gates are listed for a follow-up
sizing lane; they are **not** sized here and are not in the section-4 rule.

## 6. Past passes (descriptive, no re-score)

regime-null-4's past-pass table (W32, W36, W45, W53, W73, W79 JP) is cited, not recomputed.
**W99** (wide-60, kill-only pass, killed by R99) is added: its inputs are H.8 copies held from
FRED/ALFRED, so STEP is **not re-runnable (FRED retired)**; the row reports the record's 2009
line (FLAG easy side, Delta_x +0.98, Delta_y +0.19) and what (b) would do: kill W99 iff the
dose's least-squares break lies in 2007-01..2011-01 (unknown here).

## 7. Guesses (before any number)

- M44 pooled: (b)'s S b < 0 rate 5.5-7.0% (seed 7501 alone 4.5-7.5%); P(M44 S over 7.5% pooled)
  15%. M49 pooled power cost 3.5-5.0; P(over 5) 20%.
- D88: SQ-both S near 7% (regime-null-3), (b) brings it to 3-5% (28 rows before 2009: STEP
  fires rarely and FLAG needs the 24 rows; P((b) changes D88 by > 1 point) 50%).
- M43 (588 rows before 2009, 3-month outcome): SQ-both oversize smaller than M44's (S 6-10%);
  M72, M77, M79J: SQ-both S 8-13% where the outcome shifts after 2009, (b) 4-7%.
- Power cost of (b) on the new designs 1-5 points; P(some design over 5) 30%.
- P((b) qualifies) 45%.
- Screen: most W80-W105 monthly gates are in the class (persistent macro doses since the
  1970s or earlier); about half have FRED-origin inputs.

## Output

`research/regime-null-5.md` (record with Limits), `research/results/regime-null-5-sim.md`
(tables), code `research/lib/regimenull5.py` (checkpoints per design and cell in the lead's
scratch dir), offline tests `tests/test_regimenull5.py`. One `note` row in `tries.md`
(methods study, not a try). CPU only, BLAS threads 1, at most 3 worker processes, RSS < 4 GB
total.
