# eng-stepflag-1: a helper that applies rule (b) the same way on every new gate (2026-12-08)

Engineering lane (desktop lead), follow-up of regime-null-5 (#422) and of the `docs/DECISIONS.md`
entry of 2026-12-08 ("regime-step kill, rule (b), adopted"). This is tooling, not a test: no strategy,
no gate, no card, no tries row, counts unchanged. **No past verdict changes and no past gate is
re-scored**: existing callers of `gatenull6.dry_run_line` print exactly what they printed before.
No download. The only data read are cached MoF JGB yields (zc-widen-1 cache, for the real-row
check in section 3). No FRED-origin file, no Yahoo host.

## 1. What was built

`research/lib/gatenull6.py`:

- `regime_step_check(dose, outcome, rows, predicted_sign, freq, horizon, sq_both=None) -> StepCheck`.
  `rows` are the gate's row dates, aligned with `dose` and `outcome` (one outcome series: panel
  gates are out of scope and should not call it). `freq` is "monthly" or "weekly", `horizon` the
  outcome's length in grid steps, and `sq_both` says whether the gate passes the status-quo rule
  (None in a dry run, before the true t is known).
  - **Scope**: weekly rows with any horizon, or monthly rows with a 3- or 12-month outcome; dose
    lag-1 acf >= 0.9 on the gate rows; at least 24 rows on each side of 2009-01-01. When a gate is
    out of scope, `why_out` gives every reason that fails.
  - **STEP / FLAG / Delta / break**: computed by regime-null-4's own functions, left unchanged
    (`regimenull4.delta_cols`, `ls_break`, `step_mask`, `flag_mask`). The grid is the one the
    sized code used: month index `12 y + m - 1`, or the week `regimenull2.wk` (Saturday to
    Friday), with cut `mi(2009, 1)` / `wk(2009-01-01)` and a window of 24 months / 104 weeks.
    STEP: |Delta_x| >= 0.5, and the dose's least-squares single mean break (each segment at least
    15% of the rows, `ceil(0.15 n)`) lies within the window. FLAG: |Delta_x| >= 0.25,
    |Delta_y| >= 0.10, and sign(Delta_x Delta_y) equals the predicted sign. Delta = (mean from the
    cut minus mean before) / SD (ddof 1) over all gate rows. These are computed, and shown, even
    when the gate is out of scope.
  - **Verdict**: "out of scope"; "(b) kills" (in scope, `sq_both=True`, STEP and FLAG); "(b) kills
    if the gate passes SQ-both" (the same with `sq_both=None`, i.e. in a dry run); otherwise
    "(b) does not act". It is kill-only: `sq_both=False` never turns into a pass.
  - Rows with a NaN dose or outcome are dropped (as `regime_flag` does). Rows are sorted by the
    grid. Two rows on one grid step, a bad `freq` or sign, or lengths that differ raise ValueError.
  - acf1 is the standard lag-1 acf (`gatenull6.acf1_cols`, as `gatenull2.acf1`), the estimator
    the gate records report.
- `step_check_text(sc)` and `dry_run_line(gid, rf, sign, pre=None, step=None)`: with `step=` the
  line gets one more sentence, e.g. (W79 JP, real rows):

  > Regime-step check (rule (b), DECISIONS.md 2026-12-08): monthly rows, 12-month outcome, 458 rows
  > (270 before / 188 from 2009-01-01), dose acf1 0.976: in scope; STEP no (Delta_x -1.02 SD, dose
  > break 2012-05-28, +40 months from the cut, window +-24); FLAG yes (Delta_y -0.45 SD, favours
  > b > 0, predicted b > 0); verdict: (b) does not act.

**Wiring.** Every gate lane already prints `gatenull6.dry_run_line`. A new gate card in scope
passes `step=regime_step_check(...)` in its dry run and record. The pointer is in
`research/protocol.md` (rule (b) line), and the DECISIONS entry's parenthetical now names the
helper. No existing caller was changed: past gate scripts and records stay as they are.

## 2. Equality with the sized code (synthetic)

`tests/test_stepflag.py::test_equals_regimenull4_masks_on_random_designs`: 120 monthly designs
(1990-01 to 2024-12) and 120 weekly designs (from 2004-01-06, 700 rows). Each is a persistent
AR(1) dose with a random step (-1, 0 or +1) at a random row, plus an outcome with a random
post-2009 shift. regime-null-4's `masks` is fed the `delta_cols` / `ls_break` arrays built on its
own grid (with SQ-both forced to pass), for both predicted signs. The helper's STEP, FLAG and
kill agree with `masks["STEP"]`, `masks["FLAG"]` and `masks["B"]` on every design, and Delta_x
matches to float precision. The designs include both kills and non-kills. A second test checks
that Delta_x, Delta_y and FLAG equal #272's `regime_flag` on monthly rows.

Why there is no equality check on regime-null-5's checkpoints: the checkpoints store each
simulation's dx, dy and break row, but not its dose. The helper takes series, so it cannot be fed
from them. Instead the helper calls the same functions the checkpoints were computed with, and
the test above checks the glue around them (grid, cut, window, order, NaN, sides).

## 3. Equality on real rows

`research/lib/engstepflag1.py` runs the helper on W79's JP leg. These are the real rows of
regime-null-5's M79J design (spread-unseen-1's `build("JP", jp_curve())`, 458 monthly rows,
12-month outcome). W79 JP is the one row of `research/results/regime-null-4-past.md` whose inputs
are free, cached and not FRED-origin.

| | Delta_x | Delta_y | break | STEP | FLAG |
|---|---:|---:|---|---|---|
| regime-null-4-past.md (recorded) | -1.02 | -0.45 | 2012-05 | no | FLAG |
| `regime_step_check` | -1.02 | -0.45 | 2012-05 | no | yes |

`regimenull4`'s own path on the same rows gives identical floats, the same break row, and the
same STEP and FLAG (`identical`). The case is a good one: |Delta_x| is large and FLAG fires, but
the break is 40 months from the cut, so (b) does not act. This matches the record ("(b) changes
none of ... W79 JP"). It is descriptive only: W79 is not re-scored.

## 4. Tests (offline, seeded synthetic series; `tests/test_stepflag.py`, 13)

- In scope, monthly 3- and 12-month: STEP and FLAG give "(b) kills" with `sq_both=True`, the
  conditional verdict with None, and "does not act" with False (kill-only).
- STEP false from size alone (|Delta_x| 0.39, break 17 months from the cut, FLAG yes). STEP false
  from location alone (a 2014 step: |Delta_x| large, break more than 24 months out).
- FLAG false on the wrong predicted side, and on an outcome with no post-2009 shift.
- Scope: monthly 1- and 6-month outcomes are out (STEP and FLAG are still shown). acf1 < 0.9 is
  out. 23 rows before 2009 is out; 24 is in.
- Weekly: any horizon (1, 4, 13) is in. A step about 74 weeks after the cut fires; about 125
  weeks after does not (104-week window).
- Break-segment minimum: D88's shape (886 weekly rows from 2008-06, 28 before the cut week).
  STEP never fires, even on a -2 SD step exactly at 2009, because the 15% trim puts the earliest
  break past 104 weeks. With a 1% trim the same dose breaks at the cut. Monthly trim edge: a
  step 3 rows from the start cannot be the break (the first allowed row is row 6 of 40).
- Shuffled rows give the same answer. NaN rows are dropped. Bad inputs raise ValueError.
  `dry_run_line` changes only when `step=` is given.

## 5. A convention to know (not changed)

The sized code splits weekly rows at the grid week of the cut, not at the date. `wk(2009-01-01)`
is the week from Saturday 2008-12-27 to Friday 2009-01-02, so a weekly row dated 2008-12-27..31
(for example a Tuesday COT row on 2008-12-30) counts as "from 2009" for STEP and FLAG. #272's
date-based `regime_flag` line counts it as before 2009. The helper follows the sized code, as the
brief asks; the tests pin this. It moves one row out of hundreds, so the two FLAG answers can
differ only when a Delta sits at its threshold. Monthly rows are unaffected (month index = date).

**Lead's call (review of PR #433):** this convention is the rule. The weekly split follows the
sized code (grid week of the cut, from Saturday 2008-12-27), because that is what was sized; the
DECISIONS entry of 2026-12-08 carries it as a one-line clarification.

## Checks

`uv run ruff check .`, `uv run ruff format --check .`, `uv run mypy`, `uv run pytest -q` (full
suite, no `-n`): see the PR.

## Follow-ups

- None needed for the rule. If a lane sizes (b) on 1-month outcomes (regime-null-5's DEEPER
  follow-up) and the lead widens the scope, change `SCOPE_H_M` in `gatenull6.py`. That is one
  constant, and the scope test pins it.
