# power-floor-1: with R1's synthetic floor on every kept row, the 73 kept gates had a median power of 2.0% at a pooled IR of 0.30 (0.6% at 0.15), none reaches 50%, and about 4.2 passes would be expected if every gate carried IR 0.30; the floor binds in 28 rows and lifts all 7 below-bar critical values above the bar

Methods lane `power-floor-1`, 2026-12-15 (UTC), lead 4 (DEEPER). Branch from `main` a62ed8a4,
PR #591. Card [`cards/power-floor-1.md`](cards/power-floor-1.md), a design note pushed before
any number (97a49e54). **Post hoc by construction**: no gate, nothing re-scored, no verdict,
**no count change**, no download. SUMMARY and BAR are not edited.

- Code: `research/lib/powerfloor1.py`; tests `tests/test_powerfloor1.py` (6, offline).
- Numbers: [`results/power-floor-1.md`](results/power-floor-1.md) / `.json` (every row).
  Per-design outputs in `<cache>/power-floor-1/` (not committed).
- Every run was under the P8 open-audit hook (`research/lib/p8audit.py`) with
  `GRIMSTRADE_P8_REPRODUCE` unset. One refusal in the first run (W59, below), reported and not
  worked around; since the review of #591 the script refuses W59 itself before any load, and a
  default run exits 0.
  No held P0 or P8 row was read; nothing under `gate-power-4/p0-held-2026-12-15/` was read.
- CPU: at most 3 worker processes, one BLAS thread each; no GPU. The synthetic values took
  about 15 minutes in all (W40 9 minutes, W18 6 minutes, the rest seconds each). The finer grid
  took 13 s for W41, 5 minutes for W40, 4 minutes for W18 and 66 s for W126.

## Verdict, plainly

1. **R1's column now covers every kept row with a pooled calendar: 73 rows.** These are
   power-scale-recompute-1's 67 less W59 (66), gate-power-4's six and W96's open copy. The
   reading is the lower of the mean-t and direct-Sharpe readings, against R1's value
   max(c_own, c_syn). **At a pooled per-year IR of 0.30 the median power is 2.0%. No row reaches
   50%, and about 4.2 passes would be expected if every gate carried that IR. At IR 0.15 the
   median is 0.6% and about 0.7 passes would be expected.** All 73 rows are "large only" in
   the card's classes. No row reaches 70% at IR 0.30 under any rule.
2. Beside it, on the same 73 rows: at the bar 3.209 the median is 12.9% at IR 0.30 (3.9% at
   0.15), with 11.2 passes expected. Against c_own alone it is 3.0% (0.7%), with 5.7 expected.
   #578's 67 rows had 12.8% and 2.6%.
3. **The floor binds in 28 of 73 rows** (c_syn > c_own; median lift 0.38). **All 7 rows whose
   real-null value was at or below the bar now have R1's value above it**: W35 2.42 -> 3.38,
   W68 2.67 -> 4.72, R32, W103, W32, W41 and W106. The median R1 value is 4.01, and the median
   c_syn is 3.67. W35 was the only row with 50% against c_own (68.0% at IR 0.30). Against R1's
   value it has 32.0%.
4. **The finer r grid (#578's follow-up) lowers the sparse event rows a lot, and W126.** On the
   coarse grid their target IR fell in the first grid step, and linear interpolation across it
   read high. Against R1's value at IR 0.30, W41 falls from 38.6% to 10.5%, W40 from 7.5% to
   1.8% and W18 from 6.7% to 1.7%. **W126** (gate-power-4's row; run on the lead's call after the
   review of #591: its first coarse step is at mean-t IR 1.07 with 93.7% power) falls from
   **26.4% to 4.7%** (0.15: 13.2% to 0.7%). The fine figures decide (card). The coarse-only
   aggregate is 2.2% / 0.7%, with 4.8 / 1.1 passes expected.
5. The best rows against R1's value at IR 0.30 are W111 33.8%, W35 32.0%, R106 28.0%, W125
   27.6% and W128 26.3%. All the others are below 21% (W126 4.7% on the fine grid). Eleven other
   coarse-grid rows have IR 0.30 inside their first grid step (either reading): R111, W121,
   W127, W22, W25, W26, W28, W30, W86, W88, W93. Their power against R1's value at that step is
   only 1.2-6.9%, so the chord can add at most that much; only W126 mattered.
6. Plainly: R1's floor changes the picture only a little against #578's rule (b) (median 3.0% ->
   2.0%). The kept gates could not have found an effect of paper size (pooled IR 0.30) except
   by luck, let alone a realistic live one (0.15). Nothing is re-scored and no count changes.

## 1. Rows

| set | rows | source of the draws | c_syn |
|---|---:|---|---|
| power-scale-recompute-1 | 66 | its cached 20,000 draws (t and direct Sharpe), read as they are | new, this lane |
| gate-power-4 | 6 | its cached draws and c_syn (`gate-power-4/pooled/`) | as recorded |
| W96 (open copy, held-rows-rebuild-3) | 1 | new: powerscale1's method on the open-copy design | new, this lane |

- **W59 is out.** `gatepower2.load` refused its design: since p8-gap-3 (33b1bfa0, 2026-12-09
  23:01 UTC) W59 is in `snaps.GP2_UNTOUCHED_P8_RUN`, whose gate-power-2 designs and draws are
  refused. Its capture run read another gate's P8 vintages before W59's fits, but its own inputs
  hold no P8 value. #578 rebuilt W59 before that commit. Its recorded figures stand ("recorded
  power figures stand; only the cached draws are refused"), but no c_syn can be computed here.
  This lane did not read #578's cached W59 draws. **For the lead:** whether #578's 67-row
  figures should drop W59 is a custody call. It moves nothing here.
- **Out as before:** the 13 held custody rows other than W96 (W48 stays held, per the lead's
  ruling on #589), R36 and W50 / W53-W55 (withdrawn), the P0-held rows, the other 10 refused rows
  (W56, W74, W58, W91, W95, W98-W101, W108), and the 7 kept rows with no period calendar (W105,
  W109, W110, W120, W123, R123, W124).

**Checks:**
- From #578's cached draws, its recorded (a) and (b) lower figures and c_own recompute equal
  (relative 1e-12) in all 66 rows.
- gate-power-4's recorded (a), (b) and (c) figures recompute equal in all six.
- The reproduction (draws with t >= 3.19 among the first 1,000 at r 1% and 4%) is an **exact
  count** match in all 73 rows. That includes W96's new draws against its recorded
  `bar_family` (30.4% and 93.3%).
- The fine-grid draws reproduce in all four rows (W41, W40, W18, W126): the t's at r 0 and at
  r 0.25-4% equal the cached coarse draws' t's (largest relative gap 0.0).
- Every design has one row per period-market cell (no shared cells).

## 2. The synthetic value (card method, as run)

`gatepower4.syn_crit`, which equals `powercalib1.design_power`'s `null_crit` draw for draw, gives
the (1 - 0.10/150) quantile of 100,000 synthetic null DK t's. Its inputs:
- the design's own dose grid at k = 0;
- synthetic noise (design_power's default cell);
- the design's own DK lags;
- ppy = round(periods / years);
- seed [4242, T, M].

**Effects:** 7 designs are two-way: gate-power-4's five two-way gates plus W64 and R64 (their
projection spans the period dummies). The other 66 are market effects only, and for a single
series that is an intercept. Controls are not carried (as in gate-power-4).

Highest c_syn: W30 5.18 (a 21-year single series), W127 5.04 and R64 5.03 (24-year panels),
then W28 4.75 and W68 4.72. Where c_own
is very high the floor does not bind: W69 10.68, W64 8.55, W112 7.03, R117 6.51 against c_syn
3.7-4.4. The real nulls there are much wider than synthetic noise, as R1 expects of a floor.

## 3. Aggregates (lower reading; card's deciding set: 73 rows, fine grid for W41 / W40 / W18 / W126)

| pooled IR | rule | rows reaching | rows >= 50% | median | expected passes |
|---:|---|---:|---:|---:|---:|
| 0.15 | (a) bar 3.209 | 73 | 0 | 3.9% | 3.9 |
| 0.15 | (b) c_own | 73 | 0 | 0.7% | 1.1 |
| 0.15 | **(c) R1 value** | 73 | 0 | **0.6%** | **0.7** |
| 0.30 | (a) bar 3.209 | 73 | 2 | 12.9% | 11.2 |
| 0.30 | (b) c_own | 73 | 1 | 3.0% | 5.7 |
| 0.30 | **(c) R1 value** | 73 | 0 | **2.0%** | **4.2** |

(Before W126's fine grid: (c) 2.0% / 4.4 at IR 0.30. W126's 4.7% is still above the median, so
the median does not move; the review's estimate of about 1.9% assumed W126 near 1.4%.)

- Classes on rule (c): realistic 0, moderate 0, large only 73.
- The two rows with 50% at the bar are W125 and W128 (58.3% and 56.3%). Against R1's value
  they have 27.6% and 26.3%.
- **By set, (c) at IR 0.30:**
  - #578's 66 rows: median 1.8%, 3.4 passes expected.
  - gate-power-4's six: 4.1%, 0.7 passes expected (14.9% and 0.9 with W126's coarse figure).
  - W96: 15.2%. It has c_own 3.22 and c_syn 3.37, so the floor binds.

## 4. Finer r grid for the sparse event rows (#578 follow-up) and W126 (lead's call)

The draws use r = 0, 1e-6, 2.5e-6 ... 0.04 (16 points), with the same 20,000 draws and the same
seed as #578 (W126: gate-power-4's 20,000 pooled draws, its own load and set-up). The mean-t IR
grows as sqrt(r):
- W40: 0.25 at r 1e-5, 0.81 at 1e-4, 2.55 at 1e-3;
- W18: 0.28 / 0.89 / 2.83 at the same r;
- W41: 0.04 / 0.14 / 0.43;
- W126: 0.07 / 0.21 / 0.67.

On the coarse grid the first step (r 0.25%) was already at IR 4 or more for W40 and W18. The
power curve is convex in IR near zero, so interpolating linearly across that step read high.

| Gate | (c) coarse 0.15 / 0.30 | (c) fine 0.15 / 0.30 | fine, mean-t / direct reading at 0.30 |
|---|---|---|---|
| W41 | 19.3 / 38.6 | 1.3 / **10.5** | 10.5 / 25.8 |
| W40 | 3.7 / 7.5 | 0.2 / **1.8** | 1.8 / 99.9 |
| W18 | 3.4 / 6.7 | 0.2 / **1.7** | 1.7 / 85.0 |
| W126 | 13.2 / 26.4 | 0.7 / **4.7** | 4.7 / 10.4 |

The two readings part widely for W40 and W18. The direct Sharpe reaches IR 0.30 only at an r
where the mean t shift is already large. The lower (mean-t) counts, as the R1 note asks.

## 5. gatepower4 nits (review of #570)

- The module docstring now lists the `pooled` subcommand, and `report <day>` with its argument.
- `pooled_report`'s reproduction check is now exact: the same count of the first 1,000 draws,
  where it used to allow 0.001. The six rows pass it exactly, so the gate-power-4 record's
  "equals" is accurate as written. No number changes.

## Limits

- c_syn is a floor: synthetic noise, dose only, no controls, and the house DK t even for rows
  whose own statistic was Newey-West (W79, the one gate-power-3 own-statistic row with a
  calendar). Market effects only wherever the projection does not span the period dummies.
- c_own comes from 20,000 draws, so about 13 lie beyond it, which makes it noisy. c_syn comes from
  100,000 draws (about 67 beyond).
- The rest of #578's limits carry over: t only (no rank, no #284 condition), a lag-0 linear
  plant, years taken as a calendar span, and power interpolated linearly in IR. That
  interpolation is on the fine grid for W41, W40, W18 and W126. Eleven other rows have IR 0.30
  inside their first coarse step (R111, W121, W127, W22, W25, W26, W28, W30, W86, W88, W93;
  from the JSON, `checks.first_step`). Their power against R1's value at that step is 1.2-6.9%,
  so their figures at 0.30 read high by at most that much; only W126 mattered, and it is on the
  fine grid. The medians are if anything slight upper bounds.
- W59 and the 10 other refused rows, the 7 rows without a calendar and the held rows have no R1
  figure.

## Follow-ups

- For the lead: W59's place in #578's 67-row figures (section 1).
- WIDER: R1 figures for the refused rows once an open dose exists (held-rows lanes).

## Rows in `tries.md`

One note row (no gate, nothing re-scored), and one correction note row after the review of #591
(W126 on the fine grid; aggregate 4.4 -> 4.2 expected passes).

## Dated note 2026-12-15 (gate-power-5, #615)

W97 and W102, cured on BEA's release-archive files by held-rows-cure-4 (#613), were put on this
column by this lane's W96 steps unchanged (20,000 pooled draws, reproduction exact; c_syn 3.41
and 3.23). Against R1's value at IR 0.30 (0.15): W97 31.6% (8.3%), W102 24.2% (2.8%), both on the
mean-t reading alone (their direct-Sharpe reading never reaches 0.30). With them the column has
**75 rows: median 2.0% to 2.2% at IR 0.30 (0.6% to 0.7% at 0.15), expected passes 4.2 to 4.8 (0.7 to
0.8), still no row at 50%**; floor binds in 29 of 75, and 8 below-bar real-null values move above
the bar (W102 2.83 to 3.23). This record's 73-row figures stand as computed. Details:
[`gate-power-5.md`](gate-power-5.md).
