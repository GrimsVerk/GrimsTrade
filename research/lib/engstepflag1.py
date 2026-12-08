"""Lane eng-stepflag-1: real-row check of `gatenull6.regime_step_check` (rule (b), DECISIONS.md
2026-12-08) against regime-null-4's recorded past-pass table.

W79's JP leg (spread-unseen-1; the real rows of regime-null-5's design M79J) is the one past
gate in `research/results/regime-null-4-past.md` whose inputs are free, cached and not
FRED-origin (MoF JGB yields via the zc-widen-1 cache). The helper must give the recorded
Delta_x, Delta_y, break month, STEP and FLAG. Descriptive: W79 is not re-scored.

    uv run python -I research/lib/engstepflag1.py      # prints the comparison (needs the cache)
"""

from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))

# regime-null-4-past.md, row "W79 JP": Delta_x, Delta_y, break month, STEP, FLAG
RECORDED = {"dx": -1.02, "dy": -0.45, "brk": "2012-05", "step": False, "flag": True}


def main() -> None:  # pragma: no cover - needs the cache
    import gatenull6 as g6
    import spreadunseen1 as su

    jp = su.build("JP", su.jp_curve())
    rows = [su.to_date(m) for m in jp.rows]
    x = [jp.dose[m] for m in jp.rows]
    y = [jp.y[m] for m in jp.rows]
    sc = g6.regime_step_check(x, y, rows, su.SIGN, "monthly", su.H)
    rf = g6.regime_flag(rows, x, y, su.SIGN)
    assert sc.break_date is not None
    got = {
        "dx": round(sc.delta_x, 2),
        "dy": round(sc.delta_y, 2),
        "brk": f"{sc.break_date.year}-{sc.break_date.month:02d}",
        "step": sc.step,
        "flag": sc.flag,
    }
    print(g6.dry_run_line("W79 JP", rf, su.SIGN, step=sc))
    print(f"recorded {RECORDED}")
    print(f"helper   {got}")
    print("recorded table: " + ("equal" if got == RECORDED else "DIFFERENT"))
    # regime-null-4's own path on the same rows (as `regimenull4.one_gate` builds it)
    import numpy as np
    import regimenull4 as r4

    c = np.array(jp.rows)
    cut = r4.r2.mi(2009, 1)
    xa = np.array(x)[:, None]
    dx = r4.delta_cols(xa, c >= cut)
    dy = r4.delta_cols(np.array(y)[:, None], c >= cut)
    brk = r4.ls_break(xa)
    same = (
        dx[0] == sc.delta_x
        and dy[0] == sc.delta_y
        and sc.break_date == rows[int(brk[0])]
        and bool(r4.step_mask(dx, brk, c, cut, r4.STEP_WINDOW_M)[0]) == sc.step
        and bool(r4.flag_mask(dx, dy, su.SIGN, c, cut)[0]) == sc.flag
    )
    print("regimenull4 path, full precision: " + ("identical" if same else "DIFFERENT"))


if __name__ == "__main__":  # pragma: no cover
    main()
